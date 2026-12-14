# Lab L1 report: Build a data warehouse in MySQL (ETL and OLAP)

Week 2 · Tuesday · Solution manual with real outputs · Saathi Bazaar (fictional data) · CO1

## How this report was made

Every step of the lab manual was run on **DB Fiddle** (www.db-fiddle.com, Database: MySQL v8, server version 8.4.8), exactly as a student runs it on Route B: the setup file and the earlier steps in the Schema SQL box, the step in the Query SQL box. The SQL below is copied from `code/week02_lab.sql`, and every output table is pasted from those runs. MySQL Workbench gives the same rows; it shows DECIMAL numbers with both decimals (`2853.50` where DB Fiddle shows `2853.5`). All Saathi Bazaar figures are fictional; sales are in Rs lakh.

## Part 1. Set up

The setup file `data/week02_raw_mysql.sql` creates the database **week02**, the three raw tables (every column VARCHAR, so nothing is converted on the way in) and head office's reference extract `ref_sales`.

### S1. Check the four tables arrived

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT 'raw_northwest' AS table_name, COUNT(*) AS n_rows FROM raw_northwest
UNION ALL SELECT 'raw_south', COUNT(*) FROM raw_south
UNION ALL SELECT 'raw_east',  COUNT(*) FROM raw_east
UNION ALL SELECT 'ref_sales', COUNT(*) FROM ref_sales;
```

Output (4 rows):

| table_name | n_rows |
| --- | --- |
| raw_northwest | 672 |
| raw_south | 252 |
| raw_east | 241 |
| ref_sales | 1152 |


The three raw files hold 672 + 252 + 241 = 1,165 rows, but the clean reference extract has 1,152 (24 districts × 12 months × 4 categories). So 13 raw rows should not be in the warehouse. Part 2 finds them: 12 duplicates in the South file and one Grand Total line in the East file.

## Part 2. ETL in SQL: extract and the first transforms

### E1. Extract: look at the three sources

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT * FROM raw_northwest LIMIT 3;
SELECT * FROM raw_south     LIMIT 3;
SELECT * FROM raw_east      LIMIT 3;
```

Output (3 rows):

| txn_date | state | district | category | sales_rs_000 |
| --- | --- | --- | --- | --- |
| 01/01/2025 | Maharastra | Mumbai Suburban | Grocery | 3676 |
| 01/01/2025 | Maharastra | Mumbai Suburban | Apparel | 1502 |
| 01/01/2025 | Maharashtra | Mumbai Suburban | Electronics | 2013 |

Output (3 rows):

| month | state_name | district | product_cat | sales_lakh |
| --- | --- | --- | --- | --- |
| 2025-01 | TN | Chennai | grocery | 28.61 |
| 2025-01 | TN | Chennai | apparel | 11.16 |
| 2025-01 | TN | Chennai | electronics | 20.13 |

Output (3 rows):

| period | st | dist | cat | amount_rs |
| --- | --- | --- | --- | --- |
| Jan-25 | WB |  Kolkata  | Grocery | 29,92,000 |
| Jan-25 | WB |  Kolkata  | Apparel | 8,65,000 |
| Jan-25 | WB |  Kolkata  | Electronics | 10,34,000 |


Three systems, three layouts. None of these rows can be added together yet: 3676 (thousand), 28.61 (lakh) and 29,92,000 (rupees) are on different scales. Every problem you can see here gets one written fix in the next steps.

### E2. One staging table with the same column names

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
CREATE TABLE stage (
  row_id     INT AUTO_INCREMENT PRIMARY KEY,   -- a running number, to tell rows apart
  source     VARCHAR(20),                      -- which regional file the row came from
  date_raw   VARCHAR(12),
  state      VARCHAR(30),
  district   VARCHAR(40),
  category   VARCHAR(30),
  sales_raw  VARCHAR(20)
);
CREATE TABLE etl_log (                         -- the data-quality log: what was fixed, where, how often
  log_id  INT AUTO_INCREMENT PRIMARY KEY,
  source  VARCHAR(20),
  fix     VARCHAR(70),
  n_rows  INT
);
INSERT INTO stage (source, date_raw, state, district, category, sales_raw)
SELECT 'pos_northwest', txn_date, state, district, category, sales_rs_000 FROM raw_northwest
UNION ALL
SELECT 'pos_south', month, state_name, district, product_cat, sales_lakh FROM raw_south
UNION ALL
SELECT 'pos_east', period, st, dist, cat, amount_rs FROM raw_east;
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT source, COUNT(*) AS n_rows
FROM stage
GROUP BY source
ORDER BY source;
```

Output (3 rows):

| source | n_rows |
| --- | --- |
| pos_east | 241 |
| pos_northwest | 672 |
| pos_south | 252 |


Renaming is the cheapest transform and always comes first: from now on, one UPDATE can fix all three sources at once. Nothing has been cleaned yet, so the counts are the raw counts.

### E3. Drop summary rows

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, 'Grand Total row removed', COUNT(*)
FROM stage WHERE date_raw LIKE '%Total%'
GROUP BY source;
DELETE FROM stage WHERE date_raw LIKE '%Total%';
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT COUNT(*) AS rows_left FROM stage;
```

Output (1 row):

| rows_left |
| --- |
| 1164 |


One row left the staging table: the East file's Grand Total line. A rule (*contains Total*) is safer than deleting row 241 by hand, because next month's file may be a different length.

### E4. Dates: one month key, YYYYMM

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
ALTER TABLE stage ADD COLUMN date_key INT;
UPDATE stage
SET date_key = CASE source
  WHEN 'pos_northwest' THEN DATE_FORMAT(STR_TO_DATE(date_raw, '%d/%m/%Y'), '%Y%m')                 -- 01/10/2025
  WHEN 'pos_south'     THEN DATE_FORMAT(STR_TO_DATE(CONCAT(date_raw, '-01'), '%Y-%m-%d'), '%Y%m')  -- 2025-10
  WHEN 'pos_east'      THEN DATE_FORMAT(STR_TO_DATE(CONCAT('01-', date_raw), '%d-%b-%y'), '%Y%m')  -- Oct-25
END;
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, 'date converted to YYYYMM key', COUNT(*)
FROM stage GROUP BY source;
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT source, date_raw, date_key
FROM stage
WHERE row_id IN (1, 700, 1000);
```

Output (3 rows):

| source | date_raw | date_key |
| --- | --- | --- |
| pos_northwest | 01/01/2025 | 202501 |
| pos_south | 2025-07 | 202507 |
| pos_east | Jul-25 | 202507 |


All three formats now give the same kind of key. Giving the exact format matters: in the American convention 01/10/2025 is 10 January. With the wrong pattern MySQL returns NULL (empty) instead of guessing, and Step E8's check would catch it.

### E5. Units: everything in Rs lakh

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
ALTER TABLE stage ADD COLUMN sales_lakh DECIMAL(10,2);
UPDATE stage
SET sales_lakh = CASE source
  WHEN 'pos_northwest' THEN CAST(sales_raw AS DECIMAL(12,2)) / 100                       -- Rs thousand
  WHEN 'pos_south'     THEN CAST(sales_raw AS DECIMAL(12,2))                             -- already lakh
  WHEN 'pos_east'      THEN CAST(REPLACE(sales_raw, ',', '') AS DECIMAL(14,2)) / 100000   -- rupees
END;
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, CASE source WHEN 'pos_northwest' THEN 'Rs thousand divided by 100'
                           ELSE 'Indian digit grouping removed; rupees divided by 1,00,000' END, COUNT(*)
FROM stage WHERE source IN ('pos_northwest', 'pos_east')
GROUP BY source;
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT source, sales_raw, sales_lakh
FROM stage
WHERE row_id IN (1, 700, 1000);
```

Output (3 rows):

| source | sales_raw | sales_lakh |
| --- | --- | --- |
| pos_northwest | 3676 | 36.76 |
| pos_south | 10.25 | 10.25 |
| pos_east | 3,61,000 | 3.61 |


Every sale is now in Rs lakh, so the three sources can be added. Removing the commas first matters: CAST stops reading at the first comma, so '3,61,000' would become 3.

## Part 3. ETL in SQL: spellings, duplicates, checks and the load

### E6. Spellings: trim spaces, then a lookup table

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, 'spaces trimmed from state', COUNT(*) FROM stage WHERE state <> TRIM(state) GROUP BY source
UNION ALL
SELECT source, 'spaces trimmed from district', COUNT(*) FROM stage WHERE district <> TRIM(district) GROUP BY source;
UPDATE stage SET state = TRIM(state), district = TRIM(district), category = TRIM(category);

CREATE TABLE fix_spelling (
  col      VARCHAR(10),    -- which column: state, district or category
  wrong    VARCHAR(30),    -- the spelling found in a source
  correct  VARCHAR(30)     -- the one spelling the warehouse uses
);
INSERT INTO fix_spelling (col, wrong, correct) VALUES
('state', 'MAHARASHTRA', 'Maharashtra'),
('state', 'Maharastra', 'Maharashtra'),
('state', 'Gujrat', 'Gujarat'),
('state', 'U.P.', 'Uttar Pradesh'),
('state', 'UP', 'Uttar Pradesh'),
('state', 'Tamilnadu', 'Tamil Nadu'),
('state', 'TN', 'Tamil Nadu'),
('state', 'karnataka', 'Karnataka'),
('state', 'W. Bengal', 'West Bengal'),
('state', 'WB', 'West Bengal'),
('state', 'Orissa', 'Odisha'),
('district', 'Bangalore Urban', 'Bengaluru Urban'),
('category', 'grocery', 'Grocery'),
('category', 'apparel', 'Apparel'),
('category', 'electronics', 'Electronics'),
('category', 'home & kitchen', 'Home & Kitchen'),
('category', 'home and kitchen', 'Home & Kitchen');

INSERT INTO etl_log (source, fix, n_rows)
SELECT s.source, CONCAT(f.col, ' spelling standardised'), COUNT(*)
FROM stage s
JOIN fix_spelling f
  ON (f.col = 'state'    AND s.state    = f.wrong COLLATE utf8mb4_bin)
  OR (f.col = 'district' AND s.district = f.wrong COLLATE utf8mb4_bin)
  OR (f.col = 'category' AND s.category = f.wrong COLLATE utf8mb4_bin)
GROUP BY s.source, f.col;

UPDATE stage s JOIN fix_spelling f
  ON f.col = 'state' AND s.state = f.wrong COLLATE utf8mb4_bin
SET s.state = f.correct;
UPDATE stage s JOIN fix_spelling f
  ON f.col = 'district' AND s.district = f.wrong COLLATE utf8mb4_bin
SET s.district = f.correct;
UPDATE stage s JOIN fix_spelling f
  ON f.col = 'category' AND s.category = f.wrong COLLATE utf8mb4_bin
SET s.category = f.correct;
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT DISTINCT state COLLATE utf8mb4_bin AS state FROM stage ORDER BY state;
SELECT DISTINCT category COLLATE utf8mb4_bin AS category FROM stage ORDER BY category;
```

Output (8 rows):

| state |
| --- |
| Gujarat |
| Karnataka |
| Maharashtra |
| Odisha |
| Punjab |
| Tamil Nadu |
| Uttar Pradesh |
| West Bengal |

Output (4 rows):

| category |
| --- |
| Apparel |
| Electronics |
| Grocery |
| Home & Kitchen |


Eight states and four categories, as head office's lists say. The log shows how big the problem was: 336 North-West rows and 169 South rows had a non-standard state, every South category was in small letters, and every East district had extra spaces.

### E7. Duplicates: keep the first copy

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
INSERT INTO etl_log (source, fix, n_rows)
SELECT s.source, 'duplicate row removed', COUNT(*)
FROM stage s
JOIN stage t
  ON  t.date_key = s.date_key
  AND t.district = s.district
  AND t.category = s.category
  AND t.row_id   < s.row_id
GROUP BY s.source;
DELETE s
FROM stage s
JOIN stage t
  ON  t.date_key = s.date_key
  AND t.district = s.district
  AND t.category = s.category
  AND t.row_id   < s.row_id;
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT COUNT(*) AS rows_left FROM stage;
```

Output (1 row):

| rows_left |
| --- |
| 1152 |


12 later copies are gone (1,164 → 1,152), all from the South. This step must come **after** the spelling fix: before it, a copy with 'TN' and the original with 'Tamil Nadu' would not look the same, and the duplicate would be missed.

### E8. Checks before loading

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
CREATE TABLE state_region (        -- head office's list: which region each state belongs to
  state   VARCHAR(30) PRIMARY KEY,
  region  VARCHAR(10) NOT NULL
);
INSERT INTO state_region (state, region) VALUES
('Maharashtra', 'West'), ('Gujarat', 'West'), ('Punjab', 'North'), ('Uttar Pradesh', 'North'),
('Tamil Nadu', 'South'), ('Karnataka', 'South'), ('West Bengal', 'East'), ('Odisha', 'East');
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT 'no missing values' AS check_name,
       IF((SELECT COUNT(*) FROM stage
           WHERE date_key IS NULL OR state IS NULL OR district IS NULL
              OR category IS NULL OR sales_lakh IS NULL) = 0, 'PASS', 'FAIL') AS result
UNION ALL
SELECT 'every state known',
       IF((SELECT COUNT(*) FROM stage
           WHERE state NOT IN (SELECT state FROM state_region)) = 0, 'PASS', 'FAIL')
UNION ALL
SELECT 'sales positive',
       IF((SELECT MIN(sales_lakh) FROM stage) > 0, 'PASS', 'FAIL')
UNION ALL
SELECT 'one row per district x month x category',
       IF((SELECT COUNT(*) FROM stage) =
          (SELECT COUNT(DISTINCT date_key, district, category) FROM stage), 'PASS', 'FAIL')
UNION ALL
SELECT '24 districts x 12 months x 4 categories = 1152 rows',
       IF((SELECT COUNT(*) FROM stage) = 1152, 'PASS', 'FAIL');
```

Output (5 rows):

| check_name | result |
| --- | --- |
| no missing values | PASS |
| every state known | PASS |
| sales positive | PASS |
| one row per district x month x category | PASS |
| 24 districts x 12 months x 4 categories = 1152 rows | PASS |


Every check passes, so the staging table is ready to load. If one says FAIL, do not load: go back to the step that should have fixed it (a missing value → E4 or E5, an unknown state → E6, a duplicate → E7).

### E9. Load the star schema

**Box 1 · Change the database** (Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box)

```sql
CREATE TABLE dim_date (
  date_key    INT PRIMARY KEY,           -- 202510 = October 2025
  year        INT NOT NULL,
  quarter     CHAR(2) NOT NULL,          -- Q1 to Q4
  month_num   INT NOT NULL,
  month_name  CHAR(3) NOT NULL           -- Jan, Feb, ...
);
CREATE TABLE dim_product (
  product_key INT AUTO_INCREMENT PRIMARY KEY,   -- surrogate key: 1, 2, 3, 4
  category    VARCHAR(30) NOT NULL UNIQUE
);
CREATE TABLE dim_geography (
  geo_key   INT AUTO_INCREMENT PRIMARY KEY,     -- surrogate key: 1 to 24
  district  VARCHAR(40) NOT NULL UNIQUE,
  state     VARCHAR(30) NOT NULL,
  region    VARCHAR(10) NOT NULL
);
CREATE TABLE fact_sales (
  date_key     INT NOT NULL,
  product_key  INT NOT NULL,
  geo_key      INT NOT NULL,
  sales_lakh   DECIMAL(10,2) NOT NULL CHECK (sales_lakh > 0),   -- the measure
  PRIMARY KEY (date_key, product_key, geo_key),                 -- the grain
  FOREIGN KEY (date_key)    REFERENCES dim_date(date_key),
  FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
  FOREIGN KEY (geo_key)     REFERENCES dim_geography(geo_key)
);

INSERT INTO dim_date (date_key, year, quarter, month_num, month_name)
SELECT DISTINCT date_key,
       date_key DIV 100,
       CONCAT('Q', QUARTER(STR_TO_DATE(CONCAT(date_key, '01'), '%Y%m%d'))),
       date_key MOD 100,
       DATE_FORMAT(STR_TO_DATE(CONCAT(date_key, '01'), '%Y%m%d'), '%b')
FROM stage
ORDER BY date_key;

INSERT INTO dim_product (category)
SELECT DISTINCT category FROM stage ORDER BY category;

INSERT INTO dim_geography (district, state, region)
SELECT DISTINCT s.district, s.state, r.region
FROM stage s JOIN state_region r ON r.state = s.state
ORDER BY s.state, s.district;

INSERT INTO fact_sales (date_key, product_key, geo_key, sales_lakh)
SELECT s.date_key, p.product_key, g.geo_key, s.sales_lakh
FROM stage s
JOIN dim_product   p ON p.category = s.category
JOIN dim_geography g ON g.district = s.district;
```

**Box 2 · Look at the result** (Workbench: the same editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT 'dim_date' AS table_name, COUNT(*) AS n_rows FROM dim_date
UNION ALL SELECT 'dim_product',   COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_geography', COUNT(*) FROM dim_geography
UNION ALL SELECT 'fact_sales',    COUNT(*) FROM fact_sales;
SELECT * FROM fact_sales LIMIT 3;
```

Output (4 rows):

| table_name | n_rows |
| --- | --- |
| dim_date | 12 |
| dim_product | 4 |
| dim_geography | 24 |
| fact_sales | 1152 |

Output (3 rows):

| date_key | product_key | geo_key | sales_lakh |
| --- | --- | --- | --- |
| 202501 | 1 | 1 | 9.86 |
| 202501 | 1 | 2 | 9.46 |
| 202501 | 1 | 3 | 5.52 |


The warehouse is built: three small dimensions and one fact table with 1,152 rows. The fact table has no names in it, only keys and the measure: '202501 | 1 | 1 | 9.86' means January 2025, product 1 (Apparel), district 1 (Ahmedabad), 9.86 lakh. The keys protect the data: MySQL now refuses a second row for the same cell, a fact for a district that does not exist, and a negative sale (see the error boxes).

The keys MySQL created for the four warehouse tables (from `information_schema`, MySQL's own catalogue of tables and rules). MySQL names the CHECK `fact_sales_chk_1` and the foreign keys `fact_sales_ibfk_1` to `_3`; these names appear in its error messages:

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT table_name, constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'week02' AND table_name IN ('fact_sales', 'dim_date', 'dim_product', 'dim_geography')
ORDER BY table_name, constraint_type, constraint_name;
```

Output (10 rows):

| TABLE_NAME | CONSTRAINT_NAME | CONSTRAINT_TYPE |
| --- | --- | --- |
| dim_date | PRIMARY | PRIMARY KEY |
| dim_geography | PRIMARY | PRIMARY KEY |
| dim_geography | district | UNIQUE |
| dim_product | PRIMARY | PRIMARY KEY |
| dim_product | category | UNIQUE |
| fact_sales | fact_sales_chk_1 | CHECK |
| fact_sales | fact_sales_ibfk_1 | FOREIGN KEY |
| fact_sales | fact_sales_ibfk_2 | FOREIGN KEY |
| fact_sales | fact_sales_ibfk_3 | FOREIGN KEY |
| fact_sales | PRIMARY | PRIMARY KEY |


The geography dimension with its surrogate keys (ordered by state, then district, as E9 loaded it):

Output (24 rows):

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


### E10. Reconcile with the reference extract

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT COUNT(*)                            AS rows_matched,
       MAX(ABS(r.sales_lakh - f.sales_lakh)) AS largest_difference,
       (SELECT SUM(sales_lakh) FROM ref_sales)  AS reference_total,
       (SELECT SUM(sales_lakh) FROM fact_sales) AS warehouse_total
FROM ref_sales r
JOIN dim_geography g ON g.district    = r.district
JOIN dim_product   p ON p.category    = r.category
JOIN fact_sales    f ON f.geo_key     = g.geo_key
                    AND f.product_key = p.product_key
                    AND f.date_key    = REPLACE(r.month, '-', '');
```

Output (1 row):

| rows_matched | largest_difference | reference_total | warehouse_total |
| --- | --- | --- | --- |
| 1152 | 0.0 | 13083.0 | 13083.0 |


Reconciliation passes: all 1,152 cells match exactly and the totals agree at 13,083.00 lakh. In a real firm the independent source might be the accounts department's monthly sales figure.

### E11. The data-quality log

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT source, fix, n_rows
FROM etl_log
ORDER BY log_id;
```

Output (14 rows):

| source | fix | n_rows |
| --- | --- | --- |
| pos_east | Grand Total row removed | 1 |
| pos_northwest | date converted to YYYYMM key | 672 |
| pos_south | date converted to YYYYMM key | 252 |
| pos_east | date converted to YYYYMM key | 240 |
| pos_northwest | Rs thousand divided by 100 | 672 |
| pos_east | Indian digit grouping removed; rupees divided by 1,00,000 | 240 |
| pos_northwest | spaces trimmed from state | 72 |
| pos_east | spaces trimmed from district | 240 |
| pos_northwest | state spelling standardised | 336 |
| pos_south | category spelling standardised | 252 |
| pos_south | state spelling standardised | 169 |
| pos_south | district spelling standardised | 25 |
| pos_east | state spelling standardised | 150 |
| pos_south | duplicate row removed | 12 |


655 rows had a non-standard state name, 12 were duplicates, one was a Grand Total line, and two of the three sources needed their units converted. A warehouse without such a log asks its users to trust it blindly.

## Part 4. OLAP in SQL

### Q1. Roll-up to region

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.region, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region
ORDER BY g.region;
```

Output (4 rows):

| region | sales_lakh |
| --- | --- |
| East | 1982.58 |
| North | 2853.5 |
| South | 3330.64 |
| West | 4916.28 |


The West is largest at 4,916.28 lakh, 37.6% of the chain. The four numbers add up to 13,083.00: a roll-up changes how the total is split, never the total itself.

### Q2. State rows, region subtotals and a grand total (WITH ROLLUP)

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT IF(GROUPING(g.region), '(all regions)', g.region) AS region,
       IF(GROUPING(g.state),  '(all states)',  g.state)  AS state,
       SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region, g.state WITH ROLLUP;
```

Output (13 rows):

| region | state | sales_lakh |
| --- | --- | --- |
| East | Odisha | 670.53 |
| East | West Bengal | 1312.05 |
| East | (all states) | 1982.58 |
| North | Punjab | 1125.42 |
| North | Uttar Pradesh | 1728.08 |
| North | (all states) | 2853.5 |
| South | Karnataka | 1480.87 |
| South | Tamil Nadu | 1849.77 |
| South | (all states) | 3330.64 |
| West | Gujarat | 1930.41 |
| West | Maharashtra | 2985.87 |
| West | (all states) | 4916.28 |
| (all regions) | (all states) | 13083.0 |


Each subtotal equals the sum of its states (Odisha 670.53 + West Bengal 1312.05 = East 1982.58), and the subtotals equal Q1's region totals. The grand total is 13,083.00 again.

### Q3. Drill-down: the districts of the West

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.state, g.district, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;
```

Output (7 rows):

| state | district | sales_lakh |
| --- | --- | --- |
| Maharashtra | Mumbai Suburban | 1197.52 |
| Maharashtra | Pune | 873.95 |
| Gujarat | Ahmedabad | 805.06 |
| Gujarat | Surat | 693.34 |
| Maharashtra | Nagpur | 514.81 |
| Gujarat | Vadodara | 432.01 |
| Maharashtra | Nashik | 399.59 |


Mumbai Suburban and Pune are the West's two biggest districts. The seven numbers add up to the West's 4,916.28 from Q1.

### Q4. Slice: October 2025

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.state, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.month_name = 'Oct' AND d.year = 2025
GROUP BY g.state
ORDER BY sales_lakh DESC;
```

Output (8 rows):

| state | sales_lakh |
| --- | --- |
| Maharashtra | 331.11 |
| Gujarat | 218.87 |
| Tamil Nadu | 200.87 |
| Uttar Pradesh | 189.29 |
| Karnataka | 167.07 |
| West Bengal | 138.56 |
| Punjab | 123.46 |
| Odisha | 73.7 |


October's total is 1,442.93 lakh against an average month of 1,090.25, about 32% above average: Diwali fell in October 2025.

### Q5. Dice: two states × two categories × four quarters

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.state, p.category, d.quarter, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_date    d ON d.date_key    = f.date_key
WHERE g.state    IN ('Maharashtra', 'Tamil Nadu')
  AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state, p.category, d.quarter
ORDER BY g.state, p.category, d.quarter;
```

Output (16 rows):

| state | category | quarter | sales_lakh |
| --- | --- | --- | --- |
| Maharashtra | Apparel | Q1 | 113.57 |
| Maharashtra | Apparel | Q2 | 134.28 |
| Maharashtra | Apparel | Q3 | 129.04 |
| Maharashtra | Apparel | Q4 | 176.58 |
| Maharashtra | Electronics | Q1 | 157.69 |
| Maharashtra | Electronics | Q2 | 185.03 |
| Maharashtra | Electronics | Q3 | 179.68 |
| Maharashtra | Electronics | Q4 | 224.63 |
| Tamil Nadu | Apparel | Q1 | 66.57 |
| Tamil Nadu | Apparel | Q2 | 76.83 |
| Tamil Nadu | Apparel | Q3 | 77.32 |
| Tamil Nadu | Apparel | Q4 | 102.48 |
| Tamil Nadu | Electronics | Q1 | 111.63 |
| Tamil Nadu | Electronics | Q2 | 131.78 |
| Tamil Nadu | Electronics | Q3 | 127.61 |
| Tamil Nadu | Electronics | Q4 | 159.14 |


A small cube cut out of the big one. Q4 is the highest quarter in every line: the festive season. Maharashtra sells more of both, but it is also the larger state.

### Q6. Pivot: a region × category cross-tab

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.region,
       SUM(CASE WHEN p.category = 'Apparel'        THEN f.sales_lakh END) AS apparel,
       SUM(CASE WHEN p.category = 'Electronics'    THEN f.sales_lakh END) AS electronics,
       SUM(CASE WHEN p.category = 'Grocery'        THEN f.sales_lakh END) AS grocery,
       SUM(CASE WHEN p.category = 'Home & Kitchen' THEN f.sales_lakh END) AS home_kitchen,
       SUM(f.sales_lakh) AS total
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY g.region
ORDER BY g.region;
```

Output (4 rows):

| region | apparel | electronics | grocery | home_kitchen | total |
| --- | --- | --- | --- | --- | --- |
| East | 363.57 | 412.07 | 945.15 | 261.79 | 1982.58 |
| North | 597.55 | 687.67 | 1205.29 | 362.99 | 2853.5 |
| South | 576.85 | 955.75 | 1385.71 | 412.33 | 3330.64 |
| West | 907.7 | 1227.18 | 2142.67 | 638.73 | 4916.28 |


The same numbers as a Calc pivot table with region in Row Fields and category in Column Fields. Pivoting changes the layout, never the numbers. Grocery is the largest category in every region.

### Q7. Shares: each region's category mix, %

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.region,
       ROUND(100 * SUM(CASE WHEN p.category = 'Apparel'        THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS apparel_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Electronics'    THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS electronics_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Grocery'        THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS grocery_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Home & Kitchen' THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS home_kitchen_pct
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY g.region
ORDER BY g.region;
```

Output (4 rows):

| region | apparel_pct | electronics_pct | grocery_pct | home_kitchen_pct |
| --- | --- | --- | --- | --- |
| East | 18.3 | 20.8 | 47.7 | 13.2 |
| North | 20.9 | 24.1 | 42.2 | 12.7 |
| South | 17.3 | 28.7 | 41.6 | 12.4 |
| West | 18.5 | 25.0 | 43.6 | 13.0 |


Shares make regions of different sizes comparable. The East has the highest grocery share (47.7%) and the South the highest electronics share (28.7%). The data is fictional, so this is a pattern to explain, not a fact about India.

## Answers to the checkpoint questions

**Checkpoint 1.** The 13 extra raw rows are 12 duplicate rows in the South file (an upload that was retried) and 1 Grand Total line at the end of the East file. E3 removes the Grand Total (1,165 → 1,164) and E7 the duplicates (1,164 → 1,152).

**Checkpoint 2.** The three sources write dates differently, and a pattern that does not fit gives NULL instead of a date. `01/10/2025` is 1 October in India (day first) but 10 January in the American convention (month first): read the wrong way, October's sales would silently move to January. The exact pattern either reads the date correctly or gives NULL, which E8's *no missing values* check catches:

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT STR_TO_DATE('01/10/2025', '%Y-%m') AS wrong_format,
       STR_TO_DATE('01/10/2025', '%d/%m/%Y') AS right_format;
```

Output (1 row):

| wrong_format | right_format |
| --- | --- |
| NULL | 2025-10-01 |


**Checkpoint 3.** CAST reads a number from the start of the text and stops at the first character that cannot be part of a number, the first comma. So `'3,61,000'` becomes 3, not 3,61,000 (MySQL only adds a warning):

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT CAST('3,61,000' AS DECIMAL(14,2)) AS without_replace,
       CAST(REPLACE('3,61,000', ',', '') AS DECIMAL(14,2)) AS with_replace;
```

Output (1 row):

| without_replace | with_replace |
| --- | --- |
| 3.0 | 361000.0 |


**Checkpoint 4.** Two copies of one record may be spelt differently, for example one with `TN` and one with `Tamil Nadu`. Before the spellings are fixed they do not look identical, so the duplicate check (same district, month and category) would miss them.

**Checkpoint 5.** MySQL's usual text comparison (the collation utf8mb4_0900_ai_ci) ignores capitals, so the rule for `grocery` also matches `Grocery`. Without `COLLATE utf8mb4_bin` every one of the 1,164 rows matches some category rule, and the log would claim 1,164 fixes instead of 252:

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT COUNT(*) AS rows_matched_ignoring_case
FROM stage s JOIN fix_spelling f ON f.col = 'category' AND s.category = f.wrong;
```

Output (1 row):

| rows_matched_ignoring_case |
| --- |
| 1164 |


(The UPDATE itself would do no harm, since it writes the correct spelling, but the log would be wrong.)

**Checkpoint 6.** The Grand Total row repeats the sum of all East rows. Loaded as data it would double the East region's sales (from 1,982.58 to twice that), and every share and ranking that includes the East would be wrong.

**Checkpoint 7.** The grain is one district, one month and one product category. `PRIMARY KEY (date_key, product_key, geo_key)` makes MySQL refuse a second row for the same cell. The dimensions must be loaded first because of the three FOREIGN KEY lines: a fact may only point to a dimension row that exists. Both rules in action:

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
INSERT INTO fact_sales VALUES (202510, 3, 24, 31.06);
```

MySQL refuses it with the error `Duplicate entry '202510-3-24' for key 'fact_sales.PRIMARY'`


**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
INSERT INTO fact_sales VALUES (202510, 3, 99, 10.00);
```

MySQL refuses it with the error `` Cannot add or update a child row: a foreign key constraint fails (`week02`.`fact_sales`, CONSTRAINT `fact_sales_ibfk_3` FOREIGN KEY (`geo_key`) REFERENCES `dim_geography` (`geo_key`)) ``


**Checkpoint 8.** All three are 13,083.00. A roll-up or a pivot only changes how the total is divided or laid out; it never adds or loses sales. If they differ, a WHERE is still filtering rows, or a JOIN has lost its ON condition.

**Checkpoint 9.** October's total is 1,442.93 lakh; an average month is 13,083.00 ÷ 12 = 1,090.25 lakh, so October is about 32% above average:

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT (SELECT SUM(sales_lakh) FROM fact_sales WHERE date_key = 202510) AS october,
       ROUND((SELECT SUM(sales_lakh) FROM fact_sales) / 12, 2)          AS average_month;
```

Output (1 row):

| october | average_month |
| --- | --- |
| 1442.93 | 1090.25 |


**Checkpoint 10.** One possible answer; Maharashtra is first:

```sql
SELECT g.state, SUM(f.sales_lakh) AS sales_lakh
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
| Odisha | 194.6 |


**Checkpoint 11.** Maharashtra's share of the diced block:

```sql
SELECT g.state, SUM(f.sales_lakh) AS sales_lakh,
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
ORDER BY g.state;
```

Output (2 rows):

| state | sales_lakh | share_pct |
| --- | --- | --- |
| Maharashtra | 1300.5 | 60.4 |
| Tamil Nadu | 853.36 | 39.6 |


A bigger total does not make Maharashtra "better": it has four store districts against Tamil Nadu's three, and a larger population. Divide by the number of stores (or districts served), by population, or by floor area before comparing.

**Checkpoint 12.** The South has the highest Electronics share (28.7%). In the fictional data this is built in. Real reasons could be higher urban incomes (Bengaluru and Chennai), a younger workforce in IT and services, or more electronics stores per district. To test the income explanation you could add district income (or a proxy such as NFHS-5 asset ownership) as a column of dim_geography and check whether the electronics share rises with it across many districts; with only five South districts you could describe the pattern but not establish a cause.

## Common errors, with MySQL's real messages

Each error was produced on purpose on DB Fiddle (MySQL 8.4.8). Workbench shows the same message after `Error Code: nnnn.`

**Workbench blocks UPDATE or DELETE** (Error Code: 1175).

```sql
SET SQL_SAFE_UPDATES = 1;
UPDATE stage SET state = TRIM(state);
```

MySQL refuses it with the error `You are using safe update mode and you tried to update a table without a WHERE that uses a KEY column. `

Workbench's *safe update* mode refuses an UPDATE or DELETE whose WHERE does not use a key column. **Fix:** Run `SET SQL_SAFE_UPDATES = 0;` (the setup file does this; Workbench forgets it when you reconnect). Or: Edit > Preferences > SQL Editor, untick *Safe Updates*, reconnect.

**A spelling rule matches far too many rows** (no error, wrong count).

```sql
SELECT COUNT(*) AS rows_matched_ignoring_case
FROM stage s JOIN fix_spelling f ON f.col = 'category' AND s.category = f.wrong;
```

Output (1 row):

| rows_matched_ignoring_case |
| --- |
| 1164 |

MySQL's usual text comparison ignores capitals, so 'grocery' = 'Grocery'. **Fix:** Compare with `COLLATE utf8mb4_bin` when capitals matter.

**date_key comes out empty (NULL)** (no error, NULL).

```sql
SELECT STR_TO_DATE('01/10/2025', '%Y-%m') AS wrong_format,
       STR_TO_DATE('01/10/2025', '%d/%m/%Y') AS right_format;
```

Output (1 row):

| wrong_format | right_format |
| --- | --- |
| NULL | 2025-10-01 |

The STR_TO_DATE pattern does not fit the text, so MySQL returns NULL. **Fix:** Match the pattern to the raw text exactly: `%d/%m/%Y`, `%Y-%m-%d` or `%d-%b-%y`.

**Loading the same fact twice** (Error Code: 1062).

```sql
INSERT INTO fact_sales VALUES (202510, 3, 24, 31.06);
```

MySQL refuses it with the error `Duplicate entry '202510-3-24' for key 'fact_sales.PRIMARY'`

The fact table's primary key (the grain) allows one row per month, category and district. **Fix:** Do not run E9's INSERT twice. Start again from the setup file, or load the catch-up file.

**A fact for a district that does not exist** (Error Code: 1452).

```sql
INSERT INTO fact_sales VALUES (202510, 3, 99, 10.00);
```

MySQL refuses it with the error `` Cannot add or update a child row: a foreign key constraint fails (`week02`.`fact_sales`, CONSTRAINT `fact_sales_ibfk_3` FOREIGN KEY (`geo_key`) REFERENCES `dim_geography` (`geo_key`)) ``

The foreign key says every geo_key must exist in dim_geography; there is no district 99. **Fix:** Load the dimensions before the facts, and use only keys that exist.

**A negative sale** (Error Code: 3819).

```sql
INSERT INTO fact_sales VALUES (202601, 3, 24, -5.00);
```

MySQL refuses it with the error `Check constraint 'fact_sales_chk_1' is violated.`

CHECK (sales_lakh > 0) is a rule every row must pass. **Fix:** Find the transform that produced a negative or zero number (E5).

**Emptying a dimension that facts still use** (Error Code: 1451).

```sql
DELETE FROM dim_geography;
```

MySQL refuses it with the error `` Cannot delete or update a parent row: a foreign key constraint fails (`week02`.`fact_sales`, CONSTRAINT `fact_sales_ibfk_3` FOREIGN KEY (`geo_key`) REFERENCES `dim_geography` (`geo_key`)) ``

Facts point to dim_geography rows; deleting them would leave facts pointing at nothing. **Fix:** Delete (or drop) the fact table first, then the dimensions: children before parents.

**A column neither grouped nor added up** (Error Code: 1055).

```sql
SELECT g.region, g.state, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region;
```

MySQL refuses it with the error `Expression #2 of SELECT list is not in GROUP BY clause and contains nonaggregated column 'week02.g.state' which is not functionally dependent on columns in GROUP BY clause; this is incompatible with sql_mode=only_full_group_by`

MySQL 8 refuses a SELECT column that is not in GROUP BY and not inside SUM/COUNT/AVG (*only_full_group_by*). **Fix:** Add the column to GROUP BY, or remove it from SELECT.

## Optional homework: the same views as Calc pivot tables

The numbers below were computed from `data/district_sales_2025.csv` (the same data as `ref_sales`); LibreOffice Calc shows them with its own layout and the label *Total Result*. Compare each with its SQL query.

P2, roll-up to state (compare with Q2's state rows):

| state | sales_lakh |
| --- | --- |
| Gujarat | 1930.41 |
| Karnataka | 1480.87 |
| Maharashtra | 2985.87 |
| Odisha | 670.53 |
| Punjab | 1125.42 |
| Tamil Nadu | 1849.77 |
| Uttar Pradesh | 1728.08 |
| West Bengal | 1312.05 |
| Total Result | 13083.0 |


P3, roll-up to region (compare with Q1):

| region | sales_lakh |
| --- | --- |
| East | 1982.58 |
| North | 2853.5 |
| South | 3330.64 |
| West | 4916.28 |
| Total Result | 13083.0 |


P4, drill-down into the West by quarter (compare with Q3):

| state | district | Q1 | Q2 | Q3 | Q4 | Total Result |
| --- | --- | --- | --- | --- | --- | --- |
| Gujarat | Ahmedabad | 184.72 | 185.66 | 195.35 | 239.33 | 805.06 |
| Gujarat | Surat | 156.16 | 169.53 | 165.46 | 202.19 | 693.34 |
| Gujarat | Vadodara | 95.12 | 107.95 | 102.05 | 126.89 | 432.01 |
| Maharashtra | Mumbai Suburban | 259.62 | 288.23 | 302.48 | 347.19 | 1197.52 |
| Maharashtra | Nagpur | 114.65 | 125.64 | 129.25 | 145.27 | 514.81 |
| Maharashtra | Nashik | 89.78 | 94.71 | 96.16 | 118.94 | 399.59 |
| Maharashtra | Pune | 196.35 | 209.02 | 219.17 | 249.41 | 873.95 |
| Total Result |  | 1096.4 | 1180.74 | 1209.92 | 1429.22 | 4916.28 |


P5, slice: October 2025, state × category (compare with Q4):

| state | Apparel | Electronics | Grocery | Home & Kitchen | Total Result |
| --- | --- | --- | --- | --- | --- |
| Gujarat | 42.82 | 63.64 | 82.0 | 30.41 | 218.87 |
| Karnataka | 30.49 | 55.78 | 58.51 | 22.29 | 167.07 |
| Maharashtra | 68.08 | 97.12 | 121.54 | 44.37 | 331.11 |
| Odisha | 14.25 | 18.57 | 30.55 | 10.33 | 73.7 |
| Punjab | 28.32 | 34.18 | 44.63 | 16.33 | 123.46 |
| Tamil Nadu | 38.21 | 68.46 | 68.98 | 25.22 | 200.87 |
| Uttar Pradesh | 43.09 | 55.96 | 64.9 | 25.34 | 189.29 |
| West Bengal | 28.85 | 32.04 | 56.38 | 21.29 | 138.56 |
| Total Result | 294.11 | 425.75 | 527.49 | 195.58 | 1442.93 |


P6, dice (compare with Q5):

| state | category | Q1 | Q2 | Q3 | Q4 | Total Result |
| --- | --- | --- | --- | --- | --- | --- |
| Maharashtra | Apparel | 113.57 | 134.28 | 129.04 | 176.58 | 553.47 |
| Maharashtra | Electronics | 157.69 | 185.03 | 179.68 | 224.63 | 747.03 |
| Tamil Nadu | Apparel | 66.57 | 76.83 | 77.32 | 102.48 | 323.2 |
| Tamil Nadu | Electronics | 111.63 | 131.78 | 127.61 | 159.14 | 530.16 |
| Total Result |  | 449.46 | 527.92 | 513.65 | 662.83 | 2153.86 |


P7, pivot: region × category (compare with Q6):

| region | Apparel | Electronics | Grocery | Home & Kitchen | Total Result |
| --- | --- | --- | --- | --- | --- |
| East | 363.57 | 412.07 | 945.15 | 261.79 | 1982.58 |
| North | 597.55 | 687.67 | 1205.29 | 362.99 | 2853.5 |
| South | 576.85 | 955.75 | 1385.71 | 412.33 | 3330.64 |
| West | 907.7 | 1227.18 | 2142.67 | 638.73 | 4916.28 |
| Total Result | 2445.67 | 3282.67 | 5678.82 | 1675.84 | 13083.0 |


![Monthly sales by region, Saathi Bazaar (fictional), 2025](outputs/fig_region_month.png)

October is the peak month in all four regions; the West line sits highest because it has the most and the largest districts.
