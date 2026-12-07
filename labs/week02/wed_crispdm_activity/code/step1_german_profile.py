"""Week 2 Wednesday activity, Step 1: facts for the credit-scoring case (CRISP-DM phases 1 and 2).
Data: Statlog (German Credit Data), Hofmann (1994), UCI Machine Learning Repository, CC BY 4.0.
1,000 past loan applicants; class 1 = good (repaid), 2 = bad. Amounts are in Deutsche Mark (DM).
Run:  python code/step1_german_profile.py
"""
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

# [g2] Data understanding: bad-loan rate by checking-account status
print("=== [g2] Bad-loan rate by checking-account status ===")
LAB = {"A11": "A11: below 0 DM", "A12": "A12: 0 to 200 DM", "A13": "A13: 200 DM or more", "A14": "A14: no checking account"}
g2 = df.groupby("checking").agg(applicants=("bad", "size"), bad_loans=("bad", "sum"), bad_rate_pct=("bad", "mean"))
g2["bad_rate_pct"] = (g2.bad_rate_pct * 100).round(1)
g2.index = g2.index.map(LAB)
g2.to_csv(os.path.join(OUT, "g2_bad_rate_by_checking.csv"))
print(g2.to_string(), "\n")

# [g3] Data understanding: loan amount and duration by outcome
print("=== [g3] Amount and duration by outcome ===")
g3 = df.groupby(df.bad.map({0: "good", 1: "bad"}))[["amount_dm", "duration_m"]].median().rename(
    columns={"amount_dm": "median_amount_dm", "duration_m": "median_duration_months"})
g3.index.name = "outcome"
g3.to_csv(os.path.join(OUT, "g3_amount_duration.csv"))
print(g3.to_string(), "\n")

# [g4] Business understanding meets evaluation: the cost matrix (bad approved = 5, good rejected = 1)
print("=== [g4] Cost of two naive rules under the dataset's cost matrix ===")
n_good, n_bad = int((df.bad == 0).sum()), int(df.bad.sum())
g4 = pd.DataFrame({"rule": ["Approve everyone", "Reject everyone"],
                   "bad_loans_approved": [n_bad, 0], "good_applicants_rejected": [0, n_good]})
g4["total_cost"] = 5 * g4.bad_loans_approved + 1 * g4.good_applicants_rejected
g4.to_csv(os.path.join(OUT, "g4_naive_cost.csv"), index=False)
print(g4.to_string(index=False), "\n")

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
