from __future__ import annotations

from datetime import UTC, datetime

import pandas as pd


def utc_now() -> datetime:
    return datetime.now(UTC)


def race_frame_from_schedule(schedule: pd.DataFrame) -> pd.DataFrame:
    if schedule.empty:
        return pd.DataFrame()

    rows = []
    extracted_at = utc_now()
    for _, race in schedule.iterrows():
        event_date = pd.Timestamp(race["EventDate"])
        season = int(event_date.year)
        round_number = int(race["RoundNumber"])
        rows.append(
            {
                "race_id": f"{season}-{round_number}",
                "season": season,
                "round_number": round_number,
                "race_name": race["EventName"],
                "race_date": event_date.date().isoformat(),
                "race_time_utc": event_date.isoformat(),
                "circuit_id": _slugify(race["EventName"]),
                "circuit_name": race.get("Location"),
                "locality": race.get("Location"),
                "country": race.get("Country"),
                "source_updated_at": extracted_at,
            }
        )
    return pd.DataFrame(rows)


def results_frame_from_fastf1(results: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if results.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    result_rows = []
    driver_rows: dict[str, dict] = {}
    constructor_rows: dict[str, dict] = {}
    extracted_at = utc_now()

    for _, result in results.iterrows():
        driver_id = str(result["DriverId"])
        constructor_id = _slugify(str(result["TeamName"]))
        season = int(result["season"])
        round_number = int(result["round_number"])

        driver_rows[driver_id] = {
            "driver_id": driver_id,
            "permanent_number": str(result["DriverNumber"]) if pd.notna(result["DriverNumber"]) else None,
            "driver_code": result.get("Abbreviation"),
            "given_name": result.get("FirstName"),
            "family_name": result.get("LastName"),
            "date_of_birth": None,
            "nationality": result.get("CountryCode"),
            "source_updated_at": extracted_at,
        }
        constructor_rows[constructor_id] = {
            "constructor_id": constructor_id,
            "constructor_name": result.get("TeamName"),
            "constructor_nationality": None,
            "source_updated_at": extracted_at,
        }

        result_rows.append(
            {
                "result_id": f"{season}-{round_number}-{driver_id}",
                "race_id": f"{season}-{round_number}",
                "season": season,
                "round_number": round_number,
                "driver_id": driver_id,
                "constructor_id": constructor_id,
                "grid_position": _to_int(result.get("GridPosition")),
                "finish_position": _to_int(result.get("Position")),
                "finish_position_text": result.get("ClassifiedPosition"),
                "points": _to_float(result.get("Points")),
                "laps": _to_int(result.get("Laps")),
                "status": result.get("Status"),
                "fastest_lap_rank": None,
                "fastest_lap_number": None,
                "fastest_lap_time": None,
                "average_speed": None,
                "average_speed_units": None,
                "source_updated_at": extracted_at,
            }
        )

    return (
        pd.DataFrame(result_rows),
        pd.DataFrame(driver_rows.values()),
        pd.DataFrame(constructor_rows.values()),
    )


def driver_standings_from_results(results: pd.DataFrame) -> pd.DataFrame:
    if results.empty:
        return pd.DataFrame()

    extracted_at = utc_now()
    grouped = (
        results.groupby(["season", "driver_id", "constructor_id"], as_index=False)
        .agg(
            points=("points", "sum"),
            wins=("finish_position", lambda s: int((s == 1).sum())),
        )
    )
    grouped = grouped.sort_values(["season", "points", "wins"], ascending=[True, False, False])
    grouped["championship_position"] = grouped.groupby("season").cumcount() + 1
    grouped["standing_id"] = grouped["season"].astype(str) + "-" + grouped["driver_id"]
    grouped["source_updated_at"] = extracted_at
    return grouped[
        [
            "standing_id",
            "season",
            "driver_id",
            "constructor_id",
            "championship_position",
            "points",
            "wins",
            "source_updated_at",
        ]
    ]


def constructor_standings_from_results(results: pd.DataFrame) -> pd.DataFrame:
    if results.empty:
        return pd.DataFrame()

    extracted_at = utc_now()
    grouped = (
        results.groupby(["season", "constructor_id"], as_index=False)
        .agg(
            points=("points", "sum"),
            wins=("finish_position", lambda s: int((s == 1).sum())),
        )
    )
    grouped = grouped.sort_values(["season", "points", "wins"], ascending=[True, False, False])
    grouped["championship_position"] = grouped.groupby("season").cumcount() + 1
    grouped["standing_id"] = grouped["season"].astype(str) + "-" + grouped["constructor_id"]
    grouped["source_updated_at"] = extracted_at
    return grouped[
        [
            "standing_id",
            "season",
            "constructor_id",
            "championship_position",
            "points",
            "wins",
            "source_updated_at",
        ]
    ]


def normalize_prediction_frame(predictions: pd.DataFrame) -> pd.DataFrame:
    required = {
        "prediction_id",
        "race_id",
        "driver_id",
        "predicted_position",
        "predicted_points",
        "model_version",
        "prediction_generated_at",
    }
    missing = required - set(predictions.columns)
    if missing:
        raise ValueError(f"Prediction dataset missing required columns: {sorted(missing)}")
    return predictions.copy()


def _to_int(value: object) -> int | None:
    if value in (None, "", "\\N") or pd.isna(value):
        return None
    return int(value)


def _to_float(value: object) -> float | None:
    if value in (None, "", "\\N") or pd.isna(value):
        return None
    return float(value)


def _slugify(value: str) -> str:
    return (
        value.lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace(".", "")
        .replace("/", "_")
    )
