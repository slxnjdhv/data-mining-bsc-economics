# In-class activity: the data mining process

Week 2 · Wednesday · 60-minute theory session with an in-class activity · Module 2 begins · CO2

## Aim

Understand what data mining is, why economists once used the phrase as an insult, and how a data mining project runs from the first question to deployment, using the **CRISP-DM** process on a real credit-scoring case.

This sheet goes with Wednesday's stations on the week's website. Work in pairs. A pen is enough; the Python steps at the end are optional homework.

## Learning outcomes

By the end of the session you can:

1. Define data mining and knowledge discovery in databases (KDD), and name five data mining tasks with an economics example of each.
2. Explain the two meanings of "data mining": the econometrician's specification search, and the discipline that tests patterns on fresh data.
3. Calculate the chance of a false "discovery" when k variables are tried at the 5% level.
4. List KDD's five steps and CRISP-DM's six phases, and map one onto the other.
5. Place the tasks of a real project into the right CRISP-DM phase, and say what goes wrong if a phase is skipped.

## Tools (optional, for the homework steps)

Python 3 with pandas, scipy and matplotlib: install **Anaconda** (anaconda.com), or `pip install pandas scipy matplotlib`. The data file `data/german.data` is the Statlog (German Credit Data) set by Hans Hofmann (1994), from the UCI Machine Learning Repository, licence CC BY 4.0.

## Background recap

- **Data mining**: finding useful patterns in large data. Main tasks: classification, regression (prediction), clustering, association rules, anomaly detection.
- **KDD** (Fayyad, Piatetsky-Shapiro and Smyth, 1996): "the nontrivial process of identifying valid, novel, potentially useful, and ultimately understandable patterns in data". Five steps: selection, preprocessing, transformation, data mining, interpretation/evaluation. Data mining is one step of KDD.
- **CRISP-DM** (version 1.0, 2000): six phases, arranged as a cycle: business understanding, data understanding, data preparation, modelling, evaluation, deployment.
- **Specification search**: trying many variables or models and reporting the best. Lovell (1983) showed that this makes reported significance levels misleading. If you try k unrelated variables, each at the 5% level, the chance that at least one looks significant is **1 − 0.95^k**.

## Task 1. Searching noise (Station 3, 6 minutes)

A researcher has 50 districts. The outcome y and every candidate variable are pure random noise. She tries k variables, one at a time, and reports the one with the smallest p-value.

1. Before the simulator runs, **predict**: out of 100 such researchers, how many will "find" a variable with p < 0.05?

| Variables tried, k | Your prediction (out of 100) | 1 − 0.95^k (calculate) | Simulator result |
| --- | --- | --- | --- |
| 1 | | | |
| 5 | | | |
| 10 | | | |
| 20 | | | |
| 50 | | | |

2. Write one sentence: why is a p-value of 0.01 from the best of 20 tries weaker evidence than a p-value of 0.01 from one planned test?
3. Name two things a careful researcher can do instead of hiding the search.

## Task 2. Card sort (Station 5, 10 minutes)

These are tasks from a bank's credit-scoring project. Write the CRISP-DM phase of each card: **BU** business understanding, **DU** data understanding, **DP** data preparation, **M** modelling, **E** evaluation, **D** deployment. There are three cards for each phase.

| Card | Task | Phase |
| --- | --- | --- |
| 1 | Agree with the bank's credit head what counts as a default (for example, 90 days past due) | |
| 2 | Write down the cost of each mistake: approving a bad borrower costs about five times as much as rejecting a good one | |
| 3 | Set the target: cut defaults without rejecting more than three in ten applicants | |
| 4 | Count good and bad loans in the history | |
| 5 | Plot loan amount for good and bad loans and look for unusual values | |
| 6 | List which columns have missing or oddly coded values | |
| 7 | Turn the checking-account codes A11 to A14 into dummy variables | |
| 8 | Join the applicant table to the repayment table on the customer ID | |
| 9 | Make every branch use the same spellings and units | |
| 10 | Split the loan history into a training set and a test set | |
| 11 | Fit a logistic regression of default on amount, duration and checking-account status | |
| 12 | Compute the tree's accuracy on the test set and choose its depth | |
| 13 | Compare the model's total cost of mistakes with the bank's current approval rule | |
| 14 | Check whether the model meets the target set at the start, before anyone uses it | |
| 15 | Look back over the project for steps that were skipped or rushed | |
| 16 | Put the score on the loan officer's screen for new applications | |
| 17 | Set up a monthly report that warns if the model's accuracy starts to drift | |
| 18 | Write a one-page note for branch managers on how to read the score | |

Hint: cards 12 and 13 both "check the model". Ask yourself whether the check is technical (is it a good model?) or about the business goal (does it solve the problem?).

## Task 3. KDD and CRISP-DM (Station 4, 4 minutes)

Fill the right-hand column: which CRISP-DM phase (or phases) does each KDD step belong to?

| KDD step (Fayyad et al., 1996) | CRISP-DM phase |
| --- | --- |
| 1. Selection | |
| 2. Preprocessing | |
| 3. Transformation | |
| 4. Data mining | |
| 5. Interpretation / evaluation | |

Which two CRISP-DM phases have no KDD step of their own? Why do they matter in a real organisation?

## Task 4. The credit-scoring case (Station 6, 9 minutes)

A bank wants a score to help decide which loan applications to approve. It has 1,000 past applicants from the German Credit data, each labelled good (repaid) or bad.

**4a. Data understanding.** The table counts applicants by the status of their checking (current) account. Calculate the bad-loan rate of each group, in per cent, to one decimal.

| Checking account | Applicants | Bad loans | Bad-loan rate, % |
| --- | --- | --- | --- |
| A11: below 0 DM | 274 | 135 | |
| A12: 0 to 200 DM | 269 | 105 | |
| A13: 200 DM or more | 63 | 14 | |
| A14: no checking account | 394 | 46 | |
| All applicants | 1000 | 300 | |

Which group is the riskiest? Is checking-account status a *cause* of default? Explain in one sentence.

**4b. Business understanding and evaluation.** The dataset's documentation gives a cost matrix: approving a bad applicant costs **5**, rejecting a good applicant costs **1**. Of the 1,000 applicants, 700 were good and 300 bad. Calculate the total cost of two naive rules:

| Rule | Bad loans approved | Good applicants rejected | Total cost |
| --- | --- | --- | --- |
| Approve everyone | | | |
| Reject everyone | | | |

The cheaper rule is clearly a bad policy for a bank. What is missing from the cost matrix?

**4c. The six phases.** For each phase write one thing the bank does and one thing that goes wrong if the phase is skipped.

| Phase | What the bank does | What goes wrong if skipped |
| --- | --- | --- |
| Business understanding | | |
| Data understanding | | |
| Data preparation | | |
| Modelling | | |
| Evaluation | | |
| Deployment | | |

**4d. Fairness.** Attribute 9 of the data combines personal status and sex, and attribute 20 records whether the applicant is a foreign worker. In which phase do you decide whether to use them, and what would you decide?

## Task 5. Exit reflection (Station 7)

1. In one sentence each: what did "data mining" mean to Lovell in 1983, and what does it mean to Fayyad and colleagues in 1996?
2. Mullainathan and Spiess (2017) say machine learning is about ŷ, not β̂ (beta-hat). Give one Indian economic question of each kind.
3. Which CRISP-DM phase do you expect to be hardest in your own semester project, and why?

## Optional homework: run the numbers yourself

From the folder `wed_crispdm_activity`, run the three scripts. They print the numbers behind Tasks 1, 2 and 4 and save tables and charts in `outputs/`.

```text
python code/step1_german_profile.py
python code/step2_spec_search.py
python code/step3_check_sort.py
```

Step 1, data understanding for the credit case:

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

```python
# [g3] Data understanding: loan amount and duration by outcome
print("=== [g3] Amount and duration by outcome ===")
g3 = df.groupby(df.bad.map({0: "good", 1: "bad"}))[["amount_dm", "duration_m"]].median().rename(
    columns={"amount_dm": "median_amount_dm", "duration_m": "median_duration_months"})
g3.index.name = "outcome"
g3.to_csv(os.path.join(OUT, "g3_amount_duration.csv"))
print(g3.to_string(), "\n")
```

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

Step 2, the specification-search simulation:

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

Step 3 checks a card sort. To check yours, make a file `data/my_sort.csv` with a header line `card,phase` and one line per card, for example `1,Business understanding`, using the phase names exactly as in this sheet (Modelling with two l's). Then run the script.

```python
# [c1] The answer key, grouped by phase
cards = pd.read_csv(os.path.join(DATA, "crispdm_cards.csv"))
print("=== [c1] Cards per phase ===")
print(cards.groupby("phase").size().reindex(PHASES).rename("cards").to_string(), "\n")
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
