# Lab L1 report: Build a data warehouse in MySQL (ETL and OLAP)

Week 2 · Tuesday · Solution manual with real outputs · Saathi Bazaar (fictional data) · CO1

## How this report was made

Every step of the lab manual was run on **DB Fiddle** (www.db-fiddle.com, Database: MySQL v8, server version @@mysql_version@@), exactly as a student runs it on Route B: the setup file and the earlier steps in the Schema SQL box, the step in the Query SQL box. The SQL below is copied from `code/week02_lab.sql`, and every output table is pasted from those runs. MySQL Workbench gives the same rows; it shows DECIMAL numbers with both decimals (`2853.50` where DB Fiddle shows `2853.5`). All Saathi Bazaar figures are fictional; sales are in Rs lakh.

## Part 1. Set up

The setup file `data/week02_raw_mysql.sql` creates the database **week02**, the three raw tables (every column VARCHAR, so nothing is converted on the way in) and head office's reference extract `ref_sales`.

### S1. Check the four tables arrived

{{MYSQL:s1}}

{{MY:s1}}

{{MEANS:s1}}

## Part 2. ETL in SQL: extract and the first transforms

### E1. Extract: look at the three sources

{{MYSQL:e1}}

{{MY:e1}}

{{MEANS:e1}}

### E2. One staging table with the same column names

{{MYSQL:e2}}

{{MY:e2}}

{{MEANS:e2}}

### E3. Drop summary rows

{{MYSQL:e3}}

{{MY:e3}}

{{MEANS:e3}}

### E4. Dates: one month key, YYYYMM

{{MYSQL:e4}}

{{MY:e4}}

{{MEANS:e4}}

### E5. Units: everything in Rs lakh

{{MYSQL:e5}}

{{MY:e5}}

{{MEANS:e5}}

## Part 3. ETL in SQL: spellings, duplicates, checks and the load

### E6. Spellings: trim spaces, then a lookup table

{{MYSQL:e6}}

{{MY:e6}}

{{MEANS:e6}}

### E7. Duplicates: keep the first copy

{{MYSQL:e7}}

{{MY:e7}}

{{MEANS:e7}}

### E8. Checks before loading

{{MYSQL:e8}}

{{MY:e8}}

{{MEANS:e8}}

### E9. Load the star schema

{{MYSQL:e9}}

{{MY:e9}}

{{MEANS:e9}}

The keys MySQL created for the four warehouse tables (from `information_schema`, MySQL's own catalogue of tables and rules). MySQL names the CHECK `fact_sales_chk_1` and the foreign keys `fact_sales_ibfk_1` to `_3`; these names appear in its error messages:

{{MYSQL:x_keys}}

{{MY:x_keys}}

The geography dimension with its surrogate keys (ordered by state, then district, as E9 loaded it):

{{MY:x_geo}}

### E10. Reconcile with the reference extract

{{MYSQL:e10}}

{{MY:e10}}

{{MEANS:e10}}

### E11. The data-quality log

{{MYSQL:e11}}

{{MY:e11}}

{{MEANS:e11}}

## Part 4. OLAP in SQL

### Q1. Roll-up to region

{{MYSQL:q1}}

{{MY:q1}}

{{MEANS:q1}}

### Q2. State rows, region subtotals and a grand total (WITH ROLLUP)

{{MYSQL:q2}}

{{MY:q2}}

{{MEANS:q2}}

### Q3. Drill-down: the districts of the West

{{MYSQL:q3}}

{{MY:q3}}

{{MEANS:q3}}

### Q4. Slice: October 2025

{{MYSQL:q4}}

{{MY:q4}}

{{MEANS:q4}}

### Q5. Dice: two states × two categories × four quarters

{{MYSQL:q5}}

{{MY:q5}}

{{MEANS:q5}}

### Q6. Pivot: a region × category cross-tab

{{MYSQL:q6}}

{{MY:q6}}

{{MEANS:q6}}

### Q7. Shares: each region's category mix, %

{{MYSQL:q7}}

{{MY:q7}}

{{MEANS:q7}}

## Answers to the checkpoint questions

**Checkpoint 1.** The 13 extra raw rows are 12 duplicate rows in the South file (an upload that was retried) and 1 Grand Total line at the end of the East file. E3 removes the Grand Total (1,165 → 1,164) and E7 the duplicates (1,164 → 1,152).

**Checkpoint 2.** The three sources write dates differently, and a pattern that does not fit gives NULL instead of a date. `01/10/2025` is 1 October in India (day first) but 10 January in the American convention (month first): read the wrong way, October's sales would silently move to January. The exact pattern either reads the date correctly or gives NULL, which E8's *no missing values* check catches:

{{MYSQL:err_date}}

{{MY:err_date}}

**Checkpoint 3.** CAST reads a number from the start of the text and stops at the first character that cannot be part of a number, the first comma. So `'3,61,000'` becomes 3, not 3,61,000 (MySQL only adds a warning):

{{MYSQL:x_cast}}

{{MY:x_cast}}

**Checkpoint 4.** Two copies of one record may be spelt differently, for example one with `TN` and one with `Tamil Nadu`. Before the spellings are fixed they do not look identical, so the duplicate check (same district, month and category) would miss them.

**Checkpoint 5.** MySQL's usual text comparison (the collation utf8mb4_0900_ai_ci) ignores capitals, so the rule for `grocery` also matches `Grocery`. Without `COLLATE utf8mb4_bin` every one of the 1,164 rows matches some category rule, and the log would claim 1,164 fixes instead of 252:

{{MYSQL:err_case}}

{{MY:err_case}}

(The UPDATE itself would do no harm, since it writes the correct spelling, but the log would be wrong.)

**Checkpoint 6.** The Grand Total row repeats the sum of all East rows. Loaded as data it would double the East region's sales (from @@reg_East@@ to twice that), and every share and ranking that includes the East would be wrong.

**Checkpoint 7.** The grain is one district, one month and one product category. `PRIMARY KEY (date_key, product_key, geo_key)` makes MySQL refuse a second row for the same cell. The dimensions must be loaded first because of the three FOREIGN KEY lines: a fact may only point to a dimension row that exists. Both rules in action:

{{MYSQL:err_dup}}

{{MY:err_dup}}

{{MYSQL:err_fk}}

{{MY:err_fk}}

**Checkpoint 8.** All three are @@total@@. A roll-up or a pivot only changes how the total is divided or laid out; it never adds or loses sales. If they differ, a WHERE is still filtering rows, or a JOIN has lost its ON condition.

**Checkpoint 9.** October's total is @@oct_total@@ lakh; an average month is @@total@@ ÷ 12 = @@avg_month@@ lakh, so October is about @@oct_vs_avg@@% above average:

{{MYSQL:c5}}

{{MY:c5}}

**Checkpoint 10.** One possible answer; Maharashtra is first:

{{SQL:SELECT g.state, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.quarter = 'Q4'
GROUP BY g.state
ORDER BY sales_lakh DESC;}}

**Checkpoint 11.** Maharashtra's share of the diced block:

{{SQL:SELECT g.state, SUM(f.sales_lakh) AS sales_lakh,
       ROUND(100 * SUM(f.sales_lakh) / (SELECT SUM(f2.sales_lakh)
                                        FROM fact_sales f2
                                        JOIN dim_geography g2 ON g2.geo_key = f2.geo_key
                                        JOIN dim_product p2 ON p2.product_key = f2.product_key
                                        WHERE g2.state IN ('Maharashtra', 'Tamil Nadu')
                                          AND p2.category IN ('Apparel', 'Electronics')), 1) AS share_pct
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
WHERE g.state IN ('Maharashtra', 'Tamil Nadu')
  AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state
ORDER BY g.state;}}

A bigger total does not make Maharashtra "better": it has four store districts against Tamil Nadu's three, and a larger population. Divide by the number of stores (or districts served), by population, or by floor area before comparing.

**Checkpoint 12.** The South has the highest Electronics share (@@south_elec@@%). In the fictional data this is built in. Real reasons could be higher urban incomes (Bengaluru and Chennai), a younger workforce in IT and services, or more electronics stores per district. To test the income explanation you could add district income (or a proxy such as NFHS-5 asset ownership) as a column of dim_geography and check whether the electronics share rises with it across many districts; with only five South districts you could describe the pattern but not establish a cause.

## Common errors, with MySQL's real messages

Each error was produced on purpose on DB Fiddle (MySQL @@mysql_version@@). Workbench shows the same message after `Error Code: nnnn.`

{{ERRORS}}

## Optional homework: the same views as Calc pivot tables

The numbers below were computed from `data/district_sales_2025.csv` (the same data as `ref_sales`); LibreOffice Calc shows them with its own layout and the label *Total Result*. Compare each with its SQL query.

P2, roll-up to state (compare with Q2's state rows):

{{CSV:tue_olap_etl/outputs/p2_rollup_state.csv}}

P3, roll-up to region (compare with Q1):

{{CSV:tue_olap_etl/outputs/p3_rollup_region.csv}}

P4, drill-down into the West by quarter (compare with Q3):

{{CSV:tue_olap_etl/outputs/p4_drilldown_west.csv}}

P5, slice: October 2025, state × category (compare with Q4):

{{CSV:tue_olap_etl/outputs/p5_slice_oct2025.csv}}

P6, dice (compare with Q5):

{{CSV:tue_olap_etl/outputs/p6_dice.csv}}

P7, pivot: region × category (compare with Q6):

{{CSV:tue_olap_etl/outputs/p7a_region_by_category.csv}}

![Monthly sales by region, Saathi Bazaar (fictional), 2025](outputs/fig_region_month.png)

October is the peak month in all four regions; the West line sits highest because it has the most and the largest districts.
