from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(slots=True)
class Settings:
    sqlserver_host: str = os.getenv("SQLSERVER_HOST", "localhost")
    sqlserver_port: int = int(os.getenv("SQLSERVER_PORT", "1433"))
    sqlserver_database: str = os.getenv("SQLSERVER_DATABASE", "F1Analytics")
    sqlserver_username: str = os.getenv("SQLSERVER_USERNAME", "sa")
    sqlserver_password: str = os.getenv("SQLSERVER_PASSWORD", "")
    sqlserver_driver: str = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 18 for SQL Server")
    sqlserver_encrypt: str = os.getenv("SQLSERVER_ENCRYPT", "no")
    sqlserver_trust_server_certificate: str = os.getenv(
        "SQLSERVER_TRUST_SERVER_CERTIFICATE",
        "yes",
    )
    pipeline_start_season: int = int(os.getenv("PIPELINE_START_SEASON", "2018"))
    pipeline_end_season: int | None = (
        int(os.getenv("PIPELINE_END_SEASON"))
        if os.getenv("PIPELINE_END_SEASON")
        else None
    )
    fastf1_cache_dir: Path = Path(os.getenv("FASTF1_CACHE_DIR", "work/fastf1_cache"))

    def sqlalchemy_url(self) -> str:
        driver = self.sqlserver_driver.replace(" ", "+")
        return (
            f"mssql+pyodbc://{self.sqlserver_username}:{self.sqlserver_password}"
            f"@{self.sqlserver_host}:{self.sqlserver_port}/{self.sqlserver_database}"
            f"?driver={driver}&Encrypt={self.sqlserver_encrypt}"
            f"&TrustServerCertificate={self.sqlserver_trust_server_certificate}"
        )
