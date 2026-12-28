import pandas as pd

# --- Functions ---

# --- Load and Clean ---
runs = pd.read_csv("running_activities.csv", thousands=",", na_values="--", parse_dates=["Date"])

runs = runs[["Date", "Activity Type", "Distance", "Time", "Avg HR", "Avg Pace", "Avg GAP", "Total Ascent"]]

runs["Activity Type"] = runs["Activity Type"].replace({
    "Running": "Flat",
    "Trail Running": "Trail",
    "Treadmill Running": "Treadmill"
})

runs = runs[runs["Activity Type"].isin(["Flat", "Trail", "Treadmill"])]

# Convert to decimal minutes
runs["Time"] = pd.to_timedelta(runs["Time"]).dt.total_seconds() / 60
runs["Avg Pace"] = pd.to_timedelta("00:" + runs["Avg Pace"]).dt.total_seconds() / 60
runs["Avg GAP"] = pd.to_timedelta("00:" + runs["Avg GAP"]).dt.total_seconds() / 60


# --- Calculations ---



# --- Test prints ---
print(len(runs))

