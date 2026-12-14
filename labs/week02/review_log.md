# Week 2 review log

Student-perspective review of the website, the notes and the four lab documents, read as a second-year B.Sc. Economics student with little coding experience. Rebuild everything with `python web/build_week02.py` (system Python; it runs the lab scripts with the course venv).

## What was checked

- Every page of `web/week02_warehouses_olap.html` (Mon, Tue, Wed, Notes), with each simulation run: OLTP/OLAP, warehouse properties, ETL pipeline (Play all), schema builder (check, star and snowflake), OLAP cube (roll-up, drill-down, slice, dice, pivot), India quiz, exit tickets, the six SQL steps in the browser, timeline, specification-search simulator (1 and 500 searches), CRISP-DM wheel, card sort, credit case. No JavaScript errors; all six SQL steps return the same rows as the lab outputs; the ETL animation's 7 loaded rows all match the warehouse.
- `notes/week02_notes.md`, the Tuesday lab manual and report, and the Wednesday activity sheet and model answers, as Markdown and as branded PDFs.
- Timing: Monday 8+7+10+10+13+5+7 = 60 min; Tuesday 5+12+10+15+13+5 = 60 min; Wednesday 7+10+10+9+10+9+5 = 60 min. The station `data-min` values and the lesson-plan tables agree.
- Historical claims (authors, titles, journals, years) checked and kept conservative; claims that could not be stated with confidence were removed (see below).

## Changes made during the review

| Where | Problem found | Change |
| --- | --- | --- |
| Data generator | All four regions had the same category mix, so the category-share chart taught nothing | Added a small fictional regional tilt (more apparel in the North, electronics in the South, grocery in the East); all outputs regenerated |
| ETL script | The data-quality log did not record trimmed spaces, so " Kolkata " fixes were invisible | Logged space trimming per source and column |
| ETL script | The E11 block had no marker, so its code could not be shown in the manual | Added the `# [e11]` block marker |
| SQL Q2 | The grand total sorted to the top, unlike Calc's Total Result at the bottom | Ordered by level so subtotals follow their states and the grand total comes last |
| German Credit profile | Index headers printed as "bad" above the table, confusing | Named the index `outcome`; added a `bad_loans` count so students can compute rates by hand in Task 4a |
| All plotting scripts | `matplotlib.use("Agg")` unexplained | Added the comment "save charts to files; no window opens" |
| Tuesday manual | `margins=True`, `dtype=str` and `assert` used without explanation | Added a plain-English key mapping pivot_table arguments to Calc's fields, and one line each on `dtype=str` and `assert` |
| Tuesday manual | Part 4 (11 ETL blocks) was tight for 15 minutes | Added a time-saving route: run the whole script, read the printout against the code, finish typing at home |
| Report answers | One-line SQL in checkpoint answers was hard to read | The build now breaks one-line SQL before FROM, JOIN, WHERE, GROUP BY, ORDER BY |
| Teaching text, Station 3 | "655 misspelt state names" overstated (the count is rows with a non-standard spelling, including upper-case) | Reworded to "rows with a non-standard state name" (also in the E11 explanation) |
| Teaching text, Station 2 | A claim about how RBI DBIE handles revisions could not be verified | Removed; DBIE is described only as a public, warehouse-like portal of long time series |
| Teaching text, Station 3 | The worked example quoted a raw row and value typed by hand | Now filled from the real raw file and the warehouse at build time |
| Notes and activity docs | The combining hat on β̂ did not render in the PDF font | Wrote "β̂ (beta-hat)" everywhere |
| Website, cube | Region labels under the cube overlapped | Used initials E N S W with a one-line key; enlarged the cube |
| Website, ETL | The quality-log table was cut off on the right | Allowed text to wrap in that table |
| Website, schema | With reduced motion switched on, the schema's join lines never appeared | Lines are drawn fully when animations are off |
| Website, SQL output | Whole-number totals (13083) printed without decimals next to 13,083.00 elsewhere | Any column with decimals now shows two decimals throughout |
| Website | Page had no character set, so × and – showed as garbled text when served without one | Added `<meta charset="utf-8">` |
| Website, Wednesday | Straight double quote in a heading rendered as a closing curly quote | Used proper opening and closing quotes |

## Historical claims kept, and their basis

Tukey 1962 (*Annals of Mathematical Statistics*) and 1977 (*Exploratory Data Analysis*); Leamer 1978 (*Specification Searches*) and 1983 (*AER*); Lovell 1983 ("Data Mining", *REStat* 65(1)); the first KDD workshop in 1989 (Piatetsky-Shapiro); Agrawal, Imieliński and Swami 1993 (SIGMOD); Codd, Codd and Salley 1993 (the term OLAP); Gray et al. 1996 (data cube, ICDE); Fayyad, Piatetsky-Shapiro and Smyth 1996 (*AI Magazine* 17(3)) with the quoted KDD definition; CRISP-DM begun 1996 by a consortium including SPSS, NCR and Daimler-Benz, version 1.0 in 2000; Inmon 1992; Kimball 1996; Breiman 2001; Varian 2014; Kleinberg et al. 2015; Mullainathan and Spiess 2017 (*JEP* 31(2)); Athey 2018 (NBER volume published 2019); GST in force from 1 July 2017; Orissa renamed Odisha in 2011; Diwali in October 2025. Lovell's rule of thumb is mentioned but its formula is deliberately not given.

## Known limits

- LibreOffice menu names differ slightly between versions (Properties… versus Edit Layout…; Filters versus Page Fields); the manual names both. The Calc steps were written from LibreOffice's documented pivot-table workflow and were not clicked through on a lab PC in this build: please try P1 once on the lab image before class.
- The specification-search simulator on the website uses fresh random numbers, so its percentages vary slightly around the seeded Python results.

## 2026-12-14: Tuesday lab moved from SQLite/Python to MySQL 8, tested on DB Fiddle

| Area | Change | How it was checked |
| --- | --- | --- |
| Lab design | Tuesday is now all SQL in MySQL 8: Route A MySQL Workbench, Route B DB Fiddle (Database: MySQL v8). Parts: 1 set up (6 min), 2 ETL extract and first transforms (12), 3 ETL spellings, duplicates, checks, load, reconcile (13), 4 OLAP Q1–Q7 (24), 5 hand in (5). Calc pivot tables became optional homework; the Python/SQLite ETL (step2_etl.py, step3_olap_sql.py, retail_star.db and their CSVs) was removed | — |
| SQL files | `data/week02_raw_mysql.sql` (setup, 146 KB, 2,317 rows), `data/week02_star_mysql.sql` (catch-up), `code/week02_lab.sql` (all steps), made by `mysql/make_mysql.py` | — |
| Every step and every error | 42 runs on DB Fiddle's own engine (MySQL 8.4.8), each with the Schema SQL / Query SQL split a student uses; answers in `mysql/results.txt` | `mysql/run_on_dbfiddle.py`; no schema errors |
| Numbers | Q1, Q3, Q4, Q5, Q6 and dim_geography identical to the old Python/SQLite outputs; E10 reconciliation 1,152 cells matched, largest difference 0, totals 13,083 both; E11 log the same fixes and counts as the old Python log | Compared cell by cell before the old files were removed |
| MySQL details found in testing | Default collation ignores capitals (spelling log needs `COLLATE utf8mb4_bin`); `CAST('3,61,000' AS DECIMAL)` gives 3 (REPLACE commas first); Workbench safe-update mode (setup file sets `SQL_SAFE_UPDATES = 0`); `only_full_group_by`; deleting a dimension before facts gives Error 1451 | Each produced on purpose; real messages shown in the manual, report and website |
| DB Fiddle page | A 195 KB Schema SQL box pasted into DB Fiddle's own editor ran on "MySQL v8" (8.4.8) and returned all rows | Tried in Chrome on 2026-12-14 |
| Documents | Manual, report and notes rebuilt from the DB Fiddle answers (`{{STEP:}}`, `{{MY:}}`, `{{SQL:}}` placeholders); every notes query now runs on MySQL; WITH ROLLUP replaces the UNION ALL workaround | Build checks, PDFs opened |
| Website | Tuesday tab rebuilt (routes, Copy buttons, download links, real outputs); new tab "Lab step by step" (why, how to run, line by line, real output, meaning, real error, new words for all 19 steps, plus 8 common errors) | Checked in Chrome: copy button, tab links, Monday simulations |

Known limit: the Workbench route (tile name *Local instance MySQL80*, menus, safe-update behaviour) follows Workbench 8's documented UI but was not clicked through on a lab PC. Run `week02_raw_mysql.sql` once on the lab image before class.
