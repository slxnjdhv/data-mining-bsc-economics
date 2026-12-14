-- week02_lab.sql: every step of Tuesday's lab, in order. Run Part 1's file first (data/week02_raw_mysql.sql).
-- Each step: the statements that change the database, then a query to look at the result.

-- [s1] Check the four tables arrived
-- look at the result:
SELECT 'raw_northwest' AS table_name, COUNT(*) AS n_rows FROM raw_northwest
UNION ALL SELECT 'raw_south', COUNT(*) FROM raw_south
UNION ALL SELECT 'raw_east',  COUNT(*) FROM raw_east
UNION ALL SELECT 'ref_sales', COUNT(*) FROM ref_sales;

-- [e1] Extract: look at the three sources
-- look at the result:
SELECT * FROM raw_northwest LIMIT 3;
SELECT * FROM raw_south     LIMIT 3;
SELECT * FROM raw_east      LIMIT 3;

-- [e2] One staging table with the same column names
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
-- look at the result:
SELECT source, COUNT(*) AS n_rows
FROM stage
GROUP BY source
ORDER BY source;

-- [e3] Drop summary rows
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, 'Grand Total row removed', COUNT(*)
FROM stage WHERE date_raw LIKE '%Total%'
GROUP BY source;
DELETE FROM stage WHERE date_raw LIKE '%Total%';
-- look at the result:
SELECT COUNT(*) AS rows_left FROM stage;

-- [e4] Dates: one month key, YYYYMM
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
-- look at the result:
SELECT source, date_raw, date_key
FROM stage
WHERE row_id IN (1, 700, 1000);

-- [e5] Units: everything in Rs lakh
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
-- look at the result:
SELECT source, sales_raw, sales_lakh
FROM stage
WHERE row_id IN (1, 700, 1000);

-- [e6] Spellings: trim spaces, then a lookup table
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
-- look at the result:
SELECT DISTINCT state COLLATE utf8mb4_bin AS state FROM stage ORDER BY state;
SELECT DISTINCT category COLLATE utf8mb4_bin AS category FROM stage ORDER BY category;

-- [e7] Duplicates: keep the first copy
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
-- look at the result:
SELECT COUNT(*) AS rows_left FROM stage;

-- [e8] Checks before loading
CREATE TABLE state_region (        -- head office's list: which region each state belongs to
  state   VARCHAR(30) PRIMARY KEY,
  region  VARCHAR(10) NOT NULL
);
INSERT INTO state_region (state, region) VALUES
('Maharashtra', 'West'), ('Gujarat', 'West'), ('Punjab', 'North'), ('Uttar Pradesh', 'North'),
('Tamil Nadu', 'South'), ('Karnataka', 'South'), ('West Bengal', 'East'), ('Odisha', 'East');
-- look at the result:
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

-- [e9] Load the star schema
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
-- look at the result:
SELECT 'dim_date' AS table_name, COUNT(*) AS n_rows FROM dim_date
UNION ALL SELECT 'dim_product',   COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_geography', COUNT(*) FROM dim_geography
UNION ALL SELECT 'fact_sales',    COUNT(*) FROM fact_sales;
SELECT * FROM fact_sales LIMIT 3;

-- [e10] Reconcile with the reference extract
-- look at the result:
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

-- [e11] The data-quality log
-- look at the result:
SELECT source, fix, n_rows
FROM etl_log
ORDER BY log_id;

-- [q1] Roll-up to region (the star join)
-- look at the result:
SELECT g.region, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region
ORDER BY g.region;

-- [q2] State rows, region subtotals and a grand total (WITH ROLLUP)
-- look at the result:
SELECT IF(GROUPING(g.region), '(all regions)', g.region) AS region,
       IF(GROUPING(g.state),  '(all states)',  g.state)  AS state,
       SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region, g.state WITH ROLLUP;

-- [q3] Drill-down: the districts of the West
-- look at the result:
SELECT g.state, g.district, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;

-- [q4] Slice: October 2025
-- look at the result:
SELECT g.state, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.month_name = 'Oct' AND d.year = 2025
GROUP BY g.state
ORDER BY sales_lakh DESC;

-- [q5] Dice: two states x two categories x four quarters
-- look at the result:
SELECT g.state, p.category, d.quarter, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_date    d ON d.date_key    = f.date_key
WHERE g.state    IN ('Maharashtra', 'Tamil Nadu')
  AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state, p.category, d.quarter
ORDER BY g.state, p.category, d.quarter;

-- [q6] Pivot: region x category cross-tab
-- look at the result:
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

-- [q7] Shares: each region's category mix, %
-- look at the result:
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
