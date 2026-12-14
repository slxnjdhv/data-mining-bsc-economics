# Week 4 Tuesday walkthrough: student-perspective review

Page: `web/walkthroughs/week04_eda_nfhs_walkthrough.html` (669,305 bytes, about 0.64 MB).
Built by `web/walkthroughs/tools/build_week04_walkthrough.py`. It re-runs `lab_l1_eda_dashboard.py` step by step in a scratch copy, so the lab's own `outputs/` folder is not touched. The helper files are `week04_template.html`, `week04_page.js` and `week04_lines.py`. Numbers are checked with `check_week04_numbers.py`.

## How the page was checked

- **Real run.** The lab script was run with the Book venv (pandas 3.1.1, seaborn 0.13.2, matplotlib 3.11.2). Exit code 0. Its printed output matches `report.md` line for line. The only differences are the Step 13 file sizes, which vary by 0.1 to 0.2 KB from run to run. The page shows each step's output as captured in the build run. Tables come from the DataFrames of that run. The charts are that run's PNGs, compressed to palette PNGs (about 300 KB in total).
- **Error messages.** The "Common mistake" error messages were made by actually running the wrong code (for example `chosen.pivot(index="District", ...)`, `np.polyfit` with a NaN, and `df.corr()` with text columns). None were typed by hand.
- **Animation data.** Every animation uses the real district values: 341 stunting and schooling values, 340 rupee values, the 20 real histogram bin counts, the state medians, the correlation matrix, the within-state fitted lines and the top-ten table.
- **Number audit.** `check_week04_numbers.py` lists every number in the prose that is not in the printed output. Each remaining item was checked by hand. They are: code line numbers; code constants such as `dpi=150`, `figsize=(6.5, 4.4)` and `0.01`; the licence name "CC BY 4.0"; 13,144 (printed as 13144.0); 2,046 (= 2,032 + 13 + 1 from the printed note counts); 1,760 px (= 16 × 110); and the log skew of -0.25 (from chart 2's title, drawn by the run).
- **JavaScript.** The inline script was extracted and parsed with `esprima.parseScript` (system Python). It parses.
- **Browser test.** The page was served on 127.0.0.1 and tested in Chrome:
  - All 22 players run Play → Step → end with no console errors. Pause/Resume, Replay and 0.5× also work.
  - Clicking a line note highlights the code line.
  - The dashboard hotspots reveal their notes.
  - In 400 px and 700 px frames the page has no sideways scroll (scrollWidth 383 and 683).

## What I changed after rereading as a second-year student who has barely coded

1. **Finding 2 wording.** "More schooled women goes with less stunting" became "More schooling for women goes with less stunting". The old version was ungrammatical and easy to misread.
2. **"least squares" was unexplained** (Step 7 line note and glossary). It now says it is the line that makes the squared up-down gaps between dots and line as small as possible.
3. **"95% confidence band" was jargon.** It now reads: "the pale band shows how unsure we are about where the line lies".
4. **`>=` showed as `≥`.** JetBrains Mono turns `>=` into one ligature glyph, so a beginner would type a symbol that does not exist on the keyboard. Ligatures are now off in all code, outputs and SVG code labels.
5. **Pictures were too small on a phone.** At 400 px the SVG text shrank to about 6 px. On screens under 600 px each picture now keeps a readable minimum width inside its own sideways-swipe box, with a "Swipe sideways" hint. The page itself still never scrolls sideways.
6. **Tables overflowed at 400 px.** The two-table grid in Step 3 pushed the page to 627 px wide. Grid columns now use `minmax(0, 1fr)` so the tables scroll inside their own boxes.
7. **Labels overlapped or were clipped** in several pictures:
   - "North & Middle Andaman" ran into the next column (long → wide pictures).
   - In the mini dashboard, state names ran into values and "40% or more: 80 districts" ran into the table.
   - The heatmap notes were cut off at the right.
   - The out-of-pocket "long tail" note sat on top of its title.
   - The median label covered a bar count.
   - The `df["stunted_pct"]` label was clipped.
   - The saved-file icon covered "outputs/".
   
   All of these were moved or resized.
8. **Highlights were hidden.** The yellow row highlights in the long → wide pictures were drawn under the white table cells, so they never showed. They are now drawn on top, half-transparent.
9. **Copy button.** If the browser blocks the clipboard, the button now says "Copy blocked: select the code by hand" instead of failing silently.

## Things a student might still find hard (left as they are, with a reason)

- **The regex in Step 2** (`r"^(\d+)\."`). It is explained symbol by symbol, but it is the hardest line in the lab. The faculty may want to say "you do not need to write regex; just know it cuts the number off the front" in class.
- **Step 12 has 53 lines.** Each line has a note. The animation and the dashboard tour carry the main idea, so students can skim the matplotlib placement details.
- **Step 10 uses `transform("mean")`.** This is new to students. The "Common mistake" box shows what goes wrong with `.mean()` (all NaN, no error). That should make the difference stick.

## Not verified

- I could not test the real clipboard copy: the automated browser blocks clipboard access, so only the fallback message was seen. The code uses `navigator.clipboard.writeText` inside the click handler, as required.
- I could not see the reduced-motion mode in the browser. The code path is simple: every animation finishes instantly and the final picture shows.
- I did not open the Colab notebook in Colab. The page only says that it reads the CSV from the course GitHub page or from an uploaded copy, which is what its first code cell does.
