# Week 5 · Studio P3 · Tracks B, C and D: the few numbers each team's M2 dashboard should start from.
# Input : data/uci/online_retail_ii/online_retail_II.xlsx (Track B), data/uci/polish_bankruptcy/*.arff (Track D),
#         ../../l1_prediction_vs_inference/data/nfhs5_districts_long.csv (Track C). All CC BY 4.0.
# Output: ../outputs/trackB_*, trackC_*, trackD_*   Reading the Track B workbook takes about a minute.
import os
import numpy as np
import pandas as pd
from scipy.io import arff

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 120)

# %% Step 1: Track B (retail): monthly revenue and repeat customers, one year of invoice lines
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

# %% Step 2: Track C (districts): stunting by quartile of women's schooling, Phase 1 districts
long = pd.read_csv(os.path.join(HERE, "..", "..", "l1_prediction_vs_inference", "data", "nfhs5_districts_long.csv"))
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
w = long[long["num"].isin([73, 15])].pivot_table(index=["State", "District"], columns="num", values="NFHS-5", aggfunc="max")
w.columns = ["women_school10_pct" if c == 15 else "stunted_pct" for c in w.columns]
w["schooling_quartile"] = pd.qcut(w["women_school10_pct"], 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
q = w.groupby("schooling_quartile", observed=True)["stunted_pct"].agg(districts="size", mean="mean", median="median").round(1)
print(q.to_string())
q.to_csv(os.path.join(OUT, "trackC_stunting_by_schooling_quartile.csv"))

# %% Step 3: Track D (firm distress): bankruptcy share by forecasting horizon, and one ratio by outcome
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
