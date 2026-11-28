# Lab L1 report: exploring NFHS-5 district data and building a one-page dashboard

Week 4 · Tuesday · Lab L1 solution manual · every output below is pasted from a real run

## 1. What this report contains

This is the worked solution of Lab L1. Every step shows the code, the **real output** of running it on `data/nfhs5_districts_long.csv`, and what the output means for an economist. The data are **real**: NFHS-5 (2019–21) district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0, **Phase 1 districts only** (341 districts in 21 states and UTs). The run used pandas 3, seaborn 0.13 and matplotlib 3.11.

Summary of the run: across 341 districts, median stunting is 33.8% and 80 districts have 40% or more of children under five stunted. Women's schooling and stunting have r = -0.55 across all districts, -0.65 between state averages and -0.42 within states. These are **associations between district averages**; nothing in this lab shows what causes stunting.

## 2. Step by step

### Step 1. Set up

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

```text
pandas 3.1.1 | seaborn 0.13.2 | matplotlib 3.11.2
```

<!--EXPLAIN L1:1-->
The three colours are a design decision taken once, at the top: **blue** for the thing the reader should look at, **grey** for context, **red** for reference lines and warnings. Every chart in the lab uses the same three, so the dashboard looks like one piece. `SOURCE` is the attribution line that the CC BY 4.0 licence asks for; it goes under every chart.
<!--/EXPLAIN-->

### Step 2. Load the long file and choose six indicators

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

```text
Rows and columns: (35464, 8)
stunted_pct          <- 73. Children under 5 years who are stunted (height-for-age)18 (%)
women_school10_pct   <- 15. Women with 10 or more years of schooling (%)
clean_fuel_pct       <- 10. Households using clean fuel for cooking3 (%)
sanitation_pct       <- 9. Population living in households that use an improved sanitation facility2 (%)
child_anaemia_pct    <- 81. Children age 6-59 months who are anaemic (<11.0 g/dl)22 (%)
oop_delivery_rs      <- 39. Average out-of-pocket expenditure per delivery in a public health facility (Rs.)
```

<!--EXPLAIN L1:2-->
The file has 35,464 rows: 341 districts × 104 indicators. Printing the full wording is the most important part of this step: "stunted (height-for-age)" is low height for a child's age, a sign of long-term under-nutrition; "anaemic (<11.0 g/dl)" is a haemoglobin cut-off for children aged 6–59 months; the out-of-pocket indicator is in **rupees per delivery** in a public facility, not a percentage. The numbers glued to some words (18, 22, 3) are footnote numbers in the fact sheets, not part of the value.
<!--/EXPLAIN-->

### Step 3. Treat "not shown" values as missing, then pivot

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

```text
NFHS-5-note
NaN                                                              2032
Based on 25-49 unweighted cases                                    13
Percentage not shown; based on fewer than 25 unweighted cases       1
Values with 'not shown' that still carry a number: 0
Values based on only 25-49 cases (use with caution): {'oop_delivery_rs': 13}
Wide table: (341, 8)
Missing values per column:
State                 0
District              0
stunted_pct           0
women_school10_pct    0
clean_fuel_pct        0
sanitation_pct        0
child_anaemia_pct     0
oop_delivery_rs       1
                 District  stunted_pct  women_school10_pct  oop_delivery_rs
0                 Nicobar         21.6                53.5           2278.0
1  North & Middle Andaman         27.0                41.0           1904.0
2           South Andaman         21.1                57.5           3460.0
3               Anantapur         36.0                31.3           2682.0
4                Chittoor         27.1                40.3           2533.0
```

<!--EXPLAIN L1:3-->
For these six indicators only out-of-pocket spending has notes: 13 districts rest on 25–49 births (use with caution) and one value is "not shown" (fewer than 25 births). That value is already blank in the file, so the check prints 0, and the wide table has one missing value in `oop_delivery_rs`. The other five indicators are complete for all 341 districts. The index is (State, District) because "Aurangabad" is a district in both Bihar and Maharashtra.
<!--/EXPLAIN-->

### Step 4. Summary statistics, with skewness

```python
num_cols = list(IND.values())
summary = df[num_cols].describe().T
summary["skew"] = df[num_cols].skew()
summary = summary[["count", "mean", "50%", "std", "min", "max", "skew"]].rename(columns={"50%": "median"}).round(2)
print(summary.to_string())
summary.to_csv(os.path.join(OUT, "summary_statistics.csv"))
```

```text
                    count     mean  median      std    min      max  skew
stunted_pct         341.0    34.15    33.8     8.17   15.5     59.0  0.21
women_school10_pct  341.0    40.94    40.3    14.77   13.9     85.8  0.68
clean_fuel_pct      341.0    59.86    61.3    23.87    8.6     99.5 -0.16
sanitation_pct      341.0    72.75    74.7    15.10   29.2     99.9 -0.50
child_anaemia_pct   341.0    65.23    67.9    13.62   28.0     95.5 -0.73
oop_delivery_rs     340.0  4213.95  3671.0  2590.24  502.0  18578.0  1.84
```

<!--EXPLAIN L1:4-->
Read the table column by column. Stunting runs from 15.5% to 59.0%: in the worst district almost three in five children are stunted. Its mean and median are close and its skewness is 0.21, so the distribution is nearly symmetric. Out-of-pocket spending is different: the mean (Rs 4,214) is well above the median (Rs 3,671) and the skewness is 1.84, the sign of a long right tail. Child anaemia has a negative skew: most districts are high (median 67.9%) with a tail of lower values.
<!--/EXPLAIN-->

### Step 5. Chart 1: the distribution of stunting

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

```text
Q1 = 28.3, median = 33.8, Q3 = 39.6, IQR = 11.3, skew = 0.21
Saved chart1_stunting_distribution.png
```

![](outputs/chart1_stunting_distribution.png)

<!--EXPLAIN L1:5-->
Three views of the same 341 numbers. The **histogram** shows counts per 20 bins; the **density** smooths it into one curve, which is easier to compare across groups but hides the bin counts; the **box plot** shows the median 33.8%, the quartiles 28.3% and 39.6% (IQR 11.3 points) and the few districts beyond the whiskers. For a district collector the box plot with a marked district, or the histogram with a line at the district's value, answers "are we worse than most?" fastest.
<!--/EXPLAIN-->

### Step 6. Chart 2: a right-skewed money variable on a log scale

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

```text
Districts with a value: 340 | mean Rs 4,214 | median Rs 3,671 | max Rs 18,578
Highest five:
  State    District  oop_delivery_rs
Manipur Imphal East          18578.0
Manipur   Bishnupur          16362.0
Manipur Imphal West          14173.0
Manipur      Ukhrul          13190.0
Manipur     Thoubal          13144.0
Saved chart2_oop_log_scale.png
```

![](outputs/chart2_oop_log_scale.png)

<!--EXPLAIN L1:6-->
On the normal scale most districts are squeezed into the left third of the axis because the five most expensive districts, all in Manipur, report Rs 13,144 to Rs 18,578 per delivery. On the log scale equal distances mean equal **ratios** (Rs 1,000 to Rs 2,000 is as wide as Rs 5,000 to Rs 10,000), the skewness falls from 1.84 to -0.25, and the shape of the middle becomes visible. The log changes the **axis**, not the data: every district keeps its value. The Manipur cluster is a finding to check, not an error to delete: it may reflect real prices, few deliveries in public facilities, or estimates based on few cases.
<!--/EXPLAIN-->

### Step 7. Chart 3: scatter with a regression line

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

```text
r = -0.554 | line: stunted = 46.70 + (-0.307) x schooling
Each 10 percentage points more schooling goes with a change of -3.1 points in stunting
Saved chart3_scatter_school_stunting.png
```

![](outputs/chart3_scatter_school_stunting.png)

<!--EXPLAIN L1:7-->
r = -0.55: a moderate negative association. The fitted line is stunted = 46.7 + (-0.307) × schooling, so a district with 10 percentage points more women with 10+ years of schooling has, **on average**, -3.1 points of stunting. That is a description of districts, not a policy effect: districts with more schooled women are also richer, more urban, better served by sanitation and health services, and they differ by state. The title says "association" on purpose. Notice also the wide scatter around the line: at 30% schooling, stunting runs from below 20% to above 50%.
<!--/EXPLAIN-->

### Step 8. Chart 4: correlation heatmap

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

```text
                    stunted_pct  women_school10_pct  clean_fuel_pct  sanitation_pct  child_anaemia_pct  oop_delivery_rs
stunted_pct                1.00               -0.55           -0.43           -0.49               0.35            -0.39
women_school10_pct        -0.55                1.00            0.58            0.55              -0.39             0.22
clean_fuel_pct            -0.43                0.58            1.00            0.39               0.02             0.06
sanitation_pct            -0.49                0.55            0.39            1.00              -0.51             0.18
child_anaemia_pct          0.35               -0.39            0.02           -0.51               1.00            -0.38
oop_delivery_rs           -0.39                0.22            0.06            0.18              -0.38             1.00
Saved chart4_correlation_heatmap.png
```

![](outputs/chart4_correlation_heatmap.png)

<!--EXPLAIN L1:8-->
Stunting is most strongly correlated with women's schooling (−0.55), then sanitation (−0.49), clean fuel (−0.43) and out-of-pocket spending (−0.39), and positively with child anaemia (0.35). Clean fuel and child anaemia are almost unrelated (0.02). The predictors are also correlated with **each other** (schooling and clean fuel 0.58, schooling and sanitation 0.55): this is why a single scatter cannot tell you which one matters. The negative correlation with out-of-pocket spending is a warning against reading correlations as effects: higher spending per delivery does not reduce stunting; richer districts both pay more and have less stunting.
<!--/EXPLAIN-->

### Step 9. Chart 5: group comparison by state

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

```text
                   districts  median  mean   min   max
state_short                                           
Bihar                     38    42.7  42.6  34.2  54.2
Meghalaya                 11    42.5  43.0  29.8  59.0
Gujarat                   33    37.8  38.7  18.2  55.3
Assam                     33    37.2  35.7  22.6  48.5
Maharashtra               36    35.9  35.1  20.2  45.8
Nagaland                  11    34.1  33.2  26.3  44.0
DNH & Daman Diu            3    33.9  35.4  30.0  42.4
Karnataka                 30    32.5  34.6  15.6  57.6
Telangana                 31    32.5  33.2  22.2  49.7
West Bengal               20    32.2  33.2  25.8  44.8
Tripura                    8    31.0  33.0  22.7  47.0
Ladakh                     2    30.4  30.4  24.3  36.5
Himachal Pradesh          12    30.0  31.6  24.7  42.6
Andhra Pradesh            13    29.8  30.4  19.7  50.5
Mizoram                    8    28.8  30.5  25.3  43.8
Manipur                    9    27.1  24.6  15.5  34.0
Goa                        2    26.2  26.2  24.2  28.3
Jammu & Kashmir           20    25.8  26.2  17.7  37.3
Sikkim                     4    25.0  24.9  17.8  31.8
Kerala                    14    22.4  23.3  15.5  31.3
Andaman & Nicobar          3    21.6  23.2  21.1  27.0
Saved chart5_stunting_by_state.png
```

![](outputs/chart5_stunting_by_state.png)

<!--EXPLAIN L1:9-->
State medians run from 42.7% (Bihar) to 21.6% (Andaman & Nicobar). Bihar's whole box lies to the right of the all-district median: even its best district (34.2%) is above the median district. Karnataka has the widest range (15.6% to 57.6%), so a state average would hide its worst districts. Several "states" have two to four districts (Goa, Ladakh, Sikkim, Andaman & Nicobar, DNH & Daman Diu): their boxes look solid but rest on very few points, which is why the dots are drawn and the table shows the number of districts.
<!--/EXPLAIN-->

### Step 10. Does the pattern hold inside states?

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

```text
          state  districts  r_school_stunting
      Karnataka         30              -0.62
    Maharashtra         36              -0.53
          Assam         33              -0.50
          Bihar         38              -0.45
      Telangana         31              -0.42
    West Bengal         20              -0.22
        Gujarat         33              -0.19
Jammu & Kashmir         20               0.13
All districts r = -0.55 | between states (21 state means) r = -0.65 | within states (state means removed) r = -0.42
```

<!--EXPLAIN L1:10-->
No reversal, so no Simpson's paradox: inside seven of the eight states with 20 or more districts, districts with more schooled women still have less stunting (Karnataka −0.62, Maharashtra −0.53). But the link is **weaker within states** (r = -0.42) than **between state averages** (r = -0.65), and in Jammu & Kashmir it is slightly positive (0.13). Part of the overall −0.55 is a difference between states, which also differ in income, diet, altitude and health systems. A model in Week 8 should include state, or the pattern will be over-read.
<!--/EXPLAIN-->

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

```text
Districts with 40% or more stunted, by state: {'Bihar': 27, 'Gujarat': 11, 'Assam': 9, 'Karnataka': 7}
1. Child stunting is high and varies widely: across 341 Phase 1 districts the median is 33.8% (middle half 28.3% to 39.6%), and 80 districts have 40% or more of children under five stunted; 27 of them are in Bihar and 11 in Gujarat.
2. Districts where more women have 10 or more years of schooling have less stunting (r = -0.55; 10 points more schooling goes with 3.1 points less stunting). This is an association between district averages, not proof that schooling causes better nutrition: income, sanitation and health services move together.
3. Where a district is matters: the state median runs from 42.7% (Bihar) to 21.6% (Andaman & Nicobar). The schooling-stunting link is weaker inside states (r = -0.42) than across all districts, so part of the overall pattern is a difference between states.
```

<!--EXPLAIN L1:11-->
Each finding has a number, a comparison and a limit. Finding 1 describes the distribution and where the high-stunting districts are. Finding 2 uses the words "go with" and "association" and names why it is not causal. Finding 3 compares groups and connects to Step 10. The numbers are written by the code from the analysis, so they cannot drift from the charts.
<!--/EXPLAIN-->

### Step 12. The one-page dashboard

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

```text
              District    state_short  stunted_pct  women_school10_pct
      West Khasi Hills      Meghalaya         59.0                16.4
                Yadgir      Karnataka         57.6                26.4
                 Dahod        Gujarat         55.3                23.1
             Sitamarhi          Bihar         54.2                19.2
            Sheikhpura          Bihar         53.6                28.3
South West Khasi Hills      Meghalaya         51.4                23.4
               Kurnool Andhra Pradesh         50.5                33.4
                 Patan        Gujarat         50.5                22.6
                Araria          Bihar         49.9                16.8
    East Jaintia Hills      Meghalaya         49.8                23.0
Saved dashboard_nfhs5_stunting.png and dashboard_nfhs5_stunting.pdf
```

![](outputs/dashboard_nfhs5_stunting.png)

<!--EXPLAIN L1:12-->
One dashboard, one decision: *where should a nutrition drive start?* The **title** asks it and the **subtitle** answers it (80 districts at 40% or more; 27 in Bihar, 11 in Gujarat). The **KPI tiles** give the four numbers a manager reads first; the one in red is the call to action. The **bar chart** colours only states above the median district in blue; the rest are grey context. The **scatter** and the **distribution** support the story; the **ranked table** names the ten districts to visit. The source line and "survey estimates with sampling error" stay on the page, because a dashboard is often seen without its report.
<!--/EXPLAIN-->

### Step 13. Export tables for LibreOffice Calc

```python
df.drop(columns="state_short").round(2).to_csv(os.path.join(OUT, "districts_wide_for_calc.csv"), index=False)
calc_states = df.groupby("State").agg(districts=("District", "size"), mean_stunted=("stunted_pct", "mean"),
                                      mean_women_school10=("women_school10_pct", "mean"), mean_sanitation=("sanitation_pct", "mean")).round(1)
calc_states.sort_values("mean_stunted", ascending=False).to_csv(os.path.join(OUT, "states_for_calc.csv"))
for f in sorted(os.listdir(OUT)):
    print(f"{f:40s} {os.path.getsize(os.path.join(OUT, f)) / 1024:7.1f} KB")
```

```text
chart1_stunting_distribution.png            87.0 KB
chart2_oop_log_scale.png                    64.3 KB
chart3_scatter_school_stunting.png         101.3 KB
chart4_correlation_heatmap.png             106.0 KB
chart5_stunting_by_state.png               104.3 KB
correlation_matrix.csv                       0.4 KB
dashboard_nfhs5_stunting.pdf                52.9 KB
dashboard_nfhs5_stunting.png               192.5 KB
districts_wide_for_calc.csv                 17.8 KB
key_numbers.json                             1.2 KB
states_for_calc.csv                          0.7 KB
stunting_by_state.csv                        0.7 KB
summary_statistics.csv                       0.4 KB
three_findings.txt                           0.8 KB
top10_stunting_districts.csv                 0.4 KB
within_state_correlations.csv                0.2 KB
```

<!--EXPLAIN L1:13-->
Two tidy CSV files: one row per district (341 rows) and one row per state (21 rows). In Calc they open directly, and the formulas of Section 3 give the same KPI values as Python: COUNT 341, MEDIAN 33.8, COUNTIF 80 and CORREL -0.55. Exporting from code keeps one source of truth: if the data change, rerun the script and refresh Calc.
<!--/EXPLAIN-->

## 3. The no-code version in LibreOffice Calc

The manual (Section 7) gives the menu steps. This report does not paste a Calc screenshot, because LibreOffice was not run when this report was built; the numbers it must reproduce are the ones above: 341 districts, median 33.8%, 80 districts with 40% or more, CORREL -0.55, and a linear trend line with slope -0.307 and intercept 46.7 (R² = r² = 0.31). Check your Calc dashboard against these numbers.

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
7. Across districts, 10 percentage points more women with 10+ years of schooling go with about -3.1 percentage points of stunting on average.
8. It claims a cause from a correlation between district averages. Districts with more schooling are also richer, more urban, with better sanitation, clean fuel and health services, and they are in different states; any of these could explain part of the pattern.
9. Women's schooling (r = −0.55). Clean fuel and child anaemia are almost unrelated (r = 0.02).
10. Almost nothing: a box of two values is just those two values. Show the dots and the number of districts, or drop states with fewer than about 5 districts from box plots and list them in a note.
11. No reversal: the within-state r is still negative (-0.42). But it is weaker than the overall -0.55 and the between-state -0.65, so part of the overall association reflects differences between states.
12. For example: "NFHS-5 districts where more women finished ten years of school have less child stunting, but richer, better-served districts have both."
13. Where a nutrition drive should start. The ranked table and the red KPI tile (80 districts at 40%+) answer it fastest; the state bars say which states hold them.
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
