# Week 3 · Studio P1 · Track A (credit risk): first extract from UCI Statlog German Credit (Hofmann 1994, CC BY 4.0).
# Input : data/uci/german_credit/german.data (1,000 applicants, 20 attributes + class; codes explained in german.doc)
# Output: ../outputs/trackA_*
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 140)

# %% Step 1: Load with column names taken from german.doc
COLS = ["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "savings", "employment_since",
        "instalment_rate_pct", "personal_status_sex", "other_debtors", "residence_since", "property", "age_years",
        "other_instalment_plans", "housing", "existing_credits", "job", "dependents", "telephone", "foreign_worker", "class"]
g = pd.read_csv(os.path.join(ROOT, "data", "uci", "german_credit", "german.data"), sep=" ", header=None, names=COLS)
print("Rows, columns:", g.shape)
print(g.head(3).to_string())

# %% Step 2: Decode the target and two coded columns; first checks
g["bad"] = (g["class"] == 2).astype(int)                    # german.doc: 1 = good, 2 = bad
PURPOSE = {"A40": "car (new)", "A41": "car (used)", "A42": "furniture/equipment", "A43": "radio/television",
           "A44": "domestic appliances", "A45": "repairs", "A46": "education", "A48": "retraining", "A49": "business", "A410": "others"}
CHECKING = {"A11": "< 0 DM", "A12": "0 to < 200 DM", "A13": ">= 200 DM or salary account", "A14": "no checking account"}
g["purpose"] = g["purpose"].map(PURPOSE)
g["checking_status"] = g["checking_status"].map(CHECKING)
print("Missing cells:", int(g.isna().sum().sum()), "| duplicate rows:", int(g.duplicated().sum()))
print("Good vs bad:", g["bad"].value_counts().rename({0: "good", 1: "bad"}).to_dict())
print(g[["duration_months", "credit_amount_dm", "age_years"]].describe().round(0).to_string())
tab = g.groupby("checking_status").agg(applicants=("bad", "size"), bad_rate=("bad", "mean")).round(3).sort_values("bad_rate", ascending=False)
print(tab.to_string())
tab.to_csv(os.path.join(OUT, "trackA_bad_rate_by_checking.csv"))
g.to_csv(os.path.join(OUT, "trackA_first_extract.csv"), index=False)
print("Saved trackA_first_extract.csv and trackA_bad_rate_by_checking.csv")
