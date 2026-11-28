# Lab L1 manual: cleaning a household-survey extract in pandas

Week 3 · Tuesday · Lab L1 (guided) · 50 minutes, after the 10-minute Quiz 1

## 1. Aim

You get a file of about 300 households, modelled on the kind of extract economists take from NSS and PLFS surveys. The file is messy on purpose. Your job is to find every problem, fix it with **pandas**, write each fix in a **cleaning log**, build new variables (features) that an economist needs, and save a clean file that anyone can recreate by rerunning your code.

The data are **fictional**. A seeded Python script (`data/make_messy_survey.py`) invented every household and every number, so all students get exactly the same file.

## 2. Learning outcomes

By the end of the lab you can:

1. Load a CSV file in pandas and inspect it with `info()`, `describe()`, `value_counts()` and `isna()`.
2. Find and remove exact and hidden duplicates.
3. Standardise inconsistent labels (state names, sector, education).
4. Convert numbers stored as text, special codes (-99, 9999) and mixed units into clean numbers.
5. Detect impossible values and outliers with a range rule, the **IQR rule**, **z-scores** and a domain rule, and decide which ones are errors.
6. Measure missing values, compare **mean, median and group-median imputation**, and impute with a flag.
7. Create features: per-capita consumption (**MPCE**), log MPCE, consumption **quintiles**, land classes and **dummy variables**.
8. Save a clean file and a cleaning log, and compare summary statistics before and after.

## 3. Tools: open source only

| Tool | What for | How to get it |
| --- | --- | --- |
| Python 3 with pandas, numpy, matplotlib | All the cleaning | Anaconda Distribution (free): anaconda.com/download. It includes Python, pandas, numpy, matplotlib and Jupyter |
| Jupyter Notebook or JupyterLab | Run the code one step at a time | Comes with Anaconda. Open "Anaconda Navigator", then Launch Jupyter, or type `jupyter lab` in the Anaconda Prompt |
| LibreOffice Calc | Look at the CSV files by eye | libreoffice.org (free). Do not clean in a spreadsheet: clean in code so every step is recorded |
| A text editor (optional) | Read `.py` files | Notepad++, VS Code or the Jupyter editor |

**Install without Anaconda.** If Python 3 is already installed, open a terminal (Command Prompt on Windows) and type:

```text
pip install pandas numpy matplotlib jupyterlab
```

**Check your installation.** In a new notebook cell, run `import pandas as pd; print(pd.__version__)`. Any version from 2.0 upwards works. With pandas 2, `info()` shows text columns as `object`; with pandas 3 it shows `str`. Both are fine.

**Folder layout.** Copy the whole folder `l1_cleaning_household_survey` to your computer. Keep this layout, because the code finds the data by its position:

```text
l1_cleaning_household_survey/
  code/     lab_l1_clean_survey.py  and  lab_l1_clean_survey.ipynb   (you work here)
  data/     household_survey_messy.csv  and  make_messy_survey.py
  outputs/  the clean file, the cleaning log, tables and charts (the code fills this)
```

Open `code/lab_l1_clean_survey.ipynb` in Jupyter, or start a new notebook in the `code` folder and type each step yourself. Typing is slower but you learn more. Run the steps in order: each step uses the result of the one before.

## 4. Background recap

- **Data quality** has six dimensions: **accuracy** (values are true), **completeness** (nothing missing), **consistency** (the same thing is written the same way everywhere), **timeliness** (data are recent enough), **validity** (values follow the rules, such as age between 15 and 100 for a household head), and **uniqueness** (each household appears once).
- **Missing values.** MCAR: missing completely at random (a page was lost). MAR: missingness depends on something we observe (urban households refuse the consumption module more often). MNAR: missingness depends on the missing value itself (the richest households hide their spending).
- **Mean imputation** fills every gap with the same number, so it pulls values to the middle and **shrinks the standard deviation**. **Group-median imputation** fills a gap with the median of similar households (same state and sector).
- **Outliers.** IQR rule: flag values above Q3 + 1.5 × IQR or below Q1 − 1.5 × IQR, where IQR = Q3 − Q1. z-score: z = (x − mean) / SD; |z| > 3 is unusual. A **domain rule** uses economic sense. An outlier can be an **error** (fix or set missing) or a **genuine extreme** (keep it).
- **Features.** MPCE (monthly per-capita consumption expenditure) = household consumption ÷ household size. Log MPCE makes a right-skewed variable closer to bell-shaped. Quintiles split households into five equal groups from poorest to richest.

## 5. The data

`data/household_survey_messy.csv`, 310 rows, 10 columns. **Fictional data**, for teaching only.

| Column | Meaning | Should be |
| --- | --- | --- |
| hh_id | Household identifier | Text, unique for each household |
| state | State | One of 6 states, spelled one way |
| district | District | Two districts per state |
| sector | Rural or Urban | Exactly two labels |
| hh_size | Number of usual members | Whole number, 1 or more |
| monthly_cons_rs | Household consumption expenditure in the last 30 days, in rupees | Number, in rupees |
| head_age | Age of the household head, years | Whole number, about 15 to 100 |
| head_education | Highest level completed by the head | Illiterate, Primary, Secondary, Higher secondary, Graduate+ |
| land_acres | Land owned, acres | Number, 0 or more |
| survey_date | Date of the interview | One date format |

The file contains several kinds of problem. Finding them is part of the lab.

## 6. Tasks

Work in pairs: one types, one checks. Swap after every two steps. Time guide (50 minutes after the quiz): Steps 1–2 in 6 minutes, Step 3 in 5, Steps 4–5 in 8, 6–8 in 9, 9–10 in 8, 11–12 in 7, 13–14 in 7.

### Step 1. Set up

Import the libraries, tell Python where the data and outputs folders are, and create an empty cleaning log with a small helper function `record()`. Every time you change the data, you call `record()`.

```python
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # draw charts to files; in Jupyter you may delete this line
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)

log = []                          # the cleaning log: one entry per change we make

def record(step, column, problem, action, rows):
    """Add one line to the cleaning log and print it."""
    log.append({"step": step, "column": column, "problem": problem, "action": action, "rows_affected": int(rows)})
    print(f"LOG  step {step} | {column} | {action} | {int(rows)} rows")

print("pandas", pd.__version__, "| numpy", np.__version__)
```

**Look for:** the pandas and numpy versions printed at the end.

**Checkpoint 1.** Why do we keep a log instead of just fixing the data?

### Step 2. Load the raw file

```python
df = pd.read_csv(os.path.join(DATA, "household_survey_messy.csv"))
raw = df.copy()                   # keep an untouched copy for the before/after comparison
print("Rows and columns:", df.shape)
print(df.head(8).to_string())
```

**Look for:** the number of rows and columns, and anything odd in the first eight rows (look at `monthly_cons_rs` and `land_acres`).

**Checkpoint 2.** Name two cells in the first eight rows that look wrong, and say why.

### Step 3. Inspect

```python
df.info()
print()
print(df.describe().round(1).to_string())
print()
print(df["state"].value_counts().to_string())
print()
print("Missing cells per column:")
print(df.isna().sum().to_string())
```

**Look for:** columns that should be numbers but have type `str` or `object`; the minimum and maximum of `head_age` and `land_acres`; how many ways one state is written; which columns have missing cells.

**Checkpoint 3.** `describe()` shows only two columns. Why are `hh_size` and `monthly_cons_rs` not there?

**Checkpoint 4.** What do the values -99 and 9999 in `land_acres` probably mean? What happens to the mean if you leave them in?

### Step 4. Remove exact duplicate rows

```python
n_dup = df.duplicated().sum()
print("Exact duplicate rows:", n_dup)
df = df.drop_duplicates().reset_index(drop=True)
record(4, "all", "exact duplicate rows", "dropped repeated copies", n_dup)
print("Rows now:", len(df))
```

**Checkpoint 5.** Why must duplicates go before you compute any average?

### Step 5. Standardise labels, then look for duplicates again

`.str.strip()` removes spaces at the ends, `.str.title()` makes "bihar" into "Bihar", and a dictionary fixes the remaining spellings. Sector is mapped by its first letter. Education is mapped to five standard levels.

```python
old_state = df["state"].copy()
df["state"] = df["state"].str.strip().str.title()
STATE_FIX = {"Maharastra": "Maharashtra", "Tamilnadu": "Tamil Nadu", "Tn": "Tamil Nadu",
             "W. Bengal": "West Bengal", "West Bangal": "West Bengal", "Up": "Uttar Pradesh", "Kerela": "Kerala"}
df["state"] = df["state"].replace(STATE_FIX)
record(5, "state", "spelling, case and spaces differ", "stripped, title case, fixed spellings", (old_state != df["state"]).sum())

old_sector = df["sector"].copy()
df["sector"] = df["sector"].str.strip().str.lower().str[0].map({"r": "Rural", "u": "Urban"})
record(5, "sector", "R, rural, RURAL, 'Urban '", "mapped to Rural / Urban", (old_sector != df["sector"]).sum())

old_edu = df["head_education"].copy()
EDU_FIX = {"illiterate": "Illiterate", "primary": "Primary", "sec": "Secondary", "secondary": "Secondary",
           "hsc": "Higher secondary", "higher secondary": "Higher secondary", "grad": "Graduate+",
           "graduate": "Graduate+", "graduate+": "Graduate+"}
df["head_education"] = df["head_education"].str.strip().str.lower().map(EDU_FIX)
changed = (old_edu.notna() & (old_edu != df["head_education"])).sum()
record(5, "head_education", "Sec, HSC, Grad, lower case", "mapped to 5 standard levels", changed)

print(df["state"].value_counts().to_string())
print(df["sector"].value_counts().to_string())
print()
print("Households whose hh_id appears more than once:")
print(df[df.duplicated("hh_id", keep=False)].sort_values("hh_id").to_string())
n_near = df.duplicated().sum()
df = df.drop_duplicates().reset_index(drop=True)
record(5, "all", "duplicates hidden by a misspelt state", "dropped after standardising", n_near)
print("Rows now:", len(df), "| hh_id unique:", df["hh_id"].is_unique)
```

**Look for:** six states and two sectors after the fix; two households whose `hh_id` appears twice.

**Checkpoint 6.** Step 4 did not catch these two duplicates. Why did they appear only after the state names were fixed? What does this tell you about the order of cleaning steps?

### Step 6. Numbers stored as text

`.astype("string")` treats every cell as text so that the `.str` methods work; `str.replace` removes "Rs" and the commas; `pd.to_numeric` then turns the cleaned text into numbers. A small dictionary turns the words "five" and "six" into numbers.

```python
before = pd.to_numeric(df["monthly_cons_rs"], errors="coerce")
print("Consumption values that are not plain numbers:")
print(df.loc[before.isna() & df["monthly_cons_rs"].notna(), "monthly_cons_rs"].to_string())
cleaned = df["monthly_cons_rs"].astype("string").str.replace("Rs", "", regex=False).str.replace(",", "", regex=False).str.strip()
df["monthly_cons_rs"] = pd.to_numeric(cleaned, errors="coerce").astype(float)
record(6, "monthly_cons_rs", "text such as '12,450' and 'Rs 9800'", "removed Rs and commas, made numeric",
       (before.isna() & df["monthly_cons_rs"].notna()).sum())

words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
is_word = df["hh_size"].astype("string").str.lower().isin(list(words))
df["hh_size"] = pd.to_numeric(df["hh_size"].astype("string").str.lower().replace(words), errors="coerce").astype(int)   # safe: no household size is missing
record(6, "hh_size", "numbers written as words", "five -> 5, six -> 6", is_word.sum())
print(df.dtypes.to_string())
```

**Look for:** the list of values that were not plain numbers; the new types: `hh_size` and `monthly_cons_rs` are now numbers.

**Checkpoint 7.** What would `pd.to_numeric(df["monthly_cons_rs"], errors="coerce")` do to "12,450" without the cleaning first? Why is that dangerous?

### Step 7. Special codes

```python
for col in ["monthly_cons_rs", "head_age", "land_acres"]:
    n_codes = df[col].isin([-99, 9999]).sum()
    df[col] = df[col].replace([-99, 9999], np.nan)
    record(7, col, "-99 = not reported, 9999 = don't know", "set to missing", n_codes)
```

**Checkpoint 8.** Why must this step come **before** Step 8 (units)? Hint: what is -99 × 1000?

### Step 8. Mixed units

```python
in_thousand = df["monthly_cons_rs"] < 500
print("Values below Rs 500 a month for a whole household (impossible in rupees):")
print(df.loc[in_thousand, ["hh_id", "state", "sector", "hh_size", "monthly_cons_rs"]].to_string())
df.loc[in_thousand, "monthly_cons_rs"] = df.loc[in_thousand, "monthly_cons_rs"] * 1000
record(8, "monthly_cons_rs", "typed in Rs thousand", "multiplied by 1000", in_thousand.sum())
```

**Look for:** the rows printed: whole-household spending of Rs 3 to Rs 55 a month cannot be in rupees.

**Checkpoint 9.** Why is Rs 500 a safe cut-off here? When might a cut-off like this fail?

### Step 9. Impossible values

```python
bad_age = (df["head_age"] < 15) | (df["head_age"] > 100)
print(df.loc[bad_age, ["hh_id", "hh_size", "head_age"]].to_string())
df.loc[bad_age, "head_age"] = np.nan
record(9, "head_age", "outside 15-100 years", "set to missing", bad_age.sum())
print("hh_size range:", df["hh_size"].min(), "to", df["hh_size"].max())
```

**Checkpoint 10.** One household head is 7 years old. Is setting the age to missing better than deleting the whole household? Why?

### Step 10. Outliers

```python
mpce = df["monthly_cons_rs"] / df["hh_size"]            # per-person monthly consumption, Rs
q1, q3 = mpce.quantile([0.25, 0.75])
iqr = q3 - q1
upper = q3 + 1.5 * iqr
z = (mpce - mpce.mean()) / mpce.std()
log_m = np.log(mpce)
lq1, lq3 = log_m.quantile([0.25, 0.75])
log_upper = lq3 + 1.5 * (lq3 - lq1)
print(f"MPCE  Q1 = {q1:,.0f}  Q3 = {q3:,.0f}  IQR = {iqr:,.0f}  upper fence = {upper:,.0f}")
print("Flagged by the IQR rule on MPCE:", (mpce > upper).sum())
print("Flagged by |z| > 3 on MPCE:", (z.abs() > 3).sum())
print("Flagged by the IQR rule on log MPCE:", (log_m > log_upper).sum())
flag = df[(z.abs() > 3)].assign(mpce=mpce.round(0), z=z.round(1))
print(flag[["hh_id", "state", "district", "sector", "hh_size", "monthly_cons_rs", "head_education", "land_acres", "mpce", "z"]].to_string())
flag.to_csv(os.path.join(OUT, "outliers_flagged.csv"), index=False)

# Domain rule: a rural, landless household spending over Rs 3 lakh a month is not believable.
typo = (df["monthly_cons_rs"] > 300000) & (df["sector"] == "Rural") & (df["land_acres"] == 0)
print("Rows failing the domain rule:", df.loc[typo, "hh_id"].tolist())
df.loc[typo, "monthly_cons_rs"] = np.nan
record(10, "monthly_cons_rs", "Rs 11.8 lakh/month, rural, landless: typing error", "set to missing (kept the genuine rich household)", typo.sum())

fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
ax[0].boxplot(mpce.dropna()); ax[0].set_title("MPCE (Rs): long right tail"); ax[0].set_xticks([])
ax[1].boxplot(log_m.dropna()); ax[1].set_title("log MPCE: tail pulled in"); ax[1].set_xticks([])
fig.tight_layout(); fig.savefig(os.path.join(OUT, "outliers_box.png"), dpi=130); plt.close(fig)
```

**Look for:** how many households each rule flags; the two households with |z| > 3 and their other columns (sector, land, education).

**Checkpoint 11.** The IQR rule on MPCE flags many more households than the IQR rule on log MPCE. Why?

**Checkpoint 12.** Both flagged households spend a lot. Which one is an error and which one is genuine? Use the other columns as evidence.

Open `outputs/outliers_box.png`.

### Step 11. Missing values and imputation

`groupby(["state", "sector"])[...].transform("median")` gives every row the median of its own state-and-sector group, so a missing value in rural Bihar is filled with the median of rural Bihar. `fillna` fills only the missing cells. The table compares four ways of handling the gaps before we choose one.

```python
miss = pd.DataFrame({"missing": df.isna().sum(), "percent": (100 * df.isna().mean()).round(1)})
print(miss.to_string())
print()
print("Share of households with consumption missing, by sector (%):")
print((100 * df["monthly_cons_rs"].isna().groupby(df["sector"]).mean()).round(1).to_string())

c = df["monthly_cons_rs"]
group_median = df.groupby(["state", "sector"])["monthly_cons_rs"].transform("median")
options = {"Drop missing rows": c.dropna(), "Mean imputation": c.fillna(c.mean()),
           "Median imputation": c.fillna(c.median()), "Group-median imputation": c.fillna(group_median)}
comp = pd.DataFrame({k: {"n": v.count(), "mean": v.mean(), "median": v.median(), "sd": v.std()} for k, v in options.items()}).T.round(0)
print()
print(comp.to_string())
comp.to_csv(os.path.join(OUT, "imputation_compare.csv"))

fig, axes = plt.subplots(1, 3, figsize=(10, 3), sharey=True)
for a, k in zip(axes, ["Mean imputation", "Median imputation", "Group-median imputation"]):
    v = options[k]; v = v[v < 100000]
    bins = np.linspace(0, 100000, 41)
    a.hist(v, bins=bins, color="#9fb4e6"); a.hist(v[c.isna()], bins=bins, color="#c1272d")
    a.set_title(k, fontsize=9); a.set_xlabel("Rs a month (below 1 lakh)")
axes[0].set_ylabel("households"); fig.suptitle("Imputed values in red", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "imputation_compare.png"), dpi=130); plt.close(fig)

df["cons_imputed"] = c.isna().astype(int)              # 1 = this value was filled in by us
df["monthly_cons_rs"] = c.fillna(group_median)
record(11, "monthly_cons_rs", "missing (blank, -99 or set missing)", "group median of state x sector, flag cons_imputed = 1", df["cons_imputed"].sum())
n_edu = df["head_education"].isna().sum()
df["head_education"] = df["head_education"].fillna("Not reported")
record(11, "head_education", "missing", "own category 'Not reported'", n_edu)
miss.to_csv(os.path.join(OUT, "missing_table.csv"))
```

**Look for:** the share of missing consumption in rural and urban households; the `sd` column of the comparison table.

**Checkpoint 13.** Is consumption missing completely at random (MCAR)? Use the sector table.

**Checkpoint 14.** Which imputation method gives the smallest standard deviation? Explain why in one sentence.

**Checkpoint 15.** Why do we add the column `cons_imputed`?

Open `outputs/imputation_compare.png`.

### Step 12. Dates

In a format string, `%Y` is a four-digit year, `%m` a month number, `%d` a day and `%b` a short month name such as Jun. `errors="coerce"` gives `NaT` (not a time) where a date does not fit the format, and `fillna` combines the three attempts.

```python
d = df["survey_date"]
iso = pd.to_datetime(d, format="%Y-%m-%d", errors="coerce")
dmy = pd.to_datetime(d, format="%d/%m/%Y", errors="coerce")
dmon = pd.to_datetime(d, format="%d-%b-%Y", errors="coerce")
print("ISO 2023-06-12:", iso.notna().sum(), "| 12/06/2023:", dmy.notna().sum(), "| 12-Jun-2023:", dmon.notna().sum())
df["survey_date"] = iso.fillna(dmy).fillna(dmon)
record(12, "survey_date", "three date formats", "parsed each format explicitly", (iso.isna()).sum())
print("Unparsed dates:", df["survey_date"].isna().sum(), "| range:", df["survey_date"].min().date(), "to", df["survey_date"].max().date())
df["survey_month"] = df["survey_date"].dt.to_period("M").astype(str)
df["survey_quarter"] = df["survey_date"].dt.quarter
```

**Checkpoint 16.** Why not let pandas guess the format of "05/03/2023"?

### Step 13. Feature engineering

`pd.qcut` cuts into groups with equal numbers of households (quintiles); `pd.cut` cuts at the boundaries you choose (land classes, in acres). `pd.get_dummies` makes one 0/1 column per category. `observed=True` tells `groupby` to show only groups that exist.

```python
df["mpce"] = (df["monthly_cons_rs"] / df["hh_size"]).round(1)
df["log_mpce"] = np.log(df["mpce"]).round(3)
df["mpce_quintile"] = pd.qcut(df["mpce"], 5, labels=["Q1 poorest", "Q2", "Q3", "Q4", "Q5 richest"])
df["land_class"] = pd.cut(df["land_acres"], bins=[-0.01, 0, 2.5, 5, np.inf],
                          labels=["Landless", "Marginal (up to 2.5)", "Small (2.5-5)", "Larger (over 5)"])
df["urban"] = (df["sector"] == "Urban").astype(int)
edu_d = pd.get_dummies(df["head_education"], prefix="edu", drop_first=True, dtype=int)
df = pd.concat([df, edu_d], axis=1)

quint = df.groupby("mpce_quintile", observed=True).agg(households=("hh_id", "count"),
          mean_mpce=("mpce", "mean"), min_mpce=("mpce", "min"), max_mpce=("mpce", "max"),
          share_urban=("urban", "mean"), mean_hh_size=("hh_size", "mean")).round(2)
print(quint.to_string())
quint.to_csv(os.path.join(OUT, "quintile_table.csv"))
print()
print(df["land_class"].value_counts(dropna=False).sort_index().to_string())
print()
print("New columns:", [c for c in df.columns if c not in raw.columns])
```

**Look for:** five quintiles of 60 households each; how the share of urban households changes from Q1 to Q5; the new column names.

**Checkpoint 17.** Why is MPCE a better measure of living standards than household consumption?

**Checkpoint 18.** Why does `get_dummies` use `drop_first=True` when the dummies go into a regression?

### Step 14. Save and compare before and after

```python
df.to_csv(os.path.join(OUT, "household_survey_clean.csv"), index=False)
log_df = pd.DataFrame(log)
log_df.to_csv(os.path.join(OUT, "cleaning_log.csv"), index=False)
print(log_df[["step", "column", "action", "rows_affected"]].to_string(index=False))
print()

naive = pd.to_numeric(raw["monthly_cons_rs"], errors="coerce")   # what you get if you skip cleaning
summ = pd.DataFrame({"before (raw, numbers only)": naive.describe(), "after (clean)": df["monthly_cons_rs"].describe()}).round(0)
summ.loc["rows in file"] = [len(raw), len(df)]
print(summ.to_string())
summ.to_csv(os.path.join(OUT, "before_after_summary.csv"))

fig, ax = plt.subplots(1, 3, figsize=(11, 3.2))
ax[0].hist(naive.dropna(), bins=40, color="#c1272d"); ax[0].set_title("Before: raw consumption (Rs)", fontsize=9)
ax[1].hist(df["monthly_cons_rs"][df["monthly_cons_rs"] < 100000], bins=40, color="#2747a8"); ax[1].set_title("After: consumption below Rs 1 lakh", fontsize=9)
ax[2].hist(df["log_mpce"], bins=30, color="#0d7568"); ax[2].set_title("After: log MPCE (close to bell-shaped)", fontsize=9)
for a in ax: a.set_ylabel("households")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "before_after_hist.png"), dpi=130); plt.close(fig)

print()
print("Saved: household_survey_clean.csv, cleaning_log.csv, before_after_summary.csv and 4 charts in", os.path.normpath(OUT))
```

**Look for:** the full cleaning log; the before and after mean, SD, minimum and maximum. Open `outputs/before_after_hist.png`.

**Checkpoint 19.** By how much did cleaning change the mean of household consumption? Which problems pushed the raw mean up, and which pushed it down?

**Checkpoint 20.** A classmate reruns your notebook next week. What do they need, and will they get the same numbers?

## 7. Before you leave

- [ ] `outputs/household_survey_clean.csv` and `outputs/cleaning_log.csv` exist.
- [ ] Your notebook runs from top to bottom without errors (Kernel → Restart and Run All).
- [ ] Notebook, clean file and log pushed to your GitHub lab portfolio, folder `week03/`.
- [ ] Answers to the 20 checkpoints written in a Markdown cell at the end of the notebook.
