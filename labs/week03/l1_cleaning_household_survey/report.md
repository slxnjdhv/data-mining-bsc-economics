# Lab L1 report: cleaning a household-survey extract in pandas

Week 3 · Tuesday · Lab L1 solution manual · every output below is pasted from a real run

## 1. What this report contains

This is the worked solution of Lab L1. Every step shows the code, the **real output** of running it on `data/household_survey_messy.csv`, and what the output means for an economist. The data are **fictional**: a seeded script (`data/make_messy_survey.py`, seed 2026) created 300 households and then planted problems in them. The run used pandas 3 and numpy 2; with pandas 2 the text columns show as `object` instead of `str`, and nothing else changes.

Summary of the run: the raw file has 310 rows; the clean file has 300 households and 23 columns. The cleaning log has 16 entries. Mean household consumption moved from Rs 25,945 (raw numbers only) to Rs 23,537 after cleaning.

## 2. Step by step

### Step 1. Set up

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

```text
pandas 3.1.1 | numpy 2.5.5
```

<!--EXPLAIN L1:1-->
The helper `record()` is the heart of a reproducible cleaning job: every change adds one line (step, column, problem, action, rows affected) to a list that is saved as `cleaning_log.csv` at the end. `matplotlib.use("Agg")` makes the charts go to files, so the script also runs on a computer without a screen.
<!--/EXPLAIN-->

### Step 2. Load the raw file

```python
df = pd.read_csv(os.path.join(DATA, "household_survey_messy.csv"))
raw = df.copy()                   # keep an untouched copy for the before/after comparison
print("Rows and columns:", df.shape)
print(df.head(8).to_string())
```

```text
Rows and columns: (310, 10)
    hh_id        state district sector hh_size monthly_cons_rs  head_age    head_education  land_acres survey_date
0  HH1266       Bihar     Patna  Rural       5         10370.0        68         Secondary        4.63  2023-06-12
1  HH1185        Bihar    Patna  Rural       2           2,110        36        Illiterate        2.13  2022-08-14
2  HH1198  Maharashtra   Nashik  Urban       5          30,930        54         Secondary        0.00  2022-12-31
3  HH1024  Maharashtra   Nashik  Rural       4         22340.0        54           Primary      -99.00  2023-05-01
4  HH1008  Maharashtra   Nashik  Rural       3         17390.0        56         Secondary        0.00  2023-07-03
5  HH1030        Bihar     Gaya  Rural       6            17.9        75         Secondary        0.00  2023-04-14
6  HH1091       Kerala  Wayanad  Rural       3         17210.0        50  Higher secondary        0.00  2023-07-27
7  HH1141   Tamil Nadu  Madurai  Urban       7         37640.0        53  Higher secondary        0.00  2022-08-09
```

<!--EXPLAIN L1:2-->
310 rows and 10 columns. Even eight rows show problems: `land_acres` = -99 (row 3) is a code, not land; `monthly_cons_rs` = 17.9 for a family of six (row 5) cannot be rupees; "2,110" and "30,930" carry commas, so pandas reads them as text. `raw = df.copy()` keeps the untouched data for the before/after comparison in Step 14.
<!--/EXPLAIN-->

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

```text
<class 'pandas.DataFrame'>
RangeIndex: 310 entries, 0 to 309
Data columns (total 10 columns):
 #   Column           Non-Null Count  Dtype  
---  ------           --------------  -----  
 0   hh_id            310 non-null    str    
 1   state            310 non-null    str    
 2   district         310 non-null    str    
 3   sector           310 non-null    str    
 4   hh_size          310 non-null    str    
 5   monthly_cons_rs  296 non-null    str    
 6   head_age         310 non-null    int64  
 7   head_education   293 non-null    str    
 8   land_acres       304 non-null    float64
 9   survey_date      310 non-null    str    
dtypes: float64(1), int64(1), str(8)
memory usage: 24.3 KB

       head_age  land_acres
count     310.0       304.0
mean       45.7        98.0
std        27.0       990.2
min       -99.0       -99.0
25%        37.0         0.0
50%        48.0         0.0
75%        57.0         1.3
max       210.0      9999.0

state
Uttar Pradesh    63
Bihar            55
Maharashtra      46
Kerala           41
Tamil Nadu       41
West Bengal      33
Tamil Nadu        5
Bihar             4
Kerela            4
bihar             4
maharashtra       3
Maharastra        3
Tamilnadu         2
MAHARASHTRA       2
West Bangal       1
UP                1
Uttar pradesh     1
W. Bengal         1

Missing cells per column:
hh_id               0
state               0
district            0
sector              0
hh_size             0
monthly_cons_rs    14
head_age            0
head_education     17
land_acres          6
survey_date         0
```

<!--EXPLAIN L1:3-->
Read the output as a checklist of problems. (1) `hh_size` and `monthly_cons_rs` are text (`str`), so some cells contain words or symbols. (2) `describe()` covers only the two numeric columns: `head_age` runs from -99 to 210 and `land_acres` from -99 to 9999, so the mean land holding is 98 acres, which is absurd. (3) The six states are written 18 ways: Tamil Nadu appears as "Tamil Nadu", "Tamil Nadu " (with a hidden space at the end) and "Tamilnadu"; Maharashtra as "maharashtra", "Maharastra" and "MAHARASHTRA"; Uttar Pradesh as "UP"; Kerala as "Kerela". (4) 14 consumption cells, 17 education cells and 6 land cells are blank.
<!--/EXPLAIN-->

### Step 4. Remove exact duplicate rows

```python
n_dup = df.duplicated().sum()
print("Exact duplicate rows:", n_dup)
df = df.drop_duplicates().reset_index(drop=True)
record(4, "all", "exact duplicate rows", "dropped repeated copies", n_dup)
print("Rows now:", len(df))
```

```text
Exact duplicate rows: 8
LOG  step 4 | all | dropped repeated copies | 8 rows
Rows now: 302
```

<!--EXPLAIN L1:4-->
8 rows were exact copies of other rows (an interviewer's form entered twice). Left in, they count those households twice and push every average towards them. 302 rows remain.
<!--/EXPLAIN-->

### Step 5. Standardise labels, then look for duplicates again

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

```text
LOG  step 5 | state | stripped, title case, fixed spellings | 28 rows
LOG  step 5 | sector | mapped to Rural / Urban | 14 rows
LOG  step 5 | head_education | mapped to 5 standard levels | 12 rows
state
Uttar Pradesh    64
Bihar            61
Maharashtra      52
Tamil Nadu       46
Kerala           45
West Bengal      34
sector
Rural    214
Urban     88

Households whose hh_id appears more than once:
      hh_id        state district sector hh_size monthly_cons_rs  head_age head_education  land_acres survey_date
4    HH1008  Maharashtra   Nashik  Rural       3         17390.0        56      Secondary         0.0  2023-07-03
112  HH1008  Maharashtra   Nashik  Rural       3         17390.0        56      Secondary         0.0  2023-07-03
114  HH1249  Maharashtra   Nashik  Rural       4          9500.0        62            NaN         0.0  2023-06-13
116  HH1249  Maharashtra   Nashik  Rural       4          9500.0        62            NaN         0.0  2023-06-13
LOG  step 5 | all | dropped after standardising | 2 rows
Rows now: 300 | hh_id unique: True
```

<!--EXPLAIN L1:5-->
28 state labels, 14 sector labels and 12 education labels were changed; now there are exactly six states and two sectors. Fixing the labels uncovered two more duplicates: HH1008 and HH1249 each appeared twice, once with a misspelt state ("Maharastra"), so Step 4 had seen two different rows. After standardising they are identical and are dropped. The lesson: **standardise first, then deduplicate**, and always check that the key (`hh_id`) is unique. 300 households remain.
<!--/EXPLAIN-->

### Step 6. Numbers stored as text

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

```text
Consumption values that are not plain numbers:
1          2,110
2         30,930
18        23,810
27      Rs 54030
46        12,560
66        19,750
92      Rs 18310
95         5,980
99        11,840
123       12,320
161       20,750
162     Rs 39040
170       13,870
267    Rs 120540
LOG  step 6 | monthly_cons_rs | removed Rs and commas, made numeric | 14 rows
LOG  step 6 | hh_size | five -> 5, six -> 6 | 2 rows
hh_id                  str
state                  str
district               str
sector                 str
hh_size              int64
monthly_cons_rs    float64
head_age             int64
head_education         str
land_acres         float64
survey_date            str
```

<!--EXPLAIN L1:6-->
14 consumption values were text: ten with thousands commas ("12,450") and four with "Rs". Two household sizes were words ("five", "six"). After the fix both columns are numeric. If we had used `pd.to_numeric(..., errors="coerce")` straight away, those 14 values would have become missing without any warning.
<!--/EXPLAIN-->

### Step 7. Special codes

```python
for col in ["monthly_cons_rs", "head_age", "land_acres"]:
    n_codes = df[col].isin([-99, 9999]).sum()
    df[col] = df[col].replace([-99, 9999], np.nan)
    record(7, col, "-99 = not reported, 9999 = don't know", "set to missing", n_codes)
```

```text
LOG  step 7 | monthly_cons_rs | set to missing | 5 rows
LOG  step 7 | head_age | set to missing | 6 rows
LOG  step 7 | land_acres | set to missing | 8 rows
```

<!--EXPLAIN L1:7-->
Survey files use codes such as -99 (not reported) and 9999 (don't know). They are labels for missing information, not numbers. 5 consumption values, 6 ages and 8 land values were codes; they are now `NaN`, which pandas leaves out of means and medians.
<!--/EXPLAIN-->

### Step 8. Mixed units

```python
in_thousand = df["monthly_cons_rs"] < 500
print("Values below Rs 500 a month for a whole household (impossible in rupees):")
print(df.loc[in_thousand, ["hh_id", "state", "sector", "hh_size", "monthly_cons_rs"]].to_string())
df.loc[in_thousand, "monthly_cons_rs"] = df.loc[in_thousand, "monthly_cons_rs"] * 1000
record(8, "monthly_cons_rs", "typed in Rs thousand", "multiplied by 1000", in_thousand.sum())
```

```text
Values below Rs 500 a month for a whole household (impossible in rupees):
      hh_id          state sector  hh_size  monthly_cons_rs
5    HH1030          Bihar  Rural        6             17.9
9    HH1282    Maharashtra  Rural        2              5.0
60   HH1106    Maharashtra  Rural        6             18.8
126  HH1055  Uttar Pradesh  Urban        4             16.4
196  HH1284     Tamil Nadu  Urban        5             54.7
207  HH1232          Bihar  Rural        1              3.3
212  HH1073    West Bengal  Rural        4              7.5
214  HH1287    West Bengal  Urban        3             16.3
227  HH1036         Kerala  Rural        5             31.8
250  HH1090         Kerala  Rural        3             15.1
288  HH1136     Tamil Nadu  Rural        5             10.4
296  HH1117    Maharashtra  Rural        5             20.9
LOG  step 8 | monthly_cons_rs | multiplied by 1000 | 12 rows
```

<!--EXPLAIN L1:8-->
12 households report total monthly spending between Rs 3.3 and Rs 54.7. No household lives on that, so these were typed in **Rs thousand** (17.9 means Rs 17,900). Multiplying by 1,000 fixes them. The cut-off of Rs 500 is safe here because the smallest genuine value in the file is above Rs 1,500 and the largest value in thousands is 54.7: there is a wide gap between the two groups. This step must come after Step 7, or -99 would have become -99,000.
<!--/EXPLAIN-->

### Step 9. Impossible values

```python
bad_age = (df["head_age"] < 15) | (df["head_age"] > 100)
print(df.loc[bad_age, ["hh_id", "hh_size", "head_age"]].to_string())
df.loc[bad_age, "head_age"] = np.nan
record(9, "head_age", "outside 15-100 years", "set to missing", bad_age.sum())
print("hh_size range:", df["hh_size"].min(), "to", df["hh_size"].max())
```

```text
      hh_id  hh_size  head_age
91   HH1135        5     210.0
276  HH1153       10       7.0
279  HH1149        4     150.0
LOG  step 9 | head_age | set to missing | 3 rows
hh_size range: 1 to 11
```

<!--EXPLAIN L1:9-->
Three household heads were aged 210, 7 and 150: impossible, so the ages are set to missing. The rest of each household's data (consumption, size, land) is still good, so we keep the households. Household size runs from 1 to 11, which is plausible.
<!--/EXPLAIN-->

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

```text
MPCE  Q1 = 2,720  Q3 = 6,186  IQR = 3,466  upper fence = 11,385
Flagged by the IQR rule on MPCE: 15
Flagged by |z| > 3 on MPCE: 2
Flagged by the IQR rule on log MPCE: 2
      hh_id        state district sector  hh_size  monthly_cons_rs head_education  land_acres      mpce     z
278  HH1004        Bihar     Gaya  Rural        5        1180000.0     Illiterate         0.0  236000.0  14.6
280  HH1048  Maharashtra     Pune  Urban        4         485000.0      Graduate+        25.0  121250.0   7.3
Rows failing the domain rule: ['HH1004']
LOG  step 10 | monthly_cons_rs | set to missing (kept the genuine rich household) | 1 rows
```

![](outputs/outliers_box.png)

<!--EXPLAIN L1:10-->
Three rules disagree. The IQR rule on MPCE flags 15 households, because MPCE has a long right tail: the upper fence (Rs 11,385) is close to the bulk of the data, and ordinary better-off urban households sit above it. The z-score rule and the IQR rule on log MPCE flag only 2. Rules only **flag**; you decide with evidence. HH1004 is rural, landless, has an illiterate head and five members, yet reports Rs 11.8 lakh a month (MPCE Rs 2.36 lakh): almost certainly two extra zeros, so it is set to missing. HH1048 in urban Pune has a graduate head, 25 acres of land and four members: Rs 4.85 lakh a month is consistent with a very rich household, so it stays. Deleting genuine rich households would make inequality look smaller than it is.
<!--/EXPLAIN-->

### Step 11. Missing values and imputation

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

```text
                 missing  percent
hh_id                  0      0.0
state                  0      0.0
district               0      0.0
sector                 0      0.0
hh_size                0      0.0
monthly_cons_rs       20      6.7
head_age               9      3.0
head_education        15      5.0
land_acres            14      4.7
survey_date            0      0.0

Share of households with consumption missing, by sector (%):
sector
Rural     4.2
Urban    12.5

                             n     mean   median       sd
Drop missing rows        280.0  23493.0  17215.0  32404.0
Mean imputation          300.0  23493.0  18510.0  31301.0
Median imputation        300.0  23074.0  17215.0  31341.0
Group-median imputation  300.0  23537.0  17405.0  31400.0
LOG  step 11 | monthly_cons_rs | group median of state x sector, flag cons_imputed = 1 | 20 rows
LOG  step 11 | head_education | own category 'Not reported' | 15 rows
```

![](outputs/imputation_compare.png)

<!--EXPLAIN L1:11-->
Consumption is now missing for 20 of 300 households (6.7%): the 14 blanks, the 5 codes and the typing error. It is missing for 12.5% of urban but only 4.2% of rural households, so it is **not MCAR**: missingness depends on sector, which we observe (MAR). The comparison table shows the cost of each method. Mean imputation keeps the mean (Rs 23,493) but puts 20 identical values at the centre, so the SD falls from 32,404 to 31,301: the data look less unequal than they are. Median imputation also shrinks the SD and lowers the mean. Group-median imputation by state and sector gives each household a value typical of similar households (SD 31,400), and the red bars in the chart are spread out rather than stacked in one bar. We use it, and the flag `cons_imputed` records the 20 filled values so any result can be checked without them. Missing education becomes its own category, "Not reported", rather than a guess.
<!--/EXPLAIN-->

### Step 12. Dates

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

```text
ISO 2023-06-12: 245 | 12/06/2023: 40 | 12-Jun-2023: 15
LOG  step 12 | survey_date | parsed each format explicitly | 55 rows
Unparsed dates: 0 | range: 2022-08-01 to 2023-07-31
```

<!--EXPLAIN L1:12-->
Dates came in three formats: 245 ISO dates (2023-06-12), 40 day/month/year dates (12/06/2023) and 15 like 12-Jun-2023. Parsing each format explicitly leaves no date unparsed, and all dates fall inside the survey year (1 August 2022 to 31 July 2023). Letting pandas guess could read 05/03/2023 as 3 May instead of 5 March. Month and quarter are new features: surveys run in sub-rounds, and spending changes with seasons and festivals.
<!--/EXPLAIN-->

### Step 13. Feature engineering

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

```text
               households  mean_mpce  min_mpce  max_mpce  share_urban  mean_hh_size
mpce_quintile                                                                      
Q1 poorest             60    2017.43     947.5    2525.0         0.02          4.17
Q2                     60    3047.40    2530.0    3602.5         0.10          4.67
Q3                     60    4253.37    3618.3    4976.7         0.27          4.78
Q4                     60    5920.58    4995.0    6950.0         0.32          4.12
Q5 richest             60   11698.83    6960.0  121250.0         0.77          4.37

land_class
Landless                159
Marginal (up to 2.5)     94
Small (2.5-5)            26
Larger (over 5)           7
NaN                      14

New columns: ['cons_imputed', 'survey_month', 'survey_quarter', 'mpce', 'log_mpce', 'mpce_quintile', 'land_class', 'urban', 'edu_Higher secondary', 'edu_Illiterate', 'edu_Not reported', 'edu_Primary', 'edu_Secondary']
```

<!--EXPLAIN L1:13-->
MPCE divides household spending by household size, so a family of eight and a family of two can be compared. The quintiles split households into five groups of 60: the poorest fifth has a mean MPCE of about Rs 2,017, the richest about Rs 11,699 (the mean of Q5 is pulled up by the rich Pune household). The share of urban households rises from 2% in Q1 to 77% in Q5, as expected. Land is binned into landless (159 households), marginal, small and larger holdings; 14 households have no land value. `urban` is a 0/1 dummy, and the education dummies leave out the first category in alphabetical order (Graduate+), which becomes the base category in a regression.
<!--/EXPLAIN-->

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

```text
 step          column                                                action  rows_affected
    4             all                               dropped repeated copies              8
    5           state                 stripped, title case, fixed spellings             28
    5          sector                               mapped to Rural / Urban             14
    5  head_education                           mapped to 5 standard levels             12
    5             all                           dropped after standardising              2
    6 monthly_cons_rs                   removed Rs and commas, made numeric             14
    6         hh_size                                   five -> 5, six -> 6              2
    7 monthly_cons_rs                                        set to missing              5
    7        head_age                                        set to missing              6
    7      land_acres                                        set to missing              8
    8 monthly_cons_rs                                    multiplied by 1000             12
    9        head_age                                        set to missing              3
   10 monthly_cons_rs      set to missing (kept the genuine rich household)              1
   11 monthly_cons_rs group median of state x sector, flag cons_imputed = 1             20
   11  head_education                           own category 'Not reported'             15
   12     survey_date                         parsed each format explicitly             55

              before (raw, numbers only)  after (clean)
count                              282.0          300.0
mean                             25945.0        23537.0
std                              76071.0        31400.0
min                                -99.0         1570.0
25%                               9558.0        11155.0
50%                              16295.0        17405.0
75%                              27590.0        29588.0
max                            1180000.0       485000.0
rows in file                       310.0          300.0

Saved: household_survey_clean.csv, cleaning_log.csv, before_after_summary.csv and 4 charts in d:\LEctures\BSc_Hands_on_Plan\labs\week03\l1_cleaning_household_survey\outputs
```

![](outputs/before_after_hist.png)

<!--EXPLAIN L1:14-->
The log lists all 16 changes, so a reader can see exactly what was done. Before cleaning, pandas could read only 282 consumption values; their mean was Rs 25,945 and their SD Rs 76,071, with a minimum of -99 and a maximum of Rs 11.8 lakh. After cleaning, 300 households have a mean of Rs 23,537, a median of Rs 17,405 and an SD of Rs 31,400. The raw histogram is one tall bar because a single wrong value stretches the axis to 12 lakh; the clean one shows the usual right-skewed spending distribution, and log MPCE is close to bell-shaped, which is why economists often model log consumption.
<!--/EXPLAIN-->

## 3. Answers to the checkpoints

1. A log makes the cleaning **reproducible and checkable**: anyone can see what changed, how many rows were affected, and why. It also lets you report the cleaning honestly in a paper or project memo, and undo a decision later.
2. Row 3: `land_acres` = -99, a code (land cannot be negative). Row 5: `monthly_cons_rs` = 17.9 for six people, which cannot be rupees. Rows 1 and 2: "2,110" and "30,930" are text because of the comma.
3. They contain text in some cells ("five", "12,450", "Rs 9800"), so pandas stores the whole column as text, and `describe()` summarises only numeric columns by default.
4. They are codes for "not reported" (-99) and "don't know" (9999). Left in, they made the mean land holding 98 acres instead of about 1 acre.
5. A duplicate counts one household twice, so every mean, total and count leans towards it, and the sample looks bigger than it is.
6. In Step 4 the copies differed in the state spelling, so they were not exact duplicates. After standardising they became identical. Standardise labels first, then deduplicate, and check that the key is unique.
7. It would turn "12,450" into `NaN` silently. Those households would drop out of every average without any warning, and if they differ from the rest (for example, larger spenders), the results are biased.
8. -99 is below 500, so Step 8 would multiply it by 1,000 and create a household spending minus Rs 99,000.
9. No household spends less than Rs 500 a month in total (the official HCES 2022–23 average rural MPCE was about Rs 3,770 per person). In this file the smallest genuine total is above Rs 1,500 and the largest value in thousands is 54.7, so the two groups do not overlap. A cut-off fails when they overlap, for example when firm sales are mixed in rupees and lakh; then you need a unit column or the original questionnaire.
10. Only the age is wrong. Deleting the household would throw away good data on consumption, size and land, and could bias the sample if such errors are more common in some groups.
11. MPCE is right-skewed. The fence Q3 + 1.5 × IQR sits close to the bulk, so ordinary richer households fall above it. Taking logs pulls in the right tail, the distribution becomes roughly symmetric, and only the truly extreme values remain outside the fence.
12. HH1004 is an error: rural, landless, illiterate head, five members, Rs 11.8 lakh a month. Nothing else in the row supports such spending. HH1048 is genuine: urban Pune, graduate head, 25 acres, four members. Its other columns support high spending.
13. No. Consumption is missing for 12.5% of urban and 4.2% of rural households. Missingness depends on an observed variable (sector), so it is at least MAR. If the richest urban households refuse because they spend a lot, it is MNAR.
14. Mean imputation (SD Rs 31,301 compared with Rs 32,404 for the observed values). It adds 20 values that are all exactly at the mean, which adds households but no spread.
15. To know which values we invented, so that results can be checked with and without them, and so that a reader is told.
16. "05/03/2023" can mean 5 March or 3 May. A guess can be wrong without any error message, and every month-based feature would then be wrong.
17. Household totals rise with the number of members. MPCE puts households of different sizes on the same per-person scale, which is how official consumption, poverty and inequality figures in India are reported.
18. To avoid the **dummy-variable trap**: with an intercept, a full set of dummies always adds up to 1, which is perfect multicollinearity. The dropped category (here Graduate+) becomes the base category.
19. The mean fell from Rs 25,945 to Rs 23,537. The raw mean was pushed **up** by the Rs 11.8 lakh typing error, and pushed **down** by the -99 codes and by the 12 values typed in thousands. The 14 values stored as text were simply left out of the raw mean, and 8 duplicated households were counted twice.
20. They need the raw file (or the seeded generator), the notebook and the same packages. Because every change is code, and the data generator uses a fixed seed, they get exactly the same numbers. Nothing was edited by hand.

## 4. Common errors and fixes

| Error message or symptom | Cause | Fix |
| --- | --- | --- |
| `FileNotFoundError: ... household_survey_messy.csv` | The notebook is not in the `code` folder, so `../data` points to the wrong place | Move the notebook into `code/`, or set `DATA` to the full path of the data folder |
| `KeyError: 'monthly_cons'` | Column name typed wrongly | Copy names from `df.columns` |
| `AttributeError: Can only use .str accessor with string values` | `.str` used on a numeric column | Convert with `.astype("string")` first, as in Step 6 |
| Dummy columns appear twice, such as `edu_Primary` twice | Step 13 was run twice | Kernel → Restart and Run All |
| A different number of rows from this report | Steps run out of order, or a step skipped | Restart and run all cells in order |
| `info()` shows `object` instead of `str` | pandas 2 instead of pandas 3 | Nothing to fix; the results are the same |
| `ValueError: Bin edges must be unique` in `qcut` | Many identical MPCE values (for example after mean imputation of MPCE itself) | Impute household consumption, not MPCE, as in Step 11 |
