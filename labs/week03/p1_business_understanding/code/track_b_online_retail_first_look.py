# Week 3 · Studio P1 · Track B (retail): first extract from UCI Online Retail II (Chen 2019, CC BY 4.0).
# Input : data/uci/online_retail_ii/online_retail_II.xlsx, sheet "Year 2010-2011" (one UK online gift retailer)
# Output: ../outputs/trackB_*      Reading the 45 MB workbook takes about a minute.
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 140)

# %% Step 1: Load one sheet (one year of invoice lines)
r = pd.read_excel(os.path.join(ROOT, "data", "uci", "online_retail_ii", "online_retail_II.xlsx"), sheet_name="Year 2010-2011")
print("Rows, columns:", r.shape)
print(r.dtypes.to_string())
print(r.head(3).to_string())

# %% Step 2: First quality checks
r["Invoice"] = r["Invoice"].astype(str)
checks = {
    "invoice lines": len(r),
    "invoices": r["Invoice"].nunique(),
    "customers (non-missing ID)": r["Customer ID"].nunique(),
    "lines with no Customer ID": int(r["Customer ID"].isna().sum()),
    "cancellation lines (invoice starts with C)": int(r["Invoice"].str.startswith("C").sum()),
    "lines with quantity <= 0": int((r["Quantity"] <= 0).sum()),
    "lines with price <= 0": int((r["Price"] <= 0).sum()),
    "exact duplicate lines": int(r.duplicated().sum()),
    "countries": r["Country"].nunique(),
    "first date": str(r["InvoiceDate"].min()), "last date": str(r["InvoiceDate"].max()),
}
for k, v in checks.items():
    print(f"{k:45s} {v}")
pd.Series(checks).to_csv(os.path.join(OUT, "trackB_quality_checks.csv"), header=["value"])

# %% Step 3: A first extract for the business question: monthly sales by country (sales lines only)
s = r[(r["Quantity"] > 0) & (r["Price"] > 0) & ~r["Invoice"].str.startswith("C")].copy()
s["revenue_gbp"] = s["Quantity"] * s["Price"]
s["month"] = s["InvoiceDate"].dt.to_period("M").astype(str)
top = s.groupby("Country")["revenue_gbp"].sum().sort_values(ascending=False).head(5).round(0)
print(top.to_string())
monthly = s.pivot_table(index="month", columns=s["Country"].where(s["Country"] == "United Kingdom", "Rest of world"),
                        values="revenue_gbp", aggfunc="sum").round(0)
print(monthly.to_string())
monthly.to_csv(os.path.join(OUT, "trackB_monthly_revenue.csv"))
print("Saved trackB_quality_checks.csv and trackB_monthly_revenue.csv")
