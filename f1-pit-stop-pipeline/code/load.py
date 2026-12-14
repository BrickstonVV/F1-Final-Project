"""Load step: save the transformed tables as CSV files for the dashboard."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"


def save_outputs(
    pit_stops: pd.DataFrame,
    season_summary: pd.DataFrame,
    team_pivot: pd.DataFrame,
    out_dir: Path = PROCESSED_DIR,
) -> list[Path]:
    """Write the three output tables and return their paths."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    paths = [
        out_dir / "pit_stops_clean.csv",
        out_dir / "season_summary.csv",
        out_dir / "team_season_pivot.csv",
    ]
    pit_stops.to_csv(paths[0], index=False)
    season_summary.to_csv(paths[1], index=False)
    team_pivot.to_csv(paths[2])  # keep the index: it holds the year
    return paths
