"""Week 2 lab data generator (FICTIONAL teaching data, seeded so every run gives the same files).

Saathi Bazaar is a fictional retail chain with stores in 24 districts of 8 states. This script writes:
  data/district_sales_2025.csv   the clean reference extract (one row per district x month x category)
  data/raw/pos_northwest.csv     raw export from the North and West regional system (messy)
  data/raw/pos_south.csv         raw export from the South regional system (messy)
  data/raw/pos_east.csv          raw export from the East regional system (messy)
Sales are in Rs lakh in the clean file. The raw files use other units, spellings and date formats,
which the Tuesday ETL (in MySQL: code/week02_lab.sql, Steps E1 to E11) must fix.

Run:  python data/make_data.py
"""
import os
import csv
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
RAW = os.path.join(HERE, "raw")
os.makedirs(RAW, exist_ok=True)
rng = np.random.default_rng(2025)

# region, state, district, base monthly grocery sales (Rs lakh)
GEO = [
    ("West", "Maharashtra", "Mumbai Suburban", 42), ("West", "Maharashtra", "Pune", 30),
    ("West", "Maharashtra", "Nagpur", 18), ("West", "Maharashtra", "Nashik", 14),
    ("West", "Gujarat", "Ahmedabad", 28), ("West", "Gujarat", "Surat", 24), ("West", "Gujarat", "Vadodara", 15),
    ("North", "Punjab", "Ludhiana", 16), ("North", "Punjab", "Amritsar", 12), ("North", "Punjab", "Jalandhar", 10),
    ("North", "Uttar Pradesh", "Lucknow", 20), ("North", "Uttar Pradesh", "Kanpur Nagar", 15),
    ("North", "Uttar Pradesh", "Varanasi", 11), ("North", "Uttar Pradesh", "Agra", 12),
    ("South", "Tamil Nadu", "Chennai", 32), ("South", "Tamil Nadu", "Coimbatore", 17), ("South", "Tamil Nadu", "Madurai", 12),
    ("South", "Karnataka", "Bengaluru Urban", 38), ("South", "Karnataka", "Mysuru", 11),
    ("East", "West Bengal", "Kolkata", 26), ("East", "West Bengal", "Howrah", 13), ("East", "West Bengal", "Darjeeling", 7),
    ("East", "Odisha", "Khordha", 14), ("East", "Odisha", "Cuttack", 9),
]
CATS = {"Grocery": 1.00, "Apparel": 0.42, "Electronics": 0.55, "Home & Kitchen": 0.30}
SEASON = {  # month 1..12 multipliers; October 2025 had Diwali, November the wedding season
    "Grocery":        [1.00, 0.96, 1.02, 0.98, 1.00, 0.97, 0.99, 1.01, 1.03, 1.12, 1.06, 1.02],
    "Apparel":        [0.85, 0.80, 0.95, 1.00, 1.05, 0.90, 0.85, 0.95, 1.05, 1.45, 1.25, 1.10],
    "Electronics":    [0.90, 0.85, 0.95, 1.10, 1.15, 1.00, 0.90, 0.95, 1.10, 1.60, 1.15, 1.00],
    "Home & Kitchen": [0.90, 0.90, 0.95, 0.95, 1.00, 0.95, 0.95, 1.00, 1.05, 1.40, 1.15, 1.00],
}
# regional tastes (fictional): more apparel in the North, more electronics in the South, more grocery in the East
TILT = {"North": {"Apparel": 1.15}, "South": {"Electronics": 1.20},
        "East": {"Grocery": 1.10, "Electronics": 0.85}, "West": {}}
MONTHS = pd.period_range("2025-01", "2025-12", freq="M")

rows = []
for region, state, district, base in GEO:
    for m in MONTHS:
        for cat, share in CATS.items():
            trend = 1 + 0.005 * (m.month - 1)
            v = base * share * TILT[region].get(cat, 1.0) * SEASON[cat][m.month - 1] * trend * rng.lognormal(0, 0.06)
            rows.append(dict(region=region, state=state, district=district, month=str(m),
                             month_name=m.strftime("%b"), quarter=f"Q{m.quarter}", category=cat,
                             sales_lakh=round(float(v), 2)))
clean = pd.DataFrame(rows)
clean.to_csv(os.path.join(HERE, "district_sales_2025.csv"), index=False)

# ---------- messy raw exports ----------
def pick(options):
    return options[rng.integers(len(options))]

# North + West system: dd/mm/yyyy dates, Rs thousand, inconsistent state spellings
SPELL_NW = {"Maharashtra": ["Maharashtra", "MAHARASHTRA", "Maharastra"], "Gujarat": ["Gujarat", "Gujrat"],
            "Punjab": ["Punjab", "Punjab "], "Uttar Pradesh": ["Uttar Pradesh", "U.P.", "UP"]}
nw = clean[clean.region.isin(["North", "West"])]
with open(os.path.join(RAW, "pos_northwest.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["txn_date", "State", "District", "Category", "Sales (Rs '000)"])
    for r in nw.itertuples():
        y, mo = r.month.split("-")
        w.writerow([f"01/{mo}/{y}", pick(SPELL_NW[r.state]), r.district, r.category, f"{r.sales_lakh * 100:.0f}"])

# South system: yyyy-mm months, Rs lakh, lower-case categories, an old district name, a re-sent batch
SPELL_S = {"Tamil Nadu": ["Tamil Nadu", "Tamilnadu", "TN"], "Karnataka": ["Karnataka", "karnataka"]}
CAT_S = {"Grocery": ["grocery"], "Apparel": ["apparel"], "Electronics": ["electronics"],
         "Home & Kitchen": ["home & kitchen", "home and kitchen"]}
s = clean[clean.region == "South"]
srows = []
for r in s.itertuples():
    dist = "Bangalore Urban" if (r.district == "Bengaluru Urban" and rng.random() < 0.5) else r.district
    srows.append([r.month, pick(SPELL_S[r.state]), dist, pick(CAT_S[r.category]), f"{r.sales_lakh:.2f}"])
dup_idx = rng.choice(len(srows), size=12, replace=False)  # an upload was retried, so 12 rows arrive twice
srows += [list(srows[i]) for i in sorted(dup_idx)]
with open(os.path.join(RAW, "pos_south.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["month", "state_name", "district", "product_cat", "sales_lakh"])
    w.writerows(srows)

# East system: Mon-yy periods, rupees with Indian digit grouping, old state name, a Grand Total row
def indian(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail

SPELL_E = {"West Bengal": ["West Bengal", "W. Bengal", "WB"], "Odisha": ["Odisha", "Orissa"]}
e = clean[clean.region == "East"]
with open(os.path.join(RAW, "pos_east.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["period", "st", "dist", "cat", "amount_rs"])
    for r in e.itertuples():
        p = pd.Period(r.month, "M")
        w.writerow([p.strftime("%b-%y"), pick(SPELL_E[r.state]), f" {r.district} ", r.category,
                    indian(round(r.sales_lakh * 100000))])
    w.writerow(["Grand Total", "", "", "", indian(round(e.sales_lakh.sum() * 100000))])

print("clean rows:", len(clean), "| total sales (Rs lakh):", round(clean.sales_lakh.sum(), 2))
print("raw rows: northwest", len(nw), "| south", len(srows), f"(incl. {len(dup_idx)} duplicates)", "| east", len(e) + 1, "(incl. Grand Total)")
