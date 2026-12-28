# Running Dashboard: Spec (v1)

A Streamlit web page that reads my Garmin CSV export and shows how much I'm
running and whether I'm getting fitter.

**Done when:** I can run one command, see the four sections below in my browser,
and someone else could do the same by following the README.

## Data

- Input: `running_activities.csv` (Garmin Connect export)
- Keep: `Running`, `Trail Running`, `Treadmill Running`
- Columns: Date, Activity Type, Distance, Time, Avg HR, Avg Pace, Avg GAP, Total Ascent
- `--` means missing
- Never save over the CSV. All cleaning happens in code.

## What it shows

| # | Section | Runs included | How it's calculated |
|---|---|---|---|
| 1 | Weekly miles and climbing | All | Sum per week |
| 2 | Beats per mile (lower is better) | `Running` only | Avg GAP x Avg HR per run; by month, weighted by distance |
| 3 | Easy vs. hard miles | All | Miles by Avg HR: under 150, 150 to 159, 160 and up |
| 4 | Longest run each week | All | Max distance per week |

The heart rate cutoffs in section 3 are a starting guess. Adjust them later.

## Steps

### 1. Load and clean (`analyze.py`)
- [ ] Load the CSV with dates, commas and `--` handled
- [ ] Filter to the three run types
- [ ] Keep only the columns above
- [ ] Convert Time, Avg Pace and Avg GAP to minutes

Look up: `parse_dates`, `na_values`, `isin`

### 2. Weekly miles
- [ ] Total distance and climbing per week

Look up: `resample` and its `on` parameter

### 3. Beats per mile
- [ ] Add the column, then get one weighted number per month

Look up: `.dt.to_period`. Same idea as total time / total distance.

### 4. First page (`app.py`)
- [ ] Show the weekly miles and beats per mile charts in the browser

Look up: `st.title`, `st.bar_chart`, `st.line_chart`, `streamlit run`

### 5. Finish the sections
- [ ] Easy vs. hard miles
- [ ] Longest run each week

Look up: `pd.cut`

### 6. Clean up
- [ ] Put the loading and calculations in functions that `app.py` imports
- [ ] A few tests, starting with `format_pace`
- [ ] README with a screenshot and how to run it

Look up: `pytest`

Commit after every step.

## Numbers to check against

From the CSV as of Dec 27, 2026:

- 103 runs: 74 Running, 25 Trail Running, 4 Treadmill Running
- 762.75 total miles, 63,750 ft of climbing
- Week ending May 24: 43.02 miles
- Beats per mile: 1,155 in May, 1,210 in July, 1,197 in October
- Longest run: 18.05 miles on July 29

## Later (not v1)

- My own VO2 max estimate next to Garmin's
- Filters for date range and run type
- Automatic updates from Strava
- Goals, streaks, PRs and mileage jump warnings
