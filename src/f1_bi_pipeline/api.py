from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import fastf1
import pandas as pd


@dataclass(slots=True)
class FastF1Client:
    cache_dir: Path

    def __post_init__(self) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        fastf1.Cache.enable_cache(str(self.cache_dir))

    def fetch_race_schedule(self, season: int) -> pd.DataFrame:
        schedule = fastf1.get_event_schedule(season, include_testing=False)
        return schedule.copy()

    def fetch_race_results(self, season: int) -> pd.DataFrame:
        schedule = self.fetch_race_schedule(season)
        race_rows: list[pd.DataFrame] = []

        for _, event in schedule.iterrows():
            round_number = int(event["RoundNumber"])
            session = fastf1.get_session(season, round_number, "R")
            session.load(laps=False, telemetry=False, weather=False, messages=False)

            results = session.results.copy()
            if results.empty:
                continue

            results["season"] = season
            results["round_number"] = round_number
            results["race_name"] = event["EventName"]
            results["event_date"] = event["EventDate"]
            results["location"] = event.get("Location")
            results["country"] = event.get("Country")
            race_rows.append(results.reset_index(drop=True))

        if not race_rows:
            return pd.DataFrame()

        return pd.concat(race_rows, ignore_index=True)
