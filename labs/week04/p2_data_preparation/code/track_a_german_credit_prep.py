# Week 4 · Studio P2 · Track A (credit risk): data-preparation checks on UCI Statlog German Credit (Hofmann 1994, CC BY 4.0).
# Input : data/uci/german_credit/german.data (1,000 applicants; codes explained in german.doc)
# Output: ../outputs/trackA_*
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 130)

# %% Step 1: Load, then look for missing values that hide inside codes
COLS = ["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "savings", "employment_since",
        "instalment_rate_pct", "personal_status_sex", "other_debtors", "residence_since", "property", "age_years",
        "other_instalment_plans", "housing", "existing_credits", "job", "dependents", "telephone", "foreign_worker", "class"]
g = pd.read_csv(os.path.join(ROOT, "data", "uci", "german_credit", "german.data"), sep=" ", header=None, names=COLS)
print("Rows, columns:", g.shape, "| NaN cells:", int(g.isna().sum().sum()), "| duplicate rows:", int(g.duplicated().sum()))
hidden = {"A14 no checking account": (g["checking_status"] == "A14").sum(), "A65 savings unknown / none": (g["savings"] == "A65").sum(),
          "A124 property unknown / none": (g["property"] == "A124").sum()}
print("Codes that mean 'unknown' or 'none' (not NaN, but not a value either):")
for k, v in hidden.items():
    print(f"  {k:32s} {v} applicants")
print("personal_status_sex codes present:", g["personal_status_sex"].value_counts().sort_index().to_dict(), "(A95 'female single' never occurs)")

# %% Step 2: Target, skewed amounts and features
g["bad"] = (g["class"] == 2).astype(int)                         # german.doc: 1 = good, 2 = bad
g["log_credit_amount"] = np.log(g["credit_amount_dm"])
g["sex"] = g["personal_status_sex"].map({"A91": "male", "A92": "female", "A93": "male", "A94": "male", "A95": "female"})
checks = pd.DataFrame({"skew": g[["credit_amount_dm", "log_credit_amount", "duration_months", "age_years"]].skew().round(2),
                       "min": g[["credit_amount_dm", "log_credit_amount", "duration_months", "age_years"]].min().round(2),
                       "max": g[["credit_amount_dm", "log_credit_amount", "duration_months", "age_years"]].max().round(2)})
print(checks.to_string())
print("Bad share:", g["bad"].mean(), "| bad share by savings code:", g.groupby("savings")["bad"].mean().round(2).to_dict())
X = pd.get_dummies(g.drop(columns=["class", "bad", "personal_status_sex"]), drop_first=True, dtype=int)
print("Model-ready table after one-hot encoding (drop_first=True):", X.shape)
g.to_csv(os.path.join(OUT, "trackA_prepared.csv"), index=False)
print("Saved trackA_prepared.csv")
