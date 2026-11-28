# Lab L1 report: OLAP three ways (pivot tables, ETL and SQL)

Week 2 · Tuesday · Solution manual with real outputs · Saathi Bazaar (fictional data) · CO1

## How this report was made

Every step of the lab manual was run on the course Python (pandas, matplotlib, SQLite). The code below is copied from the scripts in `code/`, and every output block, table and chart is pasted from that run. LibreOffice Calc gives the same numbers as the pandas lines (Calc shows them with its own layout and the label *Total Result*). All Saathi Bazaar figures are fictional; sales are in Rs lakh.

## Part 1. The data

```text
python data/make_data.py
```

```text
clean rows: 1152 | total sales (Rs lakh): 13083.0
raw rows: northwest 672 | south 252 (incl. 12 duplicates) | east 241 (incl. Grand Total)
```

The clean file has 24 districts × 12 months × 4 categories = 1,152 rows. The South file has 12 rows too many (duplicates) and the East file one (a Grand Total line). These are problems you fix in Part 4, so the raw files are bigger than the clean file on purpose.

Set-up block of `step1_pivots.py`:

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

```text
1152 rows and 8 columns
region       state        district   month month_name quarter       category  sales_lakh
  West Maharashtra Mumbai Suburban 2025-01        Jan      Q1        Grocery       36.76
  West Maharashtra Mumbai Suburban 2025-01        Jan      Q1        Apparel       15.02
  West Maharashtra Mumbai Suburban 2025-01        Jan      Q1    Electronics       20.13
  West Maharashtra Mumbai Suburban 2025-01        Jan      Q1 Home & Kitchen       10.60
  West Maharashtra Mumbai Suburban 2025-02        Feb      Q1        Grocery       35.00
states: 8 | districts: 24 | months: 12 | categories: 4
total sales, Rs lakh: 13083.0
```

Each row is one district, one month and one category: this is the **grain** of the data. Eight states, 24 districts, 12 months and 4 categories give 1,152 rows, and the year's sales are 13,083.00 lakh (about Rs 131 crore).

## Part 2. Pivot tables: roll-up and drill-down

### P1. Sales by state and district

Calc: Insert > Pivot Table… > Current selection; Row Fields = state, district; Data Fields = Sum - sales_lakh.

```python
# [p1] District level: Row Fields = state, district; Data Field = Sum - sales_lakh
print("=== [p1] Sales by state and district (the most detailed geography) ===")
p1 = pd.pivot_table(df, values="sales_lakh", index=["state", "district"], aggfunc="sum")
save(p1, "p1_district.csv")
```

```text
                               sales_lakh
state         district                   
Gujarat       Ahmedabad            805.06
              Surat                693.34
              Vadodara             432.01
Karnataka     Bengaluru Urban     1152.58
              Mysuru               328.29
Maharashtra   Mumbai Suburban     1197.52
              Nagpur               514.81
              Nashik               399.59
              Pune                 873.95
Odisha        Cuttack              256.53
              Khordha              414.00
Punjab        Amritsar             357.10
              Jalandhar            294.02
              Ludhiana             474.30
Tamil Nadu    Chennai              978.49
              Coimbatore           508.86
              Madurai              362.42
Uttar Pradesh Agra                 351.22
              Kanpur Nagar         451.48
              Lucknow              602.46
              Varanasi             322.92
West Bengal   Darjeeling           199.69
              Howrah               373.18
              Kolkata              739.18
```

The most detailed geography: one row per district, grouped under its state. Calc also shows a subtotal under each state and a Total Result of 13,083.00. pandas does not add subtotals here; Steps p2 and p3 show them as roll-ups.

### P2. Roll-up: district → state

```python
# [p2] Roll-up district -> state: remove district from Row Fields
print("=== [p2] Roll-up: district -> state ===")
p2 = pd.pivot_table(df, values="sales_lakh", index="state", aggfunc="sum",
                    margins=True, margins_name="Total Result")
save(p2, "p2_rollup_state.csv")
```

```text
               sales_lakh
state                    
Gujarat           1930.41
Karnataka         1480.87
Maharashtra       2985.87
Odisha             670.53
Punjab            1125.42
Tamil Nadu        1849.77
Uttar Pradesh     1728.08
West Bengal       1312.05
Total Result     13083.00
```

Rolling up added each state's districts together: 24 numbers became 8, and the total is unchanged at 13,083.00. Maharashtra is largest because it has four districts, including Mumbai Suburban, the biggest one. A bigger total does not mean a better-run state: it mostly reflects more stores.

### P3. Roll-up: state → region

```python
# [p3] Roll-up state -> region: Row Fields = region only
print("=== [p3] Roll-up: state -> region ===")
p3 = pd.pivot_table(df, values="sales_lakh", index="region", aggfunc="sum",
                    margins=True, margins_name="Total Result")
save(p3, "p3_rollup_region.csv")
```

```text
              sales_lakh
region                  
East             1982.58
North            2853.50
South            3330.64
West             4916.28
Total Result    13083.00
```

Four regions. The West is largest at 4,916.28 lakh, 37.6% of the chain. The total is still 13,083.00: a roll-up changes how the total is split, never the total itself.

### P4. Drill-down: West → state → district, by quarter

```python
# [p4] Drill-down: West region -> its states -> districts, by quarter
print("=== [p4] Drill-down: West region -> state -> district, by quarter ===")
west = df[df.region == "West"]
p4 = pd.pivot_table(west, values="sales_lakh", index=["state", "district"], columns="quarter",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p4, "p4_drilldown_west.csv")
```

```text
quarter                            Q1       Q2       Q3       Q4  Total Result
state        district                                                         
Gujarat      Ahmedabad         184.72   185.66   195.35   239.33        805.06
             Surat             156.16   169.53   165.46   202.19        693.34
             Vadodara           95.12   107.95   102.05   126.89        432.01
Maharashtra  Mumbai Suburban   259.62   288.23   302.48   347.19       1197.52
             Nagpur            114.65   125.64   129.25   145.27        514.81
             Nashik             89.78    94.71    96.16   118.94        399.59
             Pune              196.35   209.02   219.17   249.41        873.95
Total Result                  1096.40  1180.74  1209.92  1429.22       4916.28
```

Drilling down splits the West's 4,916.28 into 7 districts and 4 quarters. Every district's best quarter is Q4, which holds October (Diwali fell in October in 2025) and November (the wedding season). This seasonal pattern is built into the fictional data on purpose; in real retail data you would test it, not assume it.

## Part 3. Pivot tables: slice, dice and pivot

### P5. Slice: October 2025

```python
# [p5] Slice: Filter month = 2025-10 (October, the Diwali month); Rows = state, Columns = category
print("=== [p5] Slice: October 2025 only ===")
oct25 = df[df.month == "2025-10"]
p5 = pd.pivot_table(oct25, values="sales_lakh", index="state", columns="category",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p5, "p5_slice_oct2025.csv")
```

```text
category       Apparel  Electronics  Grocery  Home & Kitchen  Total Result
state                                                                     
Gujarat          42.82        63.64    82.00           30.41        218.87
Karnataka        30.49        55.78    58.51           22.29        167.07
Maharashtra      68.08        97.12   121.54           44.37        331.11
Odisha           14.25        18.57    30.55           10.33         73.70
Punjab           28.32        34.18    44.63           16.33        123.46
Tamil Nadu       38.21        68.46    68.98           25.22        200.87
Uttar Pradesh    43.09        55.96    64.90           25.34        189.29
West Bengal      28.85        32.04    56.38           21.29        138.56
Total Result    294.11       425.75   527.49          195.58       1442.93
```

A slice fixes one dimension at one value: month = 2025-10. October's total is 1,442.93 lakh against an average month of 1,090.25, so the festive month is about 32% above average. Electronics and Apparel rise most in October, which is why retailers stock up before Diwali.

### P6. Dice: {Maharashtra, Tamil Nadu} × {Apparel, Electronics}

```python
# [p6] Dice: two states x two categories, by quarter
print("=== [p6] Dice: {Maharashtra, Tamil Nadu} x {Apparel, Electronics}, by quarter ===")
dice = df[df.state.isin(["Maharashtra", "Tamil Nadu"]) & df.category.isin(["Apparel", "Electronics"])]
p6 = pd.pivot_table(dice, values="sales_lakh", index=["state", "category"], columns="quarter",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p6, "p6_dice.csv")
```

```text
quarter                       Q1      Q2      Q3      Q4  Total Result
state        category                                                 
Maharashtra  Apparel      113.57  134.28  129.04  176.58        553.47
             Electronics  157.69  185.03  179.68  224.63        747.03
Tamil Nadu   Apparel       66.57   76.83   77.32  102.48        323.20
             Electronics  111.63  131.78  127.61  159.14        530.16
Total Result              449.46  527.92  513.65  662.83       2153.86
```

A dice keeps a sub-block on two or more dimensions: 2 states × 2 categories × 4 quarters = 16 cells. Maharashtra sells more of both, as a larger state should. To compare the two states fairly you would divide by the number of stores or by population.

### P7. Pivot: region × category, rotated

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

```text
category      Apparel  Electronics  Grocery  Home & Kitchen  Total Result
region                                                                   
East           363.57       412.07   945.15          261.79       1982.58
North          597.55       687.67  1205.29          362.99       2853.50
South          576.85       955.75  1385.71          412.33       3330.64
West           907.70      1227.18  2142.67          638.73       4916.28
Total Result  2445.67      3282.67  5678.82         1675.84      13083.00 

region             East    North    South     West  Total Result
category                                                        
Apparel          363.57   597.55   576.85   907.70       2445.67
Electronics      412.07   687.67   955.75  1227.18       3282.67
Grocery          945.15  1205.29  1385.71  2142.67       5678.82
Home & Kitchen   261.79   362.99   412.33   638.73       1675.84
Total Result    1982.58  2853.50  3330.64  4916.28      13083.00 

same numbers, rotated: True
```

The second table is the first turned on its side: the same 25 numbers, and pandas prints `same numbers, rotated: True`. Pivoting changes the view, never the numbers. Read across a row to compare categories within a region; read down a column to compare regions within a category.

### P8. Chart: monthly sales by region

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

```text
saved outputs/fig_region_month.png
peak month for every region: {'East': '2025-10', 'North': '2025-10', 'South': '2025-10', 'West': '2025-10'}
```

![Monthly sales by region, Saathi Bazaar (fictional), 2025](outputs/fig_region_month.png)

October is the peak month in all four regions. The West line sits highest because it has the most and the largest districts. The chart is saved as `outputs/fig_region_month.png`.

## Part 4. ETL in Python

Set-up block of `step2_etl.py`:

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

```text
pos_northwest: 672 rows, columns = ['txn_date', 'State', 'District', 'Category', "Sales (Rs '000)"]
pos_south: 252 rows, columns = ['month', 'state_name', 'district', 'product_cat', 'sales_lakh']
pos_east: 241 rows, columns = ['period', 'st', 'dist', 'cat', 'amount_rs']
```

Three files, three layouts: different column names, and the sales column is in Rs thousand, Rs lakh and rupees. Reading every column as text (`dtype=str`) means nothing is converted by guesswork on the way in. The South file has 252 rows for 240 district-month-category cells: a first sign of duplicates.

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

```text
['date_raw', 'state', 'district', 'category', 'sales_raw']
```

Renaming gives all three sources the same five column names, so they can be stacked into one table later. This is the cheapest transform and always comes first.

### E3. Drop summary rows

```python
# [e3] TRANSFORM 2: drop rows that are not data (the East file ends with a Grand Total row)
print("=== [e3] Drop summary rows ===")
total_rows = ea["date_raw"].str.contains("Total", case=False)
log.append(("pos_east", "Grand Total row removed", int(total_rows.sum())))
ea = ea[~total_rows].copy()
print("removed", int(total_rows.sum()), "row from pos_east\n")
```

```text
removed 1 row from pos_east
```

Exports from accounting systems often end with a total line. If it is loaded, every East total doubles. Removing it by a rule (any row whose period contains 'Total') is safer than deleting it by hand.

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

```text
  date_raw  date_key
01/01/2025    202501
01/01/2025    202501
date_raw  date_key
  Jan-25    202501
  Jan-25    202501
```

Each source writes dates its own way (`01/10/2025`, `2025-10`, `Oct-25`). Giving `pd.to_datetime` the exact format for each source avoids silent mistakes, such as reading 01/10/2025 as January 10. The result is one integer key, YYYYMM, the key of the date dimension.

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

```text
East example: 29,92,000 rupees -> 29.92 lakh
```

All sales are now in Rs lakh: thousand ÷ 100, rupees ÷ 1,00,000. The East file writes rupees with Indian digit grouping (`27,20,000` = 27 lakh 20 thousand), so the commas are removed before converting.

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

```text
states now: ['Gujarat', 'Karnataka', 'Maharashtra', 'Odisha', 'Punjab', 'Tamil Nadu', 'Uttar Pradesh', 'West Bengal']
categories now: ['Apparel', 'Electronics', 'Grocery', 'Home & Kitchen']
```

Spaces are trimmed first, then misspellings are fixed with written lookup tables: MAHARASHTRA and Maharastra become Maharashtra, U.P. and UP become Uttar Pradesh, Orissa becomes Odisha (the state's name since 2011), Bangalore Urban becomes Bengaluru Urban. Every source now uses exactly 8 state names and 4 category names. Because the fix is code, next month's load is fixed the same way.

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

```text
removed 12 duplicate rows; rows left: 1152
```

A duplicate is the same district, month and category twice. The check uses this key, not the whole row, so it would also catch a repeated row with a slightly different number. It runs after the spelling fix: before it, 'TN' and 'Tamil Nadu' rows would not look like duplicates.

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

```text
PASS  no missing values
PASS  every state known
PASS  sales positive
PASS  one row per district x month x category
PASS  24 districts x 12 months x 4 categories = 1152 rows
```

Five checks run before anything is loaded. If any fails, `assert` stops the script, so a bad file can never reach the warehouse. The last check is the strongest: the grain says there must be exactly 24 × 12 × 4 = 1,152 rows.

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

```text
dim_date: 12 rows
dim_product: 4 rows
dim_geography: 24 rows
fact_sales: 1152 rows
 date_key  product_key  geo_key  sales_lakh
   202501            3        6       36.76
   202501            1        6       15.02
   202501            2        6       20.13
```

The star schema: three small dimension tables (12 months, 4 categories, 24 districts) and one fact table with 1,152 rows. The fact table holds only keys and the measure. The keys are **surrogate keys**, plain integers the warehouse makes (geo_key 1 to 24), and the fact table's primary key is the combination (date_key, product_key, geo_key), which is the grain.

Two of the dimension tables, as saved in `outputs/`:

| product_key | category |
| --- | --- |
| 1 | Apparel |
| 2 | Electronics |
| 3 | Grocery |
| 4 | Home & Kitchen |


| geo_key | district | state | region |
| --- | --- | --- | --- |
| 1 | Ahmedabad | Gujarat | West |
| 2 | Surat | Gujarat | West |
| 3 | Vadodara | Gujarat | West |
| 4 | Bengaluru Urban | Karnataka | South |
| 5 | Mysuru | Karnataka | South |
| 6 | Mumbai Suburban | Maharashtra | West |
| 7 | Nagpur | Maharashtra | West |
| 8 | Nashik | Maharashtra | West |
| 9 | Pune | Maharashtra | West |
| 10 | Cuttack | Odisha | East |
| 11 | Khordha | Odisha | East |
| 12 | Amritsar | Punjab | North |
| 13 | Jalandhar | Punjab | North |
| 14 | Ludhiana | Punjab | North |
| 15 | Chennai | Tamil Nadu | South |
| 16 | Coimbatore | Tamil Nadu | South |
| 17 | Madurai | Tamil Nadu | South |
| 18 | Agra | Uttar Pradesh | North |
| 19 | Kanpur Nagar | Uttar Pradesh | North |
| 20 | Lucknow | Uttar Pradesh | North |
| 21 | Varanasi | Uttar Pradesh | North |
| 22 | Darjeeling | West Bengal | East |
| 23 | Howrah | West Bengal | East |
| 24 | Kolkata | West Bengal | East |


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

```text
rows in both: 1152 | only in one: 0
largest difference, Rs lakh: 0.0
total: reference 13083.0 | warehouse 13083.0
```

Reconciliation: every one of the 1,152 cells in the warehouse matches the reference extract used in Calc, the largest difference is 0, and the totals agree. This is how an ETL is accepted: its output is checked against an independent source.

### E11. The data-quality log

```python
# [e11] The data-quality log: what was fixed, where, in how many rows
logdf = pd.DataFrame(log, columns=["source", "fix", "rows"])
logdf.to_csv(os.path.join(OUT, "etl_quality_log.csv"), index=False)
print("\n=== [e11] Data-quality log ===")
print(logdf.to_string(index=False))
```

```text
       source                                                       fix  rows
     pos_east                                   Grand Total row removed     1
pos_northwest                              date converted to YYYYMM key   672
    pos_south                              date converted to YYYYMM key   252
     pos_east                              date converted to YYYYMM key   240
pos_northwest                                Rs thousand divided by 100   672
     pos_east Indian digit grouping removed; rupees divided by 1,00,000   240
pos_northwest                                 spaces trimmed from state    72
     pos_east                              spaces trimmed from district   240
     pos_east                               state spelling standardised   150
pos_northwest                               state spelling standardised   336
    pos_south                               state spelling standardised   169
    pos_south                            district spelling standardised    25
    pos_south                            category spelling standardised   252
    pos_south                                     duplicate row removed    12
```

The data-quality log is the audit trail. It shows, for each source, what was fixed and in how many rows: 655 rows with a non-standard state name, 12 duplicates, one Grand Total row, and the unit and date conversions. If a manager questions a number, the log shows what happened to the raw data.

## Part 5. OLAP in SQL

Set-up block of `step3_olap_sql.py`:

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

### Q1. Roll-up to region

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

```text
region  sales_lakh
  East     1982.58
 North     2853.50
 South     3330.64
  West     4916.28
```

The star join: the fact table is joined to dim_geography on geo_key, then grouped by region. The four numbers match Calc pivot P3 exactly.

### Q2. State rows, region subtotals and grand total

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

```text
       region         state  sales_lakh
         East        Odisha      670.53
         East   West Bengal     1312.05
         East  (all states)     1982.58
        North        Punjab     1125.42
        North Uttar Pradesh     1728.08
        North  (all states)     2853.50
        South     Karnataka     1480.87
        South    Tamil Nadu     1849.77
        South  (all states)     3330.64
         West       Gujarat     1930.41
         West   Maharashtra     2985.87
         West  (all states)     4916.28
(all regions)  (all states)    13083.00
```

A ROLLUP built by hand. The first SELECT gives state rows, the second the region subtotals ('(all states)'), the third the grand total. The `lvl` column only orders the rows so that each subtotal comes after its states, as in Calc.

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

```text
      state        district  sales_lakh
Maharashtra Mumbai Suburban     1197.52
Maharashtra            Pune      873.95
    Gujarat       Ahmedabad      805.06
    Gujarat           Surat      693.34
Maharashtra          Nagpur      514.81
    Gujarat        Vadodara      432.01
Maharashtra          Nashik      399.59
```

Drill-down is a finer GROUP BY (state, district) with a WHERE on the region. Mumbai Suburban and Pune are the West's two biggest districts.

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

```text
        state  sales_lakh
  Maharashtra      331.11
      Gujarat      218.87
   Tamil Nadu      200.87
Uttar Pradesh      189.29
    Karnataka      167.07
  West Bengal      138.56
       Punjab      123.46
       Odisha       73.70
```

A slice is a WHERE on one dimension member: October 2025. The total of this column is 1,442.93, the same as Calc pivot P5.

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

```text
      state    category quarter  sales_lakh
Maharashtra     Apparel      Q1      113.57
Maharashtra     Apparel      Q2      134.28
Maharashtra     Apparel      Q3      129.04
Maharashtra     Apparel      Q4      176.58
Maharashtra Electronics      Q1      157.69
Maharashtra Electronics      Q2      185.03
Maharashtra Electronics      Q3      179.68
Maharashtra Electronics      Q4      224.63
 Tamil Nadu     Apparel      Q1       66.57
 Tamil Nadu     Apparel      Q2       76.83
 Tamil Nadu     Apparel      Q3       77.32
 Tamil Nadu     Apparel      Q4      102.48
 Tamil Nadu Electronics      Q1      111.63
 Tamil Nadu Electronics      Q2      131.78
 Tamil Nadu Electronics      Q3      127.61
 Tamil Nadu Electronics      Q4      159.14
```

A dice is a WHERE with IN lists on two dimensions. The 16 rows are the 16 cells of Calc pivot P6, in long format (one row per cell).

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

```text
region  apparel  electronics  grocery  home_kitchen   total
  East   363.57       412.07   945.15        261.79 1982.58
 North   597.55       687.67  1205.29        362.99 2853.50
 South   576.85       955.75  1385.71        412.33 3330.64
  West   907.70      1227.18  2142.67        638.73 4916.28
```

SQL has no pivot button, so the cross-tab is written with `SUM(CASE WHEN ... THEN ... END)`, one column per category. It is the same table as Calc pivot P7.

### Q7. SQL against pandas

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

```text
category      Apparel  Electronics  Grocery  Home & Kitchen  Total Result
region                                                                   
East           363.57       412.07   945.15          261.79       1982.58
North          597.55       687.67  1205.29          362.99       2853.50
South          576.85       955.75  1385.71          412.33       3330.64
West           907.70      1227.18  2142.67          638.73       4916.28
Total Result  2445.67      3282.67  5678.82         1675.84      13083.00 

SQL cross-tab equals pandas pivot_table: True
warehouse pivot equals the Calc/pandas pivot from Step 1: True
```

pandas `pivot_table` on the warehouse gives the same numbers as the SQL cross-tab and as the Step 1 pivot of the clean file. Three tools, one answer: the warehouse can be trusted.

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

```text
saved outputs/fig_category_mix.png
category  Apparel  Electronics  Grocery  Home & Kitchen
region                                                 
East         18.3         20.8     47.7            13.2
North        20.9         24.1     42.2            12.7
South        17.3         28.7     41.6            12.4
West         18.5         25.0     43.6            13.0
```

![Category mix by region, Saathi Bazaar (fictional), 2025](outputs/fig_category_mix.png)

Shares make regions of different sizes comparable. Grocery is the largest category everywhere, but the East has the highest grocery share (47.7%) and the South the highest electronics share (28.7%). A difference in shares is about the mix of what people buy; a difference in totals is mostly about size.

## Answers to the checkpoint questions

**Checkpoint 1.** The 13 extra raw rows are 12 duplicate rows in the South file (an upload that was retried) and 1 Grand Total line at the end of the East file. Part 4 removes both.

**Checkpoint 2.** All three Total Results are 13,083.00. A roll-up only changes how the total is divided (by district, by state, by region); it never adds or loses sales. If the totals differ, a filter is still switched on or a field is a Count instead of a Sum.

**Checkpoint 3.** Maharashtra is the largest state, and inside it Mumbai Suburban is the largest district:

```sql
SELECT g.state, g.district, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.state = (SELECT g2.state
FROM fact_sales f2
JOIN dim_geography g2 ON g2.geo_key = f2.geo_key
GROUP BY g2.state
ORDER BY SUM(f2.sales_lakh) DESC LIMIT 1)
GROUP BY g.district
ORDER BY sales_lakh DESC LIMIT 1;
```

Output (1 row):

| state | district | sales_lakh |
| --- | --- | --- |
| Maharashtra | Mumbai Suburban | 1197.52 |


It does not mean Maharashtra is best-run. It has more districts and larger ones. To compare performance you would need sales per store, per square foot or per head of population, and costs, not just total sales.

**Checkpoint 4.** Q4 (October to December) is the highest quarter for every West district. October 2025 had Diwali, when households buy clothes, electronics and gifts, and November is the wedding season. (In this fictional data the festive effect is built in; with real data you would check it, for example against the same quarter in other years.)

**Checkpoint 5.** October's total is 1,442.93 lakh; an average month is 13,083.00 ÷ 12 = 1,090.25 lakh, so October is about 32% above average.

**Checkpoint 6.** Maharashtra's share of the diced block:

```sql
SELECT g.state, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh, ROUND(100.0 * SUM(f.sales_lakh) / (SELECT SUM(f2.sales_lakh)
FROM fact_sales f2
JOIN dim_geography g2 ON g2.geo_key = f2.geo_key
JOIN dim_product p2 ON p2.product_key = f2.product_key
WHERE g2.state IN ('Maharashtra', 'Tamil Nadu') AND p2.category IN ('Apparel', 'Electronics')), 1) AS share_pct
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
WHERE g.state IN ('Maharashtra', 'Tamil Nadu') AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state;
```

Output (2 rows):

| state | sales_lakh | share_pct |
| --- | --- | --- |
| Maharashtra | 1300.50 | 60.40 |
| Tamil Nadu | 853.36 | 39.60 |


A bigger total does not make Maharashtra "better": it has four store districts against Tamil Nadu's three, and a larger population. Divide by the number of stores (or districts served), by population, or by floor area before comparing.

**Checkpoint 7.** No number changed. Only the layout changed: categories moved from the columns to the rows and regions from the rows to the columns. The Total Result is still 13,083.00.

**Checkpoint 8.** The three sources write dates differently. `01/10/2025` is 1 October in India (day first) but 10 January in the American convention (month first). Without a format, pandas may guess, and a wrong guess silently moves sales to the wrong month. An exact format either parses correctly or stops with an error.

**Checkpoint 9.** After cleaning: North-West 672 rows (14 districts × 12 months × 4 categories), South 240 (5 × 48), East 240 (5 × 48), total 1,152. The South file lost its 12 duplicates (252 → 240) and the East file its Grand Total line (241 → 240).

**Checkpoint 10.** Two copies of one record may be spelt differently, for example one with `TN` and one with `Tamil Nadu`, or `home & kitchen` and `home and kitchen`. Before the spellings are fixed they do not look identical, so a duplicate check would miss them.

**Checkpoint 11.** The Grand Total row repeats the sum of all East rows. Loaded as data it would double the East region's sales (from 1,982.58 to twice that), and every share and ranking that includes the East would be wrong.

**Checkpoint 12.** The grain is one district, one month and one product category. `PRIMARY KEY (date_key, product_key, geo_key)` in `CREATE TABLE fact_sales` makes SQLite refuse a second row with the same three keys.

**Checkpoint 13.** One possible answer:

```sql
SELECT g.state, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.quarter = 'Q4'
GROUP BY g.state
ORDER BY sales_lakh DESC;
```

Output (8 rows):

| state | sales_lakh |
| --- | --- |
| Maharashtra | 860.81 |
| Gujarat | 568.41 |
| Tamil Nadu | 528.71 |
| Uttar Pradesh | 508.23 |
| Karnataka | 430.72 |
| West Bengal | 380.61 |
| Punjab | 326.56 |
| Odisha | 194.60 |


**Checkpoint 14.** SQLite has no `GROUP BY ROLLUP`, so each level of subtotal is a separate GROUP BY query, and UNION ALL stacks their results (UNION ALL keeps every row; UNION would also remove identical rows). In PostgreSQL you can write `GROUP BY ROLLUP (g.region, g.state)` and get the state rows, the region subtotals and the grand total in one query.

**Checkpoint 15.** The South has the highest Electronics share (28.7%). In the fictional data this is built in. Real reasons could be higher urban incomes (Bengaluru and Chennai), a younger workforce in IT and services, or more electronics stores per district. To test the income explanation you could add district income (or a proxy such as NFHS-5 asset ownership) as a column of dim_geography and check whether the electronics share rises with it across many districts; with only five South districts you could describe the pattern but not establish a cause.

## Common errors seen in this lab

| Error | Why it happens | Fix |
| --- | --- | --- |
| Calc pivot shows Count instead of Sum | sales_lakh was read as text, or Calc picked Count | Check the Text Import preview; double-click the data field and choose Sum |
| Total Result differs between pivots | A filter (month, region, state) is still active | Open each field's arrow and choose *All* |
| `ValueError: time data ... does not match format` | Wrong date format for a source | Use the format that matches that file: `%d/%m/%Y`, `%Y-%m` or `%b-%y` |
| `could not convert string to float: '27,20,000'` | The commas of Indian digit grouping were not removed | `.str.replace(",", "")` before `.astype(float)` |
| AssertionError at the checks | A transform was skipped, so a spelling or a duplicate is still there | Re-run the blocks in order from E1 |
| `UNIQUE constraint failed: fact_sales...` | Loading twice into an existing database | The script deletes `retail_star.db` before loading; run the whole E9 block |
| SQL totals far too large | A JOIN without its ON condition | Every JOIN needs `ON dimension.key = fact.key` |
