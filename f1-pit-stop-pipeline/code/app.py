"""Streamlit dashboard for the pipeline output.

Usage (from the project folder, after running the pipeline):
    python -m streamlit run code/app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
ERA_ORDER = ["Early Pirelli (2011-13)", "Hybrid (2014-21)", "Ground effect (2022+)"]
ERA_COLORS = dict(zip(ERA_ORDER, ["#9DC3E6", "#A9D8B8", "#F4C49A"]))  # soft blue, green, peach
DEFAULT_TEAMS = ["Red Bull", "Mercedes", "Ferrari", "McLaren"]

st.set_page_config(page_title="F1 Pit Stops Across Eras", layout="wide")


@st.cache_data
def load_outputs(folder: Path):
    """Read the pipeline's CSVs once; Streamlit reuses the result on every rerun."""
    summary = pd.read_csv(folder / "season_summary.csv")
    pivot = pd.read_csv(folder / "team_season_pivot.csv")
    return summary, pivot


def style(fig):
    """Same clean, light look for every chart."""
    fig.update_layout(template="simple_white", height=360, margin=dict(t=20, b=10), legend_title_text="")
    return fig


try:
    summary, pivot = load_outputs(PROCESSED_DIR)
except FileNotFoundError:
    st.error("No processed data yet. Run `python code/pipeline.py` first, then refresh.")
    st.stop()

# Plotly wants long data (one row per year + team), so melt the wide pivot table back
team_long = pivot.melt(id_vars="year", var_name="team", value_name="median_pit_s").dropna()

# ---------- Filters ----------
st.title("How has F1 pit-stop strategy changed?")
st.caption("Every pit stop from 2011 to 2024, grouped by regulation era. Source: Ergast F1 data via Kaggle.")

selected_eras = st.multiselect("Eras", ERA_ORDER, default=ERA_ORDER)
if not selected_eras:
    st.info("Pick at least one era.")
    st.stop()
season_view = summary[summary["era"].isin(selected_eras)]

# ---------- Key numbers ----------
first, last = season_view.iloc[0], season_view.iloc[-1]
col1, col2 = st.columns(2)
col1.metric(
    f"Avg stops per driver in {last['year']}",
    f"{last['avg_stops_per_driver']:.2f}",
    f"{last['avg_stops_per_driver'] - first['avg_stops_per_driver']:+.2f} vs {first['year']}",
    delta_color="off",
)
col2.metric(
    f"Median pit lane time in {last['year']}",
    f"{last['median_pit_s']:.1f} s",
    f"{last['median_pit_s'] - first['median_pit_s']:+.1f} s vs {first['year']}",
    delta_color="off",
)

# ---------- Charts ----------
left, right = st.columns(2)
with left:
    st.subheader("Stops per driver")
    fig = px.bar(
        season_view, x="year", y="avg_stops_per_driver", color="era",
        color_discrete_map=ERA_COLORS, category_orders={"era": ERA_ORDER},
        labels={"avg_stops_per_driver": "Avg stops per driver per race", "year": "Season"},
    )
    st.plotly_chart(style(fig), use_container_width=True)

with right:
    st.subheader("Median pit lane time")
    fig = px.line(
        season_view, x="year", y="median_pit_s", markers=True,
        color_discrete_sequence=["#6C9BD2"],
        labels={"median_pit_s": "Seconds", "year": "Season"},
    )
    st.plotly_chart(style(fig), use_container_width=True)

st.subheader("Pit lane time by team")
teams = sorted(team_long["team"].unique())
selected_teams = st.multiselect("Teams", teams, default=[t for t in DEFAULT_TEAMS if t in teams])
team_view = team_long[team_long["team"].isin(selected_teams) & team_long["year"].isin(season_view["year"])]
fig = px.line(
    team_view, x="year", y="median_pit_s", color="team", markers=True,
    color_discrete_sequence=px.colors.qualitative.Pastel,
    labels={"median_pit_s": "Median seconds", "year": "Season"},
)
st.plotly_chart(style(fig), use_container_width=True)
