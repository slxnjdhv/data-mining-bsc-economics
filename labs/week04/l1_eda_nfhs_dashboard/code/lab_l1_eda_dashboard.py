# Week 4 · Lab L1 (guided): exploratory data analysis and a one-page dashboard on REAL NFHS-5 district data.
# Data : ../data/nfhs5_districts_long.csv, NFHS-5 (2019-21) district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan,
#        CC BY 4.0. PHASE 1 DISTRICTS ONLY: 341 districts in 21 states and UTs (see ../data/nfhs5_SOURCE.md).
# Run the whole file:  python lab_l1_eda_dashboard.py      Or paste one "Step" cell at a time into Jupyter.
# Every chart and table is saved in ../outputs.

# %% Step 1: Set up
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

# %% Step 2: Load the long file and choose six indicators
long = pd.read_csv(os.path.join(DATA, "nfhs5_districts_long.csv"))
print("Rows and columns:", long.shape)
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)   # the indicator number at the start of the text
IND = {73: "stunted_pct", 15: "women_school10_pct", 10: "clean_fuel_pct",
       9: "sanitation_pct", 81: "child_anaemia_pct", 39: "oop_delivery_rs"}
chosen = long[long["num"].isin(IND)]
for k, name in IND.items():
    print(f"{name:20s} <- {chosen.loc[chosen['num'] == k, 'Indicator'].iloc[0]}")

# %% Step 3: Treat 'not shown' values as missing, then pivot to one row per district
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

# %% Step 4: Summary statistics, with skewness
num_cols = list(IND.values())
summary = df[num_cols].describe().T
summary["skew"] = df[num_cols].skew()
summary = summary[["count", "mean", "50%", "std", "min", "max", "skew"]].rename(columns={"50%": "median"}).round(2)
print(summary.to_string())
summary.to_csv(os.path.join(OUT, "summary_statistics.csv"))

# %% Step 5: Chart 1 · the distribution of stunting three ways: histogram, density, box plot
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

# %% Step 6: Chart 2 · a right-skewed money variable on a normal and a log scale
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

# %% Step 7: Chart 3 · scatter with a regression line: women's schooling and stunting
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

# %% Step 8: Chart 4 · correlation heatmap of all six indicators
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

# %% Step 9: Chart 5 · group comparison: stunting by state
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

# %% Step 10: Does the pattern hold inside states? (a check for a Simpson-type reversal)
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

# %% Step 11: Three written findings, with the numbers taken from the analysis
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

# %% Step 12: The one-page dashboard (16:9) in matplotlib: KPI tiles, state bars, scatter, distribution, ranked table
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

# %% Step 13: Export tidy tables for the LibreOffice Calc version of the dashboard
df.drop(columns="state_short").round(2).to_csv(os.path.join(OUT, "districts_wide_for_calc.csv"), index=False)
calc_states = df.groupby("State").agg(districts=("District", "size"), mean_stunted=("stunted_pct", "mean"),
                                      mean_women_school10=("women_school10_pct", "mean"), mean_sanitation=("sanitation_pct", "mean")).round(1)
calc_states.sort_values("mean_stunted", ascending=False).to_csv(os.path.join(OUT, "states_for_calc.csv"))
for f in sorted(os.listdir(OUT)):
    print(f"{f:40s} {os.path.getsize(os.path.join(OUT, f)) / 1024:7.1f} KB")
