# Week 4 review log

Student-perspective review of the Week 4 website, notes, Lab L1 manual and report, and the Studio P2 guide and worked example, read as a second-year B.Sc. Economics student with little coding. Each entry records what was found and what was changed.

## Numbers and outputs

| Found | Changed |
| --- | --- |
| The first dashboard subtitle said the 40%+ districts were "mostly in Bihar and Meghalaya" (the two states with the highest *median*); the real count by state is Bihar 27, Gujarat 11, Assam 9 | The script now counts the 40%+ districts by state (`by40`) and writes the subtitle, Finding 1 and the website from that count |
| The report said "six of the seven large states" had a negative within-state r; the output lists eight states with 20+ districts, seven negative | Corrected to "seven of the eight" |
| Track B: clean sales revenue (GBP 19.64 m) is higher than the raw net value (19.29 m), which looks wrong to a student | The cleaning log now records `value_removed_gbp` for every step and Step 11 prints a value check that reconciles exactly (raw − removed = clean); the explanation names the negative cancellations and bad-debt lines |
| A claim that NFHS-4 is blank "because many districts are new" was not checked | Track C script now prints it: 79 districts have no NFHS-4 value, 26 indicators have none in any district; text rewritten from that output |
| Notes and website numbers typed by hand in places | All headline numbers come from `key_numbers.json` (computed by the labs builder from the scripts' own variables) or `notes/week04_img/figures.json`; the builders assert that log rows reconcile, that Anscombe's four sets have mean 9 / 7.50 and r 0.816, and that the page's 40%+ count matches the lab |
| Website distribution explorer: skewness had to match the lab | JS uses the same adjusted formula as pandas `.skew()`; stunting shows 0.21 and out-of-pocket spending 1.84, as in Step 4 |
| One NFHS out-of-pocket value is noted "not shown" | Checked: it is already blank in the file (the check prints 0); described as such in the manual, report and notes |

## Code that a student runs

| Found | Changed |
| --- | --- |
| seaborn 0.13 box plots trigger a matplotlib 3.11 deprecation warning that would alarm students | One `warnings.filterwarnings` line in Step 1, with a comment saying it is harmless |
| `customers.round(2)` warned about datetime columns | Rounds only the revenue column |
| `head()` printouts (8 or 9 columns) wrapped into unreadable lines in the PDFs | L1 Step 3 prints four columns; Track B Step 1 prints seven |
| The Track B notebook failed: its set-up code (imports, `record()`) sat before the first Step marker and was not copied into the notebook | The labs builder now adds the set-up block as the first code cell; both notebooks execute with nbclient without errors |
| The dashboard's state labels and ranked table were cut off at the page edge | Wider left margin, `width_ratios`, a table `bbox` with fixed column widths and two-line headers; checked in the PNG |
| The Online Retail II workbook takes about 1.5 minutes to read | First run caches both sheets as a 14.9 MB compressed CSV in `outputs/cache/`; the clean sales file is 16.1 MB; the builder asserts every output is under 20 MB |
| Streamlit is not installed | `optional_streamlit_dashboard.py` is marked NOT RUN HERE in the file, the manual, the report and the website; the builder only compiles it to check syntax |

## Jargon and skipped steps

| Found | Changed |
| --- | --- |
| `str.extract`, `mask`, `pivot_table`, `log_scale=True`, `regplot`, `np.polyfit`, `transform("mean")`, `add_gridspec`, `sheet_name=None` used without explanation | One plain-English sentence before each of these steps in the manual |
| "Winsorise", "one-hot encode", "KPI" and "kernel density" appeared without a gloss | Defined where they first appear (studio guide Section 5, Station 7, notes Section 2) |
| Footnote numbers glued to indicator names ("height-for-age)18") look like data | Explained in the manual's data table and in the Step 2 explanation |
| Students may read a box of 2 districts as precise | Chart 5 shows every district as a dot; checkpoint 10 and the Tuesday teaching block discuss it |
| Causal language risk throughout the lab | Chart 3 title, Finding 2, the dashboard subtitle and KPI label say "association"; checkpoints 8 and 12 ask students to rewrite causal headlines; Step 8 explains why the negative correlation with out-of-pocket spending is not an effect |

## Timing (60 minutes per session)

| Session | Check |
| --- | --- |
| Monday | 9 stations: 5 + 8 + 8 + 9 + 6 + 7 + 8 + 5 + 4 = 60; lesson-plan rows match |
| Tuesday | 7 parts: 10 + 10 + 8 + 8 + 4 + 15 + 5 = 60; the manual's time guide gives the same split; the LibreOffice steps are short in class and full in the manual |
| Wednesday | 6 stations: 5 + 8 + 10 + 20 + 8 + 9 = 60; the studio guide's minute plan matches |

## Website (checked in headless Edge)

| Found | Changed |
| --- | --- |
| Dashboard builder ticked "each component appears once" on an empty board | Rule now needs at least one component |
| Storytelling chart cut the long title and the axis caption | Title wraps onto two lines; shorter caption |
| Tables showed Indian digit grouping (10,67,371) while the reports use 1,067,371 | Page uses one style (1,067,371) to match the PDFs |

## Checks run

- Website JS parses with `esprima.parseScript`; all 76 `$("#id")` targets exist; no duplicate ids; storage keys all start with `w04-`; no `class="teach"` on `<body>`; title "Look, Then Tell".
- Headless Edge test pressed 314 buttons, sliders and selects on all four tabs (every simulation, quiz, chart fix, dashboard slot, track card, waterfall, log editor and checklist): no JavaScript errors.
- All five lab scripts exit with code 0 and no warnings (run with `-W default`); both notebooks execute with nbclient without errors; the Streamlit file compiles (not run).
- PDFs open in PyMuPDF: notes 11 pages, L1 manual 14, L1 report 20, P2 studio guide 8, P2 worked example 20.
