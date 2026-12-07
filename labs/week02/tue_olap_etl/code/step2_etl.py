"""Week 2 Lab, Step 2: a small ETL pipeline.
Extract three messy regional exports, Transform them into one clean table, and Load it into a
SQLite star schema (one fact table, three dimension tables). Data: Saathi Bazaar, FICTIONAL.
Run:  python code/step2_etl.py      (writes outputs/retail_star.db and outputs/etl_quality_log.csv)
"""
import os
import sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
RAW = os.path.join(HERE, "..", "data", "raw")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
log = []   # one entry per data-quality fix: (source, problem, rows affected)

# [e1] EXTRACT: read each source exactly as it arrives (every column as text)
print("=== [e1] Extract ===")
nw = pd.read_csv(os.path.join(RAW, "pos_northwest.csv"), dtype=str)
so = pd.read_csv(os.path.join(RAW, "pos_south.csv"), dtype=str)
ea = pd.read_csv(os.path.join(RAW, "pos_east.csv"), dtype=str)
for name, t in [("pos_northwest", nw), ("pos_south", so), ("pos_east", ea)]:
    print(f"{name}: {len(t)} rows, columns = {list(t.columns)}")
print()

# [e2] TRANSFORM 1: give the three sources the same column names
print("=== [e2] Same column names ===")
nw = nw.rename(columns={"txn_date": "date_raw", "State": "state", "District": "district",
                        "Category": "category", "Sales (Rs '000)": "sales_raw"})
so = so.rename(columns={"month": "date_raw", "state_name": "state", "product_cat": "category", "sales_lakh": "sales_raw"})
ea = ea.rename(columns={"period": "date_raw", "st": "state", "dist": "district", "cat": "category", "amount_rs": "sales_raw"})
print(list(nw.columns), "\n")

# [e3] TRANSFORM 2: drop rows that are not data (the East file ends with a Grand Total row)
print("=== [e3] Drop summary rows ===")
total_rows = ea["date_raw"].str.contains("Total", case=False)
log.append(("pos_east", "Grand Total row removed", int(total_rows.sum())))
ea = ea[~total_rows].copy()
print("removed", int(total_rows.sum()), "row from pos_east\n")

# [e4] TRANSFORM 3: one date format -> a month key YYYYMM (an integer, e.g. 202510)
print("=== [e4] Dates ===")
nw["month"] = pd.to_datetime(nw["date_raw"], format="%d/%m/%Y")   # 01/10/2025
so["month"] = pd.to_datetime(so["date_raw"], format="%Y-%m")      # 2025-10
ea["month"] = pd.to_datetime(ea["date_raw"], format="%b-%y")      # Oct-25
for name, t in [("pos_northwest", nw), ("pos_south", so), ("pos_east", ea)]:
    t["date_key"] = t["month"].dt.year * 100 + t["month"].dt.month
    log.append((name, "date converted to YYYYMM key", len(t)))
print(nw[["date_raw", "date_key"]].head(2).to_string(index=False))
print(ea[["date_raw", "date_key"]].head(2).to_string(index=False), "\n")

# [e5] TRANSFORM 4: one unit -> Rs lakh (1 lakh = 100 thousand = 1,00,000 rupees)
print("=== [e5] Units ===")
nw["sales_lakh"] = nw["sales_raw"].astype(float) / 100                          # Rs thousand -> lakh
so["sales_lakh"] = so["sales_raw"].astype(float)                                # already lakh
ea["sales_lakh"] = ea["sales_raw"].str.replace(",", "").astype(float) / 100000   # "27,20,000" rupees -> lakh
log += [("pos_northwest", "Rs thousand divided by 100", len(nw)),
        ("pos_east", "Indian digit grouping removed; rupees divided by 1,00,000", len(ea))]
print("East example:", ea["sales_raw"].iloc[0], "rupees ->", ea["sales_lakh"].iloc[0], "lakh\n")

# [e6] TRANSFORM 5: stack the sources, then fix spellings with lookup tables
print("=== [e6] Spellings ===")
nw["source"], so["source"], ea["source"] = "pos_northwest", "pos_south", "pos_east"
keep = ["source", "date_key", "state", "district", "category", "sales_lakh"]
allr = pd.concat([nw[keep], so[keep], ea[keep]], ignore_index=True)
for col in ["state", "district", "category"]:
    spaces = allr[col] != allr[col].str.strip()
    for src, n in allr[spaces].groupby("source").size().items():
        log.append((src, f"spaces trimmed from {col}", int(n)))
    allr[col] = allr[col].str.strip()                     # " Kolkata " -> "Kolkata"
STATE_FIX = {"MAHARASHTRA": "Maharashtra", "Maharastra": "Maharashtra", "Gujrat": "Gujarat",
             "U.P.": "Uttar Pradesh", "UP": "Uttar Pradesh", "Tamilnadu": "Tamil Nadu", "TN": "Tamil Nadu",
             "karnataka": "Karnataka", "W. Bengal": "West Bengal", "WB": "West Bengal", "Orissa": "Odisha"}
DISTRICT_FIX = {"Bangalore Urban": "Bengaluru Urban"}
CATEGORY_FIX = {"grocery": "Grocery", "apparel": "Apparel", "electronics": "Electronics",
                "home & kitchen": "Home & Kitchen", "home and kitchen": "Home & Kitchen"}
for col, fix in [("state", STATE_FIX), ("district", DISTRICT_FIX), ("category", CATEGORY_FIX)]:
    bad = allr[col].isin(fix.keys())
    for src, n in allr[bad].groupby("source").size().items():
        log.append((src, f"{col} spelling standardised", int(n)))
    allr[col] = allr[col].replace(fix)
print("states now:", sorted(allr["state"].unique()))
print("categories now:", sorted(allr["category"].unique()), "\n")

# [e7] TRANSFORM 6: remove duplicates (same district, month and category twice)
print("=== [e7] Duplicates ===")
dup = allr.duplicated(subset=["date_key", "district", "category"], keep="first")
for src, n in allr[dup].groupby("source").size().items():
    log.append((src, "duplicate row removed", int(n)))
allr = allr[~dup].reset_index(drop=True)
print("removed", int(dup.sum()), "duplicate rows; rows left:", len(allr), "\n")

# [e8] TRANSFORM 7: quality checks before loading
print("=== [e8] Checks ===")
REGION = {"Maharashtra": "West", "Gujarat": "West", "Punjab": "North", "Uttar Pradesh": "North",
          "Tamil Nadu": "South", "Karnataka": "South", "West Bengal": "East", "Odisha": "East"}
checks = {"no missing values": not allr.isna().any().any(),
          "every state known": allr["state"].isin(REGION.keys()).all(),
          "sales positive": (allr["sales_lakh"] > 0).all(),
          "one row per district x month x category": not allr.duplicated(["date_key", "district", "category"]).any(),
          "24 districts x 12 months x 4 categories = 1152 rows": len(allr) == 24 * 12 * 4}
for k, v in checks.items():
    print(f"{'PASS' if v else 'FAIL'}  {k}")
assert all(checks.values()), "a quality check failed: fix the transform before loading"
print()

# [e9] LOAD: build the star schema in SQLite
print("=== [e9] Load ===")
DB = os.path.join(OUT, "retail_star.db")
if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.executescript("""
CREATE TABLE dim_date(date_key INTEGER PRIMARY KEY, year INTEGER, quarter TEXT, month_num INTEGER, month_name TEXT);
CREATE TABLE dim_product(product_key INTEGER PRIMARY KEY, category TEXT UNIQUE NOT NULL);
CREATE TABLE dim_geography(geo_key INTEGER PRIMARY KEY, district TEXT UNIQUE NOT NULL, state TEXT NOT NULL, region TEXT NOT NULL);
CREATE TABLE fact_sales(
  date_key    INTEGER NOT NULL REFERENCES dim_date(date_key),
  product_key INTEGER NOT NULL REFERENCES dim_product(product_key),
  geo_key     INTEGER NOT NULL REFERENCES dim_geography(geo_key),
  sales_lakh  REAL NOT NULL CHECK (sales_lakh > 0),
  PRIMARY KEY (date_key, product_key, geo_key));
""")
dates = pd.DataFrame({"date_key": sorted(allr["date_key"].unique())})
dates["year"] = dates.date_key // 100
dates["month_num"] = dates.date_key % 100
dates["quarter"] = "Q" + ((dates.month_num - 1) // 3 + 1).astype(str)
dates["month_name"] = pd.to_datetime(dates.date_key.astype(str), format="%Y%m").dt.strftime("%b")
prod = pd.DataFrame({"category": sorted(allr["category"].unique())})
prod.insert(0, "product_key", range(1, len(prod) + 1))           # surrogate keys 1, 2, 3, ...
geo = allr[["district", "state"]].drop_duplicates().sort_values(["state", "district"]).reset_index(drop=True)
geo["region"] = geo["state"].map(REGION)
geo.insert(0, "geo_key", range(1, len(geo) + 1))
fact = (allr.merge(prod, on="category").merge(geo[["geo_key", "district"]], on="district")
        [["date_key", "product_key", "geo_key", "sales_lakh"]])
dates[["date_key", "year", "quarter", "month_num", "month_name"]].to_sql("dim_date", con, if_exists="append", index=False)
prod.to_sql("dim_product", con, if_exists="append", index=False)
geo.to_sql("dim_geography", con, if_exists="append", index=False)
fact.to_sql("fact_sales", con, if_exists="append", index=False)
con.commit()
for t in ["dim_date", "dim_product", "dim_geography", "fact_sales"]:
    print(f"{t}: {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]} rows")
print(pd.read_sql("SELECT * FROM fact_sales LIMIT 3", con).to_string(index=False))
geo.to_csv(os.path.join(OUT, "dim_geography.csv"), index=False)
prod.to_csv(os.path.join(OUT, "dim_product.csv"), index=False)
dates.to_csv(os.path.join(OUT, "dim_date.csv"), index=False)
print()

# [e10] RECONCILE: does the warehouse agree with the reference extract used in Calc?
print("=== [e10] Reconcile ===")
ref = pd.read_csv(os.path.join(HERE, "..", "data", "district_sales_2025.csv"))
wh = pd.read_sql("""SELECT g.district, d.date_key, p.category, f.sales_lakh
                    FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
                    JOIN dim_date d ON d.date_key = f.date_key JOIN dim_product p ON p.product_key = f.product_key""", con)
ref["date_key"] = ref["month"].str.replace("-", "").astype(int)
cmp = ref.merge(wh, on=["district", "date_key", "category"], how="outer", suffixes=("_ref", "_wh"), indicator=True)
print("rows in both:", int((cmp["_merge"] == "both").sum()), "| only in one:", int((cmp["_merge"] != "both").sum()))
print("largest difference, Rs lakh:", round(float((cmp.sales_lakh_ref - cmp.sales_lakh_wh).abs().max()), 6))
print("total: reference", round(ref.sales_lakh.sum(), 2), "| warehouse", round(wh.sales_lakh.sum(), 2))
con.close()

# [e11] The data-quality log: what was fixed, where, in how many rows
logdf = pd.DataFrame(log, columns=["source", "fix", "rows"])
logdf.to_csv(os.path.join(OUT, "etl_quality_log.csv"), index=False)
print("\n=== [e11] Data-quality log ===")
print(logdf.to_string(index=False))
