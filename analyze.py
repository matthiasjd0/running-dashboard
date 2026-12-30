import pandas as pd
from sklearn.linear_model import LinearRegression

# --- Functions ---
def load_clean(file_name):
    runs = pd.read_csv("running_activities.csv", thousands=",", na_values="--", parse_dates=["Date"])

    runs = runs[["Date", "Activity Type", "Distance", "Time", "Avg HR", "Avg Pace", "Avg GAP", "Total Ascent"]]

    runs["Activity Type"] = runs["Activity Type"].replace({
        "Running": "Flat",
        "Trail Running": "Trail",
        "Treadmill Running": "Treadmill"
    })

    runs = runs[runs["Activity Type"].isin(["Flat", "Trail", "Treadmill"])]

    # Use Avg Pace for Treadmill Avg GAP
    runs = runs.fillna({"Avg GAP": runs["Avg Pace"], "Total Ascent": 0})

    # Convert to decimal minutes
    runs["Time"] = pd.to_timedelta(runs["Time"]).dt.total_seconds() / 60
    runs["Avg Pace"] = pd.to_timedelta("00:" + runs["Avg Pace"]).dt.total_seconds() / 60
    runs["Avg GAP"] = pd.to_timedelta("00:" + runs["Avg GAP"]).dt.total_seconds() / 60

    return runs

def get_weekly_training(runs):
    return runs.resample("W-MON", closed="left", label="left", on="Date")[["Distance", "Total Ascent"]].sum()

def get_fitness(runs, activity_types=["Flat", "Trail"]):
    fitness_runs = runs[runs["Activity Type"].isin(activity_types)].copy()
    fitness_runs["Ft/Mi"] = fitness_runs["Total Ascent"] / fitness_runs["Distance"]
    fitness_runs["MPH"] = 60 / fitness_runs["Avg Pace"]

    X = fitness_runs[["Avg HR", "Ft/Mi"]]
    y = fitness_runs["MPH"]
    model = LinearRegression()
    model.fit(X, y)

    expected_mph = model.predict(X)
    fitness_runs["Fit Score"] = fitness_runs["MPH"] - expected_mph
    fitness_runs["Score Weight"] = fitness_runs["Fit Score"] * fitness_runs["Distance"]

    by_month = fitness_runs.resample("MS", on="Date")
    monthly_scores = by_month["Score Weight"].sum() / by_month["Distance"].sum()

    monthly_fitness = pd.DataFrame({
        "Fit Score": monthly_scores,
        "Score Change": monthly_scores.diff(),
        "Run Count": by_month.size(),
        "Distance": by_month["Distance"].sum()
    })

    return monthly_fitness
