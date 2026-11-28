# Studio P3 guide: data understanding, a one-page dashboard and Milestone M2

Week 5 · Wednesday · Project Studio P3 · 60 minutes · teams of 3–4 · Milestone M2 is due

## 1. Aim

In Week 3 your team wrote down the **decision** your project supports (M1). In Week 4 you cleaned the project data and logged every change. Today you finish **Milestone M2: data understanding and story**. It has three parts:

1. an **EDA notebook** (exploratory data analysis) that describes the data and the target honestly, with charts and numbers;
2. a **one-page dashboard** that a busy decision maker can read in two minutes;
3. **three findings** written for that decision maker, in careful **non-causal** language.

This is CRISP-DM phase 2, **data understanding**. It comes before modelling for a simple reason: Monday showed that a model can only be as sensible as the person reading it. You need to know what the data say, and what they cannot say, before you ask a model to predict anything.

## 2. Learning outcomes

By the end of the studio your team can:

1. Run a complete EDA on the project data: quality, target, single variables, relationships with the target.
2. Compare groups with counts and a 95% confidence interval, not just percentages.
3. Build a one-page dashboard with matplotlib: a message title, number tiles, four charts and a source line.
4. Write findings for a non-technical reader, each with a number, the group size, a "so what" and a caveat.
5. Tell associations from causes in your own writing.

## 3. Tools: open source only

Python 3 with pandas, numpy and matplotlib (Anaconda, as in the labs), Jupyter, LibreOffice Calc to view CSV files, and your team's GitHub repository. Streamlit and plotly are **not** needed: the dashboard is a single matplotlib figure saved as PNG (and PDF if you like), which works on every computer, prints well and goes into the report as it is.

## 4. The minute plan

| Minutes | Station | Faculty does | Teams do |
| --- | --- | --- | --- |
| 00–05 | 1 Brief | Explains M2 and shows the Track A worked dashboard | Read the M2 checklist |
| 05–20 | 2 EDA notebook | Visits each team; asks "what is the n behind that percentage?" | Complete the EDA checklist in the notebook |
| 20–35 | 3 One-page dashboard | Helps with matplotlib layout | Build the dashboard from the template |
| 35–47 | 4 Three findings | Challenges causal wording | Write three findings for your decision maker |
| 47–55 | 5 Peer check | Pairs teams; times the swap | Score another team's M2 with the rubric; fix what they find |
| 55–60 | 6 Submit | Confirms what is due and when | Restart and Run All; push to `m2/` |

## 5. The EDA notebook checklist

Build the notebook in this order. Each heading is a Markdown cell; under each, code cells and one or two sentences that say what you see.

| # | Section | What goes in it | Done when |
| --- | --- | --- | --- |
| 1 | Data and coverage | Source, licence, unit (one row = ?), rows and columns, period or area covered | A reader knows exactly what one row is and what is **not** covered |
| 2 | Quality after P2 | Missing values per column, duplicates, impossible values, what you fixed (link the cleaning log) | Every remaining problem is listed with a decision |
| 3 | The target | Its distribution (histogram) or, for a 0/1 target, the rate and the counts | The base rate or the spread is stated as a number |
| 4 | One variable at a time | Histograms or bar charts of the main features; units on every axis | Skewed variables and odd categories are noted |
| 5 | Each feature against the target | Rate by category, with n and a 95% interval; or a scatter for two numbers | At least 4 relationships, each with a one-line takeaway |
| 6 | Two features together | One two-way table or a coloured scatter (for example duration and amount) | You have checked whether one pattern is really another in disguise |
| 7 | What the data cannot tell us | Selection, missing groups, survey error, time period | At least three honest limits |
| 8 | Findings | The three findings of Station 4 | Each finding has a number, n, a so-what and a caveat |

**Rate by category with a 95% interval.** For a share p in a group of n, the standard error is √(p(1 − p)/n) and the approximate 95% interval is p ± 1.96 × SE. A rate from 40 applicants is much less certain than one from 400: always print n next to a percentage.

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

## 6. The one-page dashboard (matplotlib)

A dashboard is one page with one message. Use this layout:

| Part | Rule |
| --- | --- |
| Title | A sentence with the message, not a topic: "Who defaults? ..." rather than "German Credit EDA" |
| Subtitle | Track, milestone, and the warning "associations, not causes" |
| Number tiles | At most four: size of the data, the base rate or average of the target, two key amounts |
| Charts | At most four, numbered, each answering one question; the same scale where charts are compared |
| Source line | Data source, licence, coverage, units |

The Track A template below builds the whole page with `fig.add_gridspec`: one grid of four tiles at the top, a 2 × 2 grid of charts below. Copy it and change the tiles and the four charts for your track. Save with `fig.savefig("m2_dashboard.png", dpi=110)`; add `fig.savefig("m2_dashboard.pdf")` for a printable copy.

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

**Checks before you save.** Can a manager find the message in 10 seconds? Does every percentage have its n? Are the axis labels in words, with units? Is there anything a reader could take as a cause?

## 7. Three findings for the decision maker

Write each finding in four parts:

1. **What we see**, with the number and the group size: "Applicants with a negative checking balance defaulted on 49% of loans (135 of 274)."
2. **Compared with what**: the overall rate or another group.
3. **So what** for the decision: "worth a closer look in screening".
4. **Caveat**: what the number does not show.

**Words to use and words to avoid.** Your data are observational: nobody was randomly assigned a checking balance, a school or a sanitation programme. Describe patterns, not effects.

| Avoid (causal) | Use (descriptive) |
| --- | --- |
| "a negative balance **causes** default" | "applicants with a negative balance **defaulted more often**" |
| "longer loans **lead to** more default" | "default was **higher among** longer loans" |
| "schooling **reduces** stunting by 0.06 pp" | "districts with more schooled women **had lower** stunting, other things in the model equal" |
| "the **impact** of savings", "the **effect** of age" | "the **association** between savings and default", "default **by** age group" |
| "**proves**", "**drives**", "**determines**" | "**is consistent with**", "**goes with**", "**suggests we look at**" |

## 8. Milestone M2 checklist

1. The EDA notebook runs from a clean start (Kernel → Restart and Run All) with no errors.
2. Coverage stated: what one row is, how many rows, what is not covered.
3. Data-quality section lists what is left after P2 and links the cleaning log.
4. The target is described with a number (base rate or mean and spread).
5. At least four feature-against-target comparisons, with n and a 95% interval for rates.
6. At least one two-way look (two features together).
7. A one-page dashboard (PNG, optional PDF): message title, at most four tiles and four charts, source line.
8. Three findings for the decision maker: number, n, comparison, so-what, caveat.
9. No causal words in the findings or the dashboard (checked by the checker in your team).
10. Data dictionary from M1 updated; everything pushed to the team repository, folder `m2/`.

## 9. M2 rubric

| Criterion | 3 · Strong | 2 · Adequate | 1 · Weak |
| --- | --- | --- | --- |
| EDA completeness | All eight sections; every chart has a takeaway | Most sections; some charts without comment | A few charts, no structure |
| Honest numbers | Every rate has n and an interval; small groups flagged | Rates with n, no intervals | Percentages alone |
| Dashboard | One message, readable in two minutes, source line, consistent scales | Clear but crowded, or no message title | Several pages, or charts without labels |
| Findings and story | Three findings tied to the M1 decision, each with so-what and caveat | Findings present, weak link to the decision | Descriptions of charts, no findings |
| Language | Descriptive throughout; limits stated | One or two causal slips | Causal claims from observational data |
| Reproducibility | Restart and Run All works; outputs saved by code | Runs with small fixes | Does not run |

## 10. What a strong M2 looks like for each track

| Track | Target to describe | Charts that usually matter | Watch out for |
| --- | --- | --- | --- |
| A Credit risk (German Credit) | Default rate, 30% overall | Rate by checking status, duration band, credit history, savings; amount by outcome | Small groups; past bank screening shapes who is in the data; amounts in DM |
| B Retail (Online Retail II) | Revenue per customer or repeat purchase | Monthly revenue; customers per month; revenue concentration; country split | Cancellations, missing customer IDs, the partial last month |
| C District development (NFHS-5) | Stunting % across districts | Distribution; stunting by state; by quartile of schooling or sanitation; map-like state table | Phase 1 districts only; survey error; ecological fallacy |
| D Firm distress (Polish bankruptcy) | Bankruptcy share by file | Share by file (horizon); ratios by outcome on a log or clipped scale | Very rare target; extreme ratios; do not pool files without a file column |

The worked example (the P3 report) shows a complete M2 for Track A and short notes with real numbers for Tracks B, C and D.

## 11. After the studio

Push `m2/eda.ipynb`, `m2/m2_dashboard.png`, `m2/findings.md` and the updated data dictionary. Next week (Week 6) the lectures move to classification: Naive Bayes, k-nearest neighbour and logistic regression, with Quiz 2 on Module 2 on Tuesday. The project returns in Week 8 with Studio P4 (modelling, Milestone M3); make the corrections to M2 that your feedback asks for before then.
