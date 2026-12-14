"""Run the full pipeline: extract -> transform -> load.

Usage (from the project folder):
    python code/pipeline.py
"""
import sys

from extract import RAW_DIR, extract
from load import PROCESSED_DIR, save_outputs
from transform import clean_pit_stops, merge_tables, summarize_seasons, team_season_pivot


def run(raw_dir=RAW_DIR, out_dir=PROCESSED_DIR):
    print("1/4 Extract: loading raw CSV files...")
    raw = extract(raw_dir)
    print(f"    {len(raw['pit_stops']):,} pit stops loaded")

    print("2/4 Transform: merging tables and cleaning times...")
    merged = merge_tables(raw["pit_stops"], raw["races"], raw["results"], raw["constructors"])
    clean, removed = clean_pit_stops(merged)
    print(f"    kept {len(clean):,} stops, removed {len(removed):,} outliers (red flags / bad data)")

    print("3/4 Transform: building season summary and team pivot...")
    summary = summarize_seasons(clean)
    pivot = team_season_pivot(clean)
    print(f"    seasons {summary['year'].min()}-{summary['year'].max()}, {pivot.shape[1]} teams")

    print("4/4 Load: saving outputs...")
    for path in save_outputs(clean, summary, pivot, out_dir):
        print(f"    saved {path}")

    print("\nDone. Start the dashboard with: python -m streamlit run code/app.py")
    return summary


def main():
    try:
        run()
    except (FileNotFoundError, ValueError, KeyError) as err:
        print(f"\nPipeline failed: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
