# Lab L1 report: exploring NFHS-5 district data and building a one-page dashboard

Week 4 · Tuesday · Lab L1 solution manual · every output below is pasted from a real run

## 1. What this report contains

This is the worked solution of Lab L1. Every step shows the code, the **real output** of running it on `data/nfhs5_districts_long.csv`, and what the output means for an economist. The data are **real**: NFHS-5 (2019–21) district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0, **Phase 1 districts only** ({{K:n_dist}} districts in {{K:n_states}} states and UTs). The run used pandas 3, seaborn 0.13 and matplotlib 3.11.

Summary of the run: across {{K:n_dist}} districts, median stunting is {{K:median}}% and {{K:n40}} districts have 40% or more of children under five stunted. Women's schooling and stunting have r = {{K:r}} across all districts, {{K:r_between}} between state averages and {{K:r_within}} within states. These are **associations between district averages**; nothing in this lab shows what causes stunting.

## 2. Step by step

### Step 1. Set up

{{CODE:L1:1}}

{{OUT:L1:1}}

<!--EXPLAIN L1:1-->
The three colours are a design decision taken once, at the top: **blue** for the thing the reader should look at, **grey** for context, **red** for reference lines and warnings. Every chart in the lab uses the same three, so the dashboard looks like one piece. `SOURCE` is the attribution line that the CC BY 4.0 licence asks for; it goes under every chart.
<!--/EXPLAIN-->

### Step 2. Load the long file and choose six indicators

{{CODE:L1:2}}

{{OUT:L1:2}}

<!--EXPLAIN L1:2-->
The file has 35,464 rows: 341 districts × 104 indicators. Printing the full wording is the most important part of this step: "stunted (height-for-age)" is low height for a child's age, a sign of long-term under-nutrition; "anaemic (<11.0 g/dl)" is a haemoglobin cut-off for children aged 6–59 months; the out-of-pocket indicator is in **rupees per delivery** in a public facility, not a percentage. The numbers glued to some words (18, 22, 3) are footnote numbers in the fact sheets, not part of the value.
<!--/EXPLAIN-->

### Step 3. Treat "not shown" values as missing, then pivot

{{CODE:L1:3}}

{{OUT:L1:3}}

<!--EXPLAIN L1:3-->
For these six indicators only out-of-pocket spending has notes: {{K:n_caution_oop}} districts rest on 25–49 births (use with caution) and one value is "not shown" (fewer than 25 births). That value is already blank in the file, so the check prints 0, and the wide table has one missing value in `oop_delivery_rs`. The other five indicators are complete for all {{K:n_dist}} districts. The index is (State, District) because "Aurangabad" is a district in both Bihar and Maharashtra.
<!--/EXPLAIN-->

### Step 4. Summary statistics, with skewness

{{CODE:L1:4}}

{{OUT:L1:4}}

<!--EXPLAIN L1:4-->
Read the table column by column. Stunting runs from {{K:min}}% to {{K:max}}%: in the worst district almost three in five children are stunted. Its mean and median are close and its skewness is {{K:skew_stunt}}, so the distribution is nearly symmetric. Out-of-pocket spending is different: the mean (Rs {{K:oop_mean}}) is well above the median (Rs {{K:oop_median}}) and the skewness is {{K:skew_oop}}, the sign of a long right tail. Child anaemia has a negative skew: most districts are high (median 67.9%) with a tail of lower values.
<!--/EXPLAIN-->

### Step 5. Chart 1: the distribution of stunting

{{CODE:L1:5}}

{{OUT:L1:5}}

![](outputs/chart1_stunting_distribution.png)

<!--EXPLAIN L1:5-->
Three views of the same 341 numbers. The **histogram** shows counts per 20 bins; the **density** smooths it into one curve, which is easier to compare across groups but hides the bin counts; the **box plot** shows the median {{K:median}}%, the quartiles {{K:q1}}% and {{K:q3}}% (IQR {{K:iqr}} points) and the few districts beyond the whiskers. For a district collector the box plot with a marked district, or the histogram with a line at the district's value, answers "are we worse than most?" fastest.
<!--/EXPLAIN-->

### Step 6. Chart 2: a right-skewed money variable on a log scale

{{CODE:L1:6}}

{{OUT:L1:6}}

![](outputs/chart2_oop_log_scale.png)

<!--EXPLAIN L1:6-->
On the normal scale most districts are squeezed into the left third of the axis because the five most expensive districts, all in Manipur, report Rs 13,144 to Rs 18,578 per delivery. On the log scale equal distances mean equal **ratios** (Rs 1,000 to Rs 2,000 is as wide as Rs 5,000 to Rs 10,000), the skewness falls from {{K:skew_oop}} to {{K:skew_logoop}}, and the shape of the middle becomes visible. The log changes the **axis**, not the data: every district keeps its value. The Manipur cluster is a finding to check, not an error to delete: it may reflect real prices, few deliveries in public facilities, or estimates based on few cases.
<!--/EXPLAIN-->

### Step 7. Chart 3: scatter with a regression line

{{CODE:L1:7}}

{{OUT:L1:7}}

![](outputs/chart3_scatter_school_stunting.png)

<!--EXPLAIN L1:7-->
r = {{K:r}}: a moderate negative association. The fitted line is stunted = {{K:intercept}} + ({{K:slope}}) × schooling, so a district with 10 percentage points more women with 10+ years of schooling has, **on average**, {{K:slope10}} points of stunting. That is a description of districts, not a policy effect: districts with more schooled women are also richer, more urban, better served by sanitation and health services, and they differ by state. The title says "association" on purpose. Notice also the wide scatter around the line: at 30% schooling, stunting runs from below 20% to above 50%.
<!--/EXPLAIN-->

### Step 8. Chart 4: correlation heatmap

{{CODE:L1:8}}

{{OUT:L1:8}}

![](outputs/chart4_correlation_heatmap.png)

<!--EXPLAIN L1:8-->
Stunting is most strongly correlated with women's schooling (−0.55), then sanitation (−0.49), clean fuel (−0.43) and out-of-pocket spending (−0.39), and positively with child anaemia (0.35). Clean fuel and child anaemia are almost unrelated (0.02). The predictors are also correlated with **each other** (schooling and clean fuel 0.58, schooling and sanitation 0.55): this is why a single scatter cannot tell you which one matters. The negative correlation with out-of-pocket spending is a warning against reading correlations as effects: higher spending per delivery does not reduce stunting; richer districts both pay more and have less stunting.
<!--/EXPLAIN-->

### Step 9. Chart 5: group comparison by state

{{CODE:L1:9}}

{{OUT:L1:9}}

![](outputs/chart5_stunting_by_state.png)

<!--EXPLAIN L1:9-->
State medians run from {{K:top_state_median}}% ({{K:top_state}}) to {{K:low_state_median}}% ({{K:low_state}}). Bihar's whole box lies to the right of the all-district median: even its best district (34.2%) is above the median district. Karnataka has the widest range (15.6% to 57.6%), so a state average would hide its worst districts. Several "states" have two to four districts (Goa, Ladakh, Sikkim, Andaman & Nicobar, DNH & Daman Diu): their boxes look solid but rest on very few points, which is why the dots are drawn and the table shows the number of districts.
<!--/EXPLAIN-->

### Step 10. Does the pattern hold inside states?

{{CODE:L1:10}}

{{OUT:L1:10}}

<!--EXPLAIN L1:10-->
No reversal, so no Simpson's paradox: inside seven of the eight states with 20 or more districts, districts with more schooled women still have less stunting (Karnataka −0.62, Maharashtra −0.53). But the link is **weaker within states** (r = {{K:r_within}}) than **between state averages** (r = {{K:r_between}}), and in Jammu & Kashmir it is slightly positive (0.13). Part of the overall −0.55 is a difference between states, which also differ in income, diet, altitude and health systems. A model in Week 8 should include state, or the pattern will be over-read.
<!--/EXPLAIN-->

### Step 11. Three written findings

{{CODE:L1:11}}

{{OUT:L1:11}}

<!--EXPLAIN L1:11-->
Each finding has a number, a comparison and a limit. Finding 1 describes the distribution and where the high-stunting districts are. Finding 2 uses the words "go with" and "association" and names why it is not causal. Finding 3 compares groups and connects to Step 10. The numbers are written by the code from the analysis, so they cannot drift from the charts.
<!--/EXPLAIN-->

### Step 12. The one-page dashboard

{{CODE:L1:12}}

{{OUT:L1:12}}

![](outputs/dashboard_nfhs5_stunting.png)

<!--EXPLAIN L1:12-->
One dashboard, one decision: *where should a nutrition drive start?* The **title** asks it and the **subtitle** answers it ({{K:n40}} districts at 40% or more; {{K:n40_first}} in {{K:n40_first_state}}, {{K:n40_second}} in {{K:n40_second_state}}). The **KPI tiles** give the four numbers a manager reads first; the one in red is the call to action. The **bar chart** colours only states above the median district in blue; the rest are grey context. The **scatter** and the **distribution** support the story; the **ranked table** names the ten districts to visit. The source line and "survey estimates with sampling error" stay on the page, because a dashboard is often seen without its report.
<!--/EXPLAIN-->

### Step 13. Export tables for LibreOffice Calc

{{CODE:L1:13}}

{{OUT:L1:13}}

<!--EXPLAIN L1:13-->
Two tidy CSV files: one row per district (341 rows) and one row per state (21 rows). In Calc they open directly, and the formulas of Section 3 give the same KPI values as Python: COUNT 341, MEDIAN {{K:median}}, COUNTIF {{K:n40}} and CORREL {{K:r}}. Exporting from code keeps one source of truth: if the data change, rerun the script and refresh Calc.
<!--/EXPLAIN-->

## 3. The no-code version in LibreOffice Calc

The manual (Section 7) gives the menu steps. This report does not paste a Calc screenshot, because LibreOffice was not run when this report was built; the numbers it must reproduce are the ones above: 341 districts, median {{K:median}}%, {{K:n40}} districts with 40% or more, CORREL {{K:r}}, and a linear trend line with slope {{K:slope}} and intercept {{K:intercept}} (R² = r² = 0.31). Check your Calc dashboard against these numbers.

## 4. The optional Streamlit version (not run here)

Streamlit is open source but **not installed** on the lab PCs, so `code/optional_streamlit_dashboard.py` was **not run**. It is checked only for correct Python syntax. It reads `outputs/districts_wide_for_calc.csv` and shows a state filter, four KPI tiles (`st.metric`), a bar chart, the scatter and the ranked table. With all states selected its KPI tiles should show the same four numbers as the matplotlib dashboard.

```python
k1, k2, k3, k4 = st.columns(4)
k1.metric("Districts", len(d))
k2.metric("Median stunting", f"{d['stunted_pct'].median():.1f}%")
k3.metric("Districts with 40%+ stunted", int((d["stunted_pct"] >= 40).sum()))
k4.metric("r: women's schooling vs stunting", f"{d['women_school10_pct'].corr(d['stunted_pct']):.2f}")
```

## 5. Answers to the checkpoints

1. The number is short and unique; the text is long, contains footnote numbers and special characters such as "<" and "≥", and some wordings appear twice (indicators 86–91 are the same blood-sugar wording for women and for men). A typo in the text silently selects nothing.
2. "Aurangabad" is a district in both Bihar and Maharashtra; with District alone the pivot would average two different districts into one row.
3. No. They are the best estimates available. Keep them, flag them (a 0/1 column), and do not build a headline on a single flagged district; show results with and without them if they matter.
4. Most districts are high, with a longer tail towards low values: the mean (65.2%) is below the median (67.9%).
5. The box plot shows Q1, the median and Q3 directly. For a district collector: the histogram or box plot with a line at the district's own value, because the question is "where do we stand?".
6. A few very high values stretch the normal axis; on a log axis equal distances are equal ratios, so the bulk of districts spreads out. No value changes, only the axis.
7. Across districts, 10 percentage points more women with 10+ years of schooling go with about {{K:slope10}} percentage points of stunting on average.
8. It claims a cause from a correlation between district averages. Districts with more schooling are also richer, more urban, with better sanitation, clean fuel and health services, and they are in different states; any of these could explain part of the pattern.
9. Women's schooling (r = −0.55). Clean fuel and child anaemia are almost unrelated (r = 0.02).
10. Almost nothing: a box of two values is just those two values. Show the dots and the number of districts, or drop states with fewer than about 5 districts from box plots and list them in a note.
11. No reversal: the within-state r is still negative ({{K:r_within}}). But it is weaker than the overall {{K:r}} and the between-state {{K:r_between}}, so part of the overall association reflects differences between states.
12. For example: "NFHS-5 districts where more women finished ten years of school have less child stunting, but richer, better-served districts have both."
13. Where a nutrition drive should start. The ranked table and the red KPI tile ({{K:n40}} districts at 40%+) answer it fastest; the state bars say which states hold them.
14. Colour is for meaning: blue marks states above the median district, grey is context. 21 colours would make the reader look for a meaning in each colour and hide the one comparison that matters.
15. The CSV is already clean and wide (one row per district, 'not shown' handled, short column names), so Calc formulas are simple and give the same numbers as Python. Pivoting 35,464 rows by hand in Calc invites mistakes and cannot be rerun.

## 6. Common errors

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `FileNotFoundError: ... nfhs5_districts_long.csv` | Notebook opened outside the `code` folder | Open Jupyter in `code/`, or set `DATA` to the full path of `data/` |
| `ModuleNotFoundError: No module named 'seaborn'` | seaborn not installed | `pip install seaborn` (it is in Anaconda) |
| The pivot has 340 rows | Index was District only | Use `index=["State", "District"]` |
| `ValueError` in `np.log` or a log histogram with an empty bar at the left | A zero or missing value | Use `.dropna()` first; a log axis needs values above 0 |
| Dashboard labels overlap or are cut off | Figure too small or margins too tight | Keep `figsize=(16, 9)`, adjust `left=` in `add_gridspec`, shorten long state names |
| The chart is blank in Jupyter | `matplotlib.use("Agg")` sends charts to files | Delete that line in Jupyter, or open the PNG in `outputs/` |
| Calc formula shows `Err:508` or `Err:501` | Wrong argument separator | Use `;` (or `,` if your locale uses it) between arguments |
