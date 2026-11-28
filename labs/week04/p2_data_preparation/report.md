# Studio P2 worked example: cleaning Online Retail II, with notes for Tracks A, C and D

Week 4 · Wednesday · Project Studio P2 · worked example · every output below is pasted from a real run

## 1. What this example contains

A complete data-preparation job for **Track B**, done on the real **UCI Online Retail II** data (Chen 2019, CC BY 4.0): the invoice lines of one UK online gift retailer from 1 December 2009 to 9 December 2011, in an Excel workbook with **two sheets**. Every step shows the code, the real output and what it means. Section 4 then gives short notes, with real counts, for Tracks A, C and D.

Summary of the run: the two sheets hold 1,067,371 invoice lines. After six logged steps the **clean sales file** has 1,003,357 lines (39,516 invoices, GBP 19.64 million), and the **clean customer file** has 776,596 lines from 5,852 customers. The 19,104 cancellation lines are kept in their own file.

The decision this supports (from a Track B M1): *which customers should a retention campaign target before the Christmas season?* That decision needs clean **sales** (not returns) linked to **customers**.

## 2. Track B, step by step

### Set-up block

```python
# Week 4 · Studio P2 · Track B (retail): the worked cleaning of UCI Online Retail II (Chen 2019, CC BY 4.0).
# Input : data/uci/online_retail_ii/online_retail_II.xlsx, TWO sheets: "Year 2009-2010" and "Year 2010-2011"
#         (invoice lines of one UK online gift retailer, Dec 2009 to Dec 2011).
# Output: ../outputs/trackB_*   The workbook is 45 MB and takes about 1.5 minutes to read, so the first run saves a
#         compressed copy of both sheets in ../outputs/cache/ (about 15 MB); later runs read that in a few seconds.
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
XLSX = os.path.join(ROOT, "data", "uci", "online_retail_ii", "online_retail_II.xlsx")
OUT = os.path.join(HERE, "..", "outputs")
CACHE = os.path.join(OUT, "cache", "online_retail_ii_both_sheets.csv.gz")
os.makedirs(os.path.dirname(CACHE), exist_ok=True)
pd.set_option("display.width", 130)

log = []
def value(d):
    return (d["Quantity"] * d["Price"]).sum()        # net value of a set of lines, in GBP

def record(step, problem, action, before, after):
    """One line of the cleaning log: what was wrong, what we did, how many rows (and GBP) it removed."""
    log.append({"step": step, "problem": problem, "action": action, "rows_before": len(before), "rows_removed": len(before) - len(after),
                "rows_after": len(after), "value_removed_gbp": round(value(before) - value(after))})
    print(f"LOG  step {step} | {action} | {len(before):,} -> {len(after):,} rows "
          f"({len(before) - len(after):,} removed, worth GBP {value(before) - value(after):,.0f})")
```

### Step 1. Load both sheets and stack them

```python
if os.path.exists(CACHE):
    r = pd.read_csv(CACHE, dtype={"Invoice": str, "StockCode": str, "Description": str, "Country": str, "sheet": str},
                    parse_dates=["InvoiceDate"])
    print("Read the cached copy:", os.path.basename(CACHE))
else:
    sheets = pd.read_excel(XLSX, sheet_name=None, dtype={"Invoice": str, "StockCode": str})   # None = every sheet
    r = pd.concat([s.assign(sheet=name) for name, s in sheets.items()], ignore_index=True)
    r.to_csv(CACHE, index=False, compression="gzip")
    print("Read the workbook and saved a cache of", f"{os.path.getsize(CACHE) / 1e6:.1f} MB")
print(r.groupby("sheet").size().rename("rows").to_string())
print("Stacked:", r.shape)
print(r[["Invoice", "StockCode", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]].head(3).to_string())
```

```text
Read the cached copy: online_retail_ii_both_sheets.csv.gz
sheet
Year 2009-2010    525461
Year 2010-2011    541910
Stacked: (1067371, 9)
  Invoice StockCode  Quantity         InvoiceDate  Price  Customer ID         Country
0  489434     85048        12 2009-12-01 07:45:00   6.95      13085.0  United Kingdom
1  489434    79323P        12 2009-12-01 07:45:00   6.75      13085.0  United Kingdom
2  489434    79323W        12 2009-12-01 07:45:00   6.75      13085.0  United Kingdom
```

<!--EXPLAIN B:1-->
The workbook has two sheets, "Year 2009-2010" with 525,461 lines and "Year 2010-2011" with 541,910, together 1,067,371. `sheet_name=None` reads every sheet into a dictionary, so neither year is forgotten; a common mistake is to read only the default first sheet and lose half the data. Reading the 45 MB workbook took about 1.5 minutes, so the first run saved a compressed CSV copy (15.7 MB) in `outputs/cache/`; this run read that copy, which is why the first line says "Read the cached copy". Invoice and StockCode are read as **text**: invoice numbers such as "C489449" and stock codes such as "79323P" are labels, not numbers.
<!--/EXPLAIN-->

### Step 2. Profile the raw data

```python
inv = r["Invoice"].astype(str)
profile = pd.Series({
    "invoice lines": len(r),
    "exact duplicate lines": int(r.drop(columns="sheet").duplicated().sum()),
    "cancellation lines (invoice starts with C)": int(inv.str.startswith("C").sum()),
    "lines with quantity < 0": int((r["Quantity"] < 0).sum()),
    "lines with price = 0": int((r["Price"] == 0).sum()),
    "lines with price < 0": int((r["Price"] < 0).sum()),
    "lines with no Customer ID": int(r["Customer ID"].isna().sum()),
    "lines with no Description": int(r["Description"].isna().sum()),
    "invoices starting with A (bad-debt adjustments)": int(inv.str.startswith("A").sum()),
}, name="count")
print(profile.to_string())
profile.to_csv(os.path.join(OUT, "trackB_profile_before.csv"))
RAW = {"invoices": r["Invoice"].nunique(), "customers": r["Customer ID"].nunique(), "revenue": (r["Quantity"] * r["Price"]).sum(),
       "first": r["InvoiceDate"].min(), "last": r["InvoiceDate"].max()}      # kept for the before/after table in Step 11
print(f"Raw: {RAW['invoices']:,} invoices, {RAW['customers']:,} customer IDs, net value GBP {RAW['revenue'] / 1e6:.2f} million")
```

```text
invoice lines                                      1067371
exact duplicate lines                                34335
cancellation lines (invoice starts with C)           19494
lines with quantity < 0                              22950
lines with price = 0                                  6202
lines with price < 0                                     5
lines with no Customer ID                           243007
lines with no Description                             4382
invoices starting with A (bad-debt adjustments)          6
Raw: 53,628 invoices, 5,942 customer IDs, net value GBP 19.29 million
```

<!--EXPLAIN B:2-->
Count every problem **before** changing anything, so the log can be checked against these numbers. Of 1,067,371 lines: 34,335 are exact duplicates, 19,494 belong to cancellations, 22,950 have a negative quantity, 6,202 have a price of zero, 5 have a negative price, and 243,007 (23%) have no Customer ID. The raw net value, adding everything including returns and adjustments, is GBP 19.29 million. The categories overlap (most cancellations also have negative quantities), so the counts cannot simply be added.
<!--/EXPLAIN-->

### Step 3. The two sheets overlap

```python
span = r.groupby("sheet")["InvoiceDate"].agg(["min", "max"])
print(span.to_string())
a, b = (r.loc[r["sheet"] == s, "Invoice"] for s in span.index)
both = set(a) & set(b)
print(f"Invoices that appear in BOTH sheets: {len(both):,}, with {int(a.isin(both).sum()):,} lines in each sheet")
print("Dates of those invoices:", r.loc[r["Invoice"].isin(both), "InvoiceDate"].min(), "to", r.loc[r["Invoice"].isin(both), "InvoiceDate"].max())
```

```text
                               min                 max
sheet                                                 
Year 2009-2010 2009-12-01 07:45:00 2010-12-09 20:01:00
Year 2010-2011 2010-12-01 08:26:00 2011-12-09 12:50:00
Invoices that appear in BOTH sheets: 1,088, with 22,523 lines in each sheet
Dates of those invoices: 2010-12-01 08:26:00 to 2010-12-09 20:01:00
```

<!--EXPLAIN B:3-->
The first sheet runs to 9 December 2010, but the second starts on 1 December 2010. 1,088 invoices from 1 to 9 December 2010, 22,523 lines, are in **both** sheets. Stacking the sheets without checking would count the first nine days of December 2010, the busiest pre-Christmas weeks, twice: monthly revenue for December 2010 would be inflated.
<!--/EXPLAIN-->

### Step 4. Remove exact duplicate lines

```python
r0 = r                                                  # the table before this step, for the log
cols = [c for c in r.columns if c != "sheet"]          # compare every real column, not the sheet label
r = r.drop_duplicates(subset=cols).reset_index(drop=True)
record(4, "exact duplicate lines, incl. the 1-9 Dec 2010 overlap of the two sheets", "drop_duplicates on all 8 columns", r0, r)
print("Invoices still in both sheets:", len(set(r.loc[r["sheet"] == span.index[0], "Invoice"]) & set(r.loc[r["sheet"] == span.index[1], "Invoice"])))
```

```text
LOG  step 4 | drop_duplicates on all 8 columns | 1,067,371 -> 1,033,036 rows (34,335 removed, worth GBP 431,717)
Invoices still in both sheets: 0
```

<!--EXPLAIN B:4-->
`drop_duplicates(subset=cols)` compares all eight real columns and ignores the `sheet` label (otherwise the overlap lines would look different only because of the sheet name). It removes 34,335 lines: the overlap plus lines that appear twice inside a sheet. Afterwards no invoice appears in both sheets. Is a repeated line ever genuine? A customer could buy the same item twice in one invoice at the same minute, but then the shop system adds the quantities in one line; identical lines in one invoice are almost certainly double entries.
<!--/EXPLAIN-->

### Step 5. Set cancellations aside

```python
is_c = r["Invoice"].str.startswith("C")
cancel = r[is_c].copy()
print(f"Cancellation lines: {len(cancel):,} | quantity < 0 in {int((cancel['Quantity'] < 0).sum()):,} of them")
print(f"Value of cancelled lines: GBP {(cancel['Quantity'] * cancel['Price']).sum():,.0f}")
cancel.to_csv(os.path.join(OUT, "trackB_cancellations.csv.gz"), index=False, compression="gzip")
r0 = r; r = r[~is_c].copy()
record(5, "cancellations (C invoices) are returns, not sales", "moved to trackB_cancellations.csv.gz", r0, r)
```

```text
Cancellation lines: 19,104 | quantity < 0 in 19,103 of them
Value of cancelled lines: GBP -1,462,051
LOG  step 5 | moved to trackB_cancellations.csv.gz | 1,033,036 -> 1,013,932 rows (19,104 removed, worth GBP -1,462,051)
```

<!--EXPLAIN B:5-->
After de-duplication 19,104 lines belong to cancellation invoices (numbers starting with "C"); all but one have a negative quantity. Together they are worth GBP −1.46 million. They are **returns**, not sales, so they leave the sales file, but they are not thrown away: `trackB_cancellations.csv.gz` keeps them, because a retention model may want each customer's return rate. Deleting them would lose that information; leaving them in would subtract returns from sales in unpredictable months.
<!--/EXPLAIN-->

### Step 6. Remaining non-positive quantities

```python
neg = r[r["Quantity"] <= 0]
print(f"Lines: {len(neg):,} | price of all of them: {neg['Price'].unique()[:5]} | with a Customer ID: {int(neg['Customer ID'].notna().sum())}")
print(neg["Description"].fillna("(blank)").str.lower().value_counts().head(8).to_string())
r0 = r; r = r[r["Quantity"] > 0]
record(6, "quantity <= 0 outside cancellations: stock adjustments at price 0", "dropped", r0, r)
```

```text
Lines: 3,393 | price of all of them: [0.] | with a Customer ID: 0
Description
(blank)                  2633
check                     124
damaged                    96
damages                    88
?                          81
missing                    30
sold as set on dotcom      20
dotcom                     11
LOG  step 6 | dropped | 1,013,932 -> 1,010,539 rows (3,393 removed, worth GBP 0)
```

<!--EXPLAIN B:6-->
3,393 lines have a zero or negative quantity but are not cancellations. All have price 0 and no customer, and their descriptions ("damaged", "missing", "check", "?", or blank) show they are **stock write-offs**, the warehouse correcting its inventory. They are not sales, so they are dropped.
<!--/EXPLAIN-->

### Step 7. Zero and negative prices

```python
zero = r[r["Price"] <= 0]
print(f"Price = 0: {int((zero['Price'] == 0).sum()):,} lines | price < 0: {int((zero['Price'] < 0).sum())} lines")
print(zero.loc[zero["Price"] < 0, ["Invoice", "StockCode", "Description", "Price"]].to_string(index=False))
r0 = r; r = r[r["Price"] > 0]
record(7, "price <= 0: free samples, unknown items, bad-debt adjustments", "dropped", r0, r)
```

```text
Price = 0: 2,621 lines | price < 0: 5 lines
Invoice StockCode     Description     Price
A506401         B Adjust bad debt -53594.36
A516228         B Adjust bad debt -44031.79
A528059         B Adjust bad debt -38925.87
A563186         B Adjust bad debt -11062.06
A563187         B Adjust bad debt -11062.06
LOG  step 7 | dropped | 1,010,539 -> 1,007,913 rows (2,626 removed, worth GBP -158,676)
```

<!--EXPLAIN B:7-->
2,626 more lines go: price 0 (free items, unknown items, missing descriptions) and the five "Adjust bad debt" lines with negative prices (accounting entries of up to GBP −53,594, invoices starting with "A"). One bad-debt line with a positive price (A563185, GBP 11,062.06) was already offset; it has the stock code B and is removed in Step 8 as a non-product code. None of these are purchases by customers.
<!--/EXPLAIN-->

### Step 8. Codes that are not products

```python
non_digit = r[~r["StockCode"].str[0].str.isdigit()]
codes = (non_digit.assign(revenue=non_digit["Quantity"] * non_digit["Price"])
         .groupby("StockCode").agg(lines=("Price", "size"), revenue_gbp=("revenue", "sum"), description=("Description", "first"))
         .sort_values("lines", ascending=False))
print(codes.head(15).round(0).to_string())
SERVICE = ["POST", "DOT", "M", "m", "C2", "D", "S", "BANK CHARGES", "ADJUST", "ADJUST2", "AMAZONFEE", "B", "CRUK", "TEST001", "TEST002"]
is_service = r["StockCode"].isin(SERVICE) | r["StockCode"].str.startswith("gift_0001")
print(f"Service, fee, test and gift-voucher lines: {int(is_service.sum()):,}, revenue GBP {(r.loc[is_service, 'Quantity'] * r.loc[is_service, 'Price']).sum():,.0f}")
r0 = r; r = r[~is_service]
record(8, "non-product codes (postage, fees, manual, test, vouchers)", "dropped from product sales", r0, r)
```

```text
              lines  revenue_gbp                          description
StockCode                                                            
POST           1851     125682.0                              POSTAGE
DOT            1415     309854.0                       DOTCOM POSTAGE
M               846     339226.0                               Manual
C2              267      13426.0                             CARRIAGE
ADJUST           36       8898.0  Adjustment by john on 26/01/2010 16
BANK CHARGES     34        519.0                         Bank Charges
DCGS0058         30         35.0                     MISO PRETTY  GUM
gift_0001_20     26        471.0   Dotcomgiftshop Gift Voucher £20.00
gift_0001_30     24        610.0   Dotcomgiftshop Gift Voucher £30.00
DCGSSGIRL        23        296.0                      GIRLS PARTY BAG
DCGSSBOY         21        251.0                       BOYS PARTY BAG
PADS             17          0.0           PADS TO MATCH ALL CUSHIONS
gift_0001_10     14        126.0   Dotcomgiftshop Gift Voucher £10.00
DCGS0076         14        276.0         SUNJAR LED NIGHT NIGHT LIGHT
DCGS0003         13         33.0                  BOXED GLASS ASHTRAY
Service, fee, test and gift-voucher lines: 4,556, revenue GBP 832,399
LOG  step 8 | dropped from product sales | 1,007,913 -> 1,003,357 rows (4,556 removed, worth GBP 832,399)
```

<!--EXPLAIN B:8-->
Real product codes start with a digit (85048, 79323P). The table lists codes that do not. Some are services or accounting entries: POST and DOT (postage), C2 (carriage), M (manual entries), BANK CHARGES, AMAZONFEE, ADJUST, test products and gift vouchers. Others are genuine products sold through the "dotcom" shop (DCGS codes, PADS), so they **stay**: the rule is a list of service codes, not "drop everything without a digit". The 4,556 service lines are worth GBP 832,399; postage and manual entries are real money for the shop, but they say nothing about which products a customer likes.
<!--/EXPLAIN-->

### Step 9. Missing Customer ID

```python
miss = r["Customer ID"].isna()
print(f"Lines with no Customer ID: {int(miss.sum()):,} of {len(r):,} ({100 * miss.mean():.1f}%)")
print(f"Their share of revenue: {100 * (r.loc[miss, 'Quantity'] * r.loc[miss, 'Price']).sum() / (r['Quantity'] * r['Price']).sum():.1f}%")
print("Countries of those lines:", r.loc[miss, "Country"].value_counts().head(3).to_dict())
sales = r.copy()                                     # file 1: every clean sales line (for revenue and stock questions)
cust_lines = r[~miss].copy()                         # file 2: lines with a customer (for customer questions)
record(9, "no Customer ID (guest checkouts or missing records)", "kept in sales file; dropped from customer file", r, cust_lines)
```

```text
Lines with no Customer ID: 226,761 of 1,003,357 (22.6%)
Their share of revenue: 13.1%
Countries of those lines: {'United Kingdom': 223959, 'EIRE': 1564, 'Hong Kong': 347}
LOG  step 9 | kept in sales file; dropped from customer file | 1,003,357 -> 776,596 rows (226,761 removed, worth GBP 2,575,279)
```

<!--EXPLAIN B:9-->
22.6% of the remaining lines have no Customer ID but only 13.1% of revenue, and almost all are in the United Kingdom: they look like guest checkouts or orders without an account. There is no way to impute a customer, so the rule depends on the question. For **sales totals** they stay (dropping them would understate revenue by 13%); for **customer analysis** (the retention decision) they are dropped. So the job produces two files, and the log records both.
<!--/EXPLAIN-->

### Step 10. Types and features

```python
for d in (sales, cust_lines):
    d["revenue_gbp"] = d["Quantity"] * d["Price"]
    d["month"] = d["InvoiceDate"].dt.to_period("M").astype(str)
cust_lines["Customer ID"] = cust_lines["Customer ID"].astype(int).astype(str)
print(sales.dtypes.to_string())
print("Country labels to note:", {c: int((sales["Country"] == c).sum()) for c in ["Unspecified", "EIRE", "European Community", "RSA"]})
customers = cust_lines.groupby("Customer ID").agg(country=("Country", "first"), invoices=("Invoice", "nunique"),
                                                   revenue_gbp=("revenue_gbp", "sum"), first=("InvoiceDate", "min"), last=("InvoiceDate", "max"))
print(f"Customers: {len(customers):,} | median revenue GBP {customers['revenue_gbp'].median():,.0f} | mean GBP {customers['revenue_gbp'].mean():,.0f}")
```

```text
Invoice                   str
StockCode                 str
Description               str
Quantity                int64
InvoiceDate    datetime64[us]
Price                 float64
Customer ID           float64
Country                   str
sheet                     str
revenue_gbp           float64
month                     str
Country labels to note: {'Unspecified': 748, 'EIRE': 16913, 'European Community': 57, 'RSA': 166}
Customers: 5,852 | median revenue GBP 856 | mean GBP 2,917
```

<!--EXPLAIN B:10-->
Revenue = quantity × price is the feature every Track B question needs; `month` allows monthly totals. Customer ID becomes text (13085, not 13085.0) because it is a label. Country labels are left as they are but noted: "EIRE" is Ireland, "RSA" is South Africa, and "Unspecified" and "European Community" are not single countries. The customer table has 5,852 customers; the median customer spent GBP 856 over two years but the mean is GBP 2,917, the usual right skew of customer spending (a log scale will help in M2).
<!--/EXPLAIN-->

### Step 11. Before and after, the log, charts and files

```python
logdf = pd.DataFrame(log)
print(logdf[["step", "rows_before", "rows_removed", "rows_after", "value_removed_gbp"]].to_string(index=False))
removed = logdf.loc[logdf["step"] < 9, "value_removed_gbp"].sum()
print(f"Value check: raw {RAW['revenue']:,.0f} - removed in steps 4-8 ({removed:,.0f}) = {RAW['revenue'] - removed:,.0f}; clean sales {sales['revenue_gbp'].sum():,.0f}")
logdf.to_csv(os.path.join(OUT, "trackB_cleaning_log.csv"), index=False)
ba =pd.DataFrame({
    "measure": ["invoice lines", "invoices", "customers with an ID", "revenue (GBP million)", "first date", "last date"],
    "raw (both sheets)": [f"{profile['invoice lines']:,}", f"{RAW['invoices']:,}", f"{RAW['customers']:,}", f"{RAW['revenue'] / 1e6:.2f}",
                          str(RAW["first"].date()), str(RAW["last"].date())],
    "clean sales file": [f"{len(sales):,}", f"{sales['Invoice'].nunique():,}", f"{sales['Customer ID'].nunique():,}",
                         f"{sales['revenue_gbp'].sum() / 1e6:.2f}", str(sales['InvoiceDate'].min().date()), str(sales['InvoiceDate'].max().date())],
    "clean customer file": [f"{len(cust_lines):,}", f"{cust_lines['Invoice'].nunique():,}", f"{len(customers):,}",
                            f"{cust_lines['revenue_gbp'].sum() / 1e6:.2f}", str(cust_lines['InvoiceDate'].min().date()), str(cust_lines['InvoiceDate'].max().date())],
})
print(ba.to_string(index=False))
ba.to_csv(os.path.join(OUT, "trackB_before_after.csv"), index=False)
# chart 1: rows left after each step
fig, ax = plt.subplots(figsize=(9, 3.8))
labels = ["raw"] + [f"step {s}" for s in logdf["step"]]
vals = [log[0]["rows_before"]] + list(logdf["rows_after"])
ax.bar(labels, vals, color=["#b8c2cc"] + ["#2747a8"] * len(logdf))
for i, v in enumerate(vals):
    ax.text(i, v, f"{v / 1000:,.0f}k", ha="center", va="bottom", fontsize=9)
ax.set_ylabel("invoice lines"); ax.set_ylim(0, vals[0] * 1.12)
ax.set_title("Online Retail II: lines left after each cleaning step", loc="left")
fig.text(0.01, -0.02, "Data: UCI Online Retail II (Chen 2019), CC BY 4.0. Step 9 = customer file.", fontsize=7.5, color="#4b5b66")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "trackB_rows_by_step.png"), dpi=150, bbox_inches="tight"); plt.close(fig)
# chart 2: monthly revenue, clean sales file
m = sales.groupby("month")["revenue_gbp"].sum() / 1000
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.plot(m.index, m.values, marker="o", color="#2747a8")
ax.set_ylim(0, m.max() * 1.1); ax.set_ylabel("revenue (GBP thousand)")
ax.set_xticks(range(0, len(m), 3)); ax.set_xticklabels(m.index[::3], rotation=0, fontsize=8.5)
ax.set_title("Monthly revenue from clean sales lines (Dec 2011 has only 9 days)", loc="left")
fig.text(0.01, -0.02, "Data: UCI Online Retail II (Chen 2019), CC BY 4.0.", fontsize=7.5, color="#4b5b66")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "trackB_monthly_revenue_clean.png"), dpi=150, bbox_inches="tight"); plt.close(fig)
monthly = pd.DataFrame({"revenue_gbp_thousand": m.round(1), "customers": cust_lines.groupby("month")["Customer ID"].nunique()})
monthly.to_csv(os.path.join(OUT, "trackB_monthly_revenue_clean.csv"))
sales.groupby("Country")["revenue_gbp"].sum().sort_values(ascending=False).round(0).to_csv(os.path.join(OUT, "trackB_revenue_by_country.csv"))
customers.round({"revenue_gbp": 2}).to_csv(os.path.join(OUT, "trackB_customers.csv"))
sales.drop(columns="sheet").to_csv(os.path.join(OUT, "trackB_sales_clean.csv.gz"), index=False, compression="gzip")
for f in sorted(os.listdir(OUT)):
    if f.startswith("trackB"):
        print(f"{f:36s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:6.2f} MB")
```

```text
 step  rows_before  rows_removed  rows_after  value_removed_gbp
    4      1067371         34335     1033036             431717
    5      1033036         19104     1013932           -1462051
    6      1013932          3393     1010539                  0
    7      1010539          2626     1007913            -158676
    8      1007913          4556     1003357             832399
    9      1003357        226761      776596            2575279
Value check: raw 19,287,251 - removed in steps 4-8 (-356,611) = 19,643,862; clean sales 19,643,862
              measure raw (both sheets) clean sales file clean customer file
        invoice lines         1,067,371        1,003,357             776,596
             invoices            53,628           39,516              36,594
 customers with an ID             5,942            5,852               5,852
revenue (GBP million)             19.29            19.64               17.07
           first date        2009-12-01       2009-12-01          2009-12-01
            last date        2011-12-09       2011-12-09          2011-12-09
trackB_before_after.csv                0.00 MB
trackB_cancellations.csv.gz            0.34 MB
trackB_cleaning_log.csv                0.00 MB
trackB_customers.csv                   0.41 MB
trackB_monthly_revenue_clean.csv       0.00 MB
trackB_monthly_revenue_clean.png       0.07 MB
trackB_profile_before.csv              0.00 MB
trackB_revenue_by_country.csv          0.00 MB
trackB_rows_by_step.png                0.04 MB
trackB_sales_clean.csv.gz             16.88 MB
```

![](outputs/trackB_rows_by_step.png)

![](outputs/trackB_monthly_revenue_clean.png)

<!--EXPLAIN B:11-->
The log reconciles: 1,067,371 − 34,335 − 19,104 − 3,393 − 2,626 − 4,556 = 1,003,357 sales lines, and 1,003,357 − 226,761 = 776,596 customer lines. The new column `value_removed_gbp` reconciles money as well as rows. Clean sales revenue (GBP 19.64 million) is **higher** than the raw net value (GBP 19.29 million) even though we removed lines, because the removed lines include cancellations worth GBP -1,462,051 and bad-debt adjustments worth GBP -158,676, which outweigh the duplicates (GBP 431,717) and the service lines (GBP 832,399) that were also removed. Without de-duplication, sales would have been overstated by GBP 431,717. The monthly chart shows the November peaks before Christmas; December 2011 looks low only because the data end on 9 December. The clean sales file is 16.9 MB compressed, under the 20 MB limit.
<!--/EXPLAIN-->

### The cleaning log

| step | problem | action | rows_before | rows_removed | rows_after | value_removed_gbp |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | exact duplicate lines, incl. the 1-9 Dec 2010 overlap of the two sheets | drop_duplicates on all 8 columns | 1067371 | 34335 | 1033036 | 431717 |
| 5 | cancellations (C invoices) are returns, not sales | moved to trackB_cancellations.csv.gz | 1033036 | 19104 | 1013932 | -1462051 |
| 6 | quantity <= 0 outside cancellations: stock adjustments at price 0 | dropped | 1013932 | 3393 | 1010539 | 0 |
| 7 | price <= 0: free samples, unknown items, bad-debt adjustments | dropped | 1010539 | 2626 | 1007913 | -158676 |
| 8 | non-product codes (postage, fees, manual, test, vouchers) | dropped from product sales | 1007913 | 4556 | 1003357 | 832399 |
| 9 | no Customer ID (guest checkouts or missing records) | kept in sales file; dropped from customer file | 1003357 | 226761 | 776596 | 2575279 |


### Before and after

| measure | raw (both sheets) | clean sales file | clean customer file |
| --- | --- | --- | --- |
| invoice lines | 1,067,371 | 1,003,357 | 776,596 |
| invoices | 53,628 | 39,516 | 36,594 |
| customers with an ID | 5,942 | 5,852 | 5,852 |
| revenue (GBP million) | 19.29 | 19.64 | 17.07 |
| first date | 2009-12-01 | 2009-12-01 | 2009-12-01 |
| last date | 2011-12-09 | 2011-12-09 | 2011-12-09 |


## 3. Track B: answers to the six report questions

1. **Problems and counts**: overlapping sheets (1,088 invoices, 22,523 lines in each), 34,335 exact duplicates in total, 19,104 cancellation lines, 3,393 stock write-offs, 2,626 zero or negative prices, 4,556 service lines, 226,761 lines without a customer (after the other steps).
2. **Rules**: duplicates dropped because identical lines are double entries; cancellations set aside because they are returns; write-offs, zero prices and service codes dropped because they are not customer purchases; missing customers kept for revenue, dropped for customer analysis, because a customer cannot be imputed.
3. **Set aside**: cancellations, for return rates in modelling.
4. **What changed**: 1.07 million lines became 1.00 million sales lines and 0.78 million customer lines; revenue moved from a raw net GBP 19.29 million to GBP 19.64 million of clean sales; December 2010 is no longer double-counted.
5. **Remaining problems**: country labels (Unspecified, European Community); very large wholesale orders that may need a separate rule; products whose description changes over time.
6. **Rebuild**: yes. The script reads the workbook (or its cache) and rebuilds every file; the log and the before-after table are written by the code.

## 4. Notes for Tracks A, C and D

### Track A · German Credit

```python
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
```

```text
Rows, columns: (1000, 21) | NaN cells: 0 | duplicate rows: 0
Codes that mean 'unknown' or 'none' (not NaN, but not a value either):
  A14 no checking account          394 applicants
  A65 savings unknown / none       183 applicants
  A124 property unknown / none     154 applicants
personal_status_sex codes present: {'A91': 50, 'A92': 310, 'A93': 548, 'A94': 92} (A95 'female single' never occurs)
```

```python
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
```

```text
                   skew     min       max
credit_amount_dm   1.95  250.00  18424.00
log_credit_amount  0.13    5.52      9.82
duration_months    1.09    4.00     72.00
age_years          1.02   19.00     75.00
Bad share: 0.3 | bad share by savings code: {'A61': 0.36, 'A62': 0.33, 'A63': 0.17, 'A64': 0.12, 'A65': 0.17}
Model-ready table after one-hot encoding (drop_first=True): (1000, 47)
Saved trackA_prepared.csv
```

<!--EXPLAIN A:2-->
There is **nothing empty** in German Credit, and no duplicates, but missing information hides in codes: 394 applicants have no checking account (A14), 183 have unknown or no savings (A65), 154 have no known property (A124). These are meaningful categories: applicants with A65 have a bad rate of 0.17, close to the richest savers, so treating A65 as "missing" and imputing it would destroy information. The personal-status column mixes sex and marital status, and the code A95 (female, single) never occurs, so the data cannot separate single women from other women; deriving `sex` from it raises a fairness question for later weeks. Credit amount has skew 1.95; its log has skew 0.13. One-hot encoding with `drop_first=True` gives a model-ready table of 1,000 rows × 47 columns. Amounts are in Deutsche Mark from the 1990s and must not be read as rupees.
<!--/EXPLAIN-->

### Track C · NFHS-5 districts

```python
long = pd.read_csv(FILE)
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
note = long["NFHS-5-note"].fillna("")
print("Rows:", len(long), "| districts (state + district):", long[["State", "District"]].drop_duplicates().shape[0],
      "| district names:", long["District"].nunique())
print("District names used in two states:", long.groupby("District")["State"].nunique().loc[lambda s: s > 1].index.tolist())
print("NFHS-5 values 'not shown' (fewer than 25 cases):", int(note.str.startswith("Percentage not shown").sum()),
      "| of these still carrying a number:", int((note.str.startswith("Percentage not shown") & long["NFHS-5"].notna()).sum()))
print("NFHS-5 values based on 25-49 cases (caution):", int(note.str.startswith("Based on 25-49").sum()))
print("Missing NFHS-5 values:", int(long["NFHS-5"].isna().sum()), "| missing NFHS-4 values:", int(long["NFHS-4"].isna().sum()))
no4_d = long.groupby(["State", "District"])["NFHS-4"].apply(lambda s: s.isna().all()).sum()
no4_i = long.groupby("num")["NFHS-4"].apply(lambda s: s.isna().all()).sum()
print(f"Districts with no NFHS-4 value at all: {no4_d} | indicators with no NFHS-4 value in any district: {no4_i}")
worst = long.assign(caution=note.str.startswith("Based on 25-49"), missing=long["NFHS-5"].isna()).groupby("num")[["caution", "missing"]].sum()
print("Indicators with the most caution or missing values:")
print(worst.assign(total=worst.sum(axis=1)).sort_values("total", ascending=False).head(5).to_string())
```

```text
Rows: 35464 | districts (state + district): 341 | district names: 340
District names used in two states: ['Aurangabad']
NFHS-5 values 'not shown' (fewer than 25 cases): 2016 | of these still carrying a number: 0
NFHS-5 values based on 25-49 cases (caution): 2720
Missing NFHS-5 values: 2018 | missing NFHS-4 values: 16427
Districts with no NFHS-4 value at all: 79 | indicators with no NFHS-4 value in any district: 26
Indicators with the most caution or missing values:
     caution  missing  total
num                         
69        28      311    339
71        24      313    337
68       151      167    318
63        72      230    302
62        72      230    302
```

```python
IND = {73: "stunted_pct", 74: "wasted_pct", 15: "women_school10_pct", 10: "clean_fuel_pct", 9: "sanitation_pct",
       81: "child_anaemia_pct", 49: "full_vaccination_pct", 39: "oop_delivery_rs"}
c = long[long["num"].isin(IND)].copy()
c["value"] = c["NFHS-5"].mask(c["NFHS-5-note"].fillna("").str.startswith("Percentage not shown"))
wide = c.pivot_table(index=["State", "District"], columns="num", values="value").rename(columns=IND)[list(IND.values())]
flags = c.assign(caution=c["NFHS-5-note"].fillna("").str.startswith("Based on 25-49")).pivot_table(index=["State", "District"], columns="num", values="caution", aggfunc="max")
for k in (49, 39):
    wide[f"{IND[k]}_caution"] = flags[k].astype(int)
wide = wide.reset_index()
print("Wide:", wide.shape)
print(wide.isna().sum().loc[lambda s: s > 0].to_string())
print(wide[[f"{IND[k]}_caution" for k in (49, 39)]].sum().to_string())
wide.to_csv(os.path.join(OUT, "trackC_prepared.csv"), index=False)
print("Saved trackC_prepared.csv")
```

```text
Wide: (341, 12)
num
full_vaccination_pct    8
oop_delivery_rs         1
num
full_vaccination_pct_caution    140
oop_delivery_rs_caution          13
Saved trackC_prepared.csv
```

<!--EXPLAIN C:2-->
Across all 104 indicators, 2,016 NFHS-5 values are "not shown" (fewer than 25 cases) and already blank, and 2,720 rest on 25–49 cases. Child-feeding and diarrhoea-treatment indicators (68, 69, 71, 62, 63) are blank or uncertain in most districts: avoid them as model inputs. NFHS-4 is blank in 16,427 of 35,464 rows (46%) for two reasons: 79 districts have no NFHS-4 value at all (mostly districts created after 2015–16), and 26 of the 104 indicators have no NFHS-4 value in any district (indicators that the NFHS-4 district fact sheets did not report); any change-since-NFHS-4 analysis covers fewer districts. In the eight indicators prepared here, full vaccination is missing in 8 districts and based on few cases in 140, so it carries a caution flag column; the one missing out-of-pocket value stays missing. The key is State + District (341), because "Aurangabad" is in two states.
<!--/EXPLAIN-->

### Track D · Polish bankruptcy

```python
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
```

```text
Rows: 43405 | ratios: 64 | bankrupt share: 4.8%
Missing cells: 41322 | rows with any missing: 23438
Most-missing ratios (%): {'Attr37': 43.7, 'Attr21': 13.5, 'Attr27': 6.4, 'Attr60': 5.0}
Exact duplicate rows (all 64 ratios, label and file): 401 | duplicates on the ratios alone: 401
```

```python
d = p[ratios].describe(percentiles=[.01, .5, .99]).T
print("Ratios whose maximum is more than 1,000 times their 99th percentile:", int((d["max"].abs() > 1000 * d["99%"].abs()).sum()))
print(d.loc[["Attr1", "Attr2", "Attr27"], ["min", "1%", "50%", "99%", "max"]].round(2).to_string())
w = p[ratios].clip(p[ratios].quantile(.01), p[ratios].quantile(.99), axis=1)      # winsorise at 1% and 99%
print("Attr27 SD before and after winsorising:", round(p["Attr27"].std(), 1), "->", round(w["Attr27"].std(), 1))
summary = pd.DataFrame({"missing_pct": miss, "p01": d["1%"], "median": d["50%"], "p99": d["99%"], "max": d["max"]}).round(3)
summary.to_csv(os.path.join(OUT, "trackD_ratio_checks.csv"))
print("Saved trackD_ratio_checks.csv")
```

```text
Ratios whose maximum is more than 1,000 times their 99th percentile: 33
              min      1%   50%      99%         max
Attr1     -463.89   -0.58  0.05     0.61       94.28
Attr2     -430.87    0.02  0.47     2.06      480.96
Attr27 -259010.00 -189.38  1.08  6961.32  4208800.00
Attr27 SD before and after winsorising: 35012.4 -> 764.0
Saved trackD_ratio_checks.csv
```

<!--EXPLAIN D:2-->
43,405 firm-years, 4.8% bankrupt: accuracy will be misleading (a model that says "never bankrupt" is 95% accurate). 41,322 cells are missing, in 23,438 rows, so dropping incomplete rows would throw away more than half the data; instead decide per ratio: Attr37 is missing in 43.7% of rows (drop it or keep it with a flag), the rest are missing in under 14% (impute with the median plus a flag). 401 rows are exact duplicates. Financial ratios explode when the denominator is close to zero: in 33 of 64 ratios the maximum is more than 1,000 times the 99th percentile, and Attr27 runs from −259,010 to 4,208,800. Winsorising at the 1st and 99th percentiles cuts its SD from 35,012 to 764 without deleting any firm. Once the data are split into training and test sets (later in the course), compute these percentiles and medians on the training data only.
<!--/EXPLAIN-->
