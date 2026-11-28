# Lab L1: OLAP three ways (pivot tables, ETL and SQL)

Week 2 · Tuesday · 60 minutes · Guided lab (L1) · CO1: retrieve and aggregate economic data with SQL, warehouses and OLAP

## Aim

Answer a retail chain's head-office questions (which regions, states, months and categories sell most) in three tools: a **pivot table** in LibreOffice Calc, a small **ETL** pipeline in Python that builds a **star schema** in SQLite, and **SQL** queries on that warehouse. You will check that all three give the same numbers.

The chain, **Saathi Bazaar**, and all its figures are **fictional**. They are made by a seeded script, so every student gets exactly the same data.

## Learning outcomes

By the end of this lab you can:

1. Build a pivot table in LibreOffice Calc and use it to **roll up**, **drill down**, **slice**, **dice** and **pivot**.
2. Reproduce any pivot table with one line of pandas (`pd.pivot_table`).
3. Write an ETL script that extracts three messy files, transforms them (spellings, units, dates, duplicates) and loads a star schema.
4. Explain the **grain**, the **fact table**, the **dimension tables** and **surrogate keys** of a star schema.
5. Write OLAP queries in SQL with GROUP BY, WHERE and UNION ALL, and check them against pandas.

## Tools (all open source) and how to install them

| Tool | What for | How to get it |
| --- | --- | --- |
| LibreOffice Calc | Pivot tables (Parts 2 and 3) | Download from libreoffice.org, install with the default options. Free and open source. Do not use Excel for this lab. |
| Python 3 with pandas and matplotlib | ETL and checks (Parts 1, 4, 5) | Easiest: install **Anaconda** (anaconda.com), which includes both. Or, with plain Python: `pip install pandas matplotlib` |
| SQLite | The warehouse database | Comes with Python (`import sqlite3`). Nothing to install. |
| Jupyter or Spyder (optional) | Running code block by block | Both come with Anaconda. |
| DB Browser for SQLite (optional) | Looking inside `retail_star.db` | sqlitebrowser.org, free and open source |

To check Python works, open a terminal (on Windows: **Anaconda Prompt**) and type `python --version`. You should see Python 3.9 or newer.

## Background recap

- **OLTP** systems record each transaction (a bill at a till). **OLAP** systems summarise history (sales by state and month). A **data warehouse** is the database built for OLAP: subject-oriented, integrated, time-variant and non-volatile.
- **ETL** = **Extract** (copy the source data as it is), **Transform** (clean it and make it consistent), **Load** (write it into the warehouse).
- A **star schema** has one **fact table** of **measures** (numbers you add up) and several **dimension tables** (when, what, where). Each fact row carries the **surrogate keys** of its dimensions. The **grain** says what one fact row means.
- OLAP operations: **roll-up** (district → state → region), **drill-down** (the reverse), **slice** (fix one value, such as October), **dice** (keep a sub-block, such as two states × two categories), **pivot** (swap rows and columns).

## The data

| File | Rows | What it is |
| --- | --- | --- |
| `data/district_sales_2025.csv` | 1,152 | Clean reference extract. Columns: region, state, district, month (2025-01 to 2025-12), month_name, quarter, category, sales_lakh |
| `data/raw/pos_northwest.csv` | 672 | North and West regional system: dates as dd/mm/yyyy, sales in Rs thousand, state names spelt several ways |
| `data/raw/pos_south.csv` | 252 | South system: months as yyyy-mm, sales in Rs lakh, lower-case categories, an old district name, some rows sent twice |
| `data/raw/pos_east.csv` | 241 | East system: months as Mon-yy, sales in rupees written with Indian digit grouping (27,20,000), old state name, a Grand Total line |

8 states, 24 districts, 12 months of 2025, 4 product categories (Apparel, Electronics, Grocery, Home & Kitchen). 1 lakh = 1,00,000 rupees; 100 lakh = 1 crore.

## Part 1. Set up (5 minutes)

1. Copy the folder `labs/week02/tue_olap_etl` to your PC (or open it on the shared drive). Keep its sub-folders as they are: `code`, `data`, `outputs`.
2. Open a terminal **in that folder**. On Windows: open Anaconda Prompt and type `cd ` followed by the folder path, for example `cd D:\labs\week02\tue_olap_etl`.
3. Make the data:

```text
python data/make_data.py
```

**What to look for:** the line `clean rows: 1152` and the three raw files' row counts. If you see `No module named pandas`, pandas is not installed: see the Tools table.

**Checkpoint 1.** The clean file has 1,152 rows, but the three raw files together have 672 + 252 + 241 = 1,165. Where could the 13 extra rows come from? (Guess now; Part 4 shows you.)

## Part 2. Pivot tables in Calc: roll-up and drill-down (12 minutes)

**Open the data.** In LibreOffice Calc: **File > Open…**, choose `data/district_sales_2025.csv`. The **Text Import** dialog opens. Set:

- Character set: **Unicode (UTF-8)**
- Separator options: **Separated by**, tick **Comma** only
- Look at the preview: the sales_lakh column should show numbers such as 36.76, right-aligned.

Click **OK**. Then **File > Save As…**, choose File type **ODF Spreadsheet (.ods)**, name it `week02_pivots.ods`, and click **Use ODF Format** if asked.

Every pivot below has a pandas line that gives the same table. You can run the whole script (`python code/step1_pivots.py`) at the end, or type the blocks into Jupyter one at a time. Start with the set-up block:

```python
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "district_sales_2025.csv")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 120)

def save(table, name):
    """Round to 2 decimals, write the CSV, and print it."""
    table = table.round(2)
    table.to_csv(os.path.join(OUT, name))
    print(table.to_string(), "\n")
    return table
```

```python
# [p0] Load the data and look at it
df = pd.read_csv(DATA)
print("=== [p0] The data ===")
print(df.shape[0], "rows and", df.shape[1], "columns")
print(df.head().to_string(index=False))
print("states:", df.state.nunique(), "| districts:", df.district.nunique(),
      "| months:", df.month.nunique(), "| categories:", df.category.nunique())
print("total sales, Rs lakh:", round(df.sales_lakh.sum(), 2), "\n")
```

### P1. A first pivot: sales by state and district

1. Click any cell inside the data, for example A2.
2. **Insert > Pivot Table…** In the **Select Source** dialog choose **Current selection** and click **OK**. Calc selects the whole block of data.
3. In the **Pivot Table Layout** dialog, drag **state** from *Available Fields* to **Row Fields**, then drag **district** under it.
4. Drag **sales_lakh** to **Data Fields**. It must say **Sum - sales_lakh**. If it says *Count - sales_lakh*, double-click it, choose **Sum**, and click OK.
5. Click **Options** (or the expander at the bottom) and check that **Total columns** and **Total rows** are ticked. Under **Source and Destination**, set Destination to **New sheet**. Click **OK**.

```python
# [p1] District level: Row Fields = state, district; Data Field = Sum - sales_lakh
print("=== [p1] Sales by state and district (the most detailed geography) ===")
p1 = pd.pivot_table(df, values="sales_lakh", index=["state", "district"], aggfunc="sum")
save(p1, "p1_district.csv")
```

**What to look for:** 24 district rows grouped under 8 states, a subtotal under each state, and a **Total Result** at the bottom.

### P2. Roll-up: district → state

1. Right-click any cell of the pivot table and choose **Properties…** (in newer versions it is called **Edit Layout…**).
2. Drag **district** out of Row Fields back to Available Fields. Click **OK**.

```python
# [p2] Roll-up district -> state: remove district from Row Fields
print("=== [p2] Roll-up: district -> state ===")
p2 = pd.pivot_table(df, values="sales_lakh", index="state", aggfunc="sum",
                    margins=True, margins_name="Total Result")
save(p2, "p2_rollup_state.csv")
```

How to read `pd.pivot_table`: `values` is Calc's Data Field, `index` is Row Fields, `columns` is Column Fields, `aggfunc="sum"` is *Sum*, and `margins=True` adds the totals row, which `margins_name` labels *Total Result* as in Calc.

### P3. Roll-up: state → region

1. Open the layout again. Drag **state** out of Row Fields and drag **region** in. Click **OK**.

```python
# [p3] Roll-up state -> region: Row Fields = region only
print("=== [p3] Roll-up: state -> region ===")
p3 = pd.pivot_table(df, values="sales_lakh", index="region", aggfunc="sum",
                    margins=True, margins_name="Total Result")
save(p3, "p3_rollup_region.csv")
```

### P4. Drill-down: West → state → district, by quarter

1. Open the layout. Row Fields: **state**, then **district**. Column Fields: **quarter**. Drag **region** to **Filters** (called *Page Fields* in old versions). Click **OK**.
2. Above the table a filter box shows **region: - all -**. Click its arrow, untick everything except **West**, and click **OK**.
3. Tip: in recent versions you can double-click a number in the pivot to open a new sheet with the rows behind it. That is a drill-down to the raw data.

```python
# [p4] Drill-down: West region -> its states -> districts, by quarter
print("=== [p4] Drill-down: West region -> state -> district, by quarter ===")
west = df[df.region == "West"]
p4 = pd.pivot_table(west, values="sales_lakh", index=["state", "district"], columns="quarter",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p4, "p4_drilldown_west.csv")
```

**Checkpoint 2.** Write down the Total Result of P1, P2 and P3. Why must they be equal?

**Checkpoint 3.** Which state has the largest sales, and which district inside it is largest? Does this mean that state is the best-run? What would you need to know?

**Checkpoint 4.** In P4, which quarter is highest for every West district? Give one economic reason.

## Part 3. Pivot tables in Calc: slice, dice and pivot (10 minutes)

### P5. Slice: October 2025 only

1. Go back to the data sheet, click inside the data, **Insert > Pivot Table…**, **Current selection**, **OK**.
2. Row Fields: **state**. Column Fields: **category**. Data Fields: **Sum - sales_lakh**. Filters: **month**. Destination: **New sheet**. **OK**.
3. Click the arrow of the **month** filter above the table. Untick all (click *All* once), tick only **2025-10**, click **OK**.

```python
# [p5] Slice: Filter month = 2025-10 (October, the Diwali month); Rows = state, Columns = category
print("=== [p5] Slice: October 2025 only ===")
oct25 = df[df.month == "2025-10"]
p5 = pd.pivot_table(oct25, values="sales_lakh", index="state", columns="category",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p5, "p5_slice_oct2025.csv")
```

### P6. Dice: two states × two categories

1. New pivot: Row Fields **state**, then **category**. Column Fields **quarter**. Data Fields **Sum - sales_lakh**. **OK**.
2. In the table, click the small arrow on the **state** field button. Untick all, tick **Maharashtra** and **Tamil Nadu**, **OK**.
3. Click the arrow on the **category** field button. Keep only **Apparel** and **Electronics**, **OK**.

```python
# [p6] Dice: two states x two categories, by quarter
print("=== [p6] Dice: {Maharashtra, Tamil Nadu} x {Apparel, Electronics}, by quarter ===")
dice = df[df.state.isin(["Maharashtra", "Tamil Nadu"]) & df.category.isin(["Apparel", "Electronics"])]
p6 = pd.pivot_table(dice, values="sales_lakh", index=["state", "category"], columns="quarter",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p6, "p6_dice.csv")
```

### P7. Pivot: swap rows and columns

1. New pivot: Row Fields **region**, Column Fields **category**, Data Fields **Sum - sales_lakh**. **OK**.
2. Copy this pivot (or make it again), open its layout, and swap: drag **region** to Column Fields and **category** to Row Fields. **OK**.

```python
# [p7] Pivot (rotate): swap Row and Column fields
print("=== [p7] Pivot: region x category, then rotated to category x region ===")
p7a = pd.pivot_table(df, values="sales_lakh", index="region", columns="category",
                     aggfunc="sum", margins=True, margins_name="Total Result")
save(p7a, "p7a_region_by_category.csv")
p7b = pd.pivot_table(df, values="sales_lakh", index="category", columns="region",
                     aggfunc="sum", margins=True, margins_name="Total Result")
save(p7b, "p7b_category_by_region.csv")
print("same numbers, rotated:", bool((p7a.T.round(2) == p7b.round(2)).all().all()), "\n")
```

The last block of the script draws a chart of monthly sales by region:

```python
# [p8] Chart: monthly sales by region
print("=== [p8] Chart ===")
m = pd.pivot_table(df, values="sales_lakh", index="month", columns="region", aggfunc="sum")
fig, ax = plt.subplots(figsize=(8, 4))
for col, c in zip(["West", "South", "North", "East"], ["#2747a8", "#0d7568", "#a86400", "#b42318"]):
    ax.plot(range(1, 13), m[col], marker="o", label=col, color=c)
ax.set_xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_ylabel("Sales, Rs lakh")
ax.set_title("Saathi Bazaar (fictional): monthly sales by region, 2025")
ax.grid(alpha=.3); ax.legend(frameon=False, ncol=4)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_region_month.png"), dpi=150)
print("saved outputs/fig_region_month.png")
print("peak month for every region:", m.idxmax().to_dict())
```

**Checkpoint 5.** In P5, October's total is how many percent above an average month? (An average month is the year's total divided by 12.)

**Checkpoint 6.** In P6, what share of the diced block's total is Maharashtra's? Is Maharashtra "better" than Tamil Nadu? What would you divide by to compare them fairly?

**Checkpoint 7.** After the pivot in P7, did any number change? What did change?

Save `week02_pivots.ods` (Ctrl+S, Keep current format).

## Part 4. ETL in Python: rebuild the warehouse (15 minutes)

The clean file you used in Calc was made from the three raw files. Now you make it yourself. Open `code/step2_etl.py`. Either run it all with `python code/step2_etl.py`, or type the blocks into Jupyter in order. Read the comment above each block before you run it. If you are short of time, run the whole script, read its printout block by block against the code below, and answer Checkpoints 8 to 12; finish typing the blocks at home.

Two Python words you will meet: `dtype=str` tells pandas to read every column as text; `assert` stops the script with an error if the condition after it is false.

Set-up block:

```python
import os
import sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
log = []   # one entry per data-quality fix: (source, problem, rows affected)
```

### E1. Extract

```python
# [e1] EXTRACT: read each source exactly as it arrives (every column as text)
print("=== [e1] Extract ===")
nw = pd.read_csv(os.path.join(RAW, "pos_northwest.csv"), dtype=str)
so = pd.read_csv(os.path.join(RAW, "pos_south.csv"), dtype=str)
ea = pd.read_csv(os.path.join(RAW, "pos_east.csv"), dtype=str)
for name, t in [("pos_northwest", nw), ("pos_south", so), ("pos_east", ea)]:
    print(f"{name}: {len(t)} rows, columns = {list(t.columns)}")
print()
```

**What to look for:** three different sets of column names. Count the rows of each file.

### E2. Same column names

```python
# [e2] TRANSFORM 1: give the three sources the same column names
print("=== [e2] Same column names ===")
nw = nw.rename(columns={"txn_date": "date_raw", "State": "state", "District": "district",
                        "Category": "category", "Sales (Rs '000)": "sales_raw"})
so = so.rename(columns={"month": "date_raw", "state_name": "state", "product_cat": "category", "sales_lakh": "sales_raw"})
ea = ea.rename(columns={"period": "date_raw", "st": "state", "dist": "district", "cat": "category", "amount_rs": "sales_raw"})
print(list(nw.columns), "\n")
```

### E3. Drop summary rows

```python
# [e3] TRANSFORM 2: drop rows that are not data (the East file ends with a Grand Total row)
print("=== [e3] Drop summary rows ===")
total_rows = ea["date_raw"].str.contains("Total", case=False)
log.append(("pos_east", "Grand Total row removed", int(total_rows.sum())))
ea = ea[~total_rows].copy()
print("removed", int(total_rows.sum()), "row from pos_east\n")
```

### E4. Dates

```python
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
```

### E5. Units

```python
# [e5] TRANSFORM 4: one unit -> Rs lakh (1 lakh = 100 thousand = 1,00,000 rupees)
print("=== [e5] Units ===")
nw["sales_lakh"] = nw["sales_raw"].astype(float) / 100                          # Rs thousand -> lakh
so["sales_lakh"] = so["sales_raw"].astype(float)                                # already lakh
ea["sales_lakh"] = ea["sales_raw"].str.replace(",", "").astype(float) / 100000   # "27,20,000" rupees -> lakh
log += [("pos_northwest", "Rs thousand divided by 100", len(nw)),
        ("pos_east", "Indian digit grouping removed; rupees divided by 1,00,000", len(ea))]
print("East example:", ea["sales_raw"].iloc[0], "rupees ->", ea["sales_lakh"].iloc[0], "lakh\n")
```

### E6. Spellings

```python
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
```

**What to look for:** exactly 8 state names and 4 category names in the printout.

### E7. Duplicates

```python
# [e7] TRANSFORM 6: remove duplicates (same district, month and category twice)
print("=== [e7] Duplicates ===")
dup = allr.duplicated(subset=["date_key", "district", "category"], keep="first")
for src, n in allr[dup].groupby("source").size().items():
    log.append((src, "duplicate row removed", int(n)))
allr = allr[~dup].reset_index(drop=True)
print("removed", int(dup.sum()), "duplicate rows; rows left:", len(allr), "\n")
```

### E8. Checks before loading

```python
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
```

**What to look for:** five lines starting with PASS. If any says FAIL, the script stops: find which transform is missing.

### E9. Load the star schema

```python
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
```

### E10. Reconcile with the reference file

```python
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
```

### E11. The data-quality log

```python
# [e11] The data-quality log: what was fixed, where, in how many rows
logdf = pd.DataFrame(log, columns=["source", "fix", "rows"])
logdf.to_csv(os.path.join(OUT, "etl_quality_log.csv"), index=False)
print("\n=== [e11] Data-quality log ===")
print(logdf.to_string(index=False))
```

**Checkpoint 8.** Why does block E4 give `pd.to_datetime` an exact `format` for each source? What could go wrong with `01/10/2025` without it?

**Checkpoint 9.** How many rows does each source contribute after cleaning? Explain the difference from the raw row counts (this answers Checkpoint 1).

**Checkpoint 10.** Why must duplicates be removed *after* the spellings are fixed, not before?

**Checkpoint 11.** What would happen to the East region's total if the Grand Total row were loaded as data?

**Checkpoint 12.** What is the grain of `fact_sales`? Which line of the `CREATE TABLE` makes the database refuse a second row for the same district, month and category?

## Part 5. The same OLAP questions in SQL (13 minutes)

Run `python code/step3_olap_sql.py`, or run the queries one by one on the week's website (Tuesday tab, Part 5), where the same star schema runs in the browser. You can also open `outputs/retail_star.db` in DB Browser for SQLite and paste the queries into its *Execute SQL* tab.

```python
import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "outputs")
con = sqlite3.connect(os.path.join(OUT, "retail_star.db"))

def run(sql, name):
    """Run a query, print the result, save it as CSV."""
    t = pd.read_sql(sql, con)
    t.to_csv(os.path.join(OUT, name), index=False)
    print(t.to_string(index=False), "\n")
    return t
```

### Q1. Roll-up to region (the star join)

```python
# [q1] The star join: the fact table joined to its dimensions, rolled up to region
print("=== [q1] Roll-up to region (star join + GROUP BY) ===")
q1 = run("""
SELECT g.region, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region
ORDER BY g.region;""", "q1_region.csv")
```

### Q2. State rows, region subtotals and a grand total

```python
# [q2] ROLLUP-style totals: state rows, region subtotals and a grand total, stacked with UNION ALL
print("=== [q2] State, region subtotal and grand total (UNION ALL) ===")
q2 = run("""
SELECT region, state, sales_lakh FROM (
  SELECT g.region, g.state, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh, 0 AS lvl
  FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
  GROUP BY g.region, g.state
  UNION ALL
  SELECT g.region, '(all states)', ROUND(SUM(f.sales_lakh), 2), 1
  FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
  GROUP BY g.region
  UNION ALL
  SELECT '(all regions)', '(all states)', ROUND(SUM(f.sales_lakh), 2), 2
  FROM fact_sales f)
ORDER BY lvl = 2, region, lvl, state;""", "q2_rollup.csv")
```

### Q3. Drill-down: districts of the West

```python
# [q3] Drill-down: West -> state -> district (add a finer level to GROUP BY)
print("=== [q3] Drill-down: districts of the West region ===")
q3 = run("""
SELECT g.state, g.district, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;""", "q3_drill_west.csv")
```

### Q4. Slice: October 2025

```python
# [q4] Slice: fix one member of the time dimension (October 2025)
print("=== [q4] Slice: October 2025, by state ===")
q4 = run("""
SELECT g.state, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.month_name = 'Oct' AND d.year = 2025
GROUP BY g.state
ORDER BY sales_lakh DESC;""", "q4_slice_oct.csv")
```

### Q5. Dice

```python
# [q5] Dice: a sub-cube, two states x two categories x four quarters
print("=== [q5] Dice: {Maharashtra, Tamil Nadu} x {Apparel, Electronics} ===")
q5 = run("""
SELECT g.state, p.category, d.quarter, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE g.state IN ('Maharashtra', 'Tamil Nadu')
  AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state, p.category, d.quarter
ORDER BY g.state, p.category, d.quarter;""", "q5_dice.csv")
```

### Q6. Pivot as a cross-tab

```python
# [q6] Pivot in SQL: turn category rows into columns with CASE WHEN (a cross-tab)
print("=== [q6] Pivot: region x category cross-tab ===")
q6 = run("""
SELECT g.region,
  ROUND(SUM(CASE WHEN p.category = 'Apparel'        THEN f.sales_lakh END), 2) AS apparel,
  ROUND(SUM(CASE WHEN p.category = 'Electronics'    THEN f.sales_lakh END), 2) AS electronics,
  ROUND(SUM(CASE WHEN p.category = 'Grocery'        THEN f.sales_lakh END), 2) AS grocery,
  ROUND(SUM(CASE WHEN p.category = 'Home & Kitchen' THEN f.sales_lakh END), 2) AS home_kitchen,
  ROUND(SUM(f.sales_lakh), 2) AS total
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY g.region
ORDER BY g.region;""", "q6_pivot_sql.csv")
```

### Q7. Check SQL against pandas

```python
# [q7] The same cross-tab with pandas pivot_table, and a check against the SQL answer
print("=== [q7] pandas pivot_table on the warehouse, compared with SQL ===")
flat = pd.read_sql("""SELECT g.region, g.state, g.district, p.category, d.quarter, d.month_name, f.sales_lakh
                      FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
                      JOIN dim_product p ON p.product_key = f.product_key
                      JOIN dim_date d ON d.date_key = f.date_key""", con)
pv = pd.pivot_table(flat, values="sales_lakh", index="region", columns="category", aggfunc="sum",
                    margins=True, margins_name="Total Result").round(2)
print(pv.to_string(), "\n")
same = (pv.drop("Total Result").values.round(2) == q6.drop(columns="region").values).all()
print("SQL cross-tab equals pandas pivot_table:", bool(same))
calc = pd.read_csv(os.path.join(OUT, "p7a_region_by_category.csv"), index_col=0)
print("warehouse pivot equals the Calc/pandas pivot from Step 1:", bool((calc.values.round(2) == pv.values).all()), "\n")
```

### Q8. Chart: category mix by region

```python
# [q8] Chart: category mix of each region (shares of the region's sales)
print("=== [q8] Chart ===")
share = pv.drop("Total Result").drop(columns="Total Result")
share = share.div(share.sum(axis=1), axis=0) * 100
fig, ax = plt.subplots(figsize=(8, 3.6))
left = pd.Series(0.0, index=share.index)
for cat, c in zip(share.columns, ["#2747a8", "#0d7568", "#a86400", "#8a5cc2"]):
    ax.barh(share.index, share[cat], left=left, color=c, label=cat)
    for i, (l, v) in enumerate(zip(left, share[cat])):
        ax.text(l + v / 2, i, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=9)
    left += share[cat]
ax.set_xlabel("Share of the region's 2025 sales, %"); ax.set_xlim(0, 100)
ax.set_title("Saathi Bazaar (fictional): category mix by region")
ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(.5, -.22))
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_category_mix.png"), dpi=150)
print("saved outputs/fig_category_mix.png")
print(share.round(1).to_string())
con.close()
```

**Checkpoint 13.** Write one SQL query that rolls up to **state** for **Q4 only** (a slice plus a roll-up), sorted from largest to smallest. Which state is first?

**Checkpoint 14.** Why does Q2 need UNION ALL in SQLite? What would PostgreSQL let you write instead?

**Checkpoint 15.** Which region has the highest share of Electronics in its sales? Remembering that the data is fictional, what real-world reasons could produce such a pattern, and how would you test one of them?

## Part 6. Save and hand in (5 minutes)

- [ ] `week02_pivots.ods` with pivots P1 to P7, one per sheet
- [ ] `outputs/` contains the CSV files, `fig_region_month.png`, `fig_category_mix.png` and `retail_star.db`
- [ ] Your answers to Checkpoints 1 to 15, in a file `week02_answers.md`
- [ ] All of the above pushed to your GitHub lab portfolio, folder `week02/`

## If something goes wrong

| Problem | Likely cause | What to do |
| --- | --- | --- |
| Pivot shows **Count - sales_lakh** | Calc picked Count | Double-click the data field, choose Sum |
| sales_lakh is left-aligned text in Calc | Wrong separator or locale in Text Import | Re-open the file, choose comma only, and set the column type to Standard |
| `FileNotFoundError` in Python | The terminal is not in the `tue_olap_etl` folder | `cd` into the folder, or run the scripts from it |
| `No module named pandas` | pandas not installed | `pip install pandas matplotlib`, or use Anaconda Prompt |
| `no such table: fact_sales` | Step 3 ran before Step 2 | Run `python code/step2_etl.py` first |
| An AssertionError at E8 | A transform step was skipped or changed | Re-run the blocks in order from E1 |
