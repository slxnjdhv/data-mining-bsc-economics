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

# %% Step 1: Load BOTH sheets of the workbook (or the cached copy) and stack them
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

# %% Step 2: Profile the raw data: every problem we will fix, counted BEFORE we touch anything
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

# %% Step 3: The two sheets overlap in December 2010
span = r.groupby("sheet")["InvoiceDate"].agg(["min", "max"])
print(span.to_string())
a, b = (r.loc[r["sheet"] == s, "Invoice"] for s in span.index)
both = set(a) & set(b)
print(f"Invoices that appear in BOTH sheets: {len(both):,}, with {int(a.isin(both).sum()):,} lines in each sheet")
print("Dates of those invoices:", r.loc[r["Invoice"].isin(both), "InvoiceDate"].min(), "to", r.loc[r["Invoice"].isin(both), "InvoiceDate"].max())

# %% Step 4: Remove exact duplicate lines (the overlap, plus lines entered twice inside a sheet)
r0 = r                                                  # the table before this step, for the log
cols = [c for c in r.columns if c != "sheet"]          # compare every real column, not the sheet label
r = r.drop_duplicates(subset=cols).reset_index(drop=True)
record(4, "exact duplicate lines, incl. the 1-9 Dec 2010 overlap of the two sheets", "drop_duplicates on all 8 columns", r0, r)
print("Invoices still in both sheets:", len(set(r.loc[r["sheet"] == span.index[0], "Invoice"]) & set(r.loc[r["sheet"] == span.index[1], "Invoice"])))

# %% Step 5: Set cancellations aside (invoice number starts with C)
is_c = r["Invoice"].str.startswith("C")
cancel = r[is_c].copy()
print(f"Cancellation lines: {len(cancel):,} | quantity < 0 in {int((cancel['Quantity'] < 0).sum()):,} of them")
print(f"Value of cancelled lines: GBP {(cancel['Quantity'] * cancel['Price']).sum():,.0f}")
cancel.to_csv(os.path.join(OUT, "trackB_cancellations.csv.gz"), index=False, compression="gzip")
r0 = r; r = r[~is_c].copy()
record(5, "cancellations (C invoices) are returns, not sales", "moved to trackB_cancellations.csv.gz", r0, r)

# %% Step 6: Remaining lines with quantity <= 0 (not cancellations): stock write-offs
neg = r[r["Quantity"] <= 0]
print(f"Lines: {len(neg):,} | price of all of them: {neg['Price'].unique()[:5]} | with a Customer ID: {int(neg['Customer ID'].notna().sum())}")
print(neg["Description"].fillna("(blank)").str.lower().value_counts().head(8).to_string())
r0 = r; r = r[r["Quantity"] > 0]
record(6, "quantity <= 0 outside cancellations: stock adjustments at price 0", "dropped", r0, r)

# %% Step 7: Zero and negative prices
zero = r[r["Price"] <= 0]
print(f"Price = 0: {int((zero['Price'] == 0).sum()):,} lines | price < 0: {int((zero['Price'] < 0).sum())} lines")
print(zero.loc[zero["Price"] < 0, ["Invoice", "StockCode", "Description", "Price"]].to_string(index=False))
r0 = r; r = r[r["Price"] > 0]
record(7, "price <= 0: free samples, unknown items, bad-debt adjustments", "dropped", r0, r)

# %% Step 8: Codes that are not products (postage, fees, manual entries, tests)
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

# %% Step 9: Missing Customer ID: keep the lines for sales totals, drop them for customer analysis
miss = r["Customer ID"].isna()
print(f"Lines with no Customer ID: {int(miss.sum()):,} of {len(r):,} ({100 * miss.mean():.1f}%)")
print(f"Their share of revenue: {100 * (r.loc[miss, 'Quantity'] * r.loc[miss, 'Price']).sum() / (r['Quantity'] * r['Price']).sum():.1f}%")
print("Countries of those lines:", r.loc[miss, "Country"].value_counts().head(3).to_dict())
sales = r.copy()                                     # file 1: every clean sales line (for revenue and stock questions)
cust_lines = r[~miss].copy()                         # file 2: lines with a customer (for customer questions)
record(9, "no Customer ID (guest checkouts or missing records)", "kept in sales file; dropped from customer file", r, cust_lines)

# %% Step 10: Types and features: IDs as text, revenue, month; country labels
for d in (sales, cust_lines):
    d["revenue_gbp"] = d["Quantity"] * d["Price"]
    d["month"] = d["InvoiceDate"].dt.to_period("M").astype(str)
cust_lines["Customer ID"] = cust_lines["Customer ID"].astype(int).astype(str)
print(sales.dtypes.to_string())
print("Country labels to note:", {c: int((sales["Country"] == c).sum()) for c in ["Unspecified", "EIRE", "European Community", "RSA"]})
customers = cust_lines.groupby("Customer ID").agg(country=("Country", "first"), invoices=("Invoice", "nunique"),
                                                   revenue_gbp=("revenue_gbp", "sum"), first=("InvoiceDate", "min"), last=("InvoiceDate", "max"))
print(f"Customers: {len(customers):,} | median revenue GBP {customers['revenue_gbp'].median():,.0f} | mean GBP {customers['revenue_gbp'].mean():,.0f}")

# %% Step 11: Before and after, the cleaning log, two charts and the clean files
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
