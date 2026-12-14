"""Transform step: merge the raw tables, clean pit stop times, and summarize by season."""
import pandas as pd

# A normal pit stop (pit lane entry to exit) takes roughly 15-40 seconds.
# Anything outside this range is a red-flag stoppage or a data error,
# not a strategy decision, so we leave it out.
MIN_PIT_SECONDS = 10
MAX_PIT_SECONDS = 60

# Teams that were renamed over the years -> their current name
TEAM_RENAMES = {
    "Force India": "Aston Martin",
    "Racing Point": "Aston Martin",
    "Toro Rosso": "RB F1 Team",
    "AlphaTauri": "RB F1 Team",
    "Lotus F1": "Alpine F1 Team",
    "Renault": "Alpine F1 Team",
    "Alfa Romeo": "Sauber",
}

ERA_ORDER = ["Early Pirelli (2011-13)", "Hybrid (2014-21)", "Ground effect (2022+)"]


def assign_era(year: int) -> str:
    """Label a season with its regulation era."""
    if year <= 2013:
        return ERA_ORDER[0]
    if year <= 2021:
        return ERA_ORDER[1]
    return ERA_ORDER[2]


def merge_tables(pit_stops, races, results, constructors) -> pd.DataFrame:
    """Add season, race name, and team to every pit stop.

    pit_stops only has IDs, so we join it to the lookup tables.
    validate="many_to_one" makes pandas raise an error if a lookup table
    has duplicate keys, instead of silently duplicating pit stops.
    """
    race_info = races[["raceId", "year", "round", "name"]].rename(columns={"name": "race_name"})
    # One team per driver per race (defensive drop in case of duplicate result rows)
    driver_team = results[["raceId", "driverId", "constructorId"]].drop_duplicates(
        subset=["raceId", "driverId"]
    )
    teams = constructors[["constructorId", "name"]].rename(columns={"name": "team"})

    df = pit_stops.merge(race_info, on="raceId", how="left", validate="many_to_one")
    df = df.merge(driver_team, on=["raceId", "driverId"], how="left", validate="many_to_one")
    df = df.merge(teams, on="constructorId", how="left", validate="many_to_one")
    return df


def clean_pit_stops(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Convert times to seconds, add era, and split off unrealistic stops.

    Returns (clean_stops, removed_stops) so the pipeline can report what it dropped.
    """
    df = df.copy()
    df["duration_s"] = df["milliseconds"] / 1000
    df["team"] = df["team"].fillna("Unknown")

    df["team"] = df["team"].replace(TEAM_RENAMES)

    df = df.dropna(subset=["duration_s", "year"])
    df["year"] = df["year"].astype(int)
    df["era"] = df["year"].apply(assign_era)

    in_range = df["duration_s"].between(MIN_PIT_SECONDS, MAX_PIT_SECONDS)
    return df[in_range].reset_index(drop=True), df[~in_range].reset_index(drop=True)


def summarize_seasons(df: pd.DataFrame) -> pd.DataFrame:
    """One row per season: average stops per driver, pit times, and race count."""
    # Count each driver's stops in each race, then average those counts per season
    stops_per_driver = df.groupby(["year", "raceId", "driverId"]).size().reset_index(name="stops")
    avg_stops = stops_per_driver.groupby("year")["stops"].mean().rename("avg_stops_per_driver")

    pit_times = df.groupby("year")["duration_s"].agg(median_pit_s="median", fastest_pit_s="min")
    race_count = df.groupby("year")["raceId"].nunique().rename("races")

    # All three are indexed by year, so concat side by side (axis=1) lines them up
    summary = pd.concat([avg_stops, pit_times, race_count], axis=1).reset_index()
    summary["era"] = summary["year"].apply(assign_era)
    return summary.round(3)


def team_season_pivot(df: pd.DataFrame) -> pd.DataFrame:
    """Wide table: one row per season, one column per team, median pit time in each cell."""
    pivot = df.pivot_table(index="year", columns="team", values="duration_s", aggfunc="median")
    return pivot.round(3)
