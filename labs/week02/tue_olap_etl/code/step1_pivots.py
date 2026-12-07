"""Week 2 Lab, Step 1: the LibreOffice Calc pivot tables, reproduced in pandas.
Each block [p1]...[p7] matches one pivot table you build in Calc with Insert > Pivot Table...
Data: data/district_sales_2025.csv (Saathi Bazaar, FICTIONAL teaching data). Sales are in Rs lakh.
Run:  python code/step1_pivots.py
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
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

# [p0] Load the data and look at it
df = pd.read_csv(DATA)
print("=== [p0] The data ===")
print(df.shape[0], "rows and", df.shape[1], "columns")
print(df.head().to_string(index=False))
print("states:", df.state.nunique(), "| districts:", df.district.nunique(),
      "| months:", df.month.nunique(), "| categories:", df.category.nunique())
print("total sales, Rs lakh:", round(df.sales_lakh.sum(), 2), "\n")

# [p1] District level: Row Fields = state, district; Data Field = Sum - sales_lakh
print("=== [p1] Sales by state and district (the most detailed geography) ===")
p1 = pd.pivot_table(df, values="sales_lakh", index=["state", "district"], aggfunc="sum")
save(p1, "p1_district.csv")

# [p2] Roll-up district -> state: remove district from Row Fields
print("=== [p2] Roll-up: district -> state ===")
p2 = pd.pivot_table(df, values="sales_lakh", index="state", aggfunc="sum",
                    margins=True, margins_name="Total Result")
save(p2, "p2_rollup_state.csv")

# [p3] Roll-up state -> region: Row Fields = region only
print("=== [p3] Roll-up: state -> region ===")
p3 = pd.pivot_table(df, values="sales_lakh", index="region", aggfunc="sum",
                    margins=True, margins_name="Total Result")
save(p3, "p3_rollup_region.csv")

# [p4] Drill-down: West region -> its states -> districts, by quarter
print("=== [p4] Drill-down: West region -> state -> district, by quarter ===")
west = df[df.region == "West"]
p4 = pd.pivot_table(west, values="sales_lakh", index=["state", "district"], columns="quarter",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p4, "p4_drilldown_west.csv")

# [p5] Slice: Filter month = 2025-10 (October, the Diwali month); Rows = state, Columns = category
print("=== [p5] Slice: October 2025 only ===")
oct25 = df[df.month == "2025-10"]
p5 = pd.pivot_table(oct25, values="sales_lakh", index="state", columns="category",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p5, "p5_slice_oct2025.csv")

# [p6] Dice: two states x two categories, by quarter
print("=== [p6] Dice: {Maharashtra, Tamil Nadu} x {Apparel, Electronics}, by quarter ===")
dice = df[df.state.isin(["Maharashtra", "Tamil Nadu"]) & df.category.isin(["Apparel", "Electronics"])]
p6 = pd.pivot_table(dice, values="sales_lakh", index=["state", "category"], columns="quarter",
                    aggfunc="sum", margins=True, margins_name="Total Result")
save(p6, "p6_dice.csv")

# [p7] Pivot (rotate): swap Row and Column fields
print("=== [p7] Pivot: region x category, then rotated to category x region ===")
p7a = pd.pivot_table(df, values="sales_lakh", index="region", columns="category",
                     aggfunc="sum", margins=True, margins_name="Total Result")
save(p7a, "p7a_region_by_category.csv")
p7b = pd.pivot_table(df, values="sales_lakh", index="category", columns="region",
                     aggfunc="sum", margins=True, margins_name="Total Result")
save(p7b, "p7b_category_by_region.csv")
print("same numbers, rotated:", bool((p7a.T.round(2) == p7b.round(2)).all().all()), "\n")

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
