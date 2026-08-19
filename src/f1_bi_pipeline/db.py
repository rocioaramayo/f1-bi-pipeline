from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


@dataclass(slots=True)
class Database:
    engine: Engine

    @classmethod
    def from_url(cls, url: str) -> "Database":
        return cls(create_engine(url, future=True))

    def run_sql_file(self, path: Path) -> None:
        script = path.read_text(encoding="utf-8")
        batches = [batch.strip() for batch in script.split("\nGO") if batch.strip()]
        with self.engine.begin() as connection:
            for batch in batches:
                connection.exec_driver_sql(batch)

    def get_loaded_seasons(self) -> set[int]:
        query = text("SELECT DISTINCT season FROM core.dim_race")
        with self.engine.begin() as connection:
            result = connection.execute(query).scalars().all()
        return {int(row) for row in result}

    def get_last_successful_load(self) -> datetime | None:
        query = text(
            """
            SELECT MAX(completed_at_utc)
            FROM audit.pipeline_run
            WHERE status = 'SUCCESS'
            """
        )
        with self.engine.begin() as connection:
            value = connection.execute(query).scalar_one_or_none()
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value

    def start_pipeline_run(self, mode: str) -> int:
        query = text(
            """
            INSERT INTO audit.pipeline_run (pipeline_name, run_mode, status, started_at_utc)
            OUTPUT INSERTED.pipeline_run_id
            VALUES ('f1_bi_pipeline', :mode, 'RUNNING', SYSUTCDATETIME())
            """
        )
        with self.engine.begin() as connection:
            return int(connection.execute(query, {"mode": mode}).scalar_one())

    def finish_pipeline_run(self, pipeline_run_id: int, status: str, message: str | None) -> None:
        query = text(
            """
            UPDATE audit.pipeline_run
            SET status = :status,
                message = :message,
                completed_at_utc = SYSUTCDATETIME()
            WHERE pipeline_run_id = :pipeline_run_id
            """
        )
        with self.engine.begin() as connection:
            connection.execute(
                query,
                {
                    "pipeline_run_id": pipeline_run_id,
                    "status": status,
                    "message": message,
                },
            )

    def upsert_dataframe(self, table_name: str, frame: pd.DataFrame, key_columns: list[str]) -> None:
        if frame.empty:
            return

        staging_table = f"stage.{table_name}"
        target_table = f"core.{table_name}"
        frame = frame.drop_duplicates(subset=key_columns).copy()

        with self.engine.begin() as connection:
            connection.exec_driver_sql(f"TRUNCATE TABLE {staging_table}")
            frame.to_sql(
                name=table_name,
                schema="stage",
                con=connection,
                if_exists="append",
                index=False,
                method="multi",
            )

            update_columns = [column for column in frame.columns if column not in key_columns]
            join_condition = " AND ".join([f"target.{col} = source.{col}" for col in key_columns])
            update_set = ", ".join([f"target.{col} = source.{col}" for col in update_columns])
            insert_columns = ", ".join(frame.columns)
            insert_values = ", ".join([f"source.{col}" for col in frame.columns])

            merge_sql = f"""
            MERGE {target_table} AS target
            USING {staging_table} AS source
              ON {join_condition}
            WHEN MATCHED THEN
              UPDATE SET {update_set}
            WHEN NOT MATCHED BY TARGET THEN
              INSERT ({insert_columns})
              VALUES ({insert_values});
            """
            connection.exec_driver_sql(merge_sql)

    def replace_prediction_snapshot(self, frame: pd.DataFrame) -> None:
        if frame.empty:
            return
        with self.engine.begin() as connection:
            connection.exec_driver_sql("TRUNCATE TABLE ml.race_predictions")
            frame.to_sql(
                name="race_predictions",
                schema="ml",
                con=connection,
                if_exists="append",
                index=False,
                method="multi",
            )
