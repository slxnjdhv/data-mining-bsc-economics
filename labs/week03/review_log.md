# Week 3 review log

Student-perspective review of the Week 3 website, notes, Lab L1 manual and report, and the Studio P1 guide and worked example, read as a second-year B.Sc. Economics student with little coding. Each entry records what was found and what was changed.

## Numbers and outputs

| Found | Changed |
| --- | --- |
| The L1 report said Tamil Nadu was also written "TN"; the real `value_counts()` output has no "TN" | Rewrote the Step 3 explanation from the actual output: 18 spellings, including "Tamil Nadu " with a hidden space, "maharashtra", "Maharastra", "MAHARASHTRA", "UP", "Kerela" |
| Track B note said 91% of sales are in the UK | Computed from `trackB_monthly_revenue.csv`: 85%; text corrected |
| The Track C script printed "98 indicator wordings appear twice" (it counted repeated rows, not indicators) | Fixed the check to count distinct indicators: 12 indicators (86–97, women and men) share 6 wordings |
| The imputation chart showed no red bar for mean and median imputation (20 identical values fell in a zero-width bin) | Both histograms now use the same fixed bins; the red spike is visible |
| Report numbers were typed by hand in places | All headline numbers in the L1 report come from `key_numbers.json`, which the builder now computes from the lab's own variables after the run; notes values come from `web/build_week03.py`; the mean-imputation SD formula (31,301) is checked against the measured SD (31,301) |
| Website outlier detector: needed to match the lab exactly | It uses the same 281 households as Step 10; the page shows Q1 2,720, Q3 6,186, fence 11,385 and 15 flags, as in the lab output |
| Website SQL presets on NFHS-5 | The pivot query is the exact SQL the script printed and ran; the builder checks that its stunting column matches `trackC_first_extract.csv` |

## Code that a student runs

| Found | Changed |
| --- | --- |
| pandas warnings (log of masked values) and a matplotlib deprecation warning (`vert=False`) would alarm students | Consumption is converted to plain floats, household size to int; box plots drawn vertically. All six scripts now run with no warnings and exit code 0 |
| The last block of Step 14 (saving `key_numbers.json`) was course plumbing that students would have to type | Moved into the builder; the student script ends at saving the clean file, the log and the charts |
| The cleaning-log printout and two `head()` printouts were too wide for the PDF and wrapped into unreadable lines | Log printed with four columns; Track C prints the first 7 columns; Track A the first 9 |
| Step numbers started at 0 in the script but at 1 in the manual | Renumbered: Steps 1–14 everywhere (script, notebook, manual, report, website) |
| The notebook had not been tested | Executed all 14 cells with nbclient: no errors |
| The Track C script read the NFHS file from the book folder, which students do not have | The file and its SOURCE note are copied into `p1_business_understanding/data/`; the script reads `../data/nfhs5_districts_long.csv` |

## Jargon and skipped steps

| Found | Changed |
| --- | --- |
| `.astype("string")`, `groupby(...).transform("median")`, date format codes (`%Y`, `%b`), `qcut` vs `cut`, `observed=True` were used without explanation | One plain-English sentence before each of Steps 6, 11, 12 and 13 in the manual |
| "MPCE" appeared in Station 4 before it was defined in Station 6 | Definition added under the Station 4 simulation title |
| SHAP, cross-validation, recall and AUC appeared in the worked M1 example | Each now has a short gloss and the week where it is taught |
| JetBrains Mono ligatures showed `==` as a single long symbol in the code boxes; a student typing it would be confused | Ligatures switched off in code, output and SQL boxes |

## Timing (60 minutes per session)

| Found | Changed |
| --- | --- |
| The lab manual's time guide (8+8+10+8+7+6+3) did not match the website's parts | Both now say: Steps 1–2 in 6 min, 3 in 5, 4–5 in 8, 6–8 in 9, 9–10 in 8, 11–12 in 7, 13–14 in 7 = 50 min after the 10-minute quiz |
| The studio guide had seven stations, the website six | Merged "self-check" and "commit" into one 52–60 station in both |
| Monday: 8 stations of 7+8+8+9+7+9+5+7 = 60 minutes; Tuesday: 10 + 50; Wednesday: 5+7+15+15+10+8 = 60 | Checked; lesson-plan tables on all three tabs follow the class timer |

## Layout (checked in headless Edge screenshots)

| Found | Changed |
| --- | --- |
| Hero table cut off the age column, so the "age 210 → NaN" step was invisible | Smaller font and padding in the hero table |
| Lesson-plan "Students do" text was cut off | Lesson-plan cells now wrap |
| Axis label "2.5 lakh" clipped at the right edge of the outlier plot | Labels centred, the last one right-aligned |

## Checks run

- Website JS parses with `esprima.parseScript`; every `$("#id")` exists; no duplicate ids; storage keys all start with `w03-`; no `class="teach"` on `<body>`.
- Headless Edge test pressed every simulation, quiz, fix, log, track, dictionary and checklist button and ran all six NFHS-5 SQL presets: no JavaScript errors.
- All lab scripts and the data generator exit with code 0 and no warnings; the notebook executes without errors.
- PDFs open in PyMuPDF: notes 15 pages, L1 manual 12, L1 report 19, P1 guide 8, P1 worked example 17.
