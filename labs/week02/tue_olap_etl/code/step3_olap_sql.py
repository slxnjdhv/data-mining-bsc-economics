"""Week 2 Lab, Step 3: the same OLAP operations in SQL on the star schema built in Step 2.
SQLite has no GROUP BY ROLLUP, so subtotals are built with UNION ALL, and the result is checked
against pandas pivot_table. Data: Saathi Bazaar, FICTIONAL. Run step2_etl.py first.
Run:  python code/step3_olap_sql.py
"""
import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
OUT = os.path.join(HERE, "..", "outputs")
con = sqlite3.connect(os.path.join(OUT, "retail_star.db"))

def run(sql, name):
    """Run a query, print the result, save it as CSV."""
    t = pd.read_sql(sql, con)
    t.to_csv(os.path.join(OUT, name), index=False)
    print(t.to_string(index=False), "\n")
    return t

# [q1] The star join: the fact table joined to its dimensions, rolled up to region
print("=== [q1] Roll-up to region (star join + GROUP BY) ===")
q1 = run("""
SELECT g.region, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region
ORDER BY g.region;""", "q1_region.csv")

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

# [q3] Drill-down: West -> state -> district (add a finer level to GROUP BY)
print("=== [q3] Drill-down: districts of the West region ===")
q3 = run("""
SELECT g.state, g.district, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;""", "q3_drill_west.csv")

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
