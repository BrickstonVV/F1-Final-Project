"""Extract step: load the raw Kaggle F1 CSV files into pandas DataFrames."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

# Each file the pipeline needs, and the columns later steps rely on.
REQUIRED_FILES = {
    "pit_stops": ["raceId", "driverId", "stop", "lap", "milliseconds"],
    "races": ["raceId", "year", "round", "name"],
    "results": ["raceId", "driverId", "constructorId"],
    "constructors": ["constructorId", "name"],
}


def load_csv(path: Path, required_columns: list[str]) -> pd.DataFrame:
    """Read one CSV and check that it has the columns we need.

    The Kaggle/Ergast files write missing values as the text \\N,
    so we tell pandas to treat that as NaN.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path.name}. Download the Kaggle dataset "
            f"'Formula 1 World Championship (1950 - 2024)' and copy "
            f"{path.name} into {path.parent}"
        )
    df = pd.read_csv(path, na_values=["\\N"])
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"{path.name} is missing required columns: {missing}")
    return df


def extract(raw_dir: Path = RAW_DIR) -> dict[str, pd.DataFrame]:
    """Load every required file. Returns a dict like {'pit_stops': df, ...}."""
    raw_dir = Path(raw_dir)
    return {
        name: load_csv(raw_dir / f"{name}.csv", columns)
        for name, columns in REQUIRED_FILES.items()
    }


if __name__ == "__main__":
    tables = extract()
    for name, df in tables.items():
        print(f"{name}: {df.shape[0]:,} rows x {df.shape[1]} columns")
