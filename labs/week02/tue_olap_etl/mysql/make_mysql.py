"""Week 2 Tuesday lab in MySQL 8 (MySQL Workbench = Route A, DB Fiddle "MySQL v8" = Route B).

Writes
  ../data/week02_raw_mysql.sql      Part 1: database week02, the three messy regional files as raw tables, the reference extract
  ../data/week02_star_mysql.sql     catch-up file: Part 1 + every ETL step (start Part 3 from here)
  ../code/week02_lab.sql            every step a student runs, in order, with -- [id] markers (the docs quote it)
  steps.json                        the steps: id, part, title, SQL to run, SQL to look at the result
  runs.json                         every (schema, query) pair run on www.db-fiddle.com (MySQL v8) for the real outputs
The answers from DB Fiddle are saved in results.txt (python run_on_dbfiddle.py) and read by results.py.
Every {{SQL:...}} query in the notes and the lab report is also run (ids sql_<hash>), so the documents show MySQL's answers.
Data: Saathi Bazaar, FICTIONAL, made by ../data/make_data.py."""
import csv, json, os, re, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
RAW = os.path.join(LAB, "data", "raw")

def q(v):  # one SQL string literal
    return "'" + v.replace("\\", "\\\\").replace("'", "''") + "'"

def rows_sql(table, cols, rows, per=200):
    out = []
    for i in range(0, len(rows), per):
        chunk = rows[i:i + per]
        vals = ["(" + ", ".join(str(v) if isinstance(v, (int, float)) else q(v) for v in row) + ")" for row in chunk]
        out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n" + ",\n".join(vals) + ";")
    return "\n".join(out)

def read(name):
    rows = list(csv.reader(open(os.path.join(RAW, name), encoding="utf-8")))
    return rows[0], rows[1:]

_, nw = read("pos_northwest.csv"); _, so = read("pos_south.csv"); _, ea = read("pos_east.csv")
ref = list(csv.reader(open(os.path.join(LAB, "data", "district_sales_2025.csv"), encoding="utf-8")))[1:]

# ---------------------------------------------------------------- Part 1: the setup file
RAW_DDL = """CREATE TABLE raw_northwest (       -- North and West system: dd/mm/yyyy, Rs thousand
  txn_date      VARCHAR(10),
  state         VARCHAR(30),
  district      VARCHAR(40),
  category      VARCHAR(30),
  sales_rs_000  VARCHAR(20)
);
CREATE TABLE raw_south (           -- South system: yyyy-mm, Rs lakh
  month         VARCHAR(10),
  state_name    VARCHAR(30),
  district      VARCHAR(40),
  product_cat   VARCHAR(30),
  sales_lakh    VARCHAR(20)
);
CREATE TABLE raw_east (            -- East system: Mon-yy, rupees written 27,20,000
  period        VARCHAR(12),
  st            VARCHAR(30),
  dist          VARCHAR(40),
  cat           VARCHAR(30),
  amount_rs     VARCHAR(20)
);
CREATE TABLE ref_sales (           -- head office's clean reference extract (used only to check the ETL)
  region        VARCHAR(10),
  state         VARCHAR(30),
  district      VARCHAR(40),
  month         CHAR(7),
  category      VARCHAR(30),
  sales_lakh    DECIMAL(10,2)
);"""
TABLES = "fact_sales, dim_date, dim_product, dim_geography, stage, etl_log, fix_spelling, state_region, raw_northwest, raw_south, raw_east, ref_sales"
SETUP_HEAD = ("CREATE DATABASE IF NOT EXISTS week02;\nUSE week02;\nSET SQL_SAFE_UPDATES = 0;   -- MySQL Workbench blocks UPDATE/DELETE without a key otherwise\n"
              f"DROP TABLE IF EXISTS {TABLES};\n")
SETUP = (SETUP_HEAD + "\n" + RAW_DDL + "\n\n"
         + rows_sql("raw_northwest", ["txn_date", "state", "district", "category", "sales_rs_000"], nw) + "\n"
         + rows_sql("raw_south", ["month", "state_name", "district", "product_cat", "sales_lakh"], so) + "\n"
         + rows_sql("raw_east", ["period", "st", "dist", "cat", "amount_rs"], ea) + "\n"
         + rows_sql("ref_sales", ["region", "state", "district", "month", "category", "sales_lakh"],
                    [[r[0], r[1], r[2], r[3], r[6], float(r[7])] for r in ref]) + "\n")

# ---------------------------------------------------------------- Parts 2 and 3: the steps
STEPS = []
def step(sid, part, title, run, look=""):
    STEPS.append({"id": sid, "part": part, "title": title, "run": run.strip(), "look": look.strip()})

step("s1", 1, "Check the four tables arrived", "", """
SELECT 'raw_northwest' AS table_name, COUNT(*) AS n_rows FROM raw_northwest
UNION ALL SELECT 'raw_south', COUNT(*) FROM raw_south
UNION ALL SELECT 'raw_east',  COUNT(*) FROM raw_east
UNION ALL SELECT 'ref_sales', COUNT(*) FROM ref_sales;""")

step("e1", 2, "Extract: look at the three sources", "", """
SELECT * FROM raw_northwest LIMIT 3;
SELECT * FROM raw_south     LIMIT 3;
SELECT * FROM raw_east      LIMIT 3;""")

step("e2", 2, "One staging table with the same column names", """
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
SELECT 'pos_east', period, st, dist, cat, amount_rs FROM raw_east;""", """
SELECT source, COUNT(*) AS n_rows
FROM stage
GROUP BY source
ORDER BY source;""")

step("e3", 2, "Drop summary rows", """
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, 'Grand Total row removed', COUNT(*)
FROM stage WHERE date_raw LIKE '%Total%'
GROUP BY source;
DELETE FROM stage WHERE date_raw LIKE '%Total%';""", """
SELECT COUNT(*) AS rows_left FROM stage;""")

step("e4", 2, "Dates: one month key, YYYYMM", """
ALTER TABLE stage ADD COLUMN date_key INT;
UPDATE stage
SET date_key = CASE source
  WHEN 'pos_northwest' THEN DATE_FORMAT(STR_TO_DATE(date_raw, '%d/%m/%Y'), '%Y%m')                 -- 01/10/2025
  WHEN 'pos_south'     THEN DATE_FORMAT(STR_TO_DATE(CONCAT(date_raw, '-01'), '%Y-%m-%d'), '%Y%m')  -- 2025-10
  WHEN 'pos_east'      THEN DATE_FORMAT(STR_TO_DATE(CONCAT('01-', date_raw), '%d-%b-%y'), '%Y%m')  -- Oct-25
END;
INSERT INTO etl_log (source, fix, n_rows)
SELECT source, 'date converted to YYYYMM key', COUNT(*)
FROM stage GROUP BY source;""", """
SELECT source, date_raw, date_key
FROM stage
WHERE row_id IN (1, 700, 1000);""")

step("e5", 2, "Units: everything in Rs lakh", """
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
GROUP BY source;""", """
SELECT source, sales_raw, sales_lakh
FROM stage
WHERE row_id IN (1, 700, 1000);""")

FIX = [("state", "MAHARASHTRA", "Maharashtra"), ("state", "Maharastra", "Maharashtra"), ("state", "Gujrat", "Gujarat"),
       ("state", "U.P.", "Uttar Pradesh"), ("state", "UP", "Uttar Pradesh"), ("state", "Tamilnadu", "Tamil Nadu"),
       ("state", "TN", "Tamil Nadu"), ("state", "karnataka", "Karnataka"), ("state", "W. Bengal", "West Bengal"),
       ("state", "WB", "West Bengal"), ("state", "Orissa", "Odisha"),
       ("district", "Bangalore Urban", "Bengaluru Urban"),
       ("category", "grocery", "Grocery"), ("category", "apparel", "Apparel"), ("category", "electronics", "Electronics"),
       ("category", "home & kitchen", "Home & Kitchen"), ("category", "home and kitchen", "Home & Kitchen")]
FIX_SQL = ",\n".join(f"({q(a)}, {q(b)}, {q(c)})" for a, b, c in FIX)
step("e6", 2, "Spellings: trim spaces, then a lookup table", f"""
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
{FIX_SQL};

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
SET s.category = f.correct;""", """
SELECT DISTINCT state COLLATE utf8mb4_bin AS state FROM stage ORDER BY state;
SELECT DISTINCT category COLLATE utf8mb4_bin AS category FROM stage ORDER BY category;""")

DUP_JOIN = """FROM stage s
JOIN stage t
  ON  t.date_key = s.date_key
  AND t.district = s.district
  AND t.category = s.category
  AND t.row_id   < s.row_id"""
step("e7", 2, "Duplicates: keep the first copy", f"""
INSERT INTO etl_log (source, fix, n_rows)
SELECT s.source, 'duplicate row removed', COUNT(*)
{DUP_JOIN}
GROUP BY s.source;
DELETE s
{DUP_JOIN};""", """
SELECT COUNT(*) AS rows_left FROM stage;""")

step("e8", 2, "Checks before loading", """
CREATE TABLE state_region (        -- head office's list: which region each state belongs to
  state   VARCHAR(30) PRIMARY KEY,
  region  VARCHAR(10) NOT NULL
);
INSERT INTO state_region (state, region) VALUES
('Maharashtra', 'West'), ('Gujarat', 'West'), ('Punjab', 'North'), ('Uttar Pradesh', 'North'),
('Tamil Nadu', 'South'), ('Karnataka', 'South'), ('West Bengal', 'East'), ('Odisha', 'East');""", """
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
       IF((SELECT COUNT(*) FROM stage) = 1152, 'PASS', 'FAIL');""")

STAR_DDL = """CREATE TABLE dim_date (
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
);"""
LOAD = """INSERT INTO dim_date (date_key, year, quarter, month_num, month_name)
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
JOIN dim_geography g ON g.district = s.district;"""
step("e9", 2, "Load the star schema", STAR_DDL + "\n\n" + LOAD, """
SELECT 'dim_date' AS table_name, COUNT(*) AS n_rows FROM dim_date
UNION ALL SELECT 'dim_product',   COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_geography', COUNT(*) FROM dim_geography
UNION ALL SELECT 'fact_sales',    COUNT(*) FROM fact_sales;
SELECT * FROM fact_sales LIMIT 3;""")

step("e10", 2, "Reconcile with the reference extract", "", """
SELECT COUNT(*)                            AS rows_matched,
       MAX(ABS(r.sales_lakh - f.sales_lakh)) AS largest_difference,
       (SELECT SUM(sales_lakh) FROM ref_sales)  AS reference_total,
       (SELECT SUM(sales_lakh) FROM fact_sales) AS warehouse_total
FROM ref_sales r
JOIN dim_geography g ON g.district    = r.district
JOIN dim_product   p ON p.category    = r.category
JOIN fact_sales    f ON f.geo_key     = g.geo_key
                    AND f.product_key = p.product_key
                    AND f.date_key    = REPLACE(r.month, '-', '');""")

step("e11", 2, "The data-quality log", "", """
SELECT source, fix, n_rows
FROM etl_log
ORDER BY log_id;""")

STAR = "FROM fact_sales f\nJOIN dim_geography g ON g.geo_key = f.geo_key"
step("q1", 3, "Roll-up to region (the star join)", "", f"""
SELECT g.region, SUM(f.sales_lakh) AS sales_lakh
{STAR}
GROUP BY g.region
ORDER BY g.region;""")
step("q2", 3, "State rows, region subtotals and a grand total (WITH ROLLUP)", "", f"""
SELECT IF(GROUPING(g.region), '(all regions)', g.region) AS region,
       IF(GROUPING(g.state),  '(all states)',  g.state)  AS state,
       SUM(f.sales_lakh) AS sales_lakh
{STAR}
GROUP BY g.region, g.state WITH ROLLUP;""")
step("q3", 3, "Drill-down: the districts of the West", "", f"""
SELECT g.state, g.district, SUM(f.sales_lakh) AS sales_lakh
{STAR}
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;""")
step("q4", 3, "Slice: October 2025", "", f"""
SELECT g.state, SUM(f.sales_lakh) AS sales_lakh
{STAR}
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.month_name = 'Oct' AND d.year = 2025
GROUP BY g.state
ORDER BY sales_lakh DESC;""")
step("q5", 3, "Dice: two states x two categories x four quarters", "", f"""
SELECT g.state, p.category, d.quarter, SUM(f.sales_lakh) AS sales_lakh
{STAR}
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_date    d ON d.date_key    = f.date_key
WHERE g.state    IN ('Maharashtra', 'Tamil Nadu')
  AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state, p.category, d.quarter
ORDER BY g.state, p.category, d.quarter;""")
step("q6", 3, "Pivot: region x category cross-tab", "", f"""
SELECT g.region,
       SUM(CASE WHEN p.category = 'Apparel'        THEN f.sales_lakh END) AS apparel,
       SUM(CASE WHEN p.category = 'Electronics'    THEN f.sales_lakh END) AS electronics,
       SUM(CASE WHEN p.category = 'Grocery'        THEN f.sales_lakh END) AS grocery,
       SUM(CASE WHEN p.category = 'Home & Kitchen' THEN f.sales_lakh END) AS home_kitchen,
       SUM(f.sales_lakh) AS total
{STAR}
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY g.region
ORDER BY g.region;""")
step("q7", 3, "Shares: each region's category mix, %", "", f"""
SELECT g.region,
       ROUND(100 * SUM(CASE WHEN p.category = 'Apparel'        THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS apparel_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Electronics'    THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS electronics_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Grocery'        THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS grocery_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Home & Kitchen' THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS home_kitchen_pct
{STAR}
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY g.region
ORDER BY g.region;""")

# model answers to checkpoints and teaching extras (report only)
step("c13", 9, "Checkpoint 13: Q4 only, rolled up to state", "", f"""
SELECT g.state, SUM(f.sales_lakh) AS sales_lakh
{STAR}
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.quarter = 'Q4'
GROUP BY g.state
ORDER BY sales_lakh DESC;""")
step("c5", 9, "Checkpoint: October against an average month", "", """
SELECT (SELECT SUM(sales_lakh) FROM fact_sales WHERE date_key = 202510) AS october,
       ROUND((SELECT SUM(sales_lakh) FROM fact_sales) / 12, 2)          AS average_month;""")
step("x_keys", 9, "The keys MySQL created", "", """
SELECT table_name, constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'week02' AND table_name IN ('fact_sales', 'dim_date', 'dim_product', 'dim_geography')
ORDER BY table_name, constraint_type, constraint_name;""")
step("x_geo", 9, "dim_geography with its surrogate keys", "", """
SELECT * FROM dim_geography ORDER BY geo_key;""")

step("x_cast", 9, "CAST without removing the commas", "", """
SELECT CAST('3,61,000' AS DECIMAL(14,2)) AS without_replace,
       CAST(REPLACE('3,61,000', ',', '') AS DECIMAL(14,2)) AS with_replace;""")

# common errors, each run for its real MySQL message
step("err_safe", 8, "Workbench's safe-update mode", "", """
SET SQL_SAFE_UPDATES = 1;
UPDATE stage SET state = TRIM(state);""")
step("err_case", 8, "Without COLLATE utf8mb4_bin: matches that ignore capitals", "", """
SELECT COUNT(*) AS rows_matched_ignoring_case
FROM stage s JOIN fix_spelling f ON f.col = 'category' AND s.category = f.wrong;""")
step("err_date", 8, "A date format that does not fit", "", """
SELECT STR_TO_DATE('01/10/2025', '%Y-%m') AS wrong_format,
       STR_TO_DATE('01/10/2025', '%d/%m/%Y') AS right_format;""")
step("err_dup", 8, "Loading the same fact twice", "", """
INSERT INTO fact_sales VALUES (202510, 3, 24, 31.06);""")
step("err_fk", 8, "A fact with a key that no dimension has", "", """
INSERT INTO fact_sales VALUES (202510, 3, 99, 10.00);""")
step("err_check", 8, "A negative sale", "", """
INSERT INTO fact_sales VALUES (202601, 3, 24, -5.00);""")
step("err_order", 8, "Emptying a dimension that facts still point to", "", """
DELETE FROM dim_geography;""")
step("err_group", 8, "A column that is neither grouped nor added up", "", f"""
SELECT g.region, g.state, SUM(f.sales_lakh) AS sales_lakh
{STAR}
GROUP BY g.region;""")

# ---------------------------------------------------------------- files
ETL = [s for s in STEPS if s["part"] == 2 and s["run"]]
ETL_SQL = "\n\n".join(s["run"] for s in ETL)
HEAD = ("-- {name}: Saathi Bazaar retail chain (FICTIONAL data, for teaching only). MySQL 8.\n"
        "-- {what}\n"
        "-- MySQL Workbench: File > Open SQL Script, then the lightning bolt (run everything).\n"
        "-- DB Fiddle (www.db-fiddle.com, Database: MySQL v8): paste ALL of this into the left box, Schema SQL.\n"
        "-- WARNING: the DROP line deletes these tables (and anything in them) before building them again.\n\n")
open(os.path.join(LAB, "data", "week02_raw_mysql.sql"), "w", encoding="utf-8", newline="\n").write(
    HEAD.format(name="week02_raw_mysql.sql", what="Part 1: the three messy regional files as raw tables, and head office's reference extract.") + SETUP)
open(os.path.join(LAB, "data", "week02_star_mysql.sql"), "w", encoding="utf-8", newline="\n").write(
    HEAD.format(name="week02_star_mysql.sql", what="Catch-up file: Part 1 plus every ETL step of Part 2. After it, start Part 3.") + SETUP + "\n" + ETL_SQL + "\n")
lab = ["-- week02_lab.sql: every step of Tuesday's lab, in order. Run Part 1's file first (data/week02_raw_mysql.sql).",
       "-- Each step: the statements that change the database, then a query to look at the result.", ""]
for s in STEPS:
    if s["part"] not in (1, 2, 3): continue
    lab.append(f"-- [{s['id']}] {s['title']}")
    if s["run"]: lab.append(s["run"])
    if s["look"]: lab.append("-- look at the result:\n" + s["look"])
    lab.append("")
os.makedirs(os.path.join(LAB, "code"), exist_ok=True)
open(os.path.join(LAB, "code", "week02_lab.sql"), "w", encoding="utf-8", newline="\n").write("\n".join(lab))
json.dump(STEPS, open(os.path.join(HERE, "steps.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# runs: each step runs on DB Fiddle with Part 1 + every earlier ETL step in the Schema box,
# and this step's statements plus its look query in the Query box (as a student does on Route B).
runs = []
order = [s["id"] for s in STEPS]
for s in STEPS:
    if s["part"] == 1:
        schema, query = SETUP, s["look"]
    elif s["part"] == 2:
        before = [e["run"] for e in ETL if order.index(e["id"]) < order.index(s["id"])]
        schema, query = SETUP + "\n" + "\n\n".join(before), "\n".join(x for x in [s["run"], s["look"]] if x)
    elif s["id"] == "err_order":   # the full warehouse, then try to empty a dimension first
        schema, query = SETUP + "\n" + ETL_SQL, s["look"]
    elif s["id"] in ("err_safe", "err_case"):   # during the ETL: after E6's lookup table exists, before the fix
        e6 = next(e for e in ETL if e["id"] == "e6")["run"]
        upto = [e["run"] for e in ETL if order.index(e["id"]) < order.index("e6")]
        lookup = e6[e6.index("CREATE TABLE fix_spelling"):e6.index("INSERT INTO etl_log", e6.index("CREATE TABLE fix_spelling"))]
        schema, query = SETUP + "\n" + "\n\n".join(upto) + "\n" + lookup, s["look"]
    else:
        schema, query = SETUP + "\n" + ETL_SQL, s["look"]
    runs.append({"id": s["id"], "schema": schema, "query": query})
# every {{SQL:...}} query of the notes and the lab report, on the finished warehouse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(LAB)))
def sql_id(sql): return "sql_" + hashlib.sha1(sql.strip().encode("utf-8")).hexdigest()[:10]
for doc in [os.path.join(ROOT, "notes", "week02_notes.src.md"), os.path.join(LAB, "solution.src.md")]:
    for m in re.findall(r"\{\{SQL:(.*?)\}\}", open(doc, encoding="utf-8").read(), flags=re.S):
        if sql_id(m) not in {r["id"] for r in runs}:
            runs.append({"id": sql_id(m), "schema": SETUP + "\n" + ETL_SQL, "query": m.strip()})
json.dump(runs, open(os.path.join(HERE, "runs.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(len(STEPS), "steps,", len(runs), "runs; setup", len(SETUP) // 1024, "KB;", "ETL statements", ETL_SQL.count(";"))
