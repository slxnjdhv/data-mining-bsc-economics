# Model answers: the data mining process

Week 2 · Wednesday · In-class activity, model answers with real outputs · German Credit (UCI) and a seeded simulation · CO2

## How these answers were made

The numbers in Tasks 1 and 4 come from the three scripts in `code/`, run on the course Python. The code is copied from the scripts and every output, table and chart is pasted from that run. The German Credit data is the Statlog (German Credit Data) set by Hans Hofmann (1994), UCI Machine Learning Repository, CC BY 4.0. The simulation is seeded (seed 1983), so it gives the same numbers every time; the live simulator on the website uses fresh random numbers, so its results vary a little around these.

## Task 1. Searching noise

```python
import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1983)
N, REPS = 50, 2000      # 50 observations (say, 50 districts); 2,000 imaginary researchers
```

### One researcher

```python
# [s1] One researcher, 20 noise variables
print("=== [s1] One researcher tries 20 unrelated variables ===")
def pvalues(y, X):
    """p-value of the slope in a simple regression of y on each column of X (two-sided t-test)."""
    r = np.array([np.corrcoef(y, X[:, j])[0, 1] for j in range(X.shape[1])])
    t = r * np.sqrt((len(y) - 2) / (1 - r ** 2))
    return 2 * stats.t.sf(np.abs(t), df=len(y) - 2)
y = rng.normal(size=N); X = rng.normal(size=(N, 20))
p = pvalues(y, X)
best = int(np.argmin(p))
print(f"best variable: x{best + 1}, p = {p[best]:.3f}; variables with p < 0.05: {int((p < 0.05).sum())} of 20\n")
```

```text
best variable: x13, p = 0.011; variables with p < 0.05: 1 of 20
```

One researcher, 20 noise variables, 50 observations: the best variable has a small p-value even though y and all the x's are random. Reported alone, it would look like a finding.

### 2,000 researchers for each k

```python
# [s2] 2,000 researchers, each searching k variables and reporting the best
print("=== [s2] How often does the search 'find' something? ===")
rows = []
for k in [1, 5, 10, 20, 50]:
    hits = 0
    for _ in range(REPS):
        y = rng.normal(size=N); X = rng.normal(size=(N, k))
        hits += pvalues(y, X).min() < 0.05
    rows.append({"candidates_k": k, "simulated_pct": round(100 * hits / REPS, 1),
                 "theory_pct": round(100 * (1 - 0.95 ** k), 1)})
res = pd.DataFrame(rows)
res.to_csv(os.path.join(OUT, "s2_spec_search.csv"), index=False)
print(res.to_string(index=False))
print("theory: P(at least one p < 0.05 among k independent tests) = 1 - 0.95^k\n")
```

```text
 candidates_k  simulated_pct  theory_pct
            1            4.8         5.0
            5           22.9        22.6
           10           39.6        40.1
           20           64.5        64.2
           50           91.7        92.3
theory: P(at least one p < 0.05 among k independent tests) = 1 - 0.95^k
```

The hit rate rises with the number of variables tried, close to the theory 1 − 0.95^k: about 5% for one planned test, 39.6% for 10 tries, 64.5% for 20 and 91.7% for 50. This is the problem Lovell (1983) warned about. The simulated numbers differ from theory by sampling noise only.

```python
# [s3] Chart
print("=== [s3] Chart ===")
fig, ax = plt.subplots(figsize=(7, 3.4))
x = np.arange(len(res))
ax.bar(x - 0.18, res.simulated_pct, 0.36, color="#2747a8", label="simulated (2,000 searches)")
ax.bar(x + 0.18, res.theory_pct, 0.36, color="#a86400", label="theory, 1 - 0.95^k")
for i, v in enumerate(res.simulated_pct):
    ax.text(i - 0.18, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9)
ax.axhline(5, color="#b42318", ls="--", lw=1); ax.text(4.3, 7, "5%", color="#b42318", fontsize=9)
ax.set_xticks(x, [f"k = {k}" for k in res.candidates_k]); ax.set_ylim(0, 105)
ax.set_ylabel("searches that 'find' p < 0.05, %")
ax.set_title("Searching noise for significance: the more you try, the more you 'find'")
ax.legend(frameon=False, loc="upper left")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_spec_search.png"), dpi=150)
print("saved outputs/fig_spec_search.png")
```

![Specification search on pure noise](outputs/fig_spec_search.png)

Simulated (blue) and theoretical (orange) hit rates side by side. The dashed red line is the 5% that a single planned test promises.

**Model answers.**

| Variables tried, k | 1 − 0.95^k | Simulated, out of 100 |
| --- | --- | --- |
| 1 | 5.0% | 4.8 |
| 5 | 22.6% | 22.9 |
| 10 | 40.1% | 39.6 |
| 20 | 64.2% | 64.5 |
| 50 | 92.3% | 91.7 |

1. A p-value of 0.01 from one planned test means a result this strong would appear by chance about once in 100 tries. From the best of 20 tries, you have had 20 chances, so a small p-value is much less surprising: the chance that at least one of 20 noise variables reaches p < 0.05 is about 64%. The reported p-value hides the search.
2. Any two of: report how many variables and models were tried; decide the test before seeing the data (a pre-analysis plan); test the chosen variable on fresh data (another year, other districts, a held-out sample); adjust the significance level for the number of tests (for example Bonferroni: 0.05 ÷ k).

## Task 2. Card sort

```python
# [c1] The answer key, grouped by phase
cards = pd.read_csv(os.path.join(DATA, "crispdm_cards.csv"))
print("=== [c1] Cards per phase ===")
print(cards.groupby("phase").size().reindex(PHASES).rename("cards").to_string(), "\n")
```

```text
phase
Business understanding    3
Data understanding        3
Data preparation          3
Modelling                 3
Evaluation                3
Deployment                3
```

```python
# [c2] Score a sort, if there is one
print("=== [c2] Score ===")
mine_path = os.path.join(DATA, "my_sort.csv")
if os.path.exists(mine_path):
    mine = pd.read_csv(mine_path)
    m = cards.merge(mine, on="card", suffixes=("", "_mine"), how="left")
    m["right"] = m.phase == m.phase_mine
    print(f"{int(m.right.sum())} of {len(m)} cards in the right phase")
    print(m.loc[~m.right, ["card", "task", "phase_mine", "phase"]].to_string(index=False))
else:
    print("No data/my_sort.csv yet. The answer key is:")
    key = cards[["card", "phase", "crisp_dm_task"]]
    key.to_csv(os.path.join(OUT, "c1_answer_key.csv"), index=False)
    print(key.to_string(index=False))
```

```text
No data/my_sort.csv yet. The answer key is:
 card                  phase                   crisp_dm_task
    1 Business understanding   Determine business objectives
    2 Business understanding                Assess situation
    3 Business understanding     Determine data mining goals
    4     Data understanding                   Describe data
    5     Data understanding                    Explore data
    6     Data understanding             Verify data quality
    7       Data preparation                  Construct data
    8       Data preparation                  Integrate data
    9       Data preparation                      Clean data
   10              Modelling            Generate test design
   11              Modelling                     Build model
   12              Modelling                    Assess model
   13             Evaluation                Evaluate results
   14             Evaluation                Evaluate results
   15             Evaluation                  Review process
   16             Deployment                 Plan deployment
   17             Deployment Plan monitoring and maintenance
   18             Deployment            Produce final report
```

Three cards per phase. The CRISP-DM 1.0 task name is given for each card, so you can see which generic task it is an example of.

| Card | Task | Phase | CRISP-DM 1.0 task |
| --- | --- | --- | --- |
| 1 | Agree with the bank's credit head what counts as a default (for example, 90 days past due) | Business understanding | Determine business objectives |
| 2 | Write down the cost of each mistake: approving a bad borrower costs about five times as much as rejecting a good one | Business understanding | Assess situation |
| 3 | Set the target: cut defaults without rejecting more than three in ten applicants | Business understanding | Determine data mining goals |
| 4 | Count good and bad loans in the history | Data understanding | Describe data |
| 5 | Plot loan amount for good and bad loans and look for unusual values | Data understanding | Explore data |
| 6 | List which columns have missing or oddly coded values | Data understanding | Verify data quality |
| 7 | Turn the checking-account codes A11 to A14 into dummy variables | Data preparation | Construct data |
| 8 | Join the applicant table to the repayment table on the customer ID | Data preparation | Integrate data |
| 9 | Make every branch use the same spellings and units | Data preparation | Clean data |
| 10 | Split the loan history into a training set and a test set | Modelling | Generate test design |
| 11 | Fit a logistic regression of default on amount, duration and checking-account status | Modelling | Build model |
| 12 | Compute the tree's accuracy on the test set and choose its depth | Modelling | Assess model |
| 13 | Compare the model's total cost of mistakes with the bank's current approval rule | Evaluation | Evaluate results |
| 14 | Check whether the model meets the target set at the start, before anyone uses it | Evaluation | Evaluate results |
| 15 | Look back over the project for steps that were skipped or rushed | Evaluation | Review process |
| 16 | Put the score on the loan officer's screen for new applications | Deployment | Plan deployment |
| 17 | Set up a monthly report that warns if the model's accuracy starts to drift | Deployment | Plan monitoring and maintenance |
| 18 | Write a one-page note for branch managers on how to read the score | Deployment | Produce final report |

**The cards most often misplaced.**

- **Card 6** (list missing or oddly coded values) is *data understanding* (verify data quality), not data preparation. You first find and describe the problems; fixing them is preparation.
- **Card 10** (training and test split) is *modelling* in CRISP-DM 1.0 ("generate test design"). Many people put it in data preparation; the guide puts it with the model because the split is chosen to test the model.
- **Card 12** (test-set accuracy, choosing depth) is *modelling* (assess model): it judges the model technically. **Card 13** (cost against the bank's current rule) is *evaluation*: it judges the model against the business goal.
- **Card 17** (monthly drift report) is *deployment* (plan monitoring and maintenance), even though it checks accuracy.

## Task 3. KDD and CRISP-DM

| KDD step (Fayyad et al., 1996) | CRISP-DM phase |
| --- | --- |
| 1. Selection | Data understanding (collect and describe the data), with the choice of data also guided by business understanding |
| 2. Preprocessing | Data preparation (clean) |
| 3. Transformation | Data preparation (construct, integrate, format) |
| 4. Data mining | Modelling |
| 5. Interpretation / evaluation | Evaluation |

**Business understanding** and **deployment** have no KDD step of their own. They matter because a model of the wrong question is useless however accurate it is, and a model nobody uses (or that nobody monitors after launch) changes no decision. Fayyad et al. do mention understanding the domain and acting on the knowledge in their text; CRISP-DM makes them full phases with their own tasks.

## Task 4. The credit-scoring case

```python
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
COLS = ["checking", "duration_m", "history", "purpose", "amount_dm", "savings", "employment", "instalment_pct",
        "status_sex", "guarantors", "residence_yrs", "property", "age", "other_plans", "housing", "n_credits",
        "job", "dependents", "telephone", "foreign", "cls"]
```

### 4a. Data understanding

```python
# [g1] Data understanding: size and outcome
print("=== [g1] Size and outcome ===")
df = pd.read_csv(os.path.join(HERE, "..", "data", "german.data"), sep=" ", header=None, names=COLS)
df["bad"] = (df.cls == 2).astype(int)
print(df.shape[0], "applicants,", df.shape[1] - 2, "attributes")
counts = df.bad.map({0: "good", 1: "bad"}).value_counts().rename("applicants").to_frame()
counts.index.name = "outcome"
counts["share_pct"] = (counts.applicants / len(df) * 100).round(1)
counts.to_csv(os.path.join(OUT, "g1_outcome.csv"))
print(counts.to_string(), "\n")
```

```text
1000 applicants, 20 attributes
         applicants  share_pct
outcome                       
good            700       70.0
bad             300       30.0
```

1,000 past applicants: 700 repaid (good) and 300 did not (bad). The 70:30 split matters later: a model that approves everyone is already 70% accurate, so accuracy alone cannot judge a credit model.

```python
# [g2] Data understanding: bad-loan rate by checking-account status
print("=== [g2] Bad-loan rate by checking-account status ===")
LAB = {"A11": "A11: below 0 DM", "A12": "A12: 0 to 200 DM", "A13": "A13: 200 DM or more", "A14": "A14: no checking account"}
g2 = df.groupby("checking").agg(applicants=("bad", "size"), bad_loans=("bad", "sum"), bad_rate_pct=("bad", "mean"))
g2["bad_rate_pct"] = (g2.bad_rate_pct * 100).round(1)
g2.index = g2.index.map(LAB)
g2.to_csv(os.path.join(OUT, "g2_bad_rate_by_checking.csv"))
print(g2.to_string(), "\n")
```

```text
                          applicants  bad_loans  bad_rate_pct
checking                                                     
A11: below 0 DM                  274        135          49.3
A12: 0 to 200 DM                 269        105          39.0
A13: 200 DM or more               63         14          22.2
A14: no checking account         394         46          11.7
```

The bad-loan rate falls from 49.3% when the checking account is overdrawn (A11) to 11.7% when there is no checking account (A14). A strong pattern, found by a simple group-by in data understanding. It is a pattern, not a cause: the account status stands in for many things about the applicant.

```python
# [g3] Data understanding: loan amount and duration by outcome
print("=== [g3] Amount and duration by outcome ===")
g3 = df.groupby(df.bad.map({0: "good", 1: "bad"}))[["amount_dm", "duration_m"]].median().rename(
    columns={"amount_dm": "median_amount_dm", "duration_m": "median_duration_months"})
g3.index.name = "outcome"
g3.to_csv(os.path.join(OUT, "g3_amount_duration.csv"))
print(g3.to_string(), "\n")
```

```text
         median_amount_dm  median_duration_months
outcome                                          
bad                2574.5                    24.0
good               2244.0                    18.0
```

Bad loans were somewhat larger and longer: median 24 months against 18. Longer loans give more time for something to go wrong, so duration will matter in the model.

```python
# [g5] Chart: bad-loan rate by checking-account status
print("=== [g5] Chart ===")
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.barh(g2.index[::-1], g2.bad_rate_pct[::-1], color="#2747a8")
for i, v in enumerate(g2.bad_rate_pct[::-1]):
    ax.text(v + 0.8, i, f"{v:.1f}%", va="center")
ax.axvline(df.bad.mean() * 100, color="#b42318", ls="--", lw=1)
ax.text(df.bad.mean() * 100 + 0.5, 3.45, f"all applicants {df.bad.mean()*100:.0f}%", color="#b42318", fontsize=9)
ax.set_xlabel("Share of loans that went bad, %"); ax.set_xlim(0, 55)
ax.set_title("German Credit (UCI): bad-loan rate by checking-account status")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_bad_rate_checking.png"), dpi=150)
print("saved outputs/fig_bad_rate_checking.png")
```

![Bad-loan rate by checking-account status](outputs/fig_bad_rate_checking.png)

The chart shows the same numbers as g2, with the 30% average as a dashed line. Two groups sit above it and two below.

**Model answer 4a.** The riskiest group is A11, an overdrawn checking account (below 0 DM): 49.3% of those loans went bad, against 30% overall. Checking-account status is not shown to be a cause: an overdrawn account is a sign of other things (low or unstable income, high spending), so it predicts default without explaining it. For approving loans a reliable predictor is enough; for a policy that changes account status you would need a causal design.

### 4b. Business understanding and evaluation

```python
# [g4] Business understanding meets evaluation: the cost matrix (bad approved = 5, good rejected = 1)
print("=== [g4] Cost of two naive rules under the dataset's cost matrix ===")
n_good, n_bad = int((df.bad == 0).sum()), int(df.bad.sum())
g4 = pd.DataFrame({"rule": ["Approve everyone", "Reject everyone"],
                   "bad_loans_approved": [n_bad, 0], "good_applicants_rejected": [0, n_good]})
g4["total_cost"] = 5 * g4.bad_loans_approved + 1 * g4.good_applicants_rejected
g4.to_csv(os.path.join(OUT, "g4_naive_cost.csv"), index=False)
print(g4.to_string(index=False), "\n")
```

```text
            rule  bad_loans_approved  good_applicants_rejected  total_cost
Approve everyone                 300                         0        1500
 Reject everyone                   0                       700         700
```

The dataset's cost matrix says approving a bad applicant costs 5 and rejecting a good one costs 1. 'Approve everyone' costs 300 × 5 = 1,500; 'reject everyone' costs 700 × 1 = 700. Rejecting everyone looks cheaper only because the matrix leaves out the profit from good loans. The business understanding phase must define the full goal before any model is built.

**Model answer 4b.** Approve everyone: 300 bad loans approved × 5 = 1,500. Reject everyone: 700 good applicants rejected × 1 = 700. The cost matrix prices only mistakes; it leaves out the interest earned on good loans (the benefit of a correct approval) and the bank's purpose of lending. The business understanding phase should state the full objective, for example expected profit, or the default rate subject to approving a minimum share of applicants.

### 4c. The six phases

| Phase | What the bank does | What goes wrong if skipped |
| --- | --- | --- |
| Business understanding | Defines "bad", the cost of each mistake, the target (for example fewer defaults while approving at least 70%) | An accurate model of the wrong goal; no agreed way to judge success |
| Data understanding | Counts good and bad loans, explores amounts and durations, checks codes and missing values | Surprises later: odd codes, a 70:30 imbalance that makes accuracy misleading |
| Data preparation | Turns codes into dummies, joins tables, fixes coding, decides which columns may be used | Errors and leaks flow straight into the model |
| Modelling | Splits into training and test sets, fits logistic regression and a tree, assesses them on the test set | No score, or one judged on the data it was fitted to |
| Evaluation | Compares the model's cost of mistakes with the current rule, checks fairness, decides to deploy or iterate | A model that is technically good but does not help, or harms a group, goes live |
| Deployment | Puts the score on the loan screen, monitors drift monthly, writes a note for branch managers | The model sits unused, or decays without anyone noticing |

### 4d. Fairness

The decision belongs in **business understanding** (what is allowed and fair) and is carried out in **data preparation** (selecting the columns), then checked again in **evaluation** (does the model treat groups differently?). A sensible decision is to exclude sex and marital status and foreign-worker status as inputs, because using them risks unfair or unlawful discrimination, and then to check that other columns are not standing in for them. Note that the German data combines sex with marital status in one attribute, so dropping sex means dropping marital status too.

## Task 5. Exit reflection

1. To Lovell (1983), data mining meant searching over many regressors and reporting the best as if it had been planned, which overstates the evidence. To Fayyad, Piatetsky-Shapiro and Smyth (1996), data mining is a step in a disciplined process for finding valid, useful patterns in large databases.
2. ŷ (prediction): which districts will have the highest crop loss this kharif season; which GST invoices are likely to be fake. β̂ (beta-hat) (effect): how much did a minimum support price increase raise the area sown; what is the effect of a cash transfer on school enrolment.
3. Most students say data preparation (it takes the most time) or business understanding (turning a broad interest into a precise question). Either is a good answer if the reason is specific to the project.

## Common misconceptions

| Misconception | Correction |
| --- | --- |
| "Data mining" and "data dredging" mean the same thing | Dredging hides the search; data mining as a discipline tests the found pattern on fresh data |
| CRISP-DM is a straight line | It is a cycle with back-arrows: data understanding to business understanding, modelling to data preparation, evaluation to business understanding |
| KDD and data mining are the same | In Fayyad et al. (1996) data mining is one step of KDD |
| A high accuracy means a good credit model | With 70% good loans, "approve everyone" is 70% accurate; judge by the cost of mistakes against the business goal |
| A strong pattern in data understanding is a cause | It is a pattern; causal claims need a design, which is the β̂ (beta-hat) side of economics |
