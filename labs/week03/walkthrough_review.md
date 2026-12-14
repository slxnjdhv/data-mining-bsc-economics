# Week 3 walkthrough: student-perspective review

Page: `web/walkthroughs/week03_clean_survey_walkthrough.html` (animated walkthrough of Lab L1, "Clean a messy household survey in pandas").

## How the page was built and checked

- Every output, table, log line, error message and chart comes from a real run of `labs/week03/l1_cleaning_household_survey/code/lab_l1_clean_survey.py`. The run used pandas 3.1.1 and numpy 2.5.5, from the Book venv.
- `web/walkthroughs/tools/build_week03_walkthrough.py` copies the lab code and data to a temporary folder, so the lab's own `outputs/` folder is not touched. It runs the script cell by cell and captures each step's printout (DataFrames become HTML tables). It also captures the small real data slices used by the animations and the real error messages. It then checks that the captured output matches a normal run of the whole script (227 lines, identical), and writes everything into the page as JSON, with the three PNG charts as data URIs. The code shown on the page is read from the script itself, so it is exact.
- `web/walkthroughs/tools/check_week03_walkthrough.py` checks the page:
  - The inline JS parses with esprima.
  - The title and `claude:search` meta come first, with a viewport meta; no alert/confirm/prompt/print/download; only Google Fonts load from outside.
  - Every code line of all 14 steps is covered by a "Line by line" note.
  - The images are embedded.
  - A number audit: every number in the prose was compared with the run output. The only numbers not found word for word are:
    - Rounded or comma forms of real outputs: 17,405 for 17405.0; about Rs 2,017 for 2017.43; about Rs 11,699 for 11698.83; Rs 4.85 lakh for 485000; 77% for 0.77; 98 acres for 98.0; Rs 1,570 for 1570.0; 17,900 for 17.9 × 1000; -99,000 for -99 × 1000.
    - Plain facts: the example date 05/03/2023, the 0.5× speed button, the Excel range A2:A311 (310 rows plus a header), and the axis label Rs 10,000.
- A headless Chrome test (Playwright) ran at widths of 400, 700 and 1200 px, with motion on and off:
  - There is no sideways page scroll at any width.
  - All 23 animation players run to the end with Step ›.
  - Play, Pause, resume and 0.5× all work.
  - With `data-theme="dark"` on the root, the page stays white with dark text.
  - There are no console errors.

## What I changed after rereading as a 2nd-year B.Sc. Economics student who has never coded

1. **Hero table.** A student sees "NaN" and "imputed" before either word is taught. I added a one-line key under the hero: NaN = a blank cell; "imputed" = filled in by us (Step 11); a red ␣ = a hidden space.
2. **Step 3, `info()` output.** It prints "RangeIndex", "memory usage" and "int64". A beginner would not know what to ignore. The line note now says that the "64" is only memory size, and that the RangeIndex and memory lines can be skipped.
3. **Step 5, sector mapping.** It was not clear why taking the first letter (`.str[0]`) is enough. I added that every spelling in the file ("R", "rural", "RURAL", "Urban ") starts with r or u.
4. **Step 12.** The printout says "ISO 2023-06-12", and "ISO" was never explained. I added: the international year-month-day format.
5. **Jargon in the "Why an economist cares" boxes.** "Enumerator" is now "enumerator (survey interviewer)". "Unit-level data" is now "household survey data (one row per household)". "NSO" is spelled out as India's National Statistics Office.
6. **Glossary gaps.** The Step 13 answer uses "intercept", "regression" and "multicollinearity". The Step 13 mistake box says "Kernel → Restart and Run All". NSS and PLFS are named without explanation. I added glossary entries for: Intercept; Regression; Multicollinearity (perfect); Jupyter notebook, cell, kernel; NSS, PLFS; Log scale; def.
7. **Step 4 on a phone.** At 400 px, the key `duplicated()` column was off-screen. The table now shows three columns (hh_id, state, monthly_cons_rs) plus the True/False column. All animated tables now scroll their own box sideways, so a newly revealed column or a changing cell is always in view. Step 12 and Step 13 add columns off to the right, so this matters there too.
8. **Step 10 chart.** On a phone the labels were tiny (about 6 px), and on a laptop they crossed the fence lines. The chart is now drawn at the screen's width, between 340 and 640 units, so its text stays readable. Labels have a white halo and sit above their dots.
9. **Step 7 "Why" box.** The first draft said households "own less than 2 acres". That number was not in the run. It now uses real outputs: the mean of 98 acres (from Step 3) against a median of 0.
10. **Common-mistake numbers.** Several mistakes give no error message: leaving out `df =`, running Step 8 before Step 7, flagging after filling, and running Step 13 twice. For these, the page shows the real effect from a test run (310 rows still there; 17 rows caught instead of 12; 0 flags instead of 20; 5 duplicate columns), not a made-up one.

## Things a teacher may still want to look at

- The page teaches Python from zero, but Step 10 (quantiles, z-scores) and Step 11 (groupby/transform, the comparison table, the chart loop) are still dense. If students struggle, teach Steps 10–11 in class with the animations, and have them read the line notes as homework.
- Step 12's "Common mistake" error comes from pandas 3. Students on pandas 2 may see a warning or a different message when they let pandas guess date formats.
- Report answer 9 quotes an official HCES 2022–23 figure. I left it out of this page, because it is not an output of the run.
