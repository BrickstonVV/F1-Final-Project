"""Tests for the extract and transform steps, using tiny hand-made tables."""
import pandas as pd
import pytest

from extract import extract
from transform import (
    assign_era,
    clean_pit_stops,
    merge_tables,
    summarize_seasons,
    team_season_pivot,
)


@pytest.fixture
def raw_tables():
    pit_stops = pd.DataFrame({
        "raceId": [1, 1, 1, 2, 2],
        "driverId": [10, 10, 20, 10, 20],
        "stop": [1, 2, 1, 1, 1],
        "lap": [15, 35, 20, 18, 22],
        "milliseconds": [22500, 23100, 24000, 1_004_000, 21800],  # 1,004 s = red flag
    })
    races = pd.DataFrame({
        "raceId": [1, 2], "year": [2013, 2022], "round": [1, 1],
        "name": ["Australian Grand Prix", "Bahrain Grand Prix"],
    })
    results = pd.DataFrame({
        "raceId": [1, 1, 2, 2], "driverId": [10, 20, 10, 20], "constructorId": [100, 200, 100, 200],
    })
    constructors = pd.DataFrame({"constructorId": [100, 200], "name": ["Ferrari", "Red Bull"]})
    return pit_stops, races, results, constructors


@pytest.mark.parametrize("year, era", [
    (2011, "Early Pirelli (2011-13)"),
    (2013, "Early Pirelli (2011-13)"),
    (2014, "Hybrid (2014-21)"),
    (2021, "Hybrid (2014-21)"),
    (2022, "Ground effect (2022+)"),
])
def test_assign_era_boundaries(year, era):
    assert assign_era(year) == era


def test_merge_adds_year_and_team_without_duplicating_rows(raw_tables):
    merged = merge_tables(*raw_tables)
    assert len(merged) == 5  # same number of pit stops as we started with
    first = merged.iloc[0]
    assert first["year"] == 2013
    assert first["team"] == "Ferrari"


def test_clean_removes_red_flag_stops(raw_tables):
    clean, removed = clean_pit_stops(merge_tables(*raw_tables))
    assert len(clean) == 4
    assert len(removed) == 1
    assert removed.iloc[0]["duration_s"] == 1004.0
    assert clean["duration_s"].between(10, 60).all()


def test_summary_averages_stops_per_driver(raw_tables):
    clean, _ = clean_pit_stops(merge_tables(*raw_tables))
    summary = summarize_seasons(clean).set_index("year")
    # 2013: driver 10 stopped twice, driver 20 once -> average 1.5
    assert summary.loc[2013, "avg_stops_per_driver"] == 1.5
    assert summary.loc[2013, "races"] == 1


def test_team_pivot_has_one_column_per_team(raw_tables):
    clean, _ = clean_pit_stops(merge_tables(*raw_tables))
    pivot = team_season_pivot(clean)
    assert set(pivot.columns) == {"Ferrari", "Red Bull"}
    assert pivot.loc[2013, "Ferrari"] == pytest.approx(22.8)  # median of 22.5 and 23.1


def test_extract_gives_clear_error_when_file_missing(tmp_path):
    with pytest.raises(FileNotFoundError, match="pit_stops.csv"):
        extract(tmp_path)
