# Studio P2 guide: data preparation for your project

Week 4 · Wednesday · Project Studio P2 · 60 minutes · teams of 3–4

## 1. Aim

Last week your team wrote the business-understanding page (M1) and pulled a first extract. Today you do **CRISP-DM phase 3, data preparation**: turn the raw project data into a clean, documented, reproducible file that next week's dashboard (Milestone M2) and later models can trust. You apply Tuesday's EDA and Week 3's cleaning rules to **real** data, write every change in a **cleaning log**, and run a set of **checks** that prove the clean file is right.

The rule of the day: **never edit the raw file**. Read it, clean a copy in code, log every change with the number of rows it touched, and save the clean file under a new name.

## 2. Learning outcomes

By the end of the studio your team can:

1. List the data problems specific to your track and decide a rule for each, with a reason.
2. Clean the data in code, one logged step at a time, and keep rows you set aside (such as cancellations) in their own file.
3. Write a cleaning log that reconciles: rows before − rows removed = rows after, for every step.
4. Run the standard checks (keys, types, ranges, missing values, duplicates, totals) and record the results.
5. Explain in plain English what the cleaning changed and what it means for the decision in M1.

## 3. Tools: open source only

Python 3 with pandas, numpy and matplotlib (Anaconda, as in the labs), Jupyter, LibreOffice Calc to look at CSV files, and your team's GitHub repository. Track B needs `openpyxl` to read the Excel file and Track D needs `scipy` to read ARFF files; both come with Anaconda (otherwise `pip install openpyxl scipy`).

**Large files.** The Online Retail II workbook is 45 MB and takes about 1.5 minutes to read. The Track B code saves a compressed copy of both sheets the first time (about {{K:b_cache_mb}} MB) and reads that copy afterwards in seconds. Do not commit any file over 20 MB to GitHub; commit the code and the cleaning log, and say in your README how to rebuild the clean file.

## 4. The minute plan

| Minutes | Station | Faculty does | Teams do |
| --- | --- | --- | --- |
| 00–05 | 1 Brief | Shows where data preparation sits in CRISP-DM; explains today's outputs | Open M1 and the track card |
| 05–13 | 2 Cleaning plan | Visits each team; asks "what is your rule and why?" | List the problems for your track (Section 5) and a rule for each |
| 13–23 | 3 Worked example | Walks through the Track B cleaning and its row counts on the website | Note the pattern: profile, fix, log, check |
| 23–43 | 4 Clean your data | Helps with code errors | Run the starter code, then add your own steps; log each one |
| 43–51 | 5 Cleaning log | Checks that each log reconciles | Fill the log template; download it as CSV |
| 51–60 | 6 Checks and commit | Reads the checks aloud; announces M2 | Run the checks, tick the checklist, push to folder `p2/` |

Roles stay as in M1: the **data** person runs the code, the **writer** keeps the log, the **checker** runs the checks, the **lead** keeps time.

## 5. What to clean, by track

| Track | Data | Problems to look for | Typical rules |
| --- | --- | --- | --- |
| **A** Credit risk | German Credit, 1,000 applicants | No empty cells, but codes that **mean** unknown or none (A14 no checking account, A65 savings unknown/none, A124 no property); a column that mixes sex and marital status (A91–A95); a skewed credit amount in Deutsche Mark (1994); the target coded 1/2 | Keep "unknown" as its own category, do not treat it as missing; split or drop the sex/marital column, and note the fairness question it raises; log the amount; recode the target to 0/1; turn codes into dummy variables (one-hot encoding) with `drop_first=True` |
| **B** Retail | Online Retail II, two Excel sheets, about 1.07 million invoice lines | Two sheets that **overlap**; exact duplicates; cancellations (invoice starts with C); negative or zero quantities; zero and negative prices (bad-debt adjustments); non-product codes (postage, fees, manual entries, tests); missing Customer ID; country labels such as "Unspecified" and "EIRE" | Stack both sheets, then drop exact duplicates; set cancellations aside in their own file; drop non-positive quantity and price; drop service codes from product sales; keep missing-ID lines for revenue but not for customer analysis |
| **C** District development | NFHS-5 Phase 1, 341 districts, long format | Values "not shown" (fewer than 25 cases) and "based on 25–49 cases"; NFHS-4 blank for new districts; "Aurangabad" in two states; one row per district and indicator; footnote numbers inside indicator names | "Not shown" → missing; caution → keep with a 0/1 flag column; pivot with State **and** District; short, documented column names; never call it "India" |
| **D** Firm distress | Polish bankruptcy, 5 files, 43,405 firm-years, 64 ratios | `?` for missing (one ratio is missing in over 40% of rows); duplicate rows; extreme ratios (division by values close to zero); only about 5% bankrupt; five files for five forecast horizons | Decide per ratio: drop if mostly missing, otherwise impute with the median and add a flag; drop exact duplicates; **winsorise** (cap every value below the 1st percentile at the 1st percentile and every value above the 99th at the 99th) or use robust scaling; keep the horizon (`file`) as a column; never balance the classes before splitting |

## 6. The cleaning-log template

Save as `p2/cleaning_log.csv`, one row per change. The website's Station 5 has an editor that downloads this file.

| step | column(s) | problem found | rule applied | rows before | rows removed or changed | rows after | evidence and reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
| *example:* 4 | all | exact duplicate invoice lines; the two sheets overlap 1–9 Dec 2010 | `drop_duplicates()` on all 8 columns | 1,067,371 | 34,335 | 1,033,036 | 1,088 invoices appear in both sheets |

The **reconciliation rule**: in every row, rows before − rows removed = rows after, and the rows after of one step are the rows before of the next. If a step changes values but removes no rows (for example, "not shown" → missing), write the number of cells changed and keep rows before = rows after.

## 7. The checks to run

Run each check on the clean file and paste the result into `p2/checks.md`.

1. **Shape**: rows and columns before and after; does the log explain every removed row?
2. **Key**: is the unit identifier unique (`df["id"].is_unique`)? For Track C: State + District; for Track B: no key per line, but Invoice + StockCode + time should not repeat exactly.
3. **Types**: `df.dtypes`: numbers are numbers, dates are dates, IDs are text.
4. **Missing**: `df.isna().sum()`: every remaining missing value is expected and explained.
5. **Ranges**: `df.describe()`: no negative quantities or prices, no percentages above 100, no impossible ages.
6. **Categories**: `value_counts()` of every text column: one spelling per category.
7. **Duplicates**: `df.duplicated().sum()` is 0, or you explain why repeats are genuine.
8. **Totals**: a total that should survive cleaning still adds up (for example, clean revenue + removed revenue = raw revenue, or the number of districts is still 341).
9. **Rerun**: Kernel → Restart and Run All from the raw file gives the same clean file.

## 8. Starter code

Each script is in `code/`. It reads the course data folder (`data/uci/...` four levels up), so keep the course layout or change the path at the top.

### Track B · Online Retail II (the worked example)

The set-up block: folders, the cache file and the `record()` helper that writes the log.

{{CODE:B:0}}

Step 1 reads both sheets with `sheet_name=None`, which returns a dictionary {sheet name: table}, adds a `sheet` column and stacks them:

{{CODE:B:1}}

The full script (`track_b_clean_online_retail.py`, Steps 1–11) and its real output are in the worked example.

### Track A · German Credit

{{CODE:A:1}}

### Track C · NFHS-5 districts

{{CODE:C:1}}

### Track D · Polish bankruptcy

{{CODE:D:1}}

## 9. Questions your cleaning report must answer

1. Which problems did you find, and how many rows or cells did each affect?
2. For each rule, why that rule and not another (delete, set to missing, flag, impute)?
3. Which rows did you set aside rather than delete, and why might you need them later?
4. What did cleaning change in the numbers your decision depends on (a total, an average, a count)?
5. Which problems remain, and how will you handle them in M2 or in modelling?
6. Can someone outside the team rebuild your clean file from the raw data and your code?

## 10. P2 checklist

- [ ] Problems listed for your track, each with a rule and a reason.
- [ ] Cleaning code runs from the raw file with Restart and Run All.
- [ ] Cleaning log in `p2/cleaning_log.csv`; every row reconciles.
- [ ] Rows set aside saved in their own file (if any).
- [ ] All nine checks run; results in `p2/checks.md`.
- [ ] Before-and-after table of the numbers that matter for your decision.
- [ ] No file over 20 MB committed; README says how to rebuild the clean file.
- [ ] Code, log and checks pushed to the team repository, folder `p2/`.

## 11. Feedback rubric (formative; it feeds M2)

| Criterion | 3 · Strong | 2 · Adequate | 1 · Weak |
| --- | --- | --- | --- |
| Problems found | All the main problems for the track, with counts | Most problems, some counts missing | A few obvious ones only |
| Rules and reasons | Each rule justified with evidence; set-aside rows kept | Rules given, reasons thin | Rows deleted without reasons |
| Cleaning log | Every step logged; rows reconcile from raw to clean | Log present, some steps or counts missing | No log or it does not reconcile |
| Checks | All nine run and recorded | Some checks run | No checks |
| Reproducibility | Restart and Run All rebuilds the clean file | Runs with small manual fixes | Cannot be rerun |

## 12. After the studio

Next week (Week 5) you build **Milestone M2**: an EDA report and a one-page dashboard for your track, from the clean file you made today, in the style of Tuesday's lab.
