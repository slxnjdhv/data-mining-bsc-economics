# Week 5 review log

Student-perspective review of the Week 5 website, notes, Lab L1 manual and report, and the Studio P3 guide and worked M2 example, read as a second-year B.Sc. Economics student who knows OLS but has little coding. Each entry records what was found and what was changed.

## Numbers and outputs

| Found | Changed |
| --- | --- |
| Draft text said Week 6 would bring cross-validation and the next studio; the session plan (`scripts/plan_data.py`) puts Naive Bayes, kNN and logistic regression in Week 6, trees in depth in Week 7, cross-validation and Studio P4/M3 in Week 8, and fairness in Weeks 14–15 | All forward references in the manual, report, studio guide, notes and website now follow the session plan |
| Headline numbers in the L1 report were at risk of drifting from the run | The L1 report's summary and the depth, split and model-answer numbers come from `key_numbers.json`, which the builder computes from the lab's own variables after the run; the website's teaching blocks fill the same numbers from `web_steps.json` |
| The tree simulation on Monday had to match the notes | The 16-applicant tree is fitted once with scikit-learn in the builder; the website animates those exact nodes and the notes print the same node table; the builder asserts the root split (EMI share ≤ 46.5) and the root Gini |
| The overfitting slider could disagree with the notes if JavaScript refitted the polynomials | Curves and errors for degrees 0–12 are computed once in Python (seed 5) and only drawn by the page; the notes table and chart use the same numbers |
| The leaf with 2 applicants and 1 default was labelled "predict no default" without explanation | Notes table and text now say it is a tie that scikit-learn settles as the first class (no default) |
| P3 report said bad loans had a median of "2,575 DM"; the output says 2,574.5 | Corrected to 2,574.5 |
| The German Credit age table came out sorted by default rate (19–25, 26–35, 46–75, 36–45) | Age bands now kept in age order in the script, the table and the explorer |
| All exit-ticket answers were the second option, so clicking B everywhere scored 5/5 (found by the automated click test) | Options reordered: the correct answers are now in positions 2, 1, 3, 4 and 1 |

## Code that a student runs

| Found | Changed |
| --- | --- |
| `plot_tree(..., fontsize=7.5)` raised `InvalidParameterError` in scikit-learn 1.9 | Uses `fontsize=8`; added to the report's common-errors table |
| `describe()` and the correlation table printed a stray header "num" left over from the pivot | `df.columns.name = None` after the pivot, with a comment |
| Step 2 printed all ten columns and Step 14 a three-column summary table; both wrapped into unreadable lines in the PDF | Step 2 prints six columns; Step 14 prints each question with the two answers underneath |
| Chart footnotes had hard-coded counts ("86 test districts", "255 training districts") | Taken from `len(y_test)` and `len(X_train)` |
| The dashboard's category labels were cut off at the left edge | Tiles and charts use two separate grids with a wide left margin; checked in the PNG |
| The four-panel default-rate chart cut off "critical account / credits elsewhere" | Wider figure and a fixed left margin (`subplots_adjust(left=0.25)`); checked in the PNG |
| A step's printed output did not explain `scores`, `feature_importances_`, `get_n_leaves()` or the 20-split loop with `dict(zip(...))` | One plain-English sentence before Steps 7, 8, 11 and 12 in the manual |
| "Heteroskedasticity-robust" appeared without a gloss | The manual explains it in one sentence and says only the standard errors and p-values change |
| The notebook had not been tested | Executed all 14 cells with nbclient: no errors |
| Warnings could alarm students | All three scripts run with `python -W error` (warnings turned into errors) and exit with code 0 |

## Jargon and skipped steps

| Found | Changed |
| --- | --- |
| "Leakage" appeared on Monday before it was defined | Station 1 explains it with the "defaulted?" column, which is not known at application; the notes define it in Section 1 |
| "Validation set" was used without a definition | Notes Section 6 defines it in brackets |
| "Double machine learning" in the comparison table would puzzle students | Marked as beyond this course |
| The ecological fallacy and selection effects appear in the M2 notes | Each explained in one sentence where it is used (Track C note; Finding 3) |
| "pp" | Defined in the lab manual's background as percentage points; used consistently |

## Timing (60 minutes per session)

| Session | Stations | Total |
| --- | --- | --- |
| Monday | 7 + 8 + 7 + 8 + 9 + 7 + 8 + 6 | 60 |
| Tuesday | 6 + 6 + 10 + 8 + 10 + 6 + 6 + 8 (14 steps) | 60 |
| Wednesday | 5 + 15 + 15 + 12 + 8 + 5 | 60 |

The lab manual's time guide, the website's part headers and the lesson-plan table agree. The studio guide's minute plan and the website's stations agree.

## Layout (checked in headless Edge screenshots)

| Found | Changed |
| --- | --- |
| Station 4's "Show test errors" button and the residual layer of the plot had the same id (`lrRes`) | The SVG layer is now `lrResG` |
| Station 1's new applicant showed "?" for loan amount even when it was a feature | Shows 2.5 lakh when the target is default, and the prediction when the target is the loan amount |
| Station 3's message began a sentence with a lower-case feature name | Capitalised |
| Degree 12 in the overfitting slider sends the curve off the chart | Curve clipped to the plot area; errors above 1 drawn at the top, as the axis title says |

## Checks run

- Website JS parses with `esprima.parseScript`; every `$("#id")` exists; no duplicate ids; all storage keys start with `w05-`; no `class="teach"` on `<body>`; title "Predict or Explain".
- Headless Edge test clicked every Monday simulation (label the table, sorter, resample, regression split, overfitting slider, split shuffler, tree growing and prediction), the exit ticket, Teach mode, the Tuesday model answer, and every Wednesday explorer button, checklist, sorter, findings form and rubric cell: no JavaScript errors.
- All lab scripts exit with code 0 with warnings treated as errors; the notebook executes without errors.
- PDFs open in PyMuPDF: notes 13 pages, L1 manual 12, L1 report 16, P3 studio guide 7, P3 worked M2 example 17.
