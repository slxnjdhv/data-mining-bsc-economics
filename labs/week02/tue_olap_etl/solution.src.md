# Lab L1 report: OLAP three ways (pivot tables, ETL and SQL)

Week 2 · Tuesday · Solution manual with real outputs · Saathi Bazaar (fictional data) · CO1

## How this report was made

Every step of the lab manual was run on the course Python (pandas, matplotlib, SQLite). The code below is copied from the scripts in `code/`, and every output block, table and chart is pasted from that run. LibreOffice Calc gives the same numbers as the pandas lines (Calc shows them with its own layout and the label *Total Result*). All Saathi Bazaar figures are fictional; sales are in Rs lakh.

## Part 1. The data

```text
python data/make_data.py
```

```text
@@make_data_out@@
```

{{EXPLAIN:make}}

Set-up block of `step1_pivots.py`:

{{SETUP:step1_pivots.py}}

{{CODE:p0}}

{{OUT:p0}}

{{EXPLAIN:p0}}

## Part 2. Pivot tables: roll-up and drill-down

### P1. Sales by state and district

Calc: Insert > Pivot Table… > Current selection; Row Fields = state, district; Data Fields = Sum - sales_lakh.

{{CODE:p1}}

{{OUT:p1}}

{{EXPLAIN:p1}}

### P2. Roll-up: district → state

{{CODE:p2}}

{{OUT:p2}}

{{EXPLAIN:p2}}

### P3. Roll-up: state → region

{{CODE:p3}}

{{OUT:p3}}

{{EXPLAIN:p3}}

### P4. Drill-down: West → state → district, by quarter

{{CODE:p4}}

{{OUT:p4}}

{{EXPLAIN:p4}}

## Part 3. Pivot tables: slice, dice and pivot

### P5. Slice: October 2025

{{CODE:p5}}

{{OUT:p5}}

{{EXPLAIN:p5}}

### P6. Dice: {Maharashtra, Tamil Nadu} × {Apparel, Electronics}

{{CODE:p6}}

{{OUT:p6}}

{{EXPLAIN:p6}}

### P7. Pivot: region × category, rotated

{{CODE:p7}}

{{OUT:p7}}

{{EXPLAIN:p7}}

### P8. Chart: monthly sales by region

{{CODE:p8}}

{{OUT:p8}}

![Monthly sales by region, Saathi Bazaar (fictional), 2025](outputs/fig_region_month.png)

{{EXPLAIN:p8}}

## Part 4. ETL in Python

Set-up block of `step2_etl.py`:

{{SETUP:step2_etl.py}}

### E1. Extract

{{CODE:e1}}

{{OUT:e1}}

{{EXPLAIN:e1}}

### E2. Same column names

{{CODE:e2}}

{{OUT:e2}}

{{EXPLAIN:e2}}

### E3. Drop summary rows

{{CODE:e3}}

{{OUT:e3}}

{{EXPLAIN:e3}}

### E4. Dates

{{CODE:e4}}

{{OUT:e4}}

{{EXPLAIN:e4}}

### E5. Units

{{CODE:e5}}

{{OUT:e5}}

{{EXPLAIN:e5}}

### E6. Spellings

{{CODE:e6}}

{{OUT:e6}}

{{EXPLAIN:e6}}

### E7. Duplicates

{{CODE:e7}}

{{OUT:e7}}

{{EXPLAIN:e7}}

### E8. Checks before loading

{{CODE:e8}}

{{OUT:e8}}

{{EXPLAIN:e8}}

### E9. Load the star schema

{{CODE:e9}}

{{OUT:e9}}

{{EXPLAIN:e9}}

Two of the dimension tables, as saved in `outputs/`:

{{CSV:tue_olap_etl/outputs/dim_product.csv}}

{{CSV:tue_olap_etl/outputs/dim_geography.csv}}

### E10. Reconcile with the reference file

{{CODE:e10}}

{{OUT:e10}}

{{EXPLAIN:e10}}

### E11. The data-quality log

{{CODE:e11}}

{{OUT:e11}}

{{EXPLAIN:e11}}

## Part 5. OLAP in SQL

Set-up block of `step3_olap_sql.py`:

{{SETUP:step3_olap_sql.py}}

### Q1. Roll-up to region

{{CODE:q1}}

{{OUT:q1}}

{{EXPLAIN:q1}}

### Q2. State rows, region subtotals and grand total

{{CODE:q2}}

{{OUT:q2}}

{{EXPLAIN:q2}}

### Q3. Drill-down: districts of the West

{{CODE:q3}}

{{OUT:q3}}

{{EXPLAIN:q3}}

### Q4. Slice: October 2025

{{CODE:q4}}

{{OUT:q4}}

{{EXPLAIN:q4}}

### Q5. Dice

{{CODE:q5}}

{{OUT:q5}}

{{EXPLAIN:q5}}

### Q6. Pivot as a cross-tab

{{CODE:q6}}

{{OUT:q6}}

{{EXPLAIN:q6}}

### Q7. SQL against pandas

{{CODE:q7}}

{{OUT:q7}}

{{EXPLAIN:q7}}

### Q8. Chart: category mix by region

{{CODE:q8}}

{{OUT:q8}}

![Category mix by region, Saathi Bazaar (fictional), 2025](outputs/fig_category_mix.png)

{{EXPLAIN:q8}}

## Answers to the checkpoint questions

**Checkpoint 1.** The 13 extra raw rows are 12 duplicate rows in the South file (an upload that was retried) and 1 Grand Total line at the end of the East file. Part 4 removes both.

**Checkpoint 2.** All three Total Results are @@total@@. A roll-up only changes how the total is divided (by district, by state, by region); it never adds or loses sales. If the totals differ, a filter is still switched on or a field is a Count instead of a Sum.

**Checkpoint 3.** Maharashtra is the largest state, and inside it Mumbai Suburban is the largest district:

{{SQL:SELECT g.state, g.district, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key WHERE g.state = (SELECT g2.state FROM fact_sales f2 JOIN dim_geography g2 ON g2.geo_key = f2.geo_key GROUP BY g2.state ORDER BY SUM(f2.sales_lakh) DESC LIMIT 1) GROUP BY g.district ORDER BY sales_lakh DESC LIMIT 1;}}

It does not mean Maharashtra is best-run. It has more districts and larger ones. To compare performance you would need sales per store, per square foot or per head of population, and costs, not just total sales.

**Checkpoint 4.** Q4 (October to December) is the highest quarter for every West district. October 2025 had Diwali, when households buy clothes, electronics and gifts, and November is the wedding season. (In this fictional data the festive effect is built in; with real data you would check it, for example against the same quarter in other years.)

**Checkpoint 5.** October's total is @@oct_total@@ lakh; an average month is @@total@@ ÷ 12 = @@avg_month@@ lakh, so October is about @@oct_vs_avg@@% above average.

**Checkpoint 6.** Maharashtra's share of the diced block:

{{SQL:SELECT g.state, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh, ROUND(100.0 * SUM(f.sales_lakh) / (SELECT SUM(f2.sales_lakh) FROM fact_sales f2 JOIN dim_geography g2 ON g2.geo_key = f2.geo_key JOIN dim_product p2 ON p2.product_key = f2.product_key WHERE g2.state IN ('Maharashtra', 'Tamil Nadu') AND p2.category IN ('Apparel', 'Electronics')), 1) AS share_pct FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key JOIN dim_product p ON p.product_key = f.product_key WHERE g.state IN ('Maharashtra', 'Tamil Nadu') AND p.category IN ('Apparel', 'Electronics') GROUP BY g.state;}}

A bigger total does not make Maharashtra "better": it has four store districts against Tamil Nadu's three, and a larger population. Divide by the number of stores (or districts served), by population, or by floor area before comparing.

**Checkpoint 7.** No number changed. Only the layout changed: categories moved from the columns to the rows and regions from the rows to the columns. The Total Result is still @@total@@.

**Checkpoint 8.** The three sources write dates differently. `01/10/2025` is 1 October in India (day first) but 10 January in the American convention (month first). Without a format, pandas may guess, and a wrong guess silently moves sales to the wrong month. An exact format either parses correctly or stops with an error.

**Checkpoint 9.** After cleaning: North-West 672 rows (14 districts × 12 months × 4 categories), South 240 (5 × 48), East 240 (5 × 48), total 1,152. The South file lost its 12 duplicates (252 → 240) and the East file its Grand Total line (241 → 240).

**Checkpoint 10.** Two copies of one record may be spelt differently, for example one with `TN` and one with `Tamil Nadu`, or `home & kitchen` and `home and kitchen`. Before the spellings are fixed they do not look identical, so a duplicate check would miss them.

**Checkpoint 11.** The Grand Total row repeats the sum of all East rows. Loaded as data it would double the East region's sales (from @@reg_East@@ to twice that), and every share and ranking that includes the East would be wrong.

**Checkpoint 12.** The grain is one district, one month and one product category. `PRIMARY KEY (date_key, product_key, geo_key)` in `CREATE TABLE fact_sales` makes SQLite refuse a second row with the same three keys.

**Checkpoint 13.** One possible answer:

{{SQL:SELECT g.state, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key JOIN dim_date d ON d.date_key = f.date_key WHERE d.quarter = 'Q4' GROUP BY g.state ORDER BY sales_lakh DESC;}}

**Checkpoint 14.** SQLite has no `GROUP BY ROLLUP`, so each level of subtotal is a separate GROUP BY query, and UNION ALL stacks their results (UNION ALL keeps every row; UNION would also remove identical rows). In PostgreSQL you can write `GROUP BY ROLLUP (g.region, g.state)` and get the state rows, the region subtotals and the grand total in one query.

**Checkpoint 15.** The South has the highest Electronics share (@@south_elec@@%). In the fictional data this is built in. Real reasons could be higher urban incomes (Bengaluru and Chennai), a younger workforce in IT and services, or more electronics stores per district. To test the income explanation you could add district income (or a proxy such as NFHS-5 asset ownership) as a column of dim_geography and check whether the electronics share rises with it across many districts; with only five South districts you could describe the pattern but not establish a cause.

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
