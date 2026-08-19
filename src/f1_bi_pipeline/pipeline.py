from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd

from .api import FastF1Client
from .config import Settings
from .db import Database
from .transforms import (
    constructor_standings_from_results,
    driver_standings_from_results,
    normalize_prediction_frame,
    race_frame_from_schedule,
    results_frame_from_fastf1,
)


@dataclass(slots=True)
class Pipeline:
    settings: Settings
    database: Database
    api_client: FastF1Client

    @classmethod
    def build(cls) -> "Pipeline":
        settings = Settings()
        database = Database.from_url(settings.sqlalchemy_url())
        api_client = FastF1Client(
            cache_dir=settings.fastf1_cache_dir,
        )
        return cls(settings=settings, database=database, api_client=api_client)

    def initialize_database(self, root: Path) -> None:
        self.database.run_sql_file(root / "sql" / "01_schema.sql")
        self.database.run_sql_file(root / "sql" / "02_power_bi_views.sql")

    def run(
        self,
        mode: str,
        start_season: int | None = None,
        end_season: int | None = None,
        predictions_path: Path | None = None,
    ) -> None:
        pipeline_run_id = self.database.start_pipeline_run(mode)
        try:
            seasons = self._resolve_seasons(mode, start_season, end_season)
            for season in seasons:
                self._load_season(season)

            if predictions_path:
                predictions = pd.read_csv(predictions_path)
                self.database.replace_prediction_snapshot(
                    normalize_prediction_frame(predictions)
                )

            self.database.finish_pipeline_run(
                pipeline_run_id,
                "SUCCESS",
                f"Loaded seasons: {', '.join(map(str, seasons))}",
            )
        except Exception as exc:
            self.database.finish_pipeline_run(pipeline_run_id, "FAILED", str(exc))
            raise

    def _resolve_seasons(
        self,
        mode: str,
        start_season: int | None,
        end_season: int | None,
    ) -> list[int]:
        if mode == "init":
            start = start_season or self.settings.pipeline_start_season
            end = end_season or self.settings.pipeline_end_season or _current_season()
            return list(range(start, end + 1))

        if mode == "backfill":
            if start_season is None or end_season is None:
                raise ValueError("backfill mode requires start_season and end_season")
            return list(range(start_season, end_season + 1))

        if mode == "incremental":
            loaded = self.database.get_loaded_seasons()
            current = _current_season()
            if not loaded:
                return list(range(self.settings.pipeline_start_season, current + 1))
            return sorted(loaded | {current})

        raise ValueError(f"Unsupported mode: {mode}")

    def _load_season(self, season: int) -> None:
        schedule_df = self.api_client.fetch_race_schedule(season)
        results_raw_df = self.api_client.fetch_race_results(season)

        races_df = race_frame_from_schedule(schedule_df)
        results_df, drivers_df, constructors_df = results_frame_from_fastf1(results_raw_df)
        driver_standings_df = driver_standings_from_results(results_df)
        constructor_standings_df = constructor_standings_from_results(results_df)

        self.database.upsert_dataframe("dim_driver", drivers_df, ["driver_id"])
        self.database.upsert_dataframe(
            "dim_constructor",
            constructors_df,
            ["constructor_id"],
        )
        self.database.upsert_dataframe("dim_race", races_df, ["race_id"])
        self.database.upsert_dataframe("fact_result", results_df, ["result_id"])
        self.database.upsert_dataframe(
            "fact_driver_standing",
            driver_standings_df,
            ["standing_id"],
        )
        self.database.upsert_dataframe(
            "fact_constructor_standing",
            constructor_standings_df,
            ["standing_id"],
        )


def _current_season() -> int:
    return datetime.now().year
