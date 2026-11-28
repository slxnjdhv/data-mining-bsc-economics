# Week 5 · Studio P3 · Track A (credit risk): data understanding and a one-page dashboard for Milestone M2.
# Input : ../data/german.data and ../data/german.doc, copied from data/uci/german_credit/
#         (UCI Statlog German Credit, Hofmann 1994, CC BY 4.0; 1,000 applicants; amounts in Deutsche Mark)
# Output: ../outputs/trackA_*  (tables as CSV, charts and the dashboard as PNG)
# Run   : python track_a_m2_eda_dashboard.py

# %% Step 1: Load and decode
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DATA = os.path.join(HERE, "..", "data", "german.data")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 120)
NOTE = "Data: UCI Statlog German Credit (Hofmann 1994), CC BY 4.0. 1,000 applicants to one German bank; amounts in Deutsche Mark (DM)."

COLS = ["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "savings", "employment_since",
        "instalment_rate_pct", "personal_status_sex", "other_debtors", "residence_since", "property", "age_years",
        "other_instalment_plans", "housing", "existing_credits", "job", "dependents", "telephone", "foreign_worker", "class"]
g = pd.read_csv(DATA, sep=" ", header=None, names=COLS)
LABELS = {   # code meanings copied from german.doc
    "checking_status": {"A11": "< 0 DM", "A12": "0 to 200 DM", "A13": "200 DM or more", "A14": "no checking account"},
    "credit_history": {"A30": "no credits / all paid duly", "A31": "all paid duly at this bank", "A32": "existing paid duly so far",
                       "A33": "delay in the past", "A34": "critical account / credits elsewhere"},
    "purpose": {"A40": "car (new)", "A41": "car (used)", "A42": "furniture/equipment", "A43": "radio/television", "A44": "domestic appliances",
                "A45": "repairs", "A46": "education", "A48": "retraining", "A49": "business", "A410": "others"},
    "savings": {"A61": "< 100 DM", "A62": "100 to 500 DM", "A63": "500 to 1000 DM", "A64": "1000 DM or more", "A65": "unknown / none"},
    "employment_since": {"A71": "unemployed", "A72": "< 1 year", "A73": "1 to 4 years", "A74": "4 to 7 years", "A75": "7 years or more"},
    "housing": {"A151": "rent", "A152": "own", "A153": "for free"},
}
for col, m in LABELS.items():
    g[col] = g[col].map(m)
g["bad"] = (g["class"] == 2).astype(int)            # german.doc: 1 = good, 2 = bad
print("Rows, columns:", g.shape)
print(g[["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "age_years", "bad"]].head(4).to_string(index=False))

# %% Step 2: Data-quality checks and the target
print("Missing cells:", int(g.isna().sum().sum()), "| duplicate rows:", int(g.duplicated().sum()))
print("Good and bad:", g["bad"].value_counts().rename({0: "good", 1: "bad"}).to_dict(), "| default (bad) rate:", g["bad"].mean())
num = ["duration_months", "credit_amount_dm", "age_years"]
print(g[num].describe().round(0).T[["mean", "min", "25%", "50%", "75%", "max"]].to_string())

# %% Step 3: Good and bad applicants compared on the numeric columns
comp = g.groupby(g["bad"].map({0: "good", 1: "bad"}))[num].median().T
comp.columns.name = None
print("Medians by outcome:")
print(comp.to_string())
comp.to_csv(os.path.join(OUT, "trackA_medians_by_outcome.csv"))

# %% Step 4: Default rate by category, with a 95% confidence interval
def rate_table(col, order=None):
    t = g.groupby(col, observed=True)["bad"].agg(applicants="size", bad="sum", bad_rate="mean")
    se = np.sqrt(t["bad_rate"] * (1 - t["bad_rate"]) / t["applicants"])     # standard error of a proportion
    t["ci_low"], t["ci_high"] = (t["bad_rate"] - 1.96 * se).clip(0), (t["bad_rate"] + 1.96 * se).clip(upper=1)
    t = t.reindex(order) if order else t.sort_values("bad_rate", ascending=False)
    return t.round(3)

ORDER = {"checking_status": ["< 0 DM", "0 to 200 DM", "200 DM or more", "no checking account"],
         "credit_history": ["no credits / all paid duly", "all paid duly at this bank", "existing paid duly so far", "delay in the past", "critical account / credits elsewhere"],
         "savings": ["< 100 DM", "100 to 500 DM", "500 to 1000 DM", "1000 DM or more", "unknown / none"],
         "age_band": ["19 to 25", "26 to 35", "36 to 45", "46 to 75"]}
g["duration_band"] = pd.cut(g["duration_months"], [0, 12, 24, 36, 72], labels=["up to 12", "13 to 24", "25 to 36", "37 to 72"])
g["age_band"] = pd.cut(g["age_years"], [18, 25, 35, 45, 75], labels=["19 to 25", "26 to 35", "36 to 45", "46 to 75"])
TABLES = {}
for col in ["checking_status", "credit_history", "savings", "duration_band", "age_band", "purpose", "housing"]:
    TABLES[col] = rate_table(col, ORDER.get(col))
    TABLES[col].to_csv(os.path.join(OUT, f"trackA_rate_by_{col}.csv"))
for col in ["checking_status", "duration_band", "credit_history"]:
    print(f"\nDefault rate by {col}:")
    print(TABLES[col].to_string())

# %% Step 5: Which columns separate good from bad most? (a first, descriptive screen)
spread = pd.Series({col: TABLES[col]["bad_rate"].max() - TABLES[col]["bad_rate"].min() for col in TABLES}).sort_values(ascending=False)
print("Gap between the highest and lowest default rate across categories (percentage points):")
print((100 * spread).round(1).to_string())

# %% Step 6: EDA charts
C_BAD, C_INK, C_MUTED = "#c1272d", "#1d2328", "#9aa3ab"
def rate_bars(ax, t, title):
    y = np.arange(len(t))[::-1]
    ax.barh(y, 100 * t["bad_rate"], color=C_BAD, alpha=.85, height=.62)
    ax.errorbar(100 * t["bad_rate"], y, xerr=[100 * (t["bad_rate"] - t["ci_low"]), 100 * (t["ci_high"] - t["bad_rate"])],
                fmt="none", ecolor=C_INK, elinewidth=.8, capsize=2)
    ax.axvline(30, color=C_MUTED, ls="--", lw=.9)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{i}  (n={n})" for i, n in zip(t.index, t["applicants"])], fontsize=7.5)
    ax.set_xlim(0, 80)
    ax.set_xlabel("default rate (%), 95% CI; dashed line = 30% overall", fontsize=7.5)
    ax.set_title(title, fontsize=9.5, loc="left")
    ax.tick_params(axis="x", labelsize=7.5)

fig, ax = plt.subplots(2, 2, figsize=(12, 6.4))
rate_bars(ax[0, 0], TABLES["checking_status"], "By checking-account balance")
rate_bars(ax[0, 1], TABLES["duration_band"], "By loan duration (months)")
rate_bars(ax[1, 0], TABLES["credit_history"], "By credit history")
rate_bars(ax[1, 1], TABLES["savings"], "By savings")
fig.text(0.01, 0.01, NOTE, fontsize=6.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.subplots_adjust(left=0.25, wspace=0.7)                  # room for the long category labels
fig.savefig(os.path.join(OUT, "trackA_default_rates.png"), dpi=130)
plt.close(fig)

fig, ax = plt.subplots(1, 3, figsize=(11, 3.3))
for a, col, lab in zip(ax, num, ["loan duration (months)", "credit amount (DM)", "age (years)"]):
    bins = np.histogram_bin_edges(g[col], bins=20)
    a.hist(g.loc[g["bad"] == 0, col], bins=bins, color="#2747a8", alpha=.55, label="good")
    a.hist(g.loc[g["bad"] == 1, col], bins=bins, color=C_BAD, alpha=.65, label="bad")
    a.set_xlabel(lab, fontsize=8); a.tick_params(labelsize=7.5)
ax[0].set_ylabel("applicants", fontsize=8); ax[0].legend(fontsize=8)
fig.text(0.01, 0.01, NOTE, fontsize=6.5)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(os.path.join(OUT, "trackA_distributions.png"), dpi=130)
plt.close(fig)
print("Saved trackA_default_rates.png and trackA_distributions.png")

# %% Step 7: A one-page dashboard for the credit manager
K = {"applicants": len(g), "bad_rate": g["bad"].mean(), "median_amount": g["credit_amount_dm"].median(),
     "median_duration": g["duration_months"].median()}
fig = plt.figure(figsize=(11.7, 8.3))                       # A4 landscape, in inches
top = fig.add_gridspec(1, 4, top=0.875, bottom=0.79, left=0.02, right=0.98, wspace=0.12)      # four number tiles
gs = fig.add_gridspec(2, 2, top=0.72, bottom=0.08, left=0.21, right=0.98, wspace=0.62, hspace=0.42)  # four charts
fig.suptitle("Who defaults? A first look at 1,000 past loan applicants", x=0.02, ha="left", fontsize=15, fontweight="bold")
fig.text(0.02, 0.925, "Track A · Milestone M2 · descriptive only: these are associations in past data, not causes", fontsize=9, color="#56606a")
tiles = [("Applicants", f"{K['applicants']:,}"), ("Default (bad) rate", f"{100 * K['bad_rate']:.0f}%"),
         ("Median loan", f"{K['median_amount']:,.0f} DM"), ("Median duration", f"{K['median_duration']:.0f} months")]
for i, (lab, val) in enumerate(tiles):
    a = fig.add_subplot(top[0, i]); a.axis("off")
    a.add_patch(plt.Rectangle((0, 0), 1, 1, transform=a.transAxes, fc="#f4f5f6", ec="#d9dde1"))
    a.text(0.06, 0.62, val, fontsize=17, fontweight="bold", color=C_BAD if "rate" in lab else C_INK, transform=a.transAxes, va="center")
    a.text(0.06, 0.2, lab, fontsize=8.5, color="#56606a", transform=a.transAxes)
rate_bars(fig.add_subplot(gs[0, 0]), TABLES["checking_status"], "1  Default rate by checking-account balance")
rate_bars(fig.add_subplot(gs[0, 1]), TABLES["duration_band"], "2  Default rate by loan duration (months)")
rate_bars(fig.add_subplot(gs[1, 0]), TABLES["credit_history"], "3  Default rate by credit history")
a = fig.add_subplot(gs[1, 1])
bins = np.histogram_bin_edges(g["credit_amount_dm"], bins=24)
a.hist(g.loc[g["bad"] == 0, "credit_amount_dm"], bins=bins, color="#2747a8", alpha=.55, label="good")
a.hist(g.loc[g["bad"] == 1, "credit_amount_dm"], bins=bins, color=C_BAD, alpha=.65, label="bad")
a.set_title("4  Loan amounts of good and bad applicants", fontsize=9.5, loc="left")
a.set_xlabel("credit amount (DM)", fontsize=7.5); a.set_ylabel("applicants", fontsize=7.5); a.tick_params(labelsize=7.5); a.legend(fontsize=8)
fig.text(0.02, 0.015, NOTE + " Bars: 95% confidence intervals. Built with matplotlib.", fontsize=7, color="#56606a")
fig.savefig(os.path.join(OUT, "trackA_dashboard.png"), dpi=110)
plt.close(fig)
print("Saved trackA_dashboard.png")

# %% Step 8: The numbers behind the three findings
cs, db, ch = TABLES["checking_status"], TABLES["duration_band"], TABLES["credit_history"]
print(f"F1 checking: '< 0 DM' {cs.loc['< 0 DM', 'bad_rate']:.1%} (n={cs.loc['< 0 DM', 'applicants']}) vs 'no checking account' "
      f"{cs.loc['no checking account', 'bad_rate']:.1%} (n={cs.loc['no checking account', 'applicants']})")
print(f"F2 duration: up to 12 months {db.loc['up to 12', 'bad_rate']:.1%} vs 37 to 72 months {db.loc['37 to 72', 'bad_rate']:.1%}; "
      f"correlation of duration and amount {g['duration_months'].corr(g['credit_amount_dm']):.2f}")
long_small = g[(g["duration_months"] > 24) & (g["credit_amount_dm"] <= g["credit_amount_dm"].median())]["bad"]
long_big = g[(g["duration_months"] > 24) & (g["credit_amount_dm"] > g["credit_amount_dm"].median())]["bad"]
short_small = g[(g["duration_months"] <= 24) & (g["credit_amount_dm"] <= g["credit_amount_dm"].median())]["bad"]
short_big = g[(g["duration_months"] <= 24) & (g["credit_amount_dm"] > g["credit_amount_dm"].median())]["bad"]
two = pd.DataFrame({"amount at or below median": [short_small.mean(), long_small.mean()], "amount above median": [short_big.mean(), long_big.mean()]},
                   index=["duration up to 24 months", "duration over 24 months"]).round(3)
two_n = pd.DataFrame({"amount at or below median": [len(short_small), len(long_small)], "amount above median": [len(short_big), len(long_big)]},
                     index=two.index)
print("Default rate by duration and amount together:"); print(two.to_string()); print("Applicants in each cell:"); print(two_n.to_string())
two.to_csv(os.path.join(OUT, "trackA_duration_amount.csv"))
print(f"F3 history: 'critical account' {ch.loc['critical account / credits elsewhere', 'bad_rate']:.1%} (n={ch.loc['critical account / credits elsewhere', 'applicants']}) vs "
      f"'no credits / all paid duly' {ch.loc['no credits / all paid duly', 'bad_rate']:.1%} (n={ch.loc['no credits / all paid duly', 'applicants']}) and "
      f"'all paid duly at this bank' {ch.loc['all paid duly at this bank', 'bad_rate']:.1%} (n={ch.loc['all paid duly at this bank', 'applicants']})")
