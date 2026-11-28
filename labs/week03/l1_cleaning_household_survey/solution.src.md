# Lab L1 report: cleaning a household-survey extract in pandas

Week 3 · Tuesday · Lab L1 solution manual · every output below is pasted from a real run

## 1. What this report contains

This is the worked solution of Lab L1. Every step shows the code, the **real output** of running it on `data/household_survey_messy.csv`, and what the output means for an economist. The data are **fictional**: a seeded script (`data/make_messy_survey.py`, seed 2026) created 300 households and then planted problems in them. The run used pandas 3 and numpy 2; with pandas 2 the text columns show as `object` instead of `str`, and nothing else changes.

Summary of the run: the raw file has {{K:rows_raw}} rows; the clean file has {{K:rows_clean}} households and {{K:n_cols_clean}} columns. The cleaning log has {{K:n_log}} entries. Mean household consumption moved from Rs {{K:raw_mean}} (raw numbers only) to Rs {{K:clean_mean}} after cleaning.

## 2. Step by step

### Step 1. Set up

{{CODE:L1:1}}

{{OUT:L1:1}}

<!--EXPLAIN L1:1-->
The helper `record()` is the heart of a reproducible cleaning job: every change adds one line (step, column, problem, action, rows affected) to a list that is saved as `cleaning_log.csv` at the end. `matplotlib.use("Agg")` makes the charts go to files, so the script also runs on a computer without a screen.
<!--/EXPLAIN-->

### Step 2. Load the raw file

{{CODE:L1:2}}

{{OUT:L1:2}}

<!--EXPLAIN L1:2-->
310 rows and 10 columns. Even eight rows show problems: `land_acres` = -99 (row 3) is a code, not land; `monthly_cons_rs` = 17.9 for a family of six (row 5) cannot be rupees; "2,110" and "30,930" carry commas, so pandas reads them as text. `raw = df.copy()` keeps the untouched data for the before/after comparison in Step 14.
<!--/EXPLAIN-->

### Step 3. Inspect

{{CODE:L1:3}}

{{OUT:L1:3}}

<!--EXPLAIN L1:3-->
Read the output as a checklist of problems. (1) `hh_size` and `monthly_cons_rs` are text (`str`), so some cells contain words or symbols. (2) `describe()` covers only the two numeric columns: `head_age` runs from -99 to 210 and `land_acres` from -99 to 9999, so the mean land holding is 98 acres, which is absurd. (3) The six states are written 18 ways: Tamil Nadu appears as "Tamil Nadu", "Tamil Nadu " (with a hidden space at the end) and "Tamilnadu"; Maharashtra as "maharashtra", "Maharastra" and "MAHARASHTRA"; Uttar Pradesh as "UP"; Kerala as "Kerela". (4) 14 consumption cells, 17 education cells and 6 land cells are blank.
<!--/EXPLAIN-->

### Step 4. Remove exact duplicate rows

{{CODE:L1:4}}

{{OUT:L1:4}}

<!--EXPLAIN L1:4-->
{{K:n_dup}} rows were exact copies of other rows (an interviewer's form entered twice). Left in, they count those households twice and push every average towards them. 302 rows remain.
<!--/EXPLAIN-->

### Step 5. Standardise labels, then look for duplicates again

{{CODE:L1:5}}

{{OUT:L1:5}}

<!--EXPLAIN L1:5-->
28 state labels, 14 sector labels and 12 education labels were changed; now there are exactly six states and two sectors. Fixing the labels uncovered two more duplicates: HH1008 and HH1249 each appeared twice, once with a misspelt state ("Maharastra"), so Step 4 had seen two different rows. After standardising they are identical and are dropped. The lesson: **standardise first, then deduplicate**, and always check that the key (`hh_id`) is unique. 300 households remain.
<!--/EXPLAIN-->

### Step 6. Numbers stored as text

{{CODE:L1:6}}

{{OUT:L1:6}}

<!--EXPLAIN L1:6-->
14 consumption values were text: ten with thousands commas ("12,450") and four with "Rs". Two household sizes were words ("five", "six"). After the fix both columns are numeric. If we had used `pd.to_numeric(..., errors="coerce")` straight away, those 14 values would have become missing without any warning.
<!--/EXPLAIN-->

### Step 7. Special codes

{{CODE:L1:7}}

{{OUT:L1:7}}

<!--EXPLAIN L1:7-->
Survey files use codes such as -99 (not reported) and 9999 (don't know). They are labels for missing information, not numbers. 5 consumption values, 6 ages and 8 land values were codes; they are now `NaN`, which pandas leaves out of means and medians.
<!--/EXPLAIN-->

### Step 8. Mixed units

{{CODE:L1:8}}

{{OUT:L1:8}}

<!--EXPLAIN L1:8-->
12 households report total monthly spending between Rs 3.3 and Rs 54.7. No household lives on that, so these were typed in **Rs thousand** (17.9 means Rs 17,900). Multiplying by 1,000 fixes them. The cut-off of Rs 500 is safe here because the smallest genuine value in the file is above Rs 1,500 and the largest value in thousands is 54.7: there is a wide gap between the two groups. This step must come after Step 7, or -99 would have become -99,000.
<!--/EXPLAIN-->

### Step 9. Impossible values

{{CODE:L1:9}}

{{OUT:L1:9}}

<!--EXPLAIN L1:9-->
Three household heads were aged 210, 7 and 150: impossible, so the ages are set to missing. The rest of each household's data (consumption, size, land) is still good, so we keep the households. Household size runs from 1 to 11, which is plausible.
<!--/EXPLAIN-->

### Step 10. Outliers

{{CODE:L1:10}}

{{OUT:L1:10}}

![](outputs/outliers_box.png)

<!--EXPLAIN L1:10-->
Three rules disagree. The IQR rule on MPCE flags {{K:iqr_flags}} households, because MPCE has a long right tail: the upper fence (Rs {{K:upper}}) is close to the bulk of the data, and ordinary better-off urban households sit above it. The z-score rule and the IQR rule on log MPCE flag only {{K:z_flags}}. Rules only **flag**; you decide with evidence. HH1004 is rural, landless, has an illiterate head and five members, yet reports Rs 11.8 lakh a month (MPCE Rs 2.36 lakh): almost certainly two extra zeros, so it is set to missing. HH1048 in urban Pune has a graduate head, 25 acres of land and four members: Rs 4.85 lakh a month is consistent with a very rich household, so it stays. Deleting genuine rich households would make inequality look smaller than it is.
<!--/EXPLAIN-->

### Step 11. Missing values and imputation

{{CODE:L1:11}}

{{OUT:L1:11}}

![](outputs/imputation_compare.png)

<!--EXPLAIN L1:11-->
Consumption is now missing for 20 of 300 households (6.7%): the 14 blanks, the 5 codes and the typing error. It is missing for 12.5% of urban but only 4.2% of rural households, so it is **not MCAR**: missingness depends on sector, which we observe (MAR). The comparison table shows the cost of each method. Mean imputation keeps the mean (Rs 23,493) but puts 20 identical values at the centre, so the SD falls from {{K:sd_drop}} to {{K:sd_mean}}: the data look less unequal than they are. Median imputation also shrinks the SD and lowers the mean. Group-median imputation by state and sector gives each household a value typical of similar households (SD {{K:sd_group}}), and the red bars in the chart are spread out rather than stacked in one bar. We use it, and the flag `cons_imputed` records the 20 filled values so any result can be checked without them. Missing education becomes its own category, "Not reported", rather than a guess.
<!--/EXPLAIN-->

### Step 12. Dates

{{CODE:L1:12}}

{{OUT:L1:12}}

<!--EXPLAIN L1:12-->
Dates came in three formats: 245 ISO dates (2023-06-12), 40 day/month/year dates (12/06/2023) and 15 like 12-Jun-2023. Parsing each format explicitly leaves no date unparsed, and all dates fall inside the survey year (1 August 2022 to 31 July 2023). Letting pandas guess could read 05/03/2023 as 3 May instead of 5 March. Month and quarter are new features: surveys run in sub-rounds, and spending changes with seasons and festivals.
<!--/EXPLAIN-->

### Step 13. Feature engineering

{{CODE:L1:13}}

{{OUT:L1:13}}

<!--EXPLAIN L1:13-->
MPCE divides household spending by household size, so a family of eight and a family of two can be compared. The quintiles split households into five groups of 60: the poorest fifth has a mean MPCE of about Rs 2,017, the richest about Rs 11,699 (the mean of Q5 is pulled up by the rich Pune household). The share of urban households rises from 2% in Q1 to 77% in Q5, as expected. Land is binned into landless (159 households), marginal, small and larger holdings; 14 households have no land value. `urban` is a 0/1 dummy, and the education dummies leave out the first category in alphabetical order (Graduate+), which becomes the base category in a regression.
<!--/EXPLAIN-->

### Step 14. Save and compare before and after

{{CODE:L1:14}}

{{OUT:L1:14}}

![](outputs/before_after_hist.png)

<!--EXPLAIN L1:14-->
The log lists all {{K:n_log}} changes, so a reader can see exactly what was done. Before cleaning, pandas could read only 282 consumption values; their mean was Rs {{K:raw_mean}} and their SD Rs 76,071, with a minimum of -99 and a maximum of Rs 11.8 lakh. After cleaning, 300 households have a mean of Rs {{K:clean_mean}}, a median of Rs {{K:clean_median}} and an SD of Rs 31,400. The raw histogram is one tall bar because a single wrong value stretches the axis to 12 lakh; the clean one shows the usual right-skewed spending distribution, and log MPCE is close to bell-shaped, which is why economists often model log consumption.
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
14. Mean imputation (SD Rs {{K:sd_mean}} compared with Rs {{K:sd_drop}} for the observed values). It adds 20 values that are all exactly at the mean, which adds households but no spread.
15. To know which values we invented, so that results can be checked with and without them, and so that a reader is told.
16. "05/03/2023" can mean 5 March or 3 May. A guess can be wrong without any error message, and every month-based feature would then be wrong.
17. Household totals rise with the number of members. MPCE puts households of different sizes on the same per-person scale, which is how official consumption, poverty and inequality figures in India are reported.
18. To avoid the **dummy-variable trap**: with an intercept, a full set of dummies always adds up to 1, which is perfect multicollinearity. The dropped category (here Graduate+) becomes the base category.
19. The mean fell from Rs {{K:raw_mean}} to Rs {{K:clean_mean}}. The raw mean was pushed **up** by the Rs 11.8 lakh typing error, and pushed **down** by the -99 codes and by the 12 values typed in thousands. The 14 values stored as text were simply left out of the raw mean, and 8 duplicated households were counted twice.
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
