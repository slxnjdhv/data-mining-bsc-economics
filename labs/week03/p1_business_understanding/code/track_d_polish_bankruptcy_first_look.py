# Week 3 · Studio P1 · Track D (firm distress): first look at UCI Polish Companies Bankruptcy (Tomczak 2016, CC BY 4.0).
# Input : data/uci/polish_bankruptcy/1year.arff ... 5year.arff  (64 financial ratios Attr1..Attr64 + class; '?' = missing)
# Output: ../outputs/trackD_*
import os
import numpy as np
import pandas as pd
from scipy.io import arff

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 140)

# %% Step 1: Load the five files (ARFF is a text format from the Weka software)
frames = []
for k in range(1, 6):
    data, meta = arff.loadarff(os.path.join(ROOT, "data", "uci", "polish_bankruptcy", f"{k}year.arff"))
    f = pd.DataFrame(data)
    f["bankrupt"] = f["class"].str.decode("utf-8").astype(int)
    f["file"] = f"{k}year"
    frames.append(f.drop(columns="class"))
p = pd.concat(frames, ignore_index=True)
print("Rows, columns:", p.shape)

# %% Step 2: Size, bankruptcy share and missing values per file
summary = p.groupby("file").agg(firms=("bankrupt", "size"), bankrupt=("bankrupt", "sum"), bankrupt_share=("bankrupt", "mean"))
summary["rows_with_any_missing"] = p.drop(columns=["bankrupt", "file"]).isna().any(axis=1).groupby(p["file"]).sum()
print(summary.round(3).to_string())
summary.round(3).to_csv(os.path.join(OUT, "trackD_summary_by_file.csv"))
miss = p.drop(columns=["bankrupt", "file"]).isna().mean().sort_values(ascending=False).head(5).mul(100).round(1)
print("Ratios with the most missing values (%):")
print(miss.to_string())

# %% Step 3: Ratios have extreme values: a first look at three of them
NAMES = {"Attr1": "net profit / total assets", "Attr2": "total liabilities / total assets", "Attr10": "equity / total assets"}
d = p[list(NAMES)].describe(percentiles=[.01, .5, .99]).T.round(2)
d.index = [f"{a} ({NAMES[a]})" for a in d.index]
print(d.to_string())
d.to_csv(os.path.join(OUT, "trackD_three_ratios.csv"))
print("Saved trackD_summary_by_file.csv and trackD_three_ratios.csv")
