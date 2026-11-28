# Lab L1 manual: exploring NFHS-5 district data and building a one-page dashboard

Week 4 · Tuesday · Lab L1 (guided) · 60 minutes · real data

## 1. Aim

You explore **real** data from the National Family Health Survey 2019–21 (**NFHS-5**) for 341 districts. You choose six indicators, draw **five exploratory charts**, write **three findings** in plain English, and then put the most important things on **one page**: a dashboard with KPI tiles, a state comparison, a scatter plot with a regression line, a distribution and a ranked table. You build it in Python with matplotlib and seaborn, and you learn how to build the same page in LibreOffice Calc without code.

Throughout, you practise one habit: **a pattern across districts is an association, not a cause**. Districts where women have more schooling also tend to be richer, have better sanitation and better health services. A scatter plot cannot separate these.

## 2. Learning outcomes

By the end of the lab you can:

1. Reshape a long survey file into one row per district with `pivot_table`, and treat survey notes ("not shown", "based on 25–49 cases") correctly.
2. Describe a distribution with a **histogram**, a **density curve** and a **box plot**, and read skewness.
3. Decide when a **log scale** helps, using a right-skewed rupee variable.
4. Draw a **scatter plot with a regression line**, compute the **correlation** r, and read the slope.
5. Compare **groups** (states) with box plots, and check whether a pattern holds **within** groups.
6. Write three **findings** with numbers, without causal language the data cannot support.
7. Build a one-page **dashboard** (16:9) in matplotlib, and know how to make it in LibreOffice Calc.

## 3. Tools: open source only

| Tool | What for | How to get it |
| --- | --- | --- |
| Python 3 with pandas, numpy, matplotlib, **seaborn** | All the analysis and the dashboard | Anaconda Distribution (free, anaconda.com/download) includes all four and Jupyter |
| Jupyter Notebook or JupyterLab | Run the code one step at a time | Comes with Anaconda: Anaconda Navigator → Launch Jupyter, or type `jupyter lab` in the Anaconda Prompt |
| LibreOffice Calc | The no-code version of the dashboard (Section 7) | libreoffice.org (free) |
| Streamlit (optional, not on the lab PCs) | An interactive web version of the dashboard (Section 8) | `pip install streamlit` on your own laptop |

**Install without Anaconda.** If Python 3 is already installed, open a terminal (Command Prompt on Windows) and type:

```text
pip install pandas numpy matplotlib seaborn jupyterlab
```

**Check your installation.** In a new notebook cell, run `import seaborn as sns; print(sns.__version__)`. Version 0.12 or later works.

**Folder layout.** Copy the whole folder `l1_eda_nfhs_dashboard` to your computer and keep this layout:

```text
l1_eda_nfhs_dashboard/
  code/     lab_l1_eda_dashboard.py and .ipynb (you work here); optional_streamlit_dashboard.py
  data/     nfhs5_districts_long.csv and nfhs5_SOURCE.md (read the source note!)
  outputs/  charts, tables and the dashboard (the code fills this)
```

## 4. Background recap

- **EDA** (exploratory data analysis) means looking at data before modelling it: what does each variable look like, how do variables move together, how do groups differ, and what is odd? EDA ends in **findings**, not in a model.
- A **histogram** counts values in bins; a **density curve** is a smoothed histogram; a **box plot** shows the median (middle line), the quartiles Q1 and Q3 (box), and points beyond 1.5 × IQR (dots). **Skewness** above about 1 means a long right tail.
- A **log scale** spaces 1,000, 10,000 and 1,00,000 equally. It suits money variables, where a few very large values stretch the axis.
- The **correlation** r runs from −1 to +1 and measures how closely points follow a straight line. The **regression line** y = a + b·x gives the average change in y for one unit more x. Neither tells you about cause.
- **Simpson's paradox**: a pattern in the whole data can weaken, vanish or reverse inside groups. Always check within groups when groups differ a lot.
- A **dashboard** answers one decision on one page: KPI tiles at the top, the main comparison next, then detail. Colour is used for meaning (one highlight colour), not decoration.

## 5. The data

`data/nfhs5_districts_long.csv`: district fact-sheet indicators from **NFHS-5 (2019–21)**, published by the International Institute for Population Sciences (IIPS) and the Ministry of Health and Family Welfare, compiled into one file by Pratap Vardhan, licence **CC BY 4.0**. It is a **long** file: one row per district and indicator, 35,464 rows = 341 districts × 104 indicators. Columns: `State`, `State-Code`, `District`, `Indicator` (full fact-sheet wording, starting with its number), `NFHS-5`, `NFHS-4` (the 2015–16 value where one exists), `NFHS-5-note`, `NFHS-4-note`.

**Coverage.** This is the **Phase 1 release only**: 341 districts in 21 states and union territories. Uttar Pradesh, Madhya Pradesh, Rajasthan, Odisha, Jharkhand, Tamil Nadu and other Phase 2 states are **not** in the file. Never call a result "India".

**The six indicators you use** (wording exactly as in the file; the small number after a word, such as "stunted (height-for-age)18", is a footnote number in the fact sheet):

| Short name | Indicator in the file | Unit |
| --- | --- | --- |
| stunted_pct | 73. Children under 5 years who are stunted (height-for-age) | % of children under 5 |
| women_school10_pct | 15. Women with 10 or more years of schooling | % of women |
| clean_fuel_pct | 10. Households using clean fuel for cooking | % of households |
| sanitation_pct | 9. Population living in households that use an improved sanitation facility | % of population |
| child_anaemia_pct | 81. Children age 6-59 months who are anaemic (<11.0 g/dl) | % of children 6–59 months |
| oop_delivery_rs | 39. Average out-of-pocket expenditure per delivery in a public health facility | Rs per delivery |

Each value is a **survey estimate** for the district, based on a sample of households, so it has sampling error. The note column says when a value rests on few cases: "Based on 25-49 unweighted cases" (use with caution) or "Percentage not shown; based on fewer than 25 unweighted cases" (treat as missing).

## 6. Tasks

Work in pairs: one types, one checks; swap every two steps. Time guide (60 minutes): Steps 1–3 in 10 minutes, 4–6 in 10, 7–8 in 8, 9–10 in 8, 11 in 4, 12 in 15, 13 in 5.

### Step 1. Set up

Import the libraries, set the folders, and choose three colours: one **accent** (blue) for the thing you want the reader to see, **grey** for context, **red** for warnings and reference lines. The `warnings` line hides a harmless notice that seaborn 0.13 triggers in matplotlib 3.11.

{{CODE:L1:1}}

### Step 2. Load the long file and choose six indicators

`str.extract(r"^(\d+)\.")` takes the number at the start of the indicator text (for "73. Children under 5…" it gives 73), so you can pick indicators by number instead of typing long names.

{{CODE:L1:2}}

**Look for:** 35,464 rows; the full wording of the six indicators. Read it: "stunted (height-for-age)" and "anaemic (<11.0 g/dl)" tell you exactly what is measured.

**Checkpoint 1.** Why is it safer to select indicators by their number than by copying their text?

### Step 3. Treat "not shown" values as missing, then pivot to one row per district

`mask(condition)` replaces a value with `NaN` where the condition is true. `pivot_table` turns the long file into a **wide** table: one row per (State, District), one column per indicator.

{{CODE:L1:3}}

**Look for:** how many values carry each note; the shape of the wide table (341 rows); which column has a missing value.

**Checkpoint 2.** Why must the index of the pivot be State *and* District, not District alone?

**Checkpoint 3.** 13 values of out-of-pocket spending rest on only 25–49 cases. Should you delete them? What would you do instead?

### Step 4. Summary statistics, with skewness

{{CODE:L1:4}}

**Look for:** the mean and the median of each column, and the skewness. Which variable has a mean far above its median?

**Checkpoint 4.** Child anaemia has a negative skew. What does that say about its shape?

### Step 5. Chart 1: the distribution of stunting, three ways

{{CODE:L1:5}}

Open `outputs/chart1_stunting_distribution.png`.

**Checkpoint 5.** Which of the three panels shows the quartiles directly? Which one would you show to a district collector, and why?

### Step 6. Chart 2: a right-skewed money variable on a normal and a log scale

`log_scale=True` draws the histogram on a logarithmic axis; the values themselves do not change.

{{CODE:L1:6}}

**Look for:** the skewness before and after; which state the five most expensive districts are in.

**Checkpoint 6.** Why does the log scale make this chart easier to read? Does it change any district's value?

### Step 7. Chart 3: scatter with a regression line

`sns.regplot` draws the points and the least-squares line with a shaded 95% confidence band. `np.polyfit(x, y, 1)` returns the slope and intercept of the same line.

{{CODE:L1:7}}

**Look for:** r, the slope, and the title of the chart: it says "association".

**Checkpoint 7.** Interpret the slope in one sentence, with units.

**Checkpoint 8.** A newspaper writes "Educating women cuts child stunting by 3 points per 10 points of schooling." What is wrong with that headline? Name two other things that differ between districts with high and low schooling.

### Step 8. Chart 4: correlation heatmap

`annot=True` writes each r in its cell; `cmap="RdBu_r"` colours negative correlations blue and positive ones red, with white at zero.

{{CODE:L1:8}}

**Checkpoint 9.** Which indicator is most strongly correlated with stunting? Which pair is almost unrelated?

### Step 9. Chart 5: group comparison by state

`groupby("state_short")` makes one group per state; `.agg(...)` computes several statistics at once. The box plot is ordered by the state median, and each dot is a district.

{{CODE:L1:9}}

Open `outputs/chart5_stunting_by_state.png`.

**Checkpoint 10.** Goa and Ladakh each have only two districts. What does a box plot of two values tell you? How should the chart warn the reader?

### Step 10. Does the pattern hold inside states?

A pattern across all districts can come from differences **between** states rather than from what happens **within** a state. Here you compute r inside each large state, and r after removing each state's average (`transform("mean")` gives every district its own state's mean).

{{CODE:L1:10}}

**Checkpoint 11.** Is there a Simpson's paradox here (does the sign reverse)? What does the difference between the overall r and the within-state r tell you?

### Step 11. Three written findings

{{CODE:L1:11}}

**Checkpoint 12.** Rewrite Finding 2 for a newspaper in 25 words without claiming a cause.

### Step 12. The one-page dashboard

The figure is 16 × 9 inches, a 16:9 page. `add_gridspec(3, 4, ...)` divides it into 3 rows and 4 columns: row 1 holds four **KPI tiles**, the left column a **state bar chart**, the middle the **scatter** and the **distribution**, the right column the **ranked table**. The title asks the decision question and the subtitle gives the **so what**.

{{CODE:L1:12}}

Open `outputs/dashboard_nfhs5_stunting.png` (and the PDF version).

**Checkpoint 13.** What decision is this dashboard built for? Which element answers it fastest?

**Checkpoint 14.** Why are most bars grey and only some blue? What would a rainbow of 21 colours do to the reader?

### Step 13. Export tables for the LibreOffice Calc version

{{CODE:L1:13}}

**Checkpoint 15.** Why export a clean CSV for Calc instead of letting Calc read the long file?

## 7. The same dashboard in LibreOffice Calc (no code)

Use the two files from Step 13. Menu names are those of LibreOffice 7 and later; in older versions they are close.

1. **Open the data.** File → Open → `outputs/districts_wide_for_calc.csv`. In the Text Import dialog choose Character set **Unicode (UTF-8)**, Separator **Comma**, then OK. Rename the sheet: right-click the tab → Rename Sheet → `Data`.
2. **Add the state table.** Sheet → Insert Sheet from File → `outputs/states_for_calc.csv` (same import options). Rename it `States`.
3. **Make a dashboard sheet.** Sheet → Insert Sheet → name `Dashboard`. Set the page: Format → Page Style → Page → Orientation **Landscape**.
4. **KPI tiles.** In four cells of row 3 type the formulas below (stunting is column C of `Data`, women's schooling column D). Make each tile big: Format → Cells → Font → size 28, bold; Background → a light blue. Put a label in the cell below each one.
   - districts: `=COUNT($Data.C2:C342)`
   - median stunting: `=MEDIAN($Data.C2:C342)`
   - districts with 40% or more: `=COUNTIF($Data.C2:C342;">=40")`
   - correlation: `=CORREL($Data.D2:D342;$Data.C2:C342)`

   LibreOffice separates function arguments with `;`. If your settings use `,`, type `,` instead.
5. **State bar chart.** On `States`, select the State column and `mean_stunted`. Insert → Chart → **Bar**, Normal → Finish. Double-click the chart, then click a bar to select the data series; Format Selection → Area: grey. Click once on a single bar of a high-stunting state and give it the blue colour to highlight it.
6. **Scatter with a regression line.** On `Data`, select `women_school10_pct` (column D) and then, holding Ctrl, `stunted_pct` (column C); the first column selected becomes x. Insert → Chart → **XY (Scatter)**, Points Only → Finish. Double-click the chart, right-click a point → **Insert Trend Line** → Linear; tick *Show Equation* and *Show Coefficient of Determination (R²)*.
7. **Distribution.** In an empty column type the bin edges 15, 20, 25, …, 60. Next to them select as many cells as there are edges, type `=FREQUENCY($Data.C2:C342;J2:J11)` (use your own bin range) and press **Ctrl+Shift+Enter** to enter it as an array formula. Select the counts and Insert → Chart → **Column**.
8. **Ranked table.** On `Data`, Data → Sort → Sort Key 1: `stunted_pct`, **Descending**. Copy the first ten rows of State, District and stunted_pct and paste them on `Dashboard`.
9. **Arrange and export.** Cut and paste the three charts onto `Dashboard` and arrange them: KPI tiles on top, the bar chart on the left, scatter and distribution in the middle, the table on the right. Add a title that asks the question and a so-what line. File → **Export as PDF**.

## 8. Optional extension: Streamlit

`code/optional_streamlit_dashboard.py` builds an interactive web version (a state filter, KPI tiles, a bar chart, the scatter and the table). **Streamlit is not installed on the lab PCs**, so this file was **not run** for this manual. On your own laptop: `pip install streamlit`, then `streamlit run optional_streamlit_dashboard.py` from the `code` folder.

## 9. Before you leave

- [ ] Five charts, `three_findings.txt` and the dashboard (PNG and PDF) are in `outputs/`.
- [ ] Kernel → Restart and Run All works without errors.
- [ ] Notebook, charts and dashboard pushed to your GitHub lab portfolio, folder `week04/`.
- [ ] Answers to the 15 checkpoints written in a Markdown cell at the end of the notebook.
