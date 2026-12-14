"""Build the Google Colab notebooks for Week 4 Lab L1 (EDA and a one-page dashboard on real NFHS-5 district data).

Writes, next to this file:
  lab_l1_colab.ipynb         the student copy: every step explained, every code line commented, no outputs yet
  lab_l1_colab_solved.ipynb  the same notebook run from top to bottom with real outputs and charts
                             (the three "Your turn" cells are filled in)

The code follows lab_l1_eda_dashboard.py and labs/week04/web_steps.json step for step (Steps 1 to 13), so the
notebook, the website and the manual give the same numbers. The checks (assert lines) use the real numbers
in ../outputs/key_numbers.json.

Run with the course venv (it has nbformat, nbclient, pandas, seaborn and matplotlib):
    d:\\LEctures\\Book\\.venv\\Scripts\\python.exe make_colab_l1.py            build both, run the solved copy
    d:\\LEctures\\Book\\.venv\\Scripts\\python.exe make_colab_l1.py --no-run   build the student copy only
The solved copy is executed in a temporary folder, so it does not write chart files into this repository."""
import copy, json, os, sys, tempfile

import nbformat

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = "slxnjdhv/data-mining-bsc-economics"
NB_REL = "labs/week04/l1_eda_nfhs_dashboard/code/lab_l1_colab.ipynb"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/{NB_REL}"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/labs/week04/l1_eda_nfhs_dashboard/data/nfhs5_districts_long.csv"
KEY = json.load(open(os.path.join(LAB, "outputs", "key_numbers.json"), encoding="utf-8"))

cells = []
def md(text):
    cells.append(nbformat.v4.new_markdown_cell(text.strip("\n")))
def code(text, tag=None):
    c = nbformat.v4.new_code_cell(text.strip("\n"))
    if tag: c.metadata["tags"] = [tag]
    cells.append(c)

# =====================================================================================================
md(f"""
# Week 4 · Lab L1 · Exploratory data analysis and a one-page dashboard on real NFHS-5 district data

<a href="{COLAB}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>

**B.Sc. Economics · Data Mining · Week 4 Tuesday · about 60 minutes**

**The question.** Child stunting (children who are too short for their age, a sign of long-term under-nutrition) differs a lot between
districts in India. *Where should a nutrition drive start, and what goes with high stunting?*

**What you will do, in 13 steps:**

| Part | Steps | What happens |
|---|---|---|
| Set up, load, reshape | 1–3 | load the tools; load 35,464 rows; keep 6 indicators; turn the long table into one row per district |
| One variable at a time | 4–6 | summary statistics; histogram, density and box plot; a log scale for money |
| Two variables | 7–8 | a scatter plot with a regression line; a correlation heatmap |
| Groups | 9–10 | stunting by state; does the pattern hold inside states? |
| Findings and dashboard | 11–13 | three written findings; a 16:9 dashboard; export tables for LibreOffice Calc |

**How to use this notebook.** Run the cells from top to bottom: click a cell and press **Shift + Enter**
(or the ▶ button on its left). Read the text cell *before* each code cell (what the step does and why) and the text cell
*after* it (how to read the output). Every line of code has a comment (`# ...`) in plain English. Python ignores comments.

**Data.** NFHS-5 (National Family Health Survey 2019–21) district fact sheets, IIPS and the Ministry of Health and Family Welfare,
compiled by Pratap Vardhan, licence CC BY 4.0. **Phase 1 districts only:** 341 districts in 21 states and union territories.
Uttar Pradesh, Madhya Pradesh, Rajasthan and the other Phase 2 states are *not* in the file, so no result here describes all of India.
""")

md("""
### Words you will meet (keep this list open)

| Word | Plain meaning |
|---|---|
| **library / package** | a ready-made toolbox of Python code; `import` opens it |
| **pandas** | the table library; a table in pandas is called a **DataFrame**, one column of it is a **Series** |
| **row, column** | one row = one record (here: one district, or one district–indicator pair); one column = one variable |
| **long vs wide table** | *long*: one row per district *and* indicator; *wide*: one row per district, one column per indicator |
| **NaN** | "Not a Number": pandas' mark for a **missing value** (an empty cell) |
| **pivot** | turn a long table into a wide one |
| **groupby** | split the rows into groups (e.g. by state), compute something for each group, put the answers together |
| **figure, axes** | in matplotlib a *figure* is the whole picture (the sheet of paper); an *axes* (`ax`) is one chart drawn on it |
| **median, quartiles, IQR** | the middle value; the values a quarter and three quarters of the way up; the distance between them |
| **skewness** | a number for lopsidedness: near 0 = symmetric, above 0 = long tail to the right, below 0 = long tail to the left |
| **correlation r** | a number from −1 to +1 for how closely two variables move together along a straight line |
""")

# ----------------------------------------------------------------------------------------------- Step 1
md("""
---
## Part 1 · Set up, load and reshape (Steps 1–3)

### Step 1 · Set up: check the tools, import them, choose colours

**What this step does.** It checks that the four libraries are installed (in Google Colab they always are; on your own
computer the cell installs any that are missing), then *imports* them, which means it loads them into memory and gives
each one a short name (`pd` for pandas, `np` for numpy, `plt` for matplotlib's plotting part, `sns` for seaborn).

**Why.** Everything later uses these tools. We also take three design decisions once, at the top: **blue** for the thing the
reader should look at, **grey** for context, **red** for reference lines and warnings, and a `SOURCE` line that the
CC BY 4.0 licence asks us to put under every chart.
""")
code(r'''
# --- Check the tools: install any library that is missing (Colab already has all four) ---
import importlib.util                                    # a standard Python module that can look for installed libraries
import subprocess, sys                                   # subprocess runs a command; sys tells us which Python is running
NEEDED = ["pandas", "numpy", "matplotlib", "seaborn"]    # the four libraries this lab needs
missing = [p for p in NEEDED if importlib.util.find_spec(p) is None]   # keep the names that cannot be found
if missing:                                              # only if something is missing...
    print("Installing:", missing)                        # ...say what will be installed...
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *missing])   # ...and install it with pip
else:                                                    # otherwise...
    print("All four libraries are installed.")           # ...nothing to do

# --- Import the tools and give each a short name ---
import os                                                # os: work with folders and file paths
import numpy as np                                       # numpy: fast maths on whole columns of numbers
import pandas as pd                                      # pandas: tables (DataFrames)
import matplotlib                                        # matplotlib: the drawing library
import matplotlib.pyplot as plt                          # pyplot: matplotlib's "make a chart" commands
import seaborn as sns                                    # seaborn: statistical charts built on matplotlib
import warnings                                          # warnings: lets us hide a harmless notice
warnings.filterwarnings("ignore", category=FutureWarning)          # hide "this will change in a future version" notices
warnings.filterwarnings("ignore", category=matplotlib.MatplotlibDeprecationWarning)  # hide a harmless seaborn/matplotlib notice

# --- Display settings ---
pd.set_option("display.width", 120)                      # print tables up to 120 characters wide
pd.set_option("display.max_columns", 20)                 # show up to 20 columns before using "..."
sns.set_theme(style="whitegrid", font_scale=0.95)        # white background with light grid lines, slightly smaller text

# --- One folder for every chart and table we save ---
OUT = "l1_outputs"                                       # the folder name (in Colab it appears in the Files panel on the left)
os.makedirs(OUT, exist_ok=True)                          # create it; exist_ok=True means "no error if it already exists"
SAVE = True                                              # True: save every chart as a PNG file as well as showing it

# --- Design decisions, taken once ---
BLUE, GREY, RED = "#2747a8", "#b8c2cc", "#b42318"        # one accent colour, grey for context, red for warnings
SOURCE = ("Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, "
          "CC BY 4.0. Phase 1 districts only.")          # the attribution line printed under every chart

def show(fig, name):                                     # a small helper we will call after every chart
    """Save the figure in OUT (if SAVE is True), then display it under the cell."""
    if SAVE:                                             # only when saving is switched on
        fig.savefig(os.path.join(OUT, name), dpi=150, bbox_inches="tight")   # write a PNG; bbox_inches="tight" trims white space
        print("Saved", os.path.join(OUT, name))          # tell the user where the file went
    plt.show()                                           # draw the chart in the notebook

print("pandas", pd.__version__, "| seaborn", sns.__version__, "| matplotlib", matplotlib.__version__)  # the versions in use
''')
md("""
**How to read the output.** You should see *All four libraries are installed.* and a line of version numbers, for example
`pandas 2.2.2 | seaborn 0.13.2 | matplotlib 3.10.0` in Colab (your numbers may differ a little; the lab works on pandas 2 and 3).
If you see `ModuleNotFoundError`, run the cell again after the installation finishes, or use *Runtime → Restart session*.
""")

# ----------------------------------------------------------------------------------------------- Step 2a load
md(f"""
### Step 2 · Load the data file

**What this step does.** `pd.read_csv()` reads a CSV file (a plain text table, values separated by commas) into a **DataFrame**.
The cell first tries the copy of the file on GitHub, which works in Colab without uploading anything. If there is no
internet (or GitHub is down) it looks for the file on your computer instead: in `../data/` (the lab folder) or next to this notebook.

**Why.** One line of code loads 35,464 rows; nobody types data by hand. Keeping the file on GitHub means everyone in the
class works on exactly the same data.

The raw file: {RAW}
""")
code(f'''
URL = "{RAW}"   # the file on GitHub
LOCAL = ["../data/nfhs5_districts_long.csv", "data/nfhs5_districts_long.csv", "nfhs5_districts_long.csv"]  # places to try offline

try:                                                     # "try" runs the next lines; if one fails, Python jumps to "except"
    long = pd.read_csv(URL)                              # read the CSV straight from the internet into a DataFrame
    print("Loaded from GitHub")                          # say where the data came from
except Exception as err:                                 # any error (no internet, address wrong) lands here
    found = [p for p in LOCAL if os.path.exists(p)]      # keep the local paths that really exist
    if not found:                                        # nothing on the internet and nothing on disk:
        raise FileNotFoundError("Could not download the file and found no local copy. "
                                "Upload nfhs5_districts_long.csv with the Files panel and run again.") from err
    long = pd.read_csv(found[0])                         # read the first local copy we found
    print("Loaded from the local file", found[0])        # say where the data came from

print("Rows and columns:", long.shape)                   # .shape is (number of rows, number of columns)
long.head(3)                                             # show the first 3 rows (the last line of a cell is displayed)
''')
md("""
**How to read the output.** `(35464, 8)` means 35,464 rows and 8 columns. Each row is **one district and one indicator**:
the column `Indicator` holds the full wording (for example *73. Children under 5 years who are stunted (height-for-age)18 (%)*),
`NFHS-5` holds the value from the 2019–21 survey, `NFHS-4` the value from 2015–16, and `NFHS-5-note` a warning when the
value rests on few cases. This shape is called a **long** table. 341 districts × 104 indicators = 35,464 rows.
""")

# ----------------------------------------------------------------------------------------------- check
md(f"""
### Check the dataset before using it

**What this step does.** Before any analysis we look at the data: its size, its columns, the **data type** (`dtype`) of each column
(text or number), how many values are missing, and how many districts and states it covers. The `assert` lines are automatic
checks: `assert condition, "message"` does nothing when the condition is true and stops with the message when it is false.

**Why.** If the file was cut off while downloading, or someone gave you a different version, these checks fail *now*,
loudly, instead of giving wrong charts later. The expected numbers come from the real run in `outputs/key_numbers.json`:
{KEY["n_dist"]} districts in {KEY["n_states"]} states and union territories.
""")
code(r'''
print("Shape (rows, columns):", long.shape)                       # size of the table
print("\nColumns and their data types:")                           # \n starts a new line
print(long.dtypes.to_string())                                     # float64 = a number with decimals; object/str = text
print("\nMissing values (NaN) per column:")                        # how many empty cells each column has
print(long.isna().sum().to_string())                               # isna() marks empty cells True; sum() counts the Trues

n_rows = len(long)                                                 # number of rows
n_states = long["State"].nunique()                                 # nunique() = number of different values
n_districts = long.groupby(["State", "District"]).ngroups          # a district is a (State, District) pair: see the note below
n_names = long["District"].nunique()                               # different district *names*
n_ind = long["Indicator"].nunique()                                # different indicators
print(f"\n{n_states} states/UTs | {n_districts} districts | {n_names} district names | {n_ind} indicators")

# Automatic checks: each one stops the notebook with a message if the data are not what we expect
assert n_rows == 35464, "Expected 35,464 rows: was the file downloaded completely?"
assert list(long.columns[:5]) == ["State", "State-Code", "District", "Indicator", "NFHS-5"], "Unexpected columns"
assert n_states == 21, "Expected 21 states and union territories (Phase 1)"
assert n_districts == 341, "Expected 341 districts (Phase 1)"
assert n_ind == 104, "Expected 104 indicators per district"
assert n_districts * n_ind == n_rows, "Every district should have every indicator exactly once"
assert long.duplicated(["State", "District", "Indicator"]).sum() == 0, "A district-indicator pair appears twice"
print("All checks passed: 341 districts x 104 indicators = 35,464 rows, no duplicates.")
''')
md("""
**How to read the output.**
* **Data types:** `State`, `District`, `Indicator` and the two note columns are text (`object` or `str`); `NFHS-5` and `NFHS-4` are
  `float64`, numbers with decimals. If a number column showed up as text, a stray character would be hiding in it.
* **Missing values:** the note columns are mostly empty (a note is written only when there is a warning). `NFHS-5` has some empty
  cells, values the survey did not publish.
* **340 district names but 341 districts:** *Aurangabad* is a district in **both** Bihar and Maharashtra. That is why a district is
  always identified by the pair (State, District), never by its name alone.
* The last line says every check passed. If an `AssertionError` appears instead, read its message: the data are not the expected file.
""")

# ----------------------------------------------------------------------------------------------- Step 2b choose
md("""
### Step 2 (continued) · Choose six indicators

**What this step does.** Every indicator's wording starts with its number and a full stop (`73. Children under 5 ...`).
We cut that number out into a new column `num` with a **regular expression** (a pattern for text): `^(\\d+)\\.` means
*"at the start (`^`), one or more digits (`\\d+`), then a full stop"*. Then we keep only the rows of six indicators.

**Why.** 104 indicators are too many for one lab. We pick the outcome (stunting) and five things that may go with it:
women's schooling, clean cooking fuel, sanitation, child anaemia, and out-of-pocket spending on a delivery. A dictionary
(`{number: short name}`) gives each one a short, readable column name. **Printing the full wording is the most important
part of this step:** units and definitions matter more than code.
""")
code(r'''
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)   # the number at the start of the text, as a whole number
IND = {73: "stunted_pct",            # 73: children under 5 who are stunted (%), our outcome
       15: "women_school10_pct",     # 15: women with 10 or more years of schooling (%)
       10: "clean_fuel_pct",         # 10: households using clean fuel for cooking (%)
       9: "sanitation_pct",          # 9: population in households with improved sanitation (%)
       81: "child_anaemia_pct",      # 81: children 6-59 months who are anaemic (%)
       39: "oop_delivery_rs"}        # 39: out-of-pocket spending per delivery in a public facility (Rs, not %)
chosen = long[long["num"].isin(IND)]                   # keep the rows whose number is one of the six keys (a "filter")
print("Rows kept:", len(chosen), "= 341 districts x 6 indicators")   # 2,046 rows
for k, name in IND.items():                            # loop over the six (number, short name) pairs
    full = chosen.loc[chosen["num"] == k, "Indicator"].iloc[0]       # the full wording of indicator k (first matching row)
    print(f"{name:20s} <- {full}")                     # short name, padded to 20 characters, then the full wording
assert len(chosen) == 341 * 6                          # check: one row per district and chosen indicator
''')
md("""
**How to read the output.** 2,046 rows are kept: 341 districts × 6 indicators. Read the six wordings:
* *stunted (height-for-age)*: too short for the child's age, a sign of **long-term** under-nutrition;
* *anaemic (<11.0 g/dl)*: a haemoglobin cut-off for children aged 6–59 months;
* the out-of-pocket indicator is in **rupees per delivery** in a public facility, not a percentage.

The small numbers glued to some words (18, 22, 3) are **footnote numbers** in the fact sheets, not part of the value.
""")

# ----------------------------------------------------------------------------------------------- Step 3
md("""
### Step 3 · Treat "not shown" values as missing, then pivot to one row per district

**What this step does.**
1. It counts the notes in `NFHS-5-note`. A note *"Percentage not shown; based on fewer than 25 unweighted cases"* means the
   survey had too few cases to publish a value, so that value must be **missing (NaN)**. `.mask(condition)` sets a value to
   NaN wherever the condition is True. A note *"Based on 25-49 unweighted cases"* means: use with caution.
2. It **pivots** the long table: `pivot_table(index=[State, District], columns="num", values="value")` makes one row per
   (State, District) pair and one column per indicator number, and puts each value in its cell.
3. `rename` swaps the numbers for the short names; `reset_index` turns State and District back into ordinary columns.

**Why.** Charts and correlations need **one row per district, one column per variable** (a *wide* or *tidy* table). And a value
the survey refused to publish must not sneak into an average as if it were real.
""")
code(r'''
print(chosen["NFHS-5-note"].value_counts(dropna=False).to_string())   # how many rows carry each note (NaN = no note)
not_shown = chosen["NFHS-5-note"].fillna("").str.startswith("Percentage not shown")   # True where the value must not be used
print("Values with 'not shown' that still carry a number:",
      int((not_shown & chosen["NFHS-5"].notna()).sum()))             # & means "and": not-shown AND has a number
chosen = chosen.assign(value=chosen["NFHS-5"].mask(not_shown))       # new column "value": NFHS-5, but NaN where not shown
caution = (chosen[chosen["NFHS-5-note"].fillna("").str.startswith("Based on 25-49")]   # rows with the caution note...
           .groupby("num").size())                                    # ...counted per indicator number
print("Values based on only 25-49 cases (use with caution):", {IND[k]: int(v) for k, v in caution.items()})

df = chosen.pivot_table(index=["State", "District"],   # one row per (State, District) pair
                        columns="num",                 # one column per indicator number
                        values="value")                # the numbers that fill the cells
df = df.rename(columns=IND)[list(IND.values())]        # numbers -> short names, columns in our chosen order
df = df.reset_index()                                  # State and District become ordinary columns again
df.columns.name = None                                 # remove the leftover label "num" above the column names
print("Wide table:", df.shape)                         # (rows, columns) of the new table
print("Missing values per column:")
print(df.isna().sum().to_string())                     # count the NaNs in each column
assert df.shape == (341, 8), "Expected 341 districts and 8 columns"
assert int(df["oop_delivery_rs"].isna().sum()) == 1, "Expected one missing out-of-pocket value"
df[["District", "stunted_pct", "women_school10_pct", "oop_delivery_rs"]].head(5)   # the first five districts, four columns
''')
md("""
**How to read the output.**
* For these six indicators only out-of-pocket spending has notes: **13** districts rest on 25–49 births (use with caution) and
  **1** value is "not shown" (Prakasam, Andhra Pradesh: fewer than 25 births). That value is already blank in the file, so the
  check prints **0**.
* The wide table has **341 rows and 8 columns** (State, District and the six indicators). Five indicators are complete; `oop_delivery_rs`
  has **one** missing value (NaN). Later steps simply skip it.
* The first district, Nicobar, has 21.6% of children stunted, 53.5% of women with 10+ years of schooling, and Rs 2,278 per delivery.
""")

# ----------------------------------------------------------------------------------------------- Step 4
md("""
---
## Part 2 · One variable at a time (Steps 4–6)

### Step 4 · Summary statistics, with skewness

**What this step does.** `describe()` computes, for every number column, the **count** of values, the **mean** (average), the
**std** (standard deviation, the typical distance from the mean), **min**, **max** and the quartiles (25%, 50%, 75%). The 50% value
is the **median**. `.T` (transpose) flips the table so that each variable is a row. `skew()` adds the **skewness**.

**Why.** Before any chart, the numbers tell you the range and the shape. Compare the **mean** with the **median**: if the mean is well
above the median, a few very large values are pulling it up (a long right tail), and the median describes a "typical" district better.
""")
code(r'''
num_cols = list(IND.values())                                     # the six indicator columns, as a list of names
summary = df[num_cols].describe().T                               # count, mean, std, min, quartiles, max; .T = one row per variable
summary["skew"] = df[num_cols].skew()                             # add a skewness column
summary = (summary[["count", "mean", "50%", "std", "min", "max", "skew"]]   # keep these columns, in this order
           .rename(columns={"50%": "median"})                     # call the 50% quantile by its usual name
           .round(2))                                             # two decimals
summary.to_csv(os.path.join(OUT, "summary_statistics.csv"))       # save the table as a CSV file
assert summary.loc["stunted_pct", "median"] == 33.8 and summary.loc["oop_delivery_rs", "skew"] == 1.84
summary                                                           # display the table
''')
md("""
**How to read the output.** Read one row at a time.
* **Stunting** runs from 15.5% to 59.0%: in the worst district almost three in five children are stunted. Mean 34.15 and median 33.8
  are close and the skewness is 0.21, so the distribution is **nearly symmetric**.
* **Out-of-pocket spending** is different: the mean (Rs 4,214) is well above the median (Rs 3,671) and the skewness is **1.84**, the sign
  of a **long right tail** (a few very expensive districts). Its count is 340, not 341: the one missing value is skipped.
* **Child anaemia** has a negative skew (−0.73): most districts are high (median 67.9%) with a tail of lower values.
""")

# ----------------------------------------------------------------------------------------------- Step 5
md("""
### Step 5 · Chart 1: the distribution of stunting three ways (histogram, density, box plot)

**What this step does.** `plt.subplots(1, 3)` makes one **figure** with **three axes** side by side (`ax[0]`, `ax[1]`, `ax[2]`).
On them seaborn draws:
* a **histogram**: the range is cut into 20 equal bins and each bar's height is the number of districts in that bin;
* a **density** (KDE) curve: a smoothed histogram;
* a **box plot**: the box runs from the first quartile Q1 to the third quartile Q3 with a line at the median; the whiskers reach the
  last values within 1.5 × IQR; points beyond them are drawn as dots (possible outliers).

A red dashed line marks the median. `quantile([.25, .75])` gives Q1 and Q3; **IQR** (inter-quartile range) = Q3 − Q1 is the width
of the middle half of the districts.

**Why.** The same 341 numbers can be shown three ways; each answers a slightly different question.
""")
code(r'''
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))                  # one figure, 1 row x 3 charts, 12 x 3.6 inches
sns.histplot(df["stunted_pct"], bins=20, color=BLUE, ax=ax[0])   # chart 1: histogram with 20 bins, on the first axes
ax[0].set_title("Histogram (20 bins)")                           # its title
sns.kdeplot(df["stunted_pct"], color=BLUE, fill=True, ax=ax[1])  # chart 2: smoothed density curve, filled
ax[1].set_title("Density (smoothed histogram)")
sns.boxplot(x=df["stunted_pct"], color=GREY, ax=ax[2])           # chart 3: horizontal box plot
ax[2].set_title("Box plot (median, quartiles, outliers)")
med = df["stunted_pct"].median()                                 # the median district (33.8)
for a in ax[:2]:                                                 # for the first two charts...
    a.axvline(med, color=RED, ls="--", lw=1.2)                   # ...draw a vertical red dashed line at the median
    a.set_xlabel("children under 5 who are stunted (%)")         # ...and label the x axis
ax[2].set_xlabel("children under 5 who are stunted (%)")         # label the box plot's x axis too
fig.suptitle(f"Stunting across {len(df)} districts: median {med:.1f}%, "
             f"from {df['stunted_pct'].min():.1f}% to {df['stunted_pct'].max():.1f}%", x=0.01, ha="left")  # one title for the figure
fig.text(0.01, -0.02, SOURCE, fontsize=7.5, color="#4b5b66")     # the source line under the charts
fig.tight_layout()                                               # move the charts so that labels do not overlap
show(fig, "chart1_stunting_distribution.png")                    # save (if SAVE) and display

q1, q3 = df["stunted_pct"].quantile([.25, .75])                  # first and third quartiles
print(f"Q1 = {q1:.1f}, median = {med:.1f}, Q3 = {q3:.1f}, IQR = {q3 - q1:.1f}, skew = {df['stunted_pct'].skew():.2f}")
assert (round(q1, 1), round(med, 1), round(q3, 1)) == (28.3, 33.8, 39.6)
''')
md("""
**How to read the output.** Q1 = 28.3, median = 33.8, Q3 = 39.6, IQR = 11.3, skew = 0.21.
* In the **histogram** the tallest bars sit between about 26% and 40%: most districts are there.
* The **density** curve is one smooth hump, nearly symmetric (skew 0.21), with a thinner tail to the right.
* In the **box plot** the middle half of the districts lies between 28.3% and 39.6%; the dots on the right are the few districts
  above about 56% (West Khasi Hills, Yadgir).

A district officer asking *"are we worse than most?"* finds the answer fastest in the box plot: is the district to the right of the box?
""")

# ----------------------------------------------------------------------------------------------- Step 6
md("""
### Step 6 · Chart 2: a right-skewed money variable on a normal and a log scale

**What this step does.** `dropna()` drops the one missing value. Two histograms of out-of-pocket spending are drawn side by side:
the left one on a normal axis, the right one with `log_scale=True`. On a **log scale** equal distances mean equal **ratios**:
Rs 1,000 → Rs 2,000 is as wide as Rs 5,000 → Rs 10,000. `np.log()` is the natural logarithm; we use it only to compute the skewness
of the logged values. `nlargest(5, column)` returns the five rows with the largest values.

**Why.** Money variables (income, prices, spending) usually have a long right tail. On a normal axis a few big values squeeze
everyone else into a corner. A log scale changes **the axis, not the data**: every district keeps its value.
""")
code(r'''
oop = df["oop_delivery_rs"].dropna()                              # out-of-pocket spending, without the one missing value
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))                   # one figure with two charts side by side
sns.histplot(oop, bins=25, color=BLUE, ax=ax[0])                  # left: ordinary histogram, 25 bins
ax[0].set_title(f"Normal scale: long right tail (skew {oop.skew():.2f})")
ax[0].set_xlabel("out-of-pocket spending per delivery, public facility (Rs)")
sns.histplot(oop, bins=25, log_scale=True, color=BLUE, ax=ax[1])  # right: same data, bins and axis on a log scale
ax[1].set_title(f"Log scale: close to symmetric (skew of log {np.log(oop).skew():.2f})")
ax[1].set_xlabel("same variable, log scale (Rs)")
for a in ax:                                                      # on both charts...
    a.axvline(oop.median(), color=RED, ls="--", lw=1.2)           # ...a red dashed line at the median
fig.text(0.01, -0.02, SOURCE, fontsize=7.5, color="#4b5b66")      # source line
fig.tight_layout()                                                # tidy the spacing
show(fig, "chart2_oop_log_scale.png")                             # save and display

print(f"Districts with a value: {len(oop)} | mean Rs {oop.mean():,.0f} | median Rs {oop.median():,.0f} | max Rs {oop.max():,.0f}")
print("Highest five:")
print(df.nlargest(5, "oop_delivery_rs")[["State", "District", "oop_delivery_rs"]].to_string(index=False))  # the five most expensive
''')
md("""
**How to read the output.** 340 districts have a value; mean Rs 4,214, median Rs 3,671, maximum Rs 18,578.
* **Left chart:** most districts are squeezed into the left third of the axis, because the five most expensive districts, **all in
  Manipur**, report Rs 13,144 to Rs 18,578 per delivery. Skewness 1.84.
* **Right chart:** on the log scale the skewness of the logged values falls to **−0.25** and the shape of the middle becomes visible.
* The Manipur cluster is **a finding to check, not an error to delete**: it may reflect real prices, few deliveries in public
  facilities, or estimates based on few cases.
""")

# ----------------------------------------------------------------------------------------------- Step 7
md("""
---
## Part 3 · Two variables: scatter and correlations (Steps 7–8)

### Step 7 · Chart 3: scatter with a regression line (women's schooling and stunting)

**What this step does.** `x.corr(y)` computes **Pearson's correlation r** between the two columns. `np.polyfit(x, y, 1)` fits the
**least-squares line** `y = intercept + slope × x` (the straight line that keeps the squared vertical distances from the points
as small as possible) and returns the slope and the intercept. `sns.regplot` draws one dot per district and the fitted line with a
shaded band (the band shows the uncertainty of the line).

**Why.** Does stunting tend to be lower where more women are educated? The scatter shows the pattern and the spread; r puts a number on
it; the slope says *how much* stunting changes, on average, per point of schooling.
""")
code(r'''
x, y = df["women_school10_pct"], df["stunted_pct"]                # x: women's schooling, y: stunting (two Series)
r = x.corr(y)                                                     # Pearson correlation between them
slope, intercept = np.polyfit(x, y, 1)                            # least-squares straight line (degree 1)
fig, ax = plt.subplots(figsize=(6.5, 4.4))                        # one figure with one chart
sns.regplot(x=x, y=y, ax=ax, color=BLUE,                          # scatter plus regression line...
            scatter_kws={"s": 14, "alpha": 0.55},                 # ...small, half-transparent dots (alpha = transparency)...
            line_kws={"color": RED})                              # ...and a red line
ax.set_xlabel("women with 10 or more years of schooling (%)")    # x-axis label
ax.set_ylabel("children under 5 who are stunted (%)")            # y-axis label
ax.set_title(f"More schooling for women goes with less stunting (r = {r:.2f})\n"
             "an association across districts, not proof of cause", loc="left", fontsize=10.5)   # \n = second line
fig.text(0.01, -0.03, SOURCE, fontsize=7, color="#4b5b66")        # source line
fig.tight_layout()
show(fig, "chart3_scatter_school_stunting.png")                   # save and display

print(f"r = {r:.3f} | line: stunted = {intercept:.2f} + ({slope:.3f}) x schooling")
print(f"Each 10 percentage points more schooling goes with a change of {10 * slope:.1f} points in stunting")
assert round(r, 2) == -0.55 and round(slope, 3) == -0.307
''')
md("""
**How to read the output.** r = −0.554: a **moderate negative** association (as schooling goes up, stunting tends to go down).
The line is *stunted = 46.70 + (−0.307) × schooling*: a district with 10 percentage points more women with 10+ years of schooling has,
**on average**, 3.1 points less stunting.

This describes districts; it is **not** a policy effect. Districts with more schooled women are also richer, more urban, better served
by sanitation and health services, and they differ by state. Notice the wide scatter around the line: at 30% schooling, stunting runs
from below 20% to above 50%.
""")

# ----------------------------------------------------------------------------------------------- Step 8
md("""
### Step 8 · Chart 4: correlation heatmap of all six indicators

**What this step does.** `df[num_cols].corr()` computes r for **every pair** of the six columns: a 6 × 6 **correlation matrix**
(the diagonal is always 1: each variable with itself). `sns.heatmap` colours each cell: red for positive, blue for negative,
white near zero (`cmap="RdBu_r"`, `vmin=-1`, `vmax=1`), and `annot=True` writes the number in the cell.

**Why.** One scatter shows one pair; the heatmap shows all 15 pairs at once, including how the *possible causes* move with
**each other**.
""")
code(r'''
corr = df[num_cols].corr().round(2)                               # 6 x 6 table of Pearson r, two decimals
print(corr.to_string())                                           # print it as text
corr.to_csv(os.path.join(OUT, "correlation_matrix.csv"))          # save it
fig, ax = plt.subplots(figsize=(7, 5.6))                          # one chart
sns.heatmap(corr, annot=True, fmt=".2f",                          # coloured cells with the number written in (2 decimals)
            cmap="RdBu_r", vmin=-1, vmax=1,                       # red = +1, white = 0, blue = -1
            square=True, cbar_kws={"shrink": .7}, ax=ax)          # square cells; a slightly shorter colour bar
ax.set_title("Correlations between six district indicators (Pearson r)", loc="left")
fig.text(0.01, -0.02, SOURCE, fontsize=7, color="#4b5b66")
fig.tight_layout()
show(fig, "chart4_correlation_heatmap.png")                       # save and display
assert corr.loc["stunted_pct", "sanitation_pct"] == -0.49
''')
md("""
**How to read the output.** Read the first row (stunting):
* stunting is most strongly correlated with women's schooling (**−0.55**), then sanitation (**−0.49**), clean fuel (**−0.43**) and
  out-of-pocket spending (**−0.39**), and positively with child anaemia (**+0.35**);
* the *predictors are correlated with each other*: schooling and clean fuel **0.58**, schooling and sanitation **0.55**. That is why one
  scatter cannot tell you which one matters;
* the negative link with out-of-pocket spending is a warning against reading correlations as effects: paying more per delivery does not
  reduce stunting; richer districts both pay more and have less stunting.
""")

# ----------------------------------------------------------------------------------------------- Step 9
md("""
---
## Part 4 · Groups: states, and the within-state check (Steps 9–10)

### Step 9 · Chart 5: stunting by state

**What this step does.** `replace` shortens three long state names for the chart. Then **groupby**: `df.groupby("state_short")["stunted_pct"]`
splits the 341 districts into 21 groups, one per state, and `.agg(...)` computes for each group the number of districts, the median, mean,
min and max. `sort_values("median", ascending=False)` puts the highest median first. The chart draws one box per state in that order, with
every district as a dot on top (`stripplot`).

**Why.** "Split, apply, combine" is the most common move in data analysis. A state average alone hides two things: how many districts
are behind it, and how much they differ.
""")
code(r'''
SHORT = {"Andaman and Nicobar Island": "Andaman & Nicobar",                 # long name -> short name, for the chart
         "Dadra & Nagar Haveli and Daman & Diu": "DNH & Daman Diu",
         "Jammu and Kashmir": "Jammu & Kashmir"}
df["state_short"] = df["State"].replace(SHORT)                              # new column with the short names
states = (df.groupby("state_short")["stunted_pct"]                          # split: one group of districts per state
          .agg(districts="size", median="median", mean="mean", min="min", max="max")   # apply: five numbers per group
          .round(1)                                                         # one decimal
          .sort_values("median", ascending=False))                         # highest median first
print(states.to_string())                                                   # combine: one row per state
states.to_csv(os.path.join(OUT, "stunting_by_state.csv"))                   # save the table

fig, ax = plt.subplots(figsize=(8, 6.4))                                    # one tall chart
sns.boxplot(data=df, y="state_short", x="stunted_pct", order=states.index,  # one horizontal box per state, in the sorted order
            color=GREY, fliersize=2, ax=ax)
sns.stripplot(data=df, y="state_short", x="stunted_pct", order=states.index,  # every district as a blue dot
              color=BLUE, size=2.5, alpha=.6, ax=ax)
ax.axvline(df["stunted_pct"].median(), color=RED, ls="--", lw=1.2)          # red line: the median of all 341 districts
ax.set_xlabel("children under 5 who are stunted (%) · red line: median of all districts")
ax.set_ylabel("")                                                           # no y label: the state names speak for themselves
ax.set_title("Stunting by state, ordered by the state median (each dot is a district)", loc="left", fontsize=10.5)
fig.text(0.01, -0.02, SOURCE, fontsize=7, color="#4b5b66")
fig.tight_layout()
show(fig, "chart5_stunting_by_state.png")                                   # save and display
assert states.index[0] == "Bihar" and states.iloc[0]["median"] == 42.7 and len(states) == 21
''')
md("""
**How to read the output.**
* State medians run from **42.7% (Bihar)** to **21.6% (Andaman & Nicobar)**. Bihar's whole box lies to the right of the red line: even its
  best district (34.2%) is above the median district.
* **Karnataka** has the widest range (15.6% to 57.6%), so a state average would hide its worst districts.
* Look at the `districts` column: Goa, Ladakh, Sikkim, Andaman & Nicobar and DNH & Daman Diu have only **2 to 4** districts. Their boxes look
  solid but rest on very few points: that is why the dots are drawn.
""")

# ----------------------------------------------------------------------------------------------- Step 10
md("""
### Step 10 · Does the pattern hold inside states? (a check for a Simpson-type reversal)

**What this step does.**
1. For each state with 20 or more districts it computes r between schooling and stunting **inside** that state (a loop over the states).
2. **Within states:** `transform("mean")` gives every district its own state's mean; subtracting it ("demeaning") removes the difference
   between states, and r of what is left is the *within-state* correlation.
3. **Between states:** r of the 21 state means.

**Why.** **Simpson's paradox** is when a pattern in the whole data reverses (or vanishes) inside the groups. If schooling and stunting were
linked only because some *states* are richer, the link would disappear inside states.
""")
code(r'''
big = states[states["districts"] >= 20].index                     # the states with at least 20 districts (8 of them)
rows = []                                                         # an empty list; we add one result per state
for s in big:                                                     # loop over those states
    g = df[df["state_short"] == s]                                # the districts of state s
    rows.append({"state": s, "districts": len(g),                 # store the state, its number of districts...
                 "r_school_stunting": round(g["women_school10_pct"].corr(g["stunted_pct"]), 2)})   # ...and r inside it
within = pd.DataFrame(rows).sort_values("r_school_stunting")      # turn the list into a table, most negative r first
print(within.to_string(index=False))

pair = ["women_school10_pct", "stunted_pct"]                      # the two columns we study
dm = df[pair] - df.groupby("state_short")[pair].transform("mean") # each value minus its own state's mean ("demeaned")
r_within = dm["women_school10_pct"].corr(dm["stunted_pct"])       # correlation after removing state differences
state_means = df.groupby("state_short")[pair].mean()              # 21 rows: the mean of each state
r_between = state_means["women_school10_pct"].corr(state_means["stunted_pct"])   # correlation between the state means
print(f"All districts r = {r:.2f} | between states (21 state means) r = {r_between:.2f} | "
      f"within states (state means removed) r = {r_within:.2f}")
within.to_csv(os.path.join(OUT, "within_state_correlations.csv"), index=False)   # save the table
assert (round(r_between, 2), round(r_within, 2)) == (-0.65, -0.42)
''')
md("""
**How to read the output.**
* **No reversal, so no Simpson's paradox:** in seven of the eight big states, districts with more schooled women still have less stunting
  (Karnataka −0.62, Maharashtra −0.53, Assam −0.50, Bihar −0.45).
* But the link is **weaker within states (−0.42)** than **between state averages (−0.65)**, and in Jammu & Kashmir it is slightly
  positive (+0.13). Part of the overall −0.55 is a difference *between states*, which also differ in income, diet, altitude and health systems.
* Lesson: a model (Week 8) should include the state, or the pattern will be over-read.
""")

# ----------------------------------------------------------------------------------------------- Step 11
md("""
---
## Part 5 · Three written findings (Step 11)

### Step 11 · Write three findings with the numbers taken from the analysis

**What this step does.** It counts the districts with 40% or more stunted (`>= 40` gives True/False; `sum()` counts the Trues) and where they
are (`value_counts()`). Then it writes three sentences as **f-strings**: text with `{...}` slots that Python fills with the computed numbers.
The sentences are saved in `three_findings.txt`.

**Why.** A good finding has **a number, a comparison and a limit**. When the code writes the numbers, they cannot drift away from the charts
if the data change.
""")
code(r'''
top, low = states.iloc[0], states.iloc[-1]                                  # first and last row of the sorted state table
n40 = int((df["stunted_pct"] >= 40).sum())                                  # districts with 40% or more stunted
by40 = df.loc[df["stunted_pct"] >= 40, "state_short"].value_counts()        # how many of them in each state
print("Districts with 40% or more stunted, by state:", by40.head(4).to_dict())
findings = [                                                                # a list of three sentences
    f"1. Child stunting is high and varies widely: across {len(df)} Phase 1 districts the median is {med:.1f}% "
    f"(middle half {q1:.1f}% to {q3:.1f}%), and {n40} districts have 40% or more of children under five stunted; "
    f"{by40.iloc[0]} of them are in {by40.index[0]} and {by40.iloc[1]} in {by40.index[1]}.",
    f"2. Districts where more women have 10 or more years of schooling have less stunting (r = {r:.2f}; "
    f"10 points more schooling goes with {abs(10 * slope):.1f} points less stunting). This is an association between "
    f"district averages, not proof that schooling causes better nutrition: income, sanitation and health services move together.",
    f"3. Where a district is matters: the state median runs from {top['median']:.1f}% ({states.index[0]}) to "
    f"{low['median']:.1f}% ({states.index[-1]}). The schooling-stunting link is weaker inside states (r = {r_within:.2f}) "
    f"than across all districts, so part of the overall pattern is a difference between states.",
]
print("\n".join(findings))                                                  # print them, one per line
with open(os.path.join(OUT, "three_findings.txt"), "w", encoding="utf-8") as fh:   # open a text file for writing
    fh.write("\n".join(findings) + "\n")                                    # write the three sentences
assert n40 == 80 and by40.index[0] == "Bihar" and by40.iloc[0] == 27
''')
md("""
**How to read the output.** **80** districts have 40% or more stunted: 27 in Bihar, 11 in Gujarat, 9 in Assam, 7 in Karnataka. Check each finding:
1. describes the distribution (median 33.8%, middle half 28.3% to 39.6%) and where the high-stunting districts are;
2. uses the words *"goes with"* and *"association"* and names why it is **not causal**;
3. compares groups and connects to Step 10 (r = −0.42 inside states).
""")

# ----------------------------------------------------------------------------------------------- Step 12
md("""
---
## Part 6 · The one-page dashboard (Step 12)

### Step 12 · A 16:9 dashboard in matplotlib: KPI tiles, state bars, scatter, distribution, ranked table

**What this step does.** `plt.figure(figsize=(16, 9))` makes a wide sheet. `add_gridspec(3, 4, ...)` divides it into a **grid** of 3 rows × 4
columns (`height_ratios` and `width_ratios` set their sizes). `fig.add_subplot(gs[row, column])` places one chart in one or more grid cells;
`gs[1:, 0]` means *rows 1 and 2, column 0*. Then we fill it:
* a title (the decision question) and a subtitle (the answer: the "so what");
* four **KPI tiles** (Key Performance Indicators: the four numbers a manager reads first), the call to action in red;
* a bar chart of mean stunting by state (states above the median district in blue, the rest grey);
* the scatter from Step 7 and the histogram from Step 5;
* a ranked table of the ten districts with the highest stunting.

**Why.** One page, one decision: *where should a nutrition drive start?* Everything on the page supports that question.
""")
code(r'''
fig = plt.figure(figsize=(16, 9))                                           # a 16:9 sheet (16 x 9 inches)
gs = fig.add_gridspec(3, 4, height_ratios=[0.55, 1.6, 1.6],                 # 3 rows (a short KPI row, two tall rows)...
                      width_ratios=[1, 1.1, 1.1, 1.45],                     # ...and 4 columns of different widths
                      hspace=0.6, wspace=0.3,                               # space between rows and between columns
                      left=0.1, right=0.985, top=0.86, bottom=0.1)          # margins of the grid on the sheet
fig.text(0.02, 0.955, "Child stunting in NFHS-5 Phase 1 districts: where should a nutrition drive start?",
         fontsize=19, weight="bold", color="#13202a")                       # title: the decision question
fig.text(0.02, 0.915, f"So what: {n40} districts have 40% or more of children stunted; {by40.iloc[0]} of them are in "
         f"{by40.index[0]} and {by40.iloc[1]} in {by40.index[1]}. Women's schooling and sanitation go with lower stunting "
         f"(association, not cause).", fontsize=11.5, color="#4b5b66")      # subtitle: the answer

# --- row 0: four KPI tiles ---
kpis = [(f"{len(df)}", f"districts · {df['State'].nunique()} states/UTs (Phase 1 only)"),   # (big number, small label) pairs
        (f"{med:.1f}%", "median district: children under 5 stunted"),
        (f"{n40}", "districts with 40% or more stunted"),
        (f"{r:.2f}", "correlation: women's schooling vs stunting")]
for i, (big_txt, small_txt) in enumerate(kpis):                             # i = 0, 1, 2, 3: one tile per column
    a = fig.add_subplot(gs[0, i]); a.axis("off")                            # a chart area in row 0, column i, with no axes
    a.add_patch(plt.Rectangle((0, 0), 1, 1, transform=a.transAxes, color="#eef2fc", zorder=0))   # light blue background
    a.text(0.05, 0.58, big_txt, fontsize=26, weight="bold", color=RED if i == 2 else BLUE,
           va="center", transform=a.transAxes)                              # the big number (red for the call to action)
    a.text(0.05, 0.16, small_txt, fontsize=10.5, color="#4b5b66", transform=a.transAxes)   # the label under it

# --- rows 1-2, column 0: mean stunting by state ---
a = fig.add_subplot(gs[1:, 0])                                              # spans rows 1 and 2 of column 0
sm = df.groupby("state_short")["stunted_pct"].mean().sort_values()          # mean per state, smallest first
a.barh(sm.index, sm.values, color=[BLUE if v > med else GREY for v in sm.values])   # horizontal bars; blue if above the median
a.axvline(med, color=RED, ls="--", lw=1)                                    # red line at the median district
a.set_title("Mean stunting by state (%)\nblue: above the median district", loc="left", fontsize=11)
a.tick_params(labelsize=8.5)                                                # smaller state names

# --- row 1, columns 1-2: scatter with regression line ---
a = fig.add_subplot(gs[1, 1:3])                                             # row 1, columns 1 and 2
sns.regplot(x=x, y=y, ax=a, color=BLUE, scatter_kws={"s": 10, "alpha": .5}, line_kws={"color": RED})
a.set_xlabel("women with 10+ years of schooling (%)"); a.set_ylabel("stunted (%)")
a.set_title(f"Schooling and stunting: r = {r:.2f} (association)", loc="left", fontsize=11)

# --- row 2, columns 1-2: distribution ---
a = fig.add_subplot(gs[2, 1:3])                                             # row 2, columns 1 and 2
sns.histplot(df["stunted_pct"], bins=20, color=GREY, ax=a)                  # grey histogram
a.axvline(40, color=RED, lw=1.5)                                            # red line at 40%
a.text(40.5, a.get_ylim()[1] * .85, f"40% or more: {n40} districts", color=RED, fontsize=9.5)   # label next to the line
a.set_xlabel("children under 5 who are stunted (%)"); a.set_ylabel("districts")
a.set_title("Distribution across districts", loc="left", fontsize=11)

# --- rows 1-2, column 3: ranked table ---
a = fig.add_subplot(gs[1:, 3]); a.axis("off")                               # a chart area with no axes, for the table
t10 = df.nlargest(10, "stunted_pct")[["District", "state_short", "stunted_pct", "women_school10_pct"]]   # top ten districts
cells = [[d, s, f"{v:.1f}", f"{w:.1f}"] for d, s, v, w in t10.itertuples(index=False)]               # rows of text for the table
tb = a.table(cellText=cells, colLabels=["district", "state", "stunted\n%", "women 10+\nyears %"],
             cellLoc="left", colLoc="left", colWidths=[0.39, 0.27, 0.15, 0.19],
             bbox=[0, 0.22, 1, 0.75])                                       # bbox: left, bottom, width, height of the table
tb.auto_set_font_size(False); tb.set_fontsize(8.5)                          # fixed font size
for (i, j), c in tb.get_celld().items():                                    # every cell of the table...
    c.set_edgecolor("#d3dcdf")                                              # ...light grey borders
    if i == 0: c.set_facecolor("#f3f5f7"); c.set_text_props(weight="bold")  # ...header row shaded and bold
a.set_title("Ten districts with the highest stunting", loc="left", fontsize=11)
fig.text(0.02, 0.015, SOURCE + " Survey estimates with sampling error.", fontsize=9, color="#4b5b66")   # source line

if SAVE:                                                                    # save the dashboard as a picture and as a PDF
    fig.savefig(os.path.join(OUT, "dashboard_nfhs5_stunting.png"), dpi=110)
    fig.savefig(os.path.join(OUT, "dashboard_nfhs5_stunting.pdf"))
    print("Saved the dashboard as PNG and PDF in", OUT)
plt.show()                                                                  # display it
t10.to_csv(os.path.join(OUT, "top10_stunting_districts.csv"), index=False)  # save the ranked table
print(t10.to_string(index=False))
assert t10.iloc[0]["District"] == "West Khasi Hills" and t10.iloc[0]["stunted_pct"] == 59.0
''')
md("""
**How to read the output.** Read the dashboard top to bottom, left to right:
* the **title** asks the question and the **subtitle** answers it (80 districts at 40% or more; 27 in Bihar, 11 in Gujarat);
* the **KPI tiles**: 341 districts · median 33.8% · **80** (red: the call to action) · r = −0.55;
* the **bars** colour only states above the median district in blue; the rest are grey context;
* the **scatter** and the **distribution** support the story; the **ranked table** names the ten districts to visit first:
  West Khasi Hills (Meghalaya, 59.0%), Yadgir (Karnataka, 57.6%), Dahod (Gujarat, 55.3%), Sitamarhi (Bihar, 54.2%) ...

If a label is cut off on your screen, the saved PNG in `l1_outputs/` is the version to hand in.
""")

# ----------------------------------------------------------------------------------------------- Step 13
md("""
---
## Part 7 · Export for LibreOffice Calc (Step 13)

### Step 13 · Export tidy tables

**What this step does.** It saves two tidy CSV files: one row per district (`districts_wide_for_calc.csv`, 341 rows) and one row per state
(`states_for_calc.csv`, 21 rows, made with `groupby` and named aggregations: `new_name=(column, function)`). Then it lists every file in the
output folder with its size.

**Why.** Calc (or Excel) opens CSV files directly, so the no-code dashboard uses exactly the same numbers. Exporting from code keeps **one
source of truth**: if the data change, rerun the notebook and refresh Calc.
""")
code(r'''
df.drop(columns="state_short").round(2).to_csv(os.path.join(OUT, "districts_wide_for_calc.csv"), index=False)  # 341 rows
calc_states = df.groupby("State").agg(districts=("District", "size"),                  # number of districts per state
                                      mean_stunted=("stunted_pct", "mean"),            # mean stunting
                                      mean_women_school10=("women_school10_pct", "mean"),   # mean schooling
                                      mean_sanitation=("sanitation_pct", "mean")).round(1)  # mean sanitation; one decimal
calc_states.sort_values("mean_stunted", ascending=False).to_csv(os.path.join(OUT, "states_for_calc.csv"))   # 21 rows, worst first
for f in sorted(os.listdir(OUT)):                                                      # every file in the output folder...
    print(f"{f:40s} {os.path.getsize(os.path.join(OUT, f)) / 1024:7.1f} KB")           # ...name and size in kilobytes
assert len(calc_states) == 21
''')
md("""
**How to read the output.** You should see five chart PNGs, the dashboard as PNG and PDF, and seven CSV/TXT tables. In Colab, open the
**Files** panel (the folder icon on the left), open `l1_outputs`, and right-click a file → *Download*. In Calc the formulas of the manual's
Section 3 give the same KPI values as Python: COUNT 341, MEDIAN 33.8, COUNTIF 80 and CORREL −0.55.
""")

# ----------------------------------------------------------------------------------------------- your turn
md("""
---
## Your turn (three short tasks)

Write your code in the empty cells. Use the steps above as models.

**Task 1.** Which district has the **lowest** stunting, and in which state? *(Hint: `nsmallest(1, "stunted_pct")`.)*
""")
code("# Task 1: your code here\n", tag="your-turn-1")
md("""**Task 2.** Compute r between **sanitation** and stunting, and between **clean fuel** and stunting. Do they match the heatmap in Step 8?""")
code("# Task 2: your code here\n", tag="your-turn-2")
md("""**Task 3.** How many districts have stunting **above 40% and** women's schooling **below 25%**? *(Hint: combine two conditions with `&`, each in brackets.)*""")
code("# Task 3: your code here\n", tag="your-turn-3")
md("""
---
### Before you leave
* *Runtime → Restart session and run all* works without errors (every `assert` passes).
* The five charts, `three_findings.txt` and the dashboard (PNG and PDF) are in `l1_outputs/`; download them.
* *File → Save a copy in Drive*, or download the notebook (*File → Download → .ipynb*), and push it to your GitHub lab portfolio, folder `week04/`.
""")

SOLVED = {
    "your-turn-1": '''# Task 1: the district with the lowest stunting
low1 = df.nsmallest(1, "stunted_pct")[["State", "District", "stunted_pct"]]   # the one row with the smallest value
low1                                                                          # display it''',
    "your-turn-2": '''# Task 2: two more correlations with stunting
r_san = df["sanitation_pct"].corr(df["stunted_pct"])      # sanitation vs stunting
r_fuel = df["clean_fuel_pct"].corr(df["stunted_pct"])     # clean fuel vs stunting
print(f"sanitation r = {r_san:.2f} | clean fuel r = {r_fuel:.2f}")   # compare with the heatmap: -0.49 and -0.43''',
    "your-turn-3": '''# Task 3: two conditions at once
both = df[(df["stunted_pct"] > 40) & (df["women_school10_pct"] < 25)]   # & = and; each condition in brackets
print(len(both), "districts")                                           # how many
both[["State", "District", "stunted_pct", "women_school10_pct"]].sort_values("stunted_pct", ascending=False)''',
}

# =====================================================================================================
def notebook(cs):
    nb = nbformat.v4.new_notebook()
    nb.cells = cs
    nb.metadata = {"colab": {"provenance": [], "toc_visible": True},
                   "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}
    return nb

student = notebook(copy.deepcopy(cells))
p_student = os.path.join(HERE, "lab_l1_colab.ipynb")
nbformat.write(student, p_student)
print("wrote", p_student, "|", len(cells), "cells,", sum(c.cell_type == "code" for c in cells), "code")

if "--no-run" in sys.argv:
    sys.exit(0)

from nbclient import NotebookClient
solved = notebook(copy.deepcopy(cells))
for c in solved.cells:
    tag = (c.metadata.get("tags") or [None])[0]
    if tag in SOLVED: c.source = SOLVED[tag]
solved.cells[0].source = solved.cells[0].source.replace(
    "**B.Sc. Economics · Data Mining · Week 4 Tuesday · about 60 minutes**",
    "**B.Sc. Economics · Data Mining · Week 4 Tuesday · about 60 minutes**\n\n"
    "> **Solved copy.** This notebook was run from top to bottom; every output and chart below is real. "
    "The three *Your turn* cells are filled in.")
run_dir = tempfile.mkdtemp(prefix="l1_colab_run_")
NotebookClient(solved, timeout=300, kernel_name="python3", resources={"metadata": {"path": run_dir}}).execute()
errs = [o for c in solved.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error"]
imgs = sum(1 for c in solved.cells if c.cell_type == "code" for o in c.get("outputs", []) if "image/png" in o.get("data", {}))
p_solved = os.path.join(HERE, "lab_l1_colab_solved.ipynb")
nbformat.write(solved, p_solved)
print("wrote", p_solved, "| errors:", len(errs), "| inline charts:", imgs, "| run folder:", run_dir)
for e in errs: print(e["ename"], e["evalue"])

# compare the tables the notebook saved with the lab's real outputs
import pandas as pd
ok = True
for f in ["summary_statistics.csv", "correlation_matrix.csv", "stunting_by_state.csv", "within_state_correlations.csv",
          "top10_stunting_districts.csv", "districts_wide_for_calc.csv", "states_for_calc.csv"]:
    a = pd.read_csv(os.path.join(run_dir, "l1_outputs", f)); b = pd.read_csv(os.path.join(LAB, "outputs", f))
    same = a.shape == b.shape and a.round(2).equals(b.round(2))
    ok &= same; print(f"  {f:34s} {'same as outputs/' if same else 'DIFFERENT'}")
t_a = open(os.path.join(run_dir, "l1_outputs", "three_findings.txt"), encoding="utf-8").read()
t_b = open(os.path.join(LAB, "outputs", "three_findings.txt"), encoding="utf-8").read()
ok &= t_a == t_b; print("  three_findings.txt                 ", "same as outputs/" if t_a == t_b else "DIFFERENT")
print("ALL MATCH" if ok and not errs else "CHECK FAILED")
