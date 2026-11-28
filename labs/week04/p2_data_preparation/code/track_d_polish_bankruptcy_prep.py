# Week 4 · Studio P2 · Track D (firm distress): data-preparation checks on UCI Polish Companies Bankruptcy (Tomczak 2016, CC BY 4.0).
# Input : data/uci/polish_bankruptcy/1year.arff ... 5year.arff (64 ratios Attr1..Attr64 + class; '?' = missing)
# Output: ../outputs/trackD_*
import os
import numpy as np
import pandas as pd
from scipy.io import arff

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 130)

# %% Step 1: Load the five files; count missing values, duplicates and the class balance
frames = []
for k in range(1, 6):
    data, meta = arff.loadarff(os.path.join(ROOT, "data", "uci", "polish_bankruptcy", f"{k}year.arff"))
    f = pd.DataFrame(data)
    f["bankrupt"] = f["class"].str.decode("utf-8").astype(int)
    f["file"] = f"{k}year"
    frames.append(f.drop(columns="class"))
p = pd.concat(frames, ignore_index=True)
ratios = [c for c in p.columns if c.startswith("Attr")]
print("Rows:", len(p), "| ratios:", len(ratios), "| bankrupt share: {:.1%}".format(p["bankrupt"].mean()))
print("Missing cells:", int(p[ratios].isna().sum().sum()), "| rows with any missing:", int(p[ratios].isna().any(axis=1).sum()))
miss = p[ratios].isna().mean().mul(100).round(1).sort_values(ascending=False)
print("Most-missing ratios (%):", miss.head(4).to_dict())
print("Exact duplicate rows (all 64 ratios, label and file):", int(p.duplicated().sum()),
      "| duplicates on the ratios alone:", int(p.duplicated(subset=ratios).sum()))

# %% Step 2: Extreme values: why ratios need winsorising or robust scaling
d = p[ratios].describe(percentiles=[.01, .5, .99]).T
print("Ratios whose maximum is more than 1,000 times their 99th percentile:", int((d["max"].abs() > 1000 * d["99%"].abs()).sum()))
print(d.loc[["Attr1", "Attr2", "Attr27"], ["min", "1%", "50%", "99%", "max"]].round(2).to_string())
w = p[ratios].clip(p[ratios].quantile(.01), p[ratios].quantile(.99), axis=1)      # winsorise at 1% and 99%
print("Attr27 SD before and after winsorising:", round(p["Attr27"].std(), 1), "->", round(w["Attr27"].std(), 1))
summary = pd.DataFrame({"missing_pct": miss, "p01": d["1%"], "median": d["50%"], "p99": d["99%"], "max": d["max"]}).round(3)
summary.to_csv(os.path.join(OUT, "trackD_ratio_checks.csv"))
print("Saved trackD_ratio_checks.csv")
