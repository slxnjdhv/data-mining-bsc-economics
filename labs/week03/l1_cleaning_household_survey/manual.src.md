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

{{CODE:L1:1}}

**Look for:** the pandas and numpy versions printed at the end.

**Checkpoint 1.** Why do we keep a log instead of just fixing the data?

### Step 2. Load the raw file

{{CODE:L1:2}}

**Look for:** the number of rows and columns, and anything odd in the first eight rows (look at `monthly_cons_rs` and `land_acres`).

**Checkpoint 2.** Name two cells in the first eight rows that look wrong, and say why.

### Step 3. Inspect

{{CODE:L1:3}}

**Look for:** columns that should be numbers but have type `str` or `object`; the minimum and maximum of `head_age` and `land_acres`; how many ways one state is written; which columns have missing cells.

**Checkpoint 3.** `describe()` shows only two columns. Why are `hh_size` and `monthly_cons_rs` not there?

**Checkpoint 4.** What do the values -99 and 9999 in `land_acres` probably mean? What happens to the mean if you leave them in?

### Step 4. Remove exact duplicate rows

{{CODE:L1:4}}

**Checkpoint 5.** Why must duplicates go before you compute any average?

### Step 5. Standardise labels, then look for duplicates again

`.str.strip()` removes spaces at the ends, `.str.title()` makes "bihar" into "Bihar", and a dictionary fixes the remaining spellings. Sector is mapped by its first letter. Education is mapped to five standard levels.

{{CODE:L1:5}}

**Look for:** six states and two sectors after the fix; two households whose `hh_id` appears twice.

**Checkpoint 6.** Step 4 did not catch these two duplicates. Why did they appear only after the state names were fixed? What does this tell you about the order of cleaning steps?

### Step 6. Numbers stored as text

`.astype("string")` treats every cell as text so that the `.str` methods work; `str.replace` removes "Rs" and the commas; `pd.to_numeric` then turns the cleaned text into numbers. A small dictionary turns the words "five" and "six" into numbers.

{{CODE:L1:6}}

**Look for:** the list of values that were not plain numbers; the new types: `hh_size` and `monthly_cons_rs` are now numbers.

**Checkpoint 7.** What would `pd.to_numeric(df["monthly_cons_rs"], errors="coerce")` do to "12,450" without the cleaning first? Why is that dangerous?

### Step 7. Special codes

{{CODE:L1:7}}

**Checkpoint 8.** Why must this step come **before** Step 8 (units)? Hint: what is -99 × 1000?

### Step 8. Mixed units

{{CODE:L1:8}}

**Look for:** the rows printed: whole-household spending of Rs 3 to Rs 55 a month cannot be in rupees.

**Checkpoint 9.** Why is Rs 500 a safe cut-off here? When might a cut-off like this fail?

### Step 9. Impossible values

{{CODE:L1:9}}

**Checkpoint 10.** One household head is 7 years old. Is setting the age to missing better than deleting the whole household? Why?

### Step 10. Outliers

{{CODE:L1:10}}

**Look for:** how many households each rule flags; the two households with |z| > 3 and their other columns (sector, land, education).

**Checkpoint 11.** The IQR rule on MPCE flags many more households than the IQR rule on log MPCE. Why?

**Checkpoint 12.** Both flagged households spend a lot. Which one is an error and which one is genuine? Use the other columns as evidence.

Open `outputs/outliers_box.png`.

### Step 11. Missing values and imputation

`groupby(["state", "sector"])[...].transform("median")` gives every row the median of its own state-and-sector group, so a missing value in rural Bihar is filled with the median of rural Bihar. `fillna` fills only the missing cells. The table compares four ways of handling the gaps before we choose one.

{{CODE:L1:11}}

**Look for:** the share of missing consumption in rural and urban households; the `sd` column of the comparison table.

**Checkpoint 13.** Is consumption missing completely at random (MCAR)? Use the sector table.

**Checkpoint 14.** Which imputation method gives the smallest standard deviation? Explain why in one sentence.

**Checkpoint 15.** Why do we add the column `cons_imputed`?

Open `outputs/imputation_compare.png`.

### Step 12. Dates

In a format string, `%Y` is a four-digit year, `%m` a month number, `%d` a day and `%b` a short month name such as Jun. `errors="coerce"` gives `NaT` (not a time) where a date does not fit the format, and `fillna` combines the three attempts.

{{CODE:L1:12}}

**Checkpoint 16.** Why not let pandas guess the format of "05/03/2023"?

### Step 13. Feature engineering

`pd.qcut` cuts into groups with equal numbers of households (quintiles); `pd.cut` cuts at the boundaries you choose (land classes, in acres). `pd.get_dummies` makes one 0/1 column per category. `observed=True` tells `groupby` to show only groups that exist.

{{CODE:L1:13}}

**Look for:** five quintiles of 60 households each; how the share of urban households changes from Q1 to Q5; the new column names.

**Checkpoint 17.** Why is MPCE a better measure of living standards than household consumption?

**Checkpoint 18.** Why does `get_dummies` use `drop_first=True` when the dummies go into a regression?

### Step 14. Save and compare before and after

{{CODE:L1:14}}

**Look for:** the full cleaning log; the before and after mean, SD, minimum and maximum. Open `outputs/before_after_hist.png`.

**Checkpoint 19.** By how much did cleaning change the mean of household consumption? Which problems pushed the raw mean up, and which pushed it down?

**Checkpoint 20.** A classmate reruns your notebook next week. What do they need, and will they get the same numbers?

## 7. Before you leave

- [ ] `outputs/household_survey_clean.csv` and `outputs/cleaning_log.csv` exist.
- [ ] Your notebook runs from top to bottom without errors (Kernel → Restart and Run All).
- [ ] Notebook, clean file and log pushed to your GitHub lab portfolio, folder `week03/`.
- [ ] Answers to the 20 checkpoints written in a Markdown cell at the end of the notebook.
