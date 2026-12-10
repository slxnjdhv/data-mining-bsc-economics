# Week 1 labs: student-perspective review log

Reviewed as a second-year B.Sc. Economics student with little coding experience: both lab manuals, both lab reports, and the Tue and Wed tabs of `web/week01_databases_sql.html`. This log records what was found and what was changed.

## What was built

| Item | Path |
| --- | --- |
| Tuesday lab (L1): code, data, outputs, manual, report, PDFs | `labs/week01/lab1_build_database/` |
| Wednesday lab (L1): code, data, outputs, manual, report, PDFs | `labs/week01/lab2_joins_having/` |
| Report template (placeholders filled from `outputs/` by `code/make_docs.py`) | `labs/week01/<lab>/code/solutions.src.md` |
| Website patch (PDF links, lesson plans, explanation boxes) | `web/content/patch_labs_week01.py` |
| Checks (brief section 6) | `labs/week01/check_week01_labs.py` |

Rebuild order: lab script → `code/make_docs.py` (writes `report.md`, brands both PDFs) → `python web/content/patch_labs_week01.py` → `python labs/week01/check_week01_labs.py`.

## Problems found and fixed

| # | Where | Problem a student would hit | Fix |
| --- | --- | --- | --- |
| 1 | Tue lab, Step 10 onwards | Pooja's L119 is accepted in Step 10, so every later result uses 17 loans. Notes and Monday examples use 16, so Education shows 3 loans (not 2) and averages 178.3 (not 230), and Rajasthan appears in the state table. A student comparing with the notes would think they made a mistake. | The script runs the steps strictly in order; the report says at the top and at each affected step that results include L119, and explains each difference (Steps 14, 16, 17c; Checkpoints 11 and 13). The Tue tab's docs box says the same. |
| 2 | Wed lab, Part 1 | The Wed tab said "the full database from Tuesday is loaded", but it loads the 16-loan database without L119. A student reusing Tuesday's `loans.db` in DB Browser would get 17, 17, 204 and 0 instead of 16, 17, 192 and 1. | Day header reworded ("Tuesday's database, as built by Steps 1–6 (12 borrowers, 16 loans, 10 states)"). The manual's "Get the database ready" section gives three routes, including `DELETE FROM loans WHERE loan_id = 'L119';`. The report shows the real counts with L119 kept (`part1_if_L119_kept.csv`), and the manual's troubleshooting table names the symptom. |
| 3 | Tue and Wed tabs | No 60-minute lesson plan table on the lab days (the brief requires one per session), and the lesson-plan highlight followed the timer on Monday only. | Added Minutes · Station · Faculty does · Students do tables to both days (7 rows, 3 rows; they add up to 60 minutes and match the stations' `data-min`). The highlight now follows the timer on whichever day is open. |
| 4 | Tue manual, Part 3 | 38 INSERT lines: typing them would take most of the hour. | The manual says not to type them and where to copy them from (PDF, website Step boxes, `week01_society.sql`, Copy-script button). |
| 5 | Tue manual, Part 1 | Python's `sqlite3` does not enforce foreign keys unless `PRAGMA foreign_keys = ON` is run on every connection, so B99's loan would be silently accepted in Jupyter. | The Jupyter setup cell runs the PRAGMA, the manual's DB Browser route checks the Edit Pragmas tab, and the report's *Common errors* shows the real silent acceptance. |
| 6 | Tue manual, DB Browser route | DB Browser wraps each Execute in its own transaction; a script with `BEGIN;` may stop with "cannot start a transaction within a transaction". | Troubleshooting note: delete `BEGIN;`/`COMMIT;` and let **Write Changes** act as COMMIT. (Not tested: DB Browser is not installed on this machine; see *Not verified*.) |
| 7 | Tue lab, "your turn" steps 13 and 15 | The explanation box would show the answer table before the student tries. | On the website the box for Steps 13 and 15 appears only after a correct **Check** or **Show a solution**; for the four predict steps (7–10) it appears after **Run**, so predictions are made first. |
| 8 | Wed challenges | Same spoiler issue. | `#chExpl` appears only after a correct Check or Show a solution, hides again when another challenge is opened, and reappears for challenges already marked done. |
| 9 | Reports | Accepted inserts showed `NULL` in the error column, which reads like a database value. | The scripts write `(no error)` / `(none)`. |
| 10 | Wed report, chart | The default-rate chart's axis ran to 1.2, a share that cannot exist. | Ticks stop at the largest value. |
| 11 | Wed outputs | File names were mangled (`ch01_borrowein_maharashtra.csv`) by a replace of "rs ". | Regex on the whole word; outputs regenerated. |
| 12 | Tue report, Step 15 | `5.449999999999999` in the CSV looks like a mistake to a beginner. | The report prints 5.45 and explains binary rounding and `ROUND(…, 2)`. |
| 13 | Jargon | Words used before being explained. | Each is defined where first used: alias, aggregate, transaction, lookup table, orphan loan, anti-join, CROSS JOIN, NULL, PRAGMA, provisions. |
| 14 | Common errors | The manuals' troubleshooting tables quoted error messages from memory. | Every message is now produced by the scripts (`outputs/common_errors.csv` in both labs) and the tables were checked against them: `ambiguous column name: borrower_id`, `misuse of aggregate: SUM()`, `no such column: l.amount`, `no such table: loan`, `table borrowers already exists`, `UNIQUE constraint failed: borrowers.borrower_id`. |

## Numbers checked against the outputs

- Tue: 38 rows (12 + 16 + 10); Steps 7–9 rejected with `UNIQUE constraint failed: loans.loan_id`, `FOREIGN KEY constraint failed`, `CHECK constraint failed: amount > 0`; loans 16 → 17 after Step 10; Step 16 has 10 states with Punjab 650 (n = 1) first; Step 17a drops Punjab, Bihar and West Bengal.
- Wed: 16 / 17 / 192 / 1; Challenge 3 = 4; Challenge 5 = Agriculture 1295, Housing 920, MSME 610; Challenge 10 excludes Tamil Nadu (exactly 400); Challenge 12 West 1410 … East 140; missing ON on states gives 160 rows and 37,250 (10 × 3,725).
- All report tables are filled from the CSVs by `make_docs.py`; the website boxes are cut from the same `report.md`, so the three cannot disagree.

## Timing

- Tuesday: 5 + 12 + 8 + 8 + 10 + 12 + 5 = 60 minutes; 17 steps, most are paste-and-run. The two "your turn" queries and Step 17 are the only writing tasks.
- Wednesday: 8 + 40 + 12 = 60 minutes. Seven Basic/Intermediate challenges in 40 minutes is about 5 minutes each; the five Advanced challenges are optional in class and set as homework, as the page already says.

## Browser test

The patched page was driven in headless Edge (Playwright): all 17 Tuesday steps run in order (Steps 7–9 rejected with the messages above, Step 10 accepted, panel ends at 12 / 17 / 10), the explanation boxes behave as described in items 7 and 8, and there are no JavaScript errors. The only console messages are two "file not found" errors for chart images inside the explanation boxes: they point to `labs/week01/<lab>/outputs/*.png`, which exists once the owner copies `labs/` next to the page, and the images remove themselves if missing.

## Not verified

- DB Browser for SQLite is not installed on this machine, so the menu clicks and its handling of `BEGIN`/`COMMIT` follow the documented interface of version 3.12/3.13 and were not tried by hand. Worth a 5-minute check on one lab PC before class.
- Re-running `web/build_week01.py` (tested on a copy) changes some Monday teaching blocks compared with the current page, probably because later patches edited them after the last build. This was already so before this work; the owner should rerun the later patches after any rebuild. The lab additions survive a rebuild (tested on a copy); run `patch_labs_week01.py` again after any rebuild anyway.

## 2026-12-01 · DB Fiddle route added to both Week 1 labs

- The owner chose DB Fiddle (www.db-fiddle.com) as the online route for the Week 1 labs.
- DB Fiddle's SQLite engine did not run that day: every SQLite version gave the server error "Cannot read properties of undefined (reading 'version')". The labs therefore use **PostgreSQL 16** on DB Fiddle, which enforces every key and CHECK rule.
- Every step of both labs (52 runs) was executed on DB Fiddle. The raw answers are in `dbfiddle/results_dbfiddle.txt`; they were checked against the browser copy with a SHA-1 fingerprint per run.
  - `dbfiddle/make_runs.py` holds the run list and writes `data/week01_society_postgres.sql` (REAL becomes NUMERIC(4,1)).
  - `dbfiddle/fiddle_md.py` renders the answers through the `{{F:run_id}}` placeholder in both `make_docs.py` files.
- **Manuals:** DB Fiddle is now Route A (DB Browser is B, Jupyter is C).
  - Steps that differ have a "DB Fiddle:" line. The main ones: the Schema box vs Query box, Pooja's L119 moved into the Schema box, ORDER BY, ROUND, and hand-in through Save.
  - Each manual has a table of PostgreSQL error messages, and two screenshots are in `img/`.
  - The Lab 2 manual has the PostgreSQL setup script as an appendix.
- **Reports:** a new section, "The same lab on DB Fiddle (PostgreSQL 16)", with real outputs, the errors and the changed checkpoint notes.
- Differences worth teaching:
  - PostgreSQL refuses an aggregate without GROUP BY (SQLite answers wrongly).
  - PostgreSQL refuses a JOIN with no ON (syntax error); the inflated totals then only happen with CROSS JOIN.
  - Averages print with 16 decimals unless ROUND is used.
- Not verified: what DB Fiddle's **Save** button does (it would create a public fiddle, so it was not clicked).
- Website: the Tue and Wed docs boxes got an "Open DB Fiddle" button and a button that copies the PostgreSQL setup script. These boxes sit inside the labdocs markers, so re-running `patch_labs_week01.py` may drop them.

## 2026-12-09 · Wednesday lab (lab2_joins_having) converted to MySQL 8

- **Owner's decisions:**
  - The course keeps its data-mining focus, now with MySQL in place of SQLite.
  - First step: convert the Week 1 Wednesday lab only.
  - Explain every technical word in detail.
  - Update the notes and GitHub.
- **Real outputs:** all 38 MySQL runs (`dbfiddle/make_runs_mysql.py`) were executed on DB Fiddle, MySQL v8 (server 8.4.8), with no schema errors.
  - The answers are in `dbfiddle/results_mysql.txt`, checked against the browser copy by SHA-1.
  - `fiddle_md.py` now loads both result files: `{{F:…}}` gives PostgreSQL and `{{M:…}}` gives MySQL, and `:Qnv` picks one value from statement n.
- **Setup script:** `data/week01_society_mysql.sql`.
  - VARCHAR keys.
  - A table-level FOREIGN KEY: MySQL ignores `REFERENCES` written beside a column.
  - CREATE DATABASE/USE week01, DROP TABLE IF EXISTS, and START TRANSACTION/COMMIT.
- **Manual (rewritten):**
  - Route A is DB Fiddle MySQL v8, with screenshots `img/mysql_result.png` and `img/mysql_error.png`.
  - Route B is MySQL Workbench on the lab PCs. Route C is the website.
  - A "Words you need" table, and a plain meaning of each term in italics at first use.
  - "Four things MySQL does its own way".
  - A MySQL error table with error codes.
  - A full alphabetical glossary of about 80 terms.
  - The MySQL script as the appendix.
- **Report (rewritten):**
  - Every output is MySQL's real reply.
  - A line-by-line reading of every challenge query.
  - Checkpoints rewritten for MySQL: JOIN without ON is accepted (160 rows, total 37,250); SUM in WHERE gives "Invalid use of group function".
  - Common errors with codes 1052, 1111, 1054, 1146, 1140 and 1064.
  - The PostgreSQL section was removed from the Wednesday report; `results_dbfiddle.txt` stays for Tuesday.
- **Charts:** still drawn by `code/lab2_joins_having.py` (SQLite). The numbers are identical to MySQL.
- **Notes:**
  - Section 8.7 "Wednesday's lab in MySQL 8".
  - MySQL remarks in 6.2, 7.2, 7.4 and 8.2.
  - A MySQL error table in section 9.
  - 16 new glossary rows and MySQL links.
- **Website:**
  - The DB Fiddle boxes are now generated by `patch_labs_week01.py`, so a re-run keeps them. The Tuesday box is unchanged (byte-identical), including the Colab button. Wednesday's box is MySQL v8 with a copy-MySQL-script button.
  - The Wednesday wording is engine-neutral ("Run", "The database returns").
  - A note says the in-page box runs SQLite, and that MySQL ignores capitals.
- **Not verified:**
  - MySQL Workbench is not installed here. Its menu names, shortcuts, error-code display and the lab-PC connection name ("Local instance MySQL80") follow the standard Workbench 8 interface. Check one lab PC before class, and give students the connection password.
  - Tuesday's lab is still SQLite/PostgreSQL. When it is converted, remember that inline `REFERENCES` is ignored by MySQL.

## 2026-12-09 · Wednesday lab: animated pictures and still images

- **Owner's request:** verify the lab and add proper animations and explanatory images. Wednesday only.
- **Verification before the change:**
  - On the live site, all 12 challenge model solutions pass Check, each with its MySQL explanation box. The prediction boxes give 16, 17, 192 and 1.
  - Both PDFs were checked page by page.
  - Found: the PDF covers still listed SQLite, LibreOffice and Jupyter as tools. Fixed with an optional 4th argument to `tools/brand_pdf.py`; other callers are unchanged.
- **Animations:** `web/content/patch_easy_wed_week01.py` adds 8 animated pictures on the Wed tab. They use the Monday player (Play/Pause, Step, slider, 0.5×, numbered steps that light up), and every number is MySQL's real answer. The pictures:
  1. INNER vs LEFT JOIN.
  2. CROSS JOIN and the forgotten ON: 192 rows; 160 rows and 37,250.
  3. Anti-join.
  4. Logical run order on Challenge 11.
  5. GROUP BY and HAVING on Challenge 5.
  6. CASE to a rate on Challenge 8.
  7. The three-table join on Challenge 12.
  8. How DB Fiddle works.
- **Placement, so the pictures do not give answers away:**
  - The Part 1 pictures sit **below** the prediction boxes.
  - The challenge pictures are in a closed `<details>`, labelled as showing the answers to Challenges 5, 8, 11 and 12.
  - The DB Fiddle picture follows the lab-documents box.
- **Re-running:** the script is safe to re-run (byte-identical on a second run). Run it after `patch_easy_week01.py` and `patch_labs_week01.py`.
- **Tested in headless Edge:**
  - All 8 pictures start when scrolled into view, hold 20–34 animations each, and show the player bar.
  - Step lights the next numbered step, and the closed section's pictures start when it is opened.
  - No JavaScript errors.
- **Still images:** `code/make_pictures.py` saves the last frame of each picture as `img/pic_*.png`.
  - **Manual:** Picture 1 (DB Fiddle) in Route A; Picture 2 (run order) in the Background recap; Pictures 3–5 (joins) after Part 1's checkpoints, marked "after you have run the four queries".
  - **Report:** 7 pictures beside their challenges, placed outside the website markers.

## 2026-12-10 · Tuesday lab converted to MySQL (Workbench first, DB Fiddle second)

- **Why:** both Week 1 labs now use MySQL 8, so Tuesday builds the `week01` database that Wednesday queries. Route A is MySQL Workbench on the lab PCs; Route B is DB Fiddle (MySQL v8). DB Browser, PostgreSQL and the Colab button were removed from the Tuesday manual and the Tue tab. Workbench wording is generic (connection "Local instance MySQL80", lightning bolt, SCHEMAS); **check it on a lab PC before class**.
- **Real outputs:** all 36 Tuesday runs (`dbfiddle/make_runs_tue_mysql.py`) were executed on DB Fiddle, MySQL 8.4.8. Replies are saved in `dbfiddle/results_tue_mysql.txt` (SHA-1 matched against the page) and rendered with `{{M:…}}`. Key findings used in the docs:
  - Step 7: error 1062 `Duplicate entry 'L101' for key 'loans.PRIMARY'`.
  - Step 8: error 1452 with `loans_ibfk_1`.
  - Step 9: error 3819 `Check constraint 'loans_chk_1' is violated.`
  - **REFERENCES written inside the column line is ignored by MySQL 8**: the B99 loan was accepted. The lab keeps the separate `FOREIGN KEY` line and teaches the trap.
  - ROLLBACK test: 17 inside the transaction, 16 after.
  - Double quotes around text work in MySQL; `SELECT name state` silently aliases.
- **Manual:** rewritten. It adds a "Words you need" table, data types, a Workbench how-to, the optional "Look inside" (information_schema) and ROLLBACK test, an error table with codes, a glossary, and new DB Fiddle MySQL screenshots. Wednesday's manual now puts Workbench first and tells Workbench users to `DELETE` L119.
- **Report:** rewritten with MySQL outputs and line-by-line readings. It notes that in MySQL a refused line does not cancel the transaction (ROLLBACK is your choice).
- **Website:**
  - `patch_tue_mysql_week01.py`: the Tue step boxes show MySQL code and run through `toLite()` (drops CREATE DATABASE/USE; START TRANSACTION → BEGIN). There is a new unnumbered Part 1 box, and MySQL's messages and codes show on Steps 7–9.
  - `patch_easy_tue_week01.py`: 8 animated pictures (Workbench, DB Fiddle, CREATE TABLE, key guards, REFERENCES trap, transaction, the four tests, average by state with n). The answer pictures are in closed `<details>`.
  - Teacher notes, lesson plan and the notes' code explanations were updated.
- **Notes:** the 5.1 schema is now MySQL; 5.4 covers data types in MySQL; there is a MySQL foreign-key note, a section 8.7 for both labs, and Tuesday's MySQL errors in section 9.
- **Tested** in headless Edge (local file and `docs/` copy):
  - Steps are labelled Part 1, then Steps 1–17.
  - All steps run; the counts go 12/16/10, then 17 after Step 10.
  - Steps 13 and 15 pass Check.
  - No JavaScript errors.
- **Not changed:** `lab1_colab.ipynb`, `make_colab.py` and the SQLite script `code/lab1_build_database.py` stay in the repository. The report still uses its chart `outputs/avg_loan_by_state.png`, which has the same numbers.
