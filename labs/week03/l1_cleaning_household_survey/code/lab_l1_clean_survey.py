# Week 3 · Lab L1 (guided): clean a messy household-survey extract with pandas.
# Data: household_survey_messy.csv, a FICTIONAL extract of 310 rows modelled on PLFS/NSS fields.
# Run the whole file:  python lab_l1_clean_survey.py   (from this folder, or any folder)
# Or paste one "Step" cell at a time into Jupyter. Every chart and table is saved in ../outputs.

# %% Step 1: Set up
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

# %% Step 2: Load the raw file and look at it
df = pd.read_csv(os.path.join(DATA, "household_survey_messy.csv"))
raw = df.copy()                   # keep an untouched copy for the before/after comparison
print("Rows and columns:", df.shape)
print(df.head(8).to_string())

# %% Step 3: Inspect: types, summary statistics, labels, missing cells
df.info()
print()
print(df.describe().round(1).to_string())
print()
print(df["state"].value_counts().to_string())
print()
print("Missing cells per column:")
print(df.isna().sum().to_string())

# %% Step 4: Remove exact duplicate rows
n_dup = df.duplicated().sum()
print("Exact duplicate rows:", n_dup)
df = df.drop_duplicates().reset_index(drop=True)
record(4, "all", "exact duplicate rows", "dropped repeated copies", n_dup)
print("Rows now:", len(df))

# %% Step 5: Standardise the labels (state, sector, education), then look for duplicates again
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

# %% Step 6: Turn numbers stored as text into numbers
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

# %% Step 7: Replace the special codes -99 and 9999 with missing (NaN)
for col in ["monthly_cons_rs", "head_age", "land_acres"]:
    n_codes = df[col].isin([-99, 9999]).sum()
    df[col] = df[col].replace([-99, 9999], np.nan)
    record(7, col, "-99 = not reported, 9999 = don't know", "set to missing", n_codes)

# %% Step 8: Fix the unit problem: some consumption figures are in Rs thousand
in_thousand = df["monthly_cons_rs"] < 500
print("Values below Rs 500 a month for a whole household (impossible in rupees):")
print(df.loc[in_thousand, ["hh_id", "state", "sector", "hh_size", "monthly_cons_rs"]].to_string())
df.loc[in_thousand, "monthly_cons_rs"] = df.loc[in_thousand, "monthly_cons_rs"] * 1000
record(8, "monthly_cons_rs", "typed in Rs thousand", "multiplied by 1000", in_thousand.sum())

# %% Step 9: Impossible values: a household head aged 7 or 210
bad_age = (df["head_age"] < 15) | (df["head_age"] > 100)
print(df.loc[bad_age, ["hh_id", "hh_size", "head_age"]].to_string())
df.loc[bad_age, "head_age"] = np.nan
record(9, "head_age", "outside 15-100 years", "set to missing", bad_age.sum())
print("hh_size range:", df["hh_size"].min(), "to", df["hh_size"].max())

# %% Step 10: Outliers: IQR rule, z-scores, then a domain check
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

# %% Step 11: Missing values: measure, compare imputation methods, then impute with a flag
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

# %% Step 12: Dates written three ways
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

# %% Step 13: Feature engineering: per-capita, log, quintiles, bins, dummies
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

# %% Step 14: Save the clean file and the log; compare before and after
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
