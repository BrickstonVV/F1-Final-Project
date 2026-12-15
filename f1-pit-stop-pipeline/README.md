# F1 Pit Stops Across Eras

## Project description
This project is a data pipeline that answers one question: **how has Formula 1 pit-stop strategy changed from 2011 to 2024?** It loads Formula 1 race data from CSV files, merges pit stops with race, result, and team tables, and removes red-flag stoppages that are not real pit stops. It then summarizes each season (average stops per driver, median pit time) and builds a team-by-season table of pit times. A Streamlit dashboard shows the results across three regulation eras: Early Pirelli (2011–13), Hybrid (2014–21) and Ground effect (2022+). It's for F1 fans and aspiring strategy analysts who want to see whether teams are pitting less and stopping faster.

## How to run it
Requires Python 3.10+.

```bash
# 0. Get the code and move into the project folder
git clone https://github.com/BrickstonVV/F1-Final-Project.git
cd F1-Final-Project/f1-pit-stop-pipeline

# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install packages
pip install -r requirements.txt

# 3. Run the pipeline (reads data/raw, writes data/processed)
python code/pipeline.py

# 4. Open the dashboard
python -m streamlit run code/app.py

# Optional: run the tests
python -m pytest
```

## Project structure
| Path | Purpose |
|---|---|
| `code/extract.py` | Loads the raw CSVs, with clear errors for missing files or columns |
| `code/transform.py` | Merges tables, cleans pit times, adds eras, builds summaries |
| `code/load.py` | Saves the processed CSVs |
| `code/pipeline.py` | Runs extract → transform → load |
| `code/app.py` | Streamlit + Plotly dashboard |
| `.streamlit/config.toml` | Light theme for the dashboard |
| `tests/` | pytest tests for the extract and transform steps |
| `experiments/` | Early exploration of the raw data |

## Data sources
- **Formula 1 World Championship (1950 – 2024)** by Rohan Rao on Kaggle: https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020. It's built from the Ergast F1 database. Files used: `pit_stops.csv`, `races.csv`, `results.csv`, `constructors.csv` (stored in `data/raw/`).
- Pit-stop data is only available from the 2011 season onward. Pit time is measured from pit lane entry to exit, not time stationary in the box.

## AI use statement
I used Claude to test and write outlines of code, and Streamlit. I ran and reviewed all code myself, checked the output against the raw data, and made changes where the AI's version was wrong or didn't fit the real data (described in my reflection video).
