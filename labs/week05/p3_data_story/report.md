# Studio P3 report: a worked Milestone M2 for Track A (German Credit), with notes for Tracks B, C and D

Week 5 · Wednesday · Studio P3 worked example · every number below comes from a real run

## 1. How to use this report

This is a complete M2 for **Track A, credit risk**, built with `code/track_a_m2_eda_dashboard.py` on the UCI Statlog German Credit data (Hofmann 1994, CC BY 4.0). It shows what each part of the M2 checklist looks like when it is done well: the EDA steps with code and real output, the charts, the one-page dashboard and three findings written for a bank manager. Section 4 gives short notes, with real numbers from `code/tracks_bcd_m2_snapshot.py`, for the other three tracks.

Do not copy the wording. Your decision, your data and your findings are different; use this as a standard to aim at.

**The M1 decision this M2 supports.** A bank's retail-credit committee must decide which personal-loan applicants to approve, knowing that approving a borrower who later defaults costs about five times as much as turning away a good borrower (the cost matrix in `german.doc`).

## 2. The EDA notebook, step by step

### 2.1 Data and coverage

```python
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
```

```text
Rows, columns: (1000, 22)
    checking_status  duration_months                       credit_history             purpose  credit_amount_dm  age_years  bad
             < 0 DM                6 critical account / credits elsewhere    radio/television              1169         67    0
        0 to 200 DM               48            existing paid duly so far    radio/television              5951         22    1
no checking account               12 critical account / credits elsewhere           education              2096         49    0
             < 0 DM               42            existing paid duly so far furniture/equipment              7882         45    0
```

<!--EXPLAIN A:1-->
One row is one **past loan applicant** of one German bank: 1,000 rows, 20 attributes and the class. The codes (A11, A43, ...) are replaced by their meanings from `german.doc`; `bad` = 1 marks a loan that went bad. **Coverage:** the data are from 1994, amounts are in Deutsche Mark, and the applicants are people **the bank approved** (only approved loans can turn out good or bad). That last point matters for every finding below.
<!--/EXPLAIN-->

### 2.2 Quality and the target

```python
print("Missing cells:", int(g.isna().sum().sum()), "| duplicate rows:", int(g.duplicated().sum()))
print("Good and bad:", g["bad"].value_counts().rename({0: "good", 1: "bad"}).to_dict(), "| default (bad) rate:", g["bad"].mean())
num = ["duration_months", "credit_amount_dm", "age_years"]
print(g[num].describe().round(0).T[["mean", "min", "25%", "50%", "75%", "max"]].to_string())
```

```text
Missing cells: 0 | duplicate rows: 0
Good and bad: {'good': 700, 'bad': 300} | default (bad) rate: 0.3
                    mean    min     25%     50%     75%      max
duration_months     21.0    4.0    12.0    18.0    24.0     72.0
credit_amount_dm  3271.0  250.0  1366.0  2320.0  3972.0  18424.0
age_years           36.0   19.0    27.0    33.0    42.0     75.0
```

<!--EXPLAIN A:2-->
No missing cells and no duplicate rows: this file needed almost no cleaning in P2, apart from decoding. The target: 700 good and 300 bad, a **default rate of 30%**. That is the base rate every later comparison is measured against, and the accuracy of the lazy rule "approve everyone" (70%) that any model in M3 must beat on cost. The median loan is 2,320 DM over 18 months; amounts are right-skewed (mean 3,271 DM, maximum 18,424 DM).
<!--/EXPLAIN-->

### 2.3 Good and bad applicants compared

```python
comp = g.groupby(g["bad"].map({0: "good", 1: "bad"}))[num].median().T
comp.columns.name = None
print("Medians by outcome:")
print(comp.to_string())
comp.to_csv(os.path.join(OUT, "trackA_medians_by_outcome.csv"))
```

```text
Medians by outcome:
                     bad    good
duration_months     24.0    18.0
credit_amount_dm  2574.5  2244.0
age_years           31.0    34.0
```

<!--EXPLAIN A:3-->
Bad loans were longer (median 24 against 18 months) and somewhat larger (2,574.5 against 2,244 DM), and bad borrowers were a little younger (31 against 34). Medians are used because duration and amount are skewed.
<!--/EXPLAIN-->

### 2.4 Default rate by category, with n and a 95% interval

```python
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
```

```text

Default rate by checking_status:
                     applicants  bad  bad_rate  ci_low  ci_high
checking_status                                                
< 0 DM                      274  135     0.493   0.434    0.552
0 to 200 DM                 269  105     0.390   0.332    0.449
200 DM or more               63   14     0.222   0.120    0.325
no checking account         394   46     0.117   0.085    0.148

Default rate by duration_band:
               applicants  bad  bad_rate  ci_low  ci_high
duration_band                                            
37 to 72               87   45     0.517   0.412    0.622
25 to 36              143   57     0.399   0.318    0.479
13 to 24              411  122     0.297   0.253    0.341
up to 12              359   76     0.212   0.169    0.254

Default rate by credit_history:
                                      applicants  bad  bad_rate  ci_low  ci_high
credit_history                                                                  
no credits / all paid duly                    40   25     0.625   0.475    0.775
all paid duly at this bank                    49   28     0.571   0.433    0.710
existing paid duly so far                    530  169     0.319   0.279    0.359
delay in the past                             88   28     0.318   0.221    0.415
critical account / credits elsewhere         293   50     0.171   0.128    0.214
```

The other tables saved by this step:

| savings | applicants | bad | bad_rate | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- |
| < 100 DM | 603 | 217 | 0.36 | 0.322 | 0.398 |
| 100 to 500 DM | 103 | 34 | 0.33 | 0.239 | 0.421 |
| 500 to 1000 DM | 63 | 11 | 0.175 | 0.081 | 0.268 |
| 1000 DM or more | 48 | 6 | 0.125 | 0.031 | 0.219 |
| unknown / none | 183 | 32 | 0.175 | 0.12 | 0.23 |


| age_band | applicants | bad | bad_rate | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- |
| 19 to 25 | 190 | 80 | 0.421 | 0.351 | 0.491 |
| 26 to 35 | 398 | 118 | 0.296 | 0.252 | 0.341 |
| 36 to 45 | 226 | 55 | 0.243 | 0.187 | 0.299 |
| 46 to 75 | 186 | 47 | 0.253 | 0.19 | 0.315 |


| purpose | applicants | bad | bad_rate | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- |
| education | 50 | 22 | 0.44 | 0.302 | 0.578 |
| others | 12 | 5 | 0.417 | 0.138 | 0.696 |
| car (new) | 234 | 89 | 0.38 | 0.318 | 0.443 |
| repairs | 22 | 8 | 0.364 | 0.163 | 0.565 |
| business | 97 | 34 | 0.351 | 0.256 | 0.445 |
| domestic appliances | 12 | 4 | 0.333 | 0.067 | 0.6 |
| furniture/equipment | 181 | 58 | 0.32 | 0.252 | 0.388 |
| radio/television | 280 | 62 | 0.221 | 0.173 | 0.27 |
| car (used) | 103 | 17 | 0.165 | 0.093 | 0.237 |
| retraining | 9 | 1 | 0.111 | 0 | 0.316 |


<!--EXPLAIN A:4-->
Every rate comes with its n and a 95% interval. The checking-account pattern is strong and precise: 49.3% default for a negative balance (n = 274) against 11.7% for applicants with no checking account (n = 394), and the intervals do not overlap. Default rises with loan duration, from 21.2% for loans up to a year to 51.7% for 37–72 months. Credit history looks **backwards**: applicants with a "critical account" defaulted least (17.1%), and those whose credits were all paid duly defaulted most (62.5% and 57.1%), but these last two groups are small (40 and 49) with wide intervals. Purposes with fewer than 25 applicants (retraining, n = 9; others, 12; domestic appliances, 12; repairs, 22) have intervals so wide that they say almost nothing; the simple interval formula is also unreliable at such small n.
<!--/EXPLAIN-->

### 2.5 Which columns separate good from bad most?

```python
spread = pd.Series({col: TABLES[col]["bad_rate"].max() - TABLES[col]["bad_rate"].min() for col in TABLES}).sort_values(ascending=False)
print("Gap between the highest and lowest default rate across categories (percentage points):")
print((100 * spread).round(1).to_string())
```

```text
Gap between the highest and lowest default rate across categories (percentage points):
credit_history     45.4
checking_status    37.6
purpose            32.9
duration_band      30.5
savings            23.5
age_band           17.8
housing            14.6
```

<!--EXPLAIN A:5-->
A quick screen: the gap between the highest and lowest default rate across a column's categories. Credit history and checking status separate most, then purpose and duration. This is a **descriptive ranking**: the purpose gap is inflated by tiny groups, and none of it says which column would matter in a model that uses all of them together (that is M3).
<!--/EXPLAIN-->

### 2.6 EDA charts

```python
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
```

```text
Saved trackA_default_rates.png and trackA_distributions.png
```

![](outputs/trackA_default_rates.png)

![](outputs/trackA_distributions.png)

<!--EXPLAIN A:6-->
The bar charts put the four strongest patterns side by side on the same 0–80% scale, with the 30% overall rate as a dashed line and n in every label. The histograms compare good and bad applicants: bad loans are spread towards longer durations; amounts overlap a lot; the youngest applicants include more bad loans.
<!--/EXPLAIN-->

### 2.7 The one-page dashboard

```python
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
```

```text
Saved trackA_dashboard.png
```

![](outputs/trackA_dashboard.png)

<!--EXPLAIN A:7-->
The dashboard follows the guide's layout: a **message title** ("Who defaults?"), a subtitle that warns "associations, not causes", four number tiles, four numbered charts that each answer one question, and a source line. Everything is drawn by code, so it updates if the data change. One page in A4 landscape: it prints, goes into the report as it is, and needs no software beyond matplotlib.
<!--/EXPLAIN-->

### 2.8 The numbers behind the findings, and a two-way check

```python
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
```

```text
F1 checking: '< 0 DM' 49.3% (n=274) vs 'no checking account' 11.7% (n=394)
F2 duration: up to 12 months 21.2% vs 37 to 72 months 51.7%; correlation of duration and amount 0.62
Default rate by duration and amount together:
                          amount at or below median  amount above median
duration up to 24 months                      0.265                0.244
duration over 24 months                       0.647                0.427
Applicants in each cell:
                          amount at or below median  amount above median
duration up to 24 months                        483                  287
duration over 24 months                          17                  213
F3 history: 'critical account' 17.1% (n=293) vs 'no credits / all paid duly' 62.5% (n=40) and 'all paid duly at this bank' 57.1% (n=49)
```

<!--EXPLAIN A:8-->
Duration and amount are correlated (0.62): longer loans are usually bigger. The two-way table checks whether the duration pattern is really an amount pattern. Among loans up to 24 months, default is about the same for small and large amounts (26.5% and 24.4%); among loans over 24 months it is much higher in both columns (64.7% and 42.7%). So duration goes with default even at similar amounts. But the "long and small" cell has only **17 applicants**, so its 64.7% is very uncertain.
<!--/EXPLAIN-->

## 3. Three findings for the credit committee

**Finding 1: the checking account is the clearest warning sign in past data.** Applicants with a negative checking balance defaulted on 49% of their loans (135 of 274), against 30% overall and 12% for applicants with no checking account at this bank (46 of 394). *So what:* the balance is cheap to observe at application, so it belongs in any screening rule or model in M3. *Caveat:* this is an association. A negative balance may signal money trouble, or simply a type of customer; it does not show that the balance itself causes default, and "no checking account" applicants may differ in ways the file does not record.

**Finding 2: longer loans went bad more often, also at similar loan amounts.** Default was 21% for loans of up to 12 months (n = 359) and 52% for loans of 37–72 months (n = 87). Duration and amount move together (correlation 0.62), but among loans over 24 months default was high both for amounts above the median (43% of 213) and at or below it (65%, though only 17 applicants). *So what:* the committee should look at duration and amount together rather than amount alone. *Caveat:* we cannot say that shortening a loan would lower its risk; borrowers who ask for long loans may already be different.

**Finding 3: credit history behaves "backwards", which tells us about the data, not about borrowers.** Applicants with a "critical account / credits elsewhere" defaulted least (17%, n = 293), while those with no credits or all credits paid duly defaulted most (63% of 40 and 57% of 49). The most likely reason is **selection**: these are applicants the bank approved, so a "critical" history probably passed only with other strong signs, while a clean-looking history let weaker applicants through. *So what:* do not build a rule that rewards a critical history; treat this column with care in M3 and ask the bank how past approvals were made. *Caveat:* the two "paid duly" groups are small, and the selection story is a hypothesis we cannot test with this file.

**Ethics note for M3.** `personal_status_sex` mixes marital status and sex, and `foreign_worker` marks a protected group. They are described in the EDA, but whether a lending model may use them is a fairness and legal question for Weeks 14 and 15, not a modelling choice.

**What the data cannot tell us.** (1) Rejected applicants are missing, so every rate is a rate among approved loans. (2) One bank in Germany in 1994: conditions in Indian retail lending today differ. (3) No dates, so no way to see how risk changes over time. (4) All findings are associations.

## 4. Model notes for the other tracks

### 4.1 Track B · retail (UCI Online Retail II)

```python
r = pd.read_excel(os.path.join(ROOT, "data", "uci", "online_retail_ii", "online_retail_II.xlsx"), sheet_name="Year 2010-2011")
r["Invoice"] = r["Invoice"].astype(str)
s = r[(r["Quantity"] > 0) & (r["Price"] > 0) & ~r["Invoice"].str.startswith("C") & r["Customer ID"].notna()].copy()
s["revenue_gbp"] = s["Quantity"] * s["Price"]
s["month"] = s["InvoiceDate"].dt.to_period("M").astype(str)
monthly = s.groupby("month").agg(revenue_gbp=("revenue_gbp", "sum"), customers=("Customer ID", "nunique"), invoices=("Invoice", "nunique")).round(0)
print(monthly.to_string())
monthly.to_csv(os.path.join(OUT, "trackB_monthly.csv"))
orders = s.groupby("Customer ID")["Invoice"].nunique()
spend = s.groupby("Customer ID")["revenue_gbp"].sum().sort_values(ascending=False)
print("Customers with an ID:", len(orders), "| bought only once:", f"{(orders == 1).mean():.1%}",
      "| share of revenue from the top 10% of customers:", f"{spend.head(len(spend) // 10).sum() / spend.sum():.1%}")
```

```text
         revenue_gbp  customers  invoices
month                                    
2010-12     572714.0        885      1400
2011-01     569445.0        741       987
2011-02     447137.0        758       997
2011-03     595501.0        974      1321
2011-04     469200.0        856      1149
2011-05     678595.0       1056      1555
2011-06     661214.0        991      1393
2011-07     600091.0        949      1331
2011-08     645344.0        935      1280
2011-09     952838.0       1266      1755
2011-10    1039319.0       1364      1929
2011-11    1161817.0       1664      2657
2011-12     518211.0        615       778
Customers with an ID: 4338 | bought only once: 34.4% | share of revenue from the top 10% of customers: 61.3%
```

**Dashboard tiles.** Customers with an ID (4,338), the share who bought only once (34.4%), the share of revenue from the top 10% of customers (61.3%), and monthly revenue. **Charts.** Monthly revenue and active customers (the build-up to November is the story); revenue by customer decile; top countries. **Watch out.** These numbers use sales lines with a customer ID only (cancellations, zero prices and lines without an ID removed); say so on the page. December 2011 stops on the 9th, so its low figure is a partial month, not a collapse. A finding like "the top 10% of customers bring 61% of revenue" is descriptive; it does not say that targeting them would raise sales.

### 4.2 Track C · district development (NFHS-5)

```python
long = pd.read_csv(os.path.join(HERE, "..", "..", "l1_prediction_vs_inference", "data", "nfhs5_districts_long.csv"))
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
w = long[long["num"].isin([73, 15])].pivot_table(index=["State", "District"], columns="num", values="NFHS-5", aggfunc="max")
w.columns = ["women_school10_pct" if c == 15 else "stunted_pct" for c in w.columns]
w["schooling_quartile"] = pd.qcut(w["women_school10_pct"], 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
q = w.groupby("schooling_quartile", observed=True)["stunted_pct"].agg(districts="size", mean="mean", median="median").round(1)
print(q.to_string())
q.to_csv(os.path.join(OUT, "trackC_stunting_by_schooling_quartile.csv"))
```

```text
                    districts  mean  median
schooling_quartile                         
Q1 lowest                  87  40.4    40.5
Q2                         84  35.0    36.0
Q3                         85  32.5    32.4
Q4 highest                 85  28.5    28.3
```

**Dashboard tiles.** Districts (341, Phase 1 only), median stunting, the range, the number of states and UTs (21). **Charts.** Distribution of stunting; stunting by state; stunting by quartile of women's schooling (above: from 40.4% in the lowest quartile to 28.5% in the highest); a top-20 table of districts. **Watch out.** Say "Phase 1 districts" on every chart, never "India". The schooling gradient is an association across districts: richer districts have both more schooled women and better-fed children. Do not move from districts to individuals (the **ecological fallacy**): a district pattern does not say that a particular schooled mother's child is less likely to be stunted. Tuesday's lab is a ready-made start for Track C's M3.

### 4.3 Track D · firm distress (UCI Polish Companies Bankruptcy)

```python
frames = []
for k in range(1, 6):
    data, meta = arff.loadarff(os.path.join(ROOT, "data", "uci", "polish_bankruptcy", f"{k}year.arff"))
    f = pd.DataFrame(data)
    f["bankrupt"] = f["class"].str.decode("utf-8").astype(int)
    f["file"] = f"{k}year"
    frames.append(f.drop(columns="class"))
p = pd.concat(frames, ignore_index=True)
by_file = p.groupby("file").agg(firm_years=("bankrupt", "size"), bankrupt_share=("bankrupt", "mean")).round(3)
print(by_file.to_string())
by_file.to_csv(os.path.join(OUT, "trackD_bankrupt_share_by_file.csv"))
med = p.groupby("bankrupt")[["Attr1", "Attr2"]].median().round(3)
med.index = ["did not go bankrupt", "went bankrupt"]
med.columns = ["Attr1 net profit / total assets (median)", "Attr2 total liabilities / total assets (median)"]
print(med.T.to_string())
```

```text
       firm_years  bankrupt_share
file                             
1year        7027           0.039
2year       10173           0.039
3year       10503           0.047
4year        9792           0.053
5year        5910           0.069
                                                 did not go bankrupt  went bankrupt
Attr1 net profit / total assets (median)                       0.053          0.003
Attr2 total liabilities / total assets (median)                0.462          0.669
```

**Dashboard tiles.** Firm-years (43,405 across the five files), the bankruptcy share (3.9% to 6.9% by file), and the medians of two ratios by outcome. **Charts.** Bankruptcy share by file; box plots of a few ratios by outcome on a clipped or log scale (the ratios have extreme values); missing values by ratio. **Watch out.** The files differ in forecasting horizon: `1year` holds ratios from the first year of the forecasting period with the bankruptcy status after five years, while `5year` has the shortest horizon. Keep a column that records the file. Bankrupt firms had a median return on assets of 0.003 against 0.053 for the others, and higher leverage (0.669 against 0.462): useful warning signs, not causes, and with a target this rare, accuracy will be a misleading measure in M3.

## 5. Sources

- Hofmann, H. (1994). Statlog (German Credit Data) [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/144. CC BY 4.0.
- Chen, D. (2019). Online Retail II [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/502. CC BY 4.0.
- Tomczak, S. (2016). Polish Companies Bankruptcy [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/365. CC BY 4.0.
- International Institute for Population Sciences (IIPS) and ICF (2021). National Family Health Survey (NFHS-5), 2019–21: District Fact Sheets. Compiled by P. Vardhan, https://github.com/pratapvardhan/NFHS-5, CC BY 4.0. Phase 1 districts only.
