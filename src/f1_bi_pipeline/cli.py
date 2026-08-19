from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import Pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the F1 BI pipeline.")
    parser.add_argument(
        "--mode",
        choices=["init", "incremental", "backfill"],
        default="incremental",
    )
    parser.add_argument("--start-season", type=int)
    parser.add_argument("--end-season", type=int)
    parser.add_argument("--predictions-path", type=Path)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]

    pipeline = Pipeline.build()
    if args.mode == "init":
        pipeline.initialize_database(root)
    pipeline.run(
        mode=args.mode,
        start_season=args.start_season,
        end_season=args.end_season,
        predictions_path=args.predictions_path,
    )


if __name__ == "__main__":
    main()
