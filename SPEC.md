# Running Dashboard: Spec (v1)

A Streamlit web page that reads my Garmin CSV export and answers two questions:
how much am I running, and am I getting fitter?

**Done when:** I can run one command, see the four sections below in my browser,
and someone else could do the same by following the README.

## Files

- `analyze.py`: loads the data and does the math. Doesn't display anything.
- `app.py`: the web page. Gets results from `analyze.py` and shows them.
- `running_activities.csv`: the Garmin export. Code never saves over it.

---

## Step 1: Load and clean (`analyze.py`)

**Goal:** one clean table called `runs` that everything else uses.

**What it should do**
- Load the CSV so numbers with commas are numbers, dates are real dates, and
  `--` counts as missing.
- Keep only running. Hikes and anything else get dropped, even if a future
  export includes them.
- Shorten the activity names to Flat, Trail and Treadmill.
- Keep only: Date, Activity Type, Distance, Time, Avg HR, Avg Pace, Avg GAP,
  Total Ascent.
- Turn Time, Avg Pace and Avg GAP into decimal minutes (7:30 becomes 7.5).
- Fill in the missing treadmill values: GAP becomes Avg Pace and Total Ascent
  becomes 0, since my treadmill is always flat.

**Good to know**
- Only treadmill runs have missing values, so filling them doesn't touch
  anything else.
- Avg GAP isn't used in v1, but keep it to compare with the fitness score later.
- Drop the non-running activities before converting pace. Some of them store
  pace in a different format and will crash the conversion.

**Look up**
- `isin`: checks whether each value in a column is in a list you give it. Good
  for keeping several activity types at once.
- `parse_dates`: an option in `read_csv` that turns a text column into dates.
- `na_values`: an option in `read_csv` for what should count as missing.
- `fillna`: replaces missing values. It can take one value or another column.

**Check:** 103 runs (74 Flat, 25 Trail, 4 Treadmill), 762.75 total miles.
Every column except Activity Type is a number or date type, and nothing is
missing.

---

## Step 2: Weekly miles and climbing

**Goal:** see how much I'm training and whether it's steady, building or
dropping off.

**What it should do**
- Give one row per week with total miles and total feet of climbing.
- Count all three run types, since they're all training.
- Run Monday to Sunday, with each week named by its Monday.
- Show weeks with no runs as 0 instead of skipping them. A gap in training
  should look like a gap.

**Good to know**
- The first and most recent weeks are usually partial, so they can look low.

**Look up**
- `resample`: like `groupby`, but the groups are stretches of time (days, weeks,
  months). It needs a real date column, and `on` tells it which one. Like
  `groupby`, it gives nothing useful until you say what to calculate.
- "pandas resample frequency": the short codes for week, month and so on. Check
  which day the weekly one ends on and which date it uses as the label.

**Check:** the week of May 18 has 43.02 miles and 4,501 ft. The week of June 1
shows 0. All the weeks add up to 762.75 miles and 63,750 ft.

---

## Step 3: Fitness score

**Goal:** see whether I'm getting fitter, using flat and trail runs together.

**The idea:** my heart rate on a run depends mostly on how fast I went and how
much I climbed. So work out what heart rate is normal *for me* at that speed and
climb, then see how the real one compares. It's like par in golf: par is how hard
the course was, and the score is how I did against it.

> Expected HR = base + a x (speed in mph) + b x (feet climbed per mile)
>
> Score = expected HR - actual HR

**Higher is better.** +5 means my heart beat 5 bpm slower than it normally would
for that run. 0 is my average fitness across all the runs in the data.

**What it should do**
- Give each run a speed in mph and a climb per mile.
- Find base, a and b from my own runs, using scikit-learn. Never type them in, so
  they update when I add runs.
- Give each run a score.
- Combine runs into one score per month, where longer runs count more.
- Keep the number of runs in each month next to it.
- Use Flat and Trail runs by default. Let whoever uses the calculation choose the
  types, so the page can have a treadmill switch later.

**Good to know**
- Finding the numbers is fitting a plane, like z = base + ax + by from Math 126.
  It picks the plane that misses my real heart rates by the least overall.
- The scores always average to 0, so about half the runs are on each side.
- Adding runs shifts old scores a little, since "average me" changes. The shape
  of the trend stays about the same, and that's what matters.
- One run can be off by 6 bpm or so because of heat, tiredness or rough trail.
  Trust the monthly trend, and ignore months with only 1 to 3 runs.
- For the monthly number, a plain average would count a 2 mile run as much as a
  10 mile one. It's the same problem as simple vs. real average pace.

**Look up**
- "scikit-learn LinearRegression example": `fit` finds the numbers, `predict`
  gives the expected values. It wants a table of inputs and a column of answers.
- `coef_` and `intercept_`: where it stores a, b and base after fitting.
- `.dt.to_period`: turns a full date into just its month, so all of May's runs
  share one value you can group by.
- "weighted average": the math idea, if the longer-runs-count-more part isn't
  clear.

**Check:** 99 runs. Base is about 108.5, a is about 6.66, b is about 0.046. The
scores average to 0. By month: +2.0 in April (21 runs), +2.3 in May (22 runs),
-7.5 in September (7 runs), +1.5 in October (6 runs).

---

## Step 4: First version of the page (`app.py`)

**Goal:** see something real in the browser early, before all the math is done.

**What it should do**
- Show a title and a one-line description.
- Show weekly miles as a bar chart, since each week is a separate total.
- Show the monthly fitness score as a line chart, since it's a trend. Say on the
  page that higher is better and 0 is my average.

**Good to know**
- `app.py` needs the results from `analyze.py`, so this is when the code in
  `analyze.py` should move into functions, like one that loads the runs and one
  per calculation. Check prints get removed or they'll run every time.
- You start a Streamlit page with its own terminal command, not the play button.

**Look up**
- "streamlit get started": how to install it and run a page.
- `st.title` and `st.write`: put text on the page.
- `st.bar_chart` and `st.line_chart`: take a table and draw it. See what they
  use for the x-axis by default.
- "python import function from another file": how `app.py` uses `analyze.py`.

**Check:** the numbers in the charts match steps 2 and 3.

---

## Step 5: The last two sections

### Easy vs. hard miles

**Goal:** see whether I run too many miles at a medium-hard effort.

**What it should do**
- Sort every run into a group by Avg HR: easy (under 150), moderate (150 to
  159), hard (160 and up).
- Show total miles in each group, and what percent of all miles that is.

**Good to know**
- The cutoffs are a starting guess, so keep them somewhere easy to change.
- A run with hard intervals and easy jogging can average out to moderate. This
  is a rough picture.

**Look up**
- `pd.cut`: sorts numbers into ranges and can label them. Check which group a
  value exactly on the edge goes into, like 150.

**Check:** easy 59.39 miles (8%), moderate 146.64 (19%), hard 556.72 (73%).

### Longest run each week

**Goal:** see whether my long runs are building up.

**What it should do**
- Give the distance of the single longest run in each week, any run type.

**Good to know**
- Almost the same as step 2, with a different calculation at the end.
- Weeks with no runs come out as missing here instead of 0. Decide how the
  chart should show them.

**Check:** 10.04 miles for the week of May 18, 18.05 for the week of July 27.

---

## Step 6: Clean up and share

**Goal:** someone who finds the repo can understand it and run it.

**What it should do**
- Each function has a short docstring saying what it gives back.
- `requirements.txt` lists the packages someone needs to install.
- A few tests check that functions give the right answer, starting with
  `format_pace`.
- The README says what the project is, shows a screenshot, explains the
  fitness score in a sentence or two, and gives the steps to run it.

**Look up**
- "python requirements.txt": what goes in it and how people install from it.
- `pytest`: runs your tests. Each test calls a function and says what the
  answer should be, like JUnit in Java.

---

## Progress

- [ ] 1. Load and clean
- [ ] 2. Weekly miles and climbing
- [ ] 3. Fitness score
- [ ] 4. First version of the page
- [ ] 5. Easy vs. hard miles, longest run each week
- [ ] 6. Clean up and share

Commit after every step. Check numbers are from the CSV as of Dec 27, 2026, so
they'll change once new runs are added.

## Later (not v1)

**Bigger projects**
- Map of each run on satellite imagery, colored by slope, pace or heart rate,
  then 3D terrain. Uses FIT files (Garmin's second-by-second recordings). Never
  commit FIT files, since they show where I live. Look up `folium` and `pydeck`.
- My own GAP from the same FIT files. Compare my heart rate on different slopes to
  see how much each one slows *me* down, then use it to improve the fitness score.
- Automatic updates from Garmin or Strava. Strava's API needs a paid
  subscription, so compare options first.

**Fitness numbers**
- Do the step 3 math myself with NumPy instead of scikit-learn, and check that I
  get the same three numbers. Look up "least squares normal equations" and
  `np.linalg.solve`. Good practice for MATH 208.
- My own VO2 max estimate, compared with Garmin's. Needs my real resting HR:
  pulse for 60 seconds on waking, averaged over 3 mornings.

**Dashboard features**
- Upload button for a new Garmin export
- Switch to include treadmill runs in the fitness score, off by default. Look up
  `st.toggle`.
- Filters for date range and run type
- Weekly running time next to miles
- Goals, streaks, PRs and mileage jump warnings
