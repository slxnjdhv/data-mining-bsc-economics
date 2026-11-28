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

```python
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # draw charts to files; in Jupyter you may delete this line
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore", category=matplotlib.MatplotlibDeprecationWarning)  # seaborn 0.13 + matplotlib 3.11 notice; harmless

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)
sns.set_theme(style="whitegrid", font_scale=0.95)
BLUE, GREY, RED = "#2747a8", "#b8c2cc", "#b42318"      # one accent colour, grey for context, red for warnings
SOURCE = "Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only."
print("pandas", pd.__version__, "| seaborn", sns.__version__, "| matplotlib", matplotlib.__version__)
```

### Step 2. Load the long file and choose six indicators

`str.extract(r"^(\d+)\.")` takes the number at the start of the indicator text (for "73. Children under 5…" it gives 73), so you can pick indicators by number instead of typing long names.

```python
long = pd.read_csv(os.path.join(DATA, "nfhs5_districts_long.csv"))
print("Rows and columns:", long.shape)
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)   # the indicator number at the start of the text
IND = {73: "stunted_pct", 15: "women_school10_pct", 10: "clean_fuel_pct",
       9: "sanitation_pct", 81: "child_anaemia_pct", 39: "oop_delivery_rs"}
chosen = long[long["num"].isin(IND)]
for k, name in IND.items():
    print(f"{name:20s} <- {chosen.loc[chosen['num'] == k, 'Indicator'].iloc[0]}")
```

**Look for:** 35,464 rows; the full wording of the six indicators. Read it: "stunted (height-for-age)" and "anaemic (<11.0 g/dl)" tell you exactly what is measured.

**Checkpoint 1.** Why is it safer to select indicators by their number than by copying their text?

### Step 3. Treat "not shown" values as missing, then pivot to one row per district

`mask(condition)` replaces a value with `NaN` where the condition is true. `pivot_table` turns the long file into a **wide** table: one row per (State, District), one column per indicator.

```python
print(chosen["NFHS-5-note"].value_counts(dropna=False).to_string())
not_shown = chosen["NFHS-5-note"].fillna("").str.startswith("Percentage not shown")
print("Values with 'not shown' that still carry a number:", int((not_shown & chosen["NFHS-5"].notna()).sum()))
chosen = chosen.assign(value=chosen["NFHS-5"].mask(not_shown))      # mask(): set to NaN where the condition is True
caution = chosen[chosen["NFHS-5-note"].fillna("").str.startswith("Based on 25-49")].groupby("num").size()
print("Values based on only 25-49 cases (use with caution):", {IND[k]: int(v) for k, v in caution.items()})
df = chosen.pivot_table(index=["State", "District"], columns="num", values="value").rename(columns=IND)[list(IND.values())]
df = df.reset_index()
df.columns.name = None
print("Wide table:", df.shape)
print("Missing values per column:")
print(df.isna().sum().to_string())
print(df[["District", "stunted_pct", "women_school10_pct", "oop_delivery_rs"]].head(5).to_string())   # four columns fit the screen
```

**Look for:** how many values carry each note; the shape of the wide table (341 rows); which column has a missing value.

**Checkpoint 2.** Why must the index of the pivot be State *and* District, not District alone?

**Checkpoint 3.** 13 values of out-of-pocket spending rest on only 25–49 cases. Should you delete them? What would you do instead?

### Step 4. Summary statistics, with skewness

```python
num_cols = list(IND.values())
summary = df[num_cols].describe().T
summary["skew"] = df[num_cols].skew()
summary = summary[["count", "mean", "50%", "std", "min", "max", "skew"]].rename(columns={"50%": "median"}).round(2)
print(summary.to_string())
summary.to_csv(os.path.join(OUT, "summary_statistics.csv"))
```

**Look for:** the mean and the median of each column, and the skewness. Which variable has a mean far above its median?

**Checkpoint 4.** Child anaemia has a negative skew. What does that say about its shape?

### Step 5. Chart 1: the distribution of stunting, three ways

```python
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
sns.histplot(df["stunted_pct"], bins=20, color=BLUE, ax=ax[0])
ax[0].set_title("Histogram (20 bins)")
sns.kdeplot(df["stunted_pct"], color=BLUE, fill=True, ax=ax[1])
ax[1].set_title("Density (smoothed histogram)")
sns.boxplot(x=df["stunted_pct"], color=GREY, ax=ax[2])
ax[2].set_title("Box plot (median, quartiles, outliers)")
med = df["stunted_pct"].median()
for a in ax[:2]:
    a.axvline(med, color=RED, ls="--", lw=1.2)
    a.set_xlabel("children under 5 who are stunted (%)")
ax[2].set_xlabel("children under 5 who are stunted (%)")
fig.suptitle(f"Stunting across {len(df)} districts: median {med:.1f}%, from {df['stunted_pct'].min():.1f}% to {df['stunted_pct'].max():.1f}%", x=0.01, ha="left")
fig.text(0.01, -0.02, SOURCE, fontsize=7.5, color="#4b5b66")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart1_stunting_distribution.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
q1, q3 = df["stunted_pct"].quantile([.25, .75])
print(f"Q1 = {q1:.1f}, median = {med:.1f}, Q3 = {q3:.1f}, IQR = {q3 - q1:.1f}, skew = {df['stunted_pct'].skew():.2f}")
print("Saved chart1_stunting_distribution.png")
```

Open `outputs/chart1_stunting_distribution.png`.

**Checkpoint 5.** Which of the three panels shows the quartiles directly? Which one would you show to a district collector, and why?

### Step 6. Chart 2: a right-skewed money variable on a normal and a log scale

`log_scale=True` draws the histogram on a logarithmic axis; the values themselves do not change.

```python
oop = df["oop_delivery_rs"].dropna()
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
sns.histplot(oop, bins=25, color=BLUE, ax=ax[0])
ax[0].set_title(f"Normal scale: long right tail (skew {oop.skew():.2f})")
ax[0].set_xlabel("out-of-pocket spending per delivery, public facility (Rs)")
sns.histplot(oop, bins=25, log_scale=True, color=BLUE, ax=ax[1])
ax[1].set_title(f"Log scale: close to symmetric (skew of log {np.log(oop).skew():.2f})")
ax[1].set_xlabel("same variable, log scale (Rs)")
for a in ax:
    a.axvline(oop.median(), color=RED, ls="--", lw=1.2)
fig.text(0.01, -0.02, SOURCE, fontsize=7.5, color="#4b5b66")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart2_oop_log_scale.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print(f"Districts with a value: {len(oop)} | mean Rs {oop.mean():,.0f} | median Rs {oop.median():,.0f} | max Rs {oop.max():,.0f}")
print("Highest five:")
print(df.nlargest(5, "oop_delivery_rs")[["State", "District", "oop_delivery_rs"]].to_string(index=False))
print("Saved chart2_oop_log_scale.png")
```

**Look for:** the skewness before and after; which state the five most expensive districts are in.

**Checkpoint 6.** Why does the log scale make this chart easier to read? Does it change any district's value?

### Step 7. Chart 3: scatter with a regression line

`sns.regplot` draws the points and the least-squares line with a shaded 95% confidence band. `np.polyfit(x, y, 1)` returns the slope and intercept of the same line.

```python
x, y = df["women_school10_pct"], df["stunted_pct"]
r = x.corr(y)
slope, intercept = np.polyfit(x, y, 1)            # least-squares line y = intercept + slope * x
fig, ax = plt.subplots(figsize=(6.5, 4.4))
sns.regplot(x=x, y=y, ax=ax, color=BLUE, scatter_kws={"s": 14, "alpha": 0.55}, line_kws={"color": RED})
ax.set_xlabel("women with 10 or more years of schooling (%)")
ax.set_ylabel("children under 5 who are stunted (%)")
ax.set_title(f"More schooling for women goes with less stunting (r = {r:.2f})\nan association across districts, not proof of cause", loc="left", fontsize=10.5)
fig.text(0.01, -0.03, SOURCE, fontsize=7, color="#4b5b66")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart3_scatter_school_stunting.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print(f"r = {r:.3f} | line: stunted = {intercept:.2f} + ({slope:.3f}) x schooling")
print(f"Each 10 percentage points more schooling goes with a change of {10 * slope:.1f} points in stunting")
print("Saved chart3_scatter_school_stunting.png")
```

**Look for:** r, the slope, and the title of the chart: it says "association".

**Checkpoint 7.** Interpret the slope in one sentence, with units.

**Checkpoint 8.** A newspaper writes "Educating women cuts child stunting by 3 points per 10 points of schooling." What is wrong with that headline? Name two other things that differ between districts with high and low schooling.

### Step 8. Chart 4: correlation heatmap

`annot=True` writes each r in its cell; `cmap="RdBu_r"` colours negative correlations blue and positive ones red, with white at zero.

```python
corr = df[num_cols].corr().round(2)
print(corr.to_string())
corr.to_csv(os.path.join(OUT, "correlation_matrix.csv"))
fig, ax = plt.subplots(figsize=(7, 5.6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, square=True, cbar_kws={"shrink": .7}, ax=ax)
ax.set_title("Correlations between six district indicators (Pearson r)", loc="left")
fig.text(0.01, -0.02, SOURCE, fontsize=7, color="#4b5b66")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart4_correlation_heatmap.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved chart4_correlation_heatmap.png")
```

**Checkpoint 9.** Which indicator is most strongly correlated with stunting? Which pair is almost unrelated?

### Step 9. Chart 5: group comparison by state

`groupby("state_short")` makes one group per state; `.agg(...)` computes several statistics at once. The box plot is ordered by the state median, and each dot is a district.

```python
SHORT = {"Andaman and Nicobar Island": "Andaman & Nicobar", "Dadra & Nagar Haveli and Daman & Diu": "DNH & Daman Diu",
         "Jammu and Kashmir": "Jammu & Kashmir"}
df["state_short"] = df["State"].replace(SHORT)
states = (df.groupby("state_short")["stunted_pct"].agg(districts="size", median="median", mean="mean", min="min", max="max")
          .round(1).sort_values("median", ascending=False))
print(states.to_string())
states.to_csv(os.path.join(OUT, "stunting_by_state.csv"))
fig, ax = plt.subplots(figsize=(8, 6.4))
sns.boxplot(data=df, y="state_short", x="stunted_pct", order=states.index, color=GREY, fliersize=2, ax=ax)
sns.stripplot(data=df, y="state_short", x="stunted_pct", order=states.index, color=BLUE, size=2.5, alpha=.6, ax=ax)
ax.axvline(df["stunted_pct"].median(), color=RED, ls="--", lw=1.2)
ax.set_xlabel("children under 5 who are stunted (%) · red line: median of all districts")
ax.set_ylabel("")
ax.set_title("Stunting by state, ordered by the state median (each dot is a district)", loc="left", fontsize=10.5)
fig.text(0.01, -0.02, SOURCE, fontsize=7, color="#4b5b66")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart5_stunting_by_state.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved chart5_stunting_by_state.png")
```

Open `outputs/chart5_stunting_by_state.png`.

**Checkpoint 10.** Goa and Ladakh each have only two districts. What does a box plot of two values tell you? How should the chart warn the reader?

### Step 10. Does the pattern hold inside states?

A pattern across all districts can come from differences **between** states rather than from what happens **within** a state. Here you compute r inside each large state, and r after removing each state's average (`transform("mean")` gives every district its own state's mean).

```python
big = states[states["districts"] >= 20].index
rows = []
for s in big:
    g = df[df["state_short"] == s]
    rows.append({"state": s, "districts": len(g), "r_school_stunting": round(g["women_school10_pct"].corr(g["stunted_pct"]), 2)})
within = pd.DataFrame(rows).sort_values("r_school_stunting")
print(within.to_string(index=False))
dm = df[["women_school10_pct", "stunted_pct"]] - df.groupby("state_short")[["women_school10_pct", "stunted_pct"]].transform("mean")
r_within = dm["women_school10_pct"].corr(dm["stunted_pct"])
state_means = df.groupby("state_short")[["women_school10_pct", "stunted_pct"]].mean()
r_between = state_means["women_school10_pct"].corr(state_means["stunted_pct"])
print(f"All districts r = {r:.2f} | between states (21 state means) r = {r_between:.2f} | within states (state means removed) r = {r_within:.2f}")
within.to_csv(os.path.join(OUT, "within_state_correlations.csv"), index=False)
```

**Checkpoint 11.** Is there a Simpson's paradox here (does the sign reverse)? What does the difference between the overall r and the within-state r tell you?

### Step 11. Three written findings

```python
top = states.iloc[0]; low = states.iloc[-1]
n40 = int((df["stunted_pct"] >= 40).sum())
by40 = df.loc[df["stunted_pct"] >= 40, "state_short"].value_counts()      # where the 40%+ districts are
print("Districts with 40% or more stunted, by state:", by40.head(4).to_dict())
findings = [
    f"1. Child stunting is high and varies widely: across {len(df)} Phase 1 districts the median is {med:.1f}% "
    f"(middle half {q1:.1f}% to {q3:.1f}%), and {n40} districts have 40% or more of children under five stunted; "
    f"{by40.iloc[0]} of them are in {by40.index[0]} and {by40.iloc[1]} in {by40.index[1]}.",
    f"2. Districts where more women have 10 or more years of schooling have less stunting (r = {r:.2f}; "
    f"10 points more schooling goes with {abs(10 * slope):.1f} points less stunting). This is an association between "
    f"district averages, not proof that schooling causes better nutrition: income, sanitation and health services move together.",
    f"3. Where a district is matters: the state median runs from {top['median']:.1f}% ({states.index[0]}) to "
    f"{low['median']:.1f}% ({states.index[-1]}). The schooling-stunting link is weaker inside states (r = {r_within:.2f}) "
    f"than across all districts, so part of the overall pattern is a difference between states.",
]
print("\n".join(findings))
with open(os.path.join(OUT, "three_findings.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(findings) + "\n")
```

**Checkpoint 12.** Rewrite Finding 2 for a newspaper in 25 words without claiming a cause.

### Step 12. The one-page dashboard

The figure is 16 × 9 inches, a 16:9 page. `add_gridspec(3, 4, ...)` divides it into 3 rows and 4 columns: row 1 holds four **KPI tiles**, the left column a **state bar chart**, the middle the **scatter** and the **distribution**, the right column the **ranked table**. The title asks the decision question and the subtitle gives the **so what**.

```python
fig = plt.figure(figsize=(16, 9))
gs = fig.add_gridspec(3, 4, height_ratios=[0.55, 1.6, 1.6], width_ratios=[1, 1.1, 1.1, 1.45], hspace=0.6, wspace=0.3,
                      left=0.1, right=0.985, top=0.86, bottom=0.1)
fig.text(0.02, 0.955, "Child stunting in NFHS-5 Phase 1 districts: where should a nutrition drive start?", fontsize=19, weight="bold", color="#13202a")
fig.text(0.02, 0.915, f"So what: {n40} districts have 40% or more of children stunted; {by40.iloc[0]} of them are in {by40.index[0]} and "
         f"{by40.iloc[1]} in {by40.index[1]}. Women's schooling and sanitation go with lower stunting (association, not cause).",
         fontsize=11.5, color="#4b5b66")
kpis = [(f"{len(df)}", f"districts · {df['State'].nunique()} states/UTs (Phase 1 only)"),
        (f"{med:.1f}%", "median district: children under 5 stunted"),
        (f"{n40}", "districts with 40% or more stunted"),
        (f"{r:.2f}", "correlation: women's schooling vs stunting")]
for i, (big_txt, small_txt) in enumerate(kpis):
    a = fig.add_subplot(gs[0, i]); a.axis("off")
    a.add_patch(plt.Rectangle((0, 0), 1, 1, transform=a.transAxes, color="#eef2fc", zorder=0))
    a.text(0.05, 0.58, big_txt, fontsize=26, weight="bold", color=RED if i == 2 else BLUE, va="center", transform=a.transAxes)
    a.text(0.05, 0.16, small_txt, fontsize=10.5, color="#4b5b66", transform=a.transAxes)
# state comparison: mean stunting by state, states above the all-district median in blue, others grey
a = fig.add_subplot(gs[1:, 0])
sm = df.groupby("state_short")["stunted_pct"].mean().sort_values()
a.barh(sm.index, sm.values, color=[BLUE if v > med else GREY for v in sm.values])
a.axvline(med, color=RED, ls="--", lw=1)
a.set_title("Mean stunting by state (%)\nblue: above the median district", loc="left", fontsize=11)
a.tick_params(labelsize=8.5)
# scatter with regression line
a = fig.add_subplot(gs[1, 1:3])
sns.regplot(x=x, y=y, ax=a, color=BLUE, scatter_kws={"s": 10, "alpha": .5}, line_kws={"color": RED})
a.set_xlabel("women with 10+ years of schooling (%)"); a.set_ylabel("stunted (%)")
a.set_title(f"Schooling and stunting: r = {r:.2f} (association)", loc="left", fontsize=11)
# distribution
a = fig.add_subplot(gs[2, 1:3])
sns.histplot(df["stunted_pct"], bins=20, color=GREY, ax=a)
a.axvline(40, color=RED, lw=1.5); a.text(40.5, a.get_ylim()[1] * .85, f"40% or more: {n40} districts", color=RED, fontsize=9.5)
a.set_xlabel("children under 5 who are stunted (%)"); a.set_ylabel("districts")
a.set_title("Distribution across districts", loc="left", fontsize=11)
# ranked table: the ten districts with the highest stunting
a = fig.add_subplot(gs[1:, 3]); a.axis("off")
t10 = df.nlargest(10, "stunted_pct")[["District", "state_short", "stunted_pct", "women_school10_pct"]]
cells = [[d, s, f"{v:.1f}", f"{w:.1f}"] for d, s, v, w in t10.itertuples(index=False)]
tb = a.table(cellText=cells, colLabels=["district", "state", "stunted\n%", "women 10+\nyears %"], cellLoc="left", colLoc="left",
             colWidths=[0.39, 0.27, 0.15, 0.19], bbox=[0, 0.22, 1, 0.75])      # bbox: left, bottom, width, height
tb.auto_set_font_size(False); tb.set_fontsize(8.5)
for (i, j), c in tb.get_celld().items():
    c.set_edgecolor("#d3dcdf")
    if i == 0: c.set_facecolor("#f3f5f7"); c.set_text_props(weight="bold")
a.set_title("Ten districts with the highest stunting", loc="left", fontsize=11)
fig.text(0.02, 0.015, SOURCE + " Survey estimates with sampling error.", fontsize=9, color="#4b5b66")
fig.savefig(os.path.join(OUT, "dashboard_nfhs5_stunting.png"), dpi=110)
fig.savefig(os.path.join(OUT, "dashboard_nfhs5_stunting.pdf"))
plt.close(fig)
t10.to_csv(os.path.join(OUT, "top10_stunting_districts.csv"), index=False)
print(t10.to_string(index=False))
print("Saved dashboard_nfhs5_stunting.png and dashboard_nfhs5_stunting.pdf")
```

Open `outputs/dashboard_nfhs5_stunting.png` (and the PDF version).

**Checkpoint 13.** What decision is this dashboard built for? Which element answers it fastest?

**Checkpoint 14.** Why are most bars grey and only some blue? What would a rainbow of 21 colours do to the reader?

### Step 13. Export tables for the LibreOffice Calc version

```python
df.drop(columns="state_short").round(2).to_csv(os.path.join(OUT, "districts_wide_for_calc.csv"), index=False)
calc_states = df.groupby("State").agg(districts=("District", "size"), mean_stunted=("stunted_pct", "mean"),
                                      mean_women_school10=("women_school10_pct", "mean"), mean_sanitation=("sanitation_pct", "mean")).round(1)
calc_states.sort_values("mean_stunted", ascending=False).to_csv(os.path.join(OUT, "states_for_calc.csv"))
for f in sorted(os.listdir(OUT)):
    print(f"{f:40s} {os.path.getsize(os.path.join(OUT, f)) / 1024:7.1f} KB")
```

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
