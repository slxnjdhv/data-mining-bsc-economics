# Lab L1: Build a data warehouse in MySQL (ETL and OLAP)

Week 2 · Tuesday · 60 minutes · Guided lab (L1) · CO1: retrieve and aggregate economic data with SQL, warehouses and OLAP

## Aim

A retail chain's three regional systems send their sales in three different layouts. You clean them with an **ETL** written entirely in **SQL**, load the clean data into Monday's **star schema**, check it against head office's figures, and then answer head office's questions with **OLAP** queries: roll-up, subtotals, drill-down, slice, dice and pivot.

Everything runs in **MySQL 8**, either in **MySQL Workbench** on a lab PC or on **DB Fiddle** in any browser. Every step in this manual was run on DB Fiddle (MySQL 8.4); the lab report shows the real outputs.

The chain, **Saathi Bazaar**, and all its figures are **fictional**, made by a seeded script, so every student gets exactly the same data.

## Learning outcomes

By the end of this lab you can:

1. Explain each stage of **ETL** (extract, transform, load) and write the transform as SQL: UPDATE, CASE, STR_TO_DATE, CAST, a lookup table and a self-join.
2. Log every data-quality fix and **check** the data before loading it.
3. Build a **star schema** with a fact table, dimension tables, **surrogate keys**, a primary key that states the **grain**, and foreign keys.
4. **Reconcile** a warehouse with an independent source.
5. Write OLAP queries: roll-up (GROUP BY), subtotals (WITH ROLLUP), drill-down, slice and dice (WHERE), pivot (SUM(CASE WHEN …)) and shares.

## Two ways to run MySQL

| | Route A: MySQL Workbench | Route B: DB Fiddle |
| --- | --- | --- |
| Where | Lab PC (MySQL Server 8 and Workbench installed, both free) | Any browser: www.db-fiddle.com, nothing to install |
| Open it | Start **MySQL Workbench**, click the **Local instance MySQL80** tile, enter the lab password | Open the site; top left, set **Database** to **MySQL v8** |
| Your work is kept | In the MySQL server, until you drop the tables | Only in the two boxes: every **Run** rebuilds the database from the **Schema SQL** box |
| Numbers look like | `2853.50` (DECIMAL keeps both decimals) | `2853.5` (DB Fiddle drops a final zero; the number is the same) |

Use Route A if your PC has Workbench; otherwise Route B. Both give the same answers.

**Terms.** *MySQL* is a database server: a program that stores tables and answers SQL. *Workbench* is MySQL's free desktop program for typing SQL. *DB Fiddle* is a website that runs a real MySQL for you. *SQL* (Structured Query Language) is the language for asking a database questions and changing its tables. A *statement* is one SQL command, ending with a semicolon (`;`).

## How every step is laid out

Each step has up to two boxes of SQL:

- **Box 1, Change the database**: statements that create tables or change rows (CREATE, INSERT, UPDATE, DELETE, ALTER).
- **Box 2, Look at the result**: a SELECT that shows what the step did.

**Route A (Workbench).** Paste box 1 and box 2 into the SQL editor tab and click the **lightning bolt** (*Execute all*, Ctrl+Shift+Enter). Each SELECT opens its own **Result** tab below. A green tick in the **Output** panel means every statement ran; a red cross shows the error.

**Route B (DB Fiddle).** Paste box 1 at the **bottom of the Schema SQL box** (left), below everything already there. Replace the **Query SQL box** (right) with box 2. Click **Run**. DB Fiddle forgets everything between runs and rebuilds the database from the Schema SQL box each time, so **never delete what is already in the Schema SQL box**: it is your saved work.

Under each step you also get a line-by-line explanation, what to look for, and the most common error.

## The data

| Table (made by the setup file) | Rows | What it is |
| --- | --- | --- |
| `raw_northwest` | 672 | North and West system: dates as dd/mm/yyyy, sales in Rs thousand, state names spelt several ways |
| `raw_south` | 252 | South system: months as yyyy-mm, sales in Rs lakh, lower-case categories, an old district name, some rows sent twice |
| `raw_east` | 241 | East system: months as Mon-yy, sales in rupees written with Indian digit grouping (27,20,000), old state name, a Grand Total line |
| `ref_sales` | 1,152 | Head office's clean reference extract, used only to check your ETL (Step E10) |

8 states, 24 districts, 12 months of 2025, 4 product categories (Apparel, Electronics, Grocery, Home & Kitchen). 1 lakh = 1,00,000 rupees; 100 lakh = 1 crore.

Two SQL files come with the lab, in `labs/week02/tue_olap_etl/data/` (also on the week's website, Tuesday tab, with **Copy** buttons):

- `week02_raw_mysql.sql`: the setup file for Part 1 (about 146 KB).
- `week02_star_mysql.sql`: the **catch-up file**: setup plus every ETL step. If you fall behind, run it and continue with Part 4.

`code/week02_lab.sql` holds every step of Parts 1 to 4, in order.

## Background recap

- **OLTP** systems record each transaction (a bill at a till). **OLAP** summarises history (sales by state and month). A **data warehouse** is the database built for OLAP.
- **ETL** = **Extract** (copy the source data as it is), **Transform** (clean it and make it consistent), **Load** (write it into the warehouse).
- A **star schema** has one **fact table** of **measures** (numbers you add up) and **dimension tables** (when, what, where). Each fact row carries the **surrogate keys** of its dimensions. The **grain** says what one fact row means.
- OLAP operations: **roll-up** (district → state → region), **drill-down** (the reverse), **slice** (fix one value, such as October), **dice** (keep a sub-block, such as two states × two categories), **pivot** (swap rows and columns).

## Part 1. Set up (6 minutes)

**Route A (Workbench)**

1. Start MySQL Workbench and click the **Local instance MySQL80** tile. Enter the password your teacher gives you.
2. **File > Open SQL Script…** and choose `week02_raw_mysql.sql`. It opens in a new editor tab.
3. Click the **lightning bolt**. The Output panel fills with green ticks (about 20 lines). It takes a few seconds.
4. In the **Navigator** on the left (tab *Schemas*), click the refresh arrows: a database **week02** appears. Double-click it, so it is shown in bold: that makes it the database your queries use.
5. Open a new query tab (**File > New Query Tab**, Ctrl+T) for the steps below.

**Route B (DB Fiddle)**

1. Open www.db-fiddle.com. Top left, click **Database** and choose **MySQL v8**.
2. Open `week02_raw_mysql.sql` in Notepad (right-click > Open with > Notepad), press **Ctrl+A** then **Ctrl+C**. Or, on the website, click **Copy the setup SQL**.
3. Click inside the **Schema SQL** box, delete what is there, and press **Ctrl+V**. The box now starts with `-- week02_raw_mysql.sql`.

Both routes: now run Step S1.

**Why.** Before cleaning anything, make sure the raw data arrived. The setup file `week02_raw_mysql.sql` creates a database called **week02** and four tables: the three regional exports exactly as the tills sent them, and head office's clean reference extract. Counting the rows of each table is the first check of every ETL job.

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT 'raw_northwest' AS table_name, COUNT(*) AS n_rows FROM raw_northwest
UNION ALL SELECT 'raw_south', COUNT(*) FROM raw_south
UNION ALL SELECT 'raw_east',  COUNT(*) FROM raw_east
UNION ALL SELECT 'ref_sales', COUNT(*) FROM ref_sales;
```

**Line by line**

| SQL | What it does |
| --- | --- |
| `CREATE DATABASE IF NOT EXISTS week02; USE week02;` | In the setup file: make an empty database called week02 (only if it is not there yet) and work inside it. |
| `SET SQL_SAFE_UPDATES = 0;` | In the setup file: switch off Workbench's *safe update* guard, which would block today's UPDATE and DELETE statements (see the error box). |
| `DROP TABLE IF EXISTS ...;` | In the setup file: delete old copies of today's tables, so the file can be run again from a clean start. |
| `SELECT 'raw_northwest' AS table_name, COUNT(*) AS n_rows FROM raw_northwest` | Count the rows of one table. The text in quotes is a label, so you can tell the four counts apart. |
| `UNION ALL` | Stack the next SELECT's rows under this one. UNION ALL keeps every row (UNION would also drop identical rows). |


**What to look for:** Four rows: raw_northwest 672, raw_south 252, raw_east 241, ref_sales 1152.

**New words**

- **database**: A named container of tables. Today's is called week02.
- **table**: Rows and columns, like one sheet of a spreadsheet, with a fixed type for each column.
- **raw data**: Data exactly as the source system sent it, before any cleaning.
- **COUNT(*)**: The number of rows.

**Checkpoint 1.** The three raw tables hold 672 + 252 + 241 = 1,165 rows, but the clean reference has 1,152. Where could the 13 extra rows come from? (Guess now; Part 2 shows you.)

## Part 2. ETL in SQL: extract and the first transforms (12 minutes)

The staging table you build in Step E2 is where all the cleaning happens. Run the steps **in order**: each one needs the one before.

### E1. Extract: look at the three sources

**Why.** **Extract** is the E of ETL: copy the data from each source *as it is* and look at it before changing anything. The setup file already did the copying; now you look. Every column was stored as text (VARCHAR), so MySQL has not guessed at any dates or numbers.

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT * FROM raw_northwest LIMIT 3;
SELECT * FROM raw_south     LIMIT 3;
SELECT * FROM raw_east      LIMIT 3;
```

**Line by line**

| SQL | What it does |
| --- | --- |
| `SELECT * FROM raw_northwest LIMIT 3;` | Show every column (`*`) of the North-West table, but only the first 3 rows (`LIMIT 3`). |
| `SELECT * FROM raw_south LIMIT 3;` | The same for the South table. |
| `SELECT * FROM raw_east LIMIT 3;` | The same for the East table. |


**What to look for:** Three small tables with **different column names** (txn_date, month, period), **different dates** (01/01/2025, 2025-01, Jan-25), **different units** (3676 Rs thousand, 28.61 lakh, 29,92,000 rupees) and spelling problems (Maharastra, TN, WB, grocery in small letters, ' Kolkata ' with spaces).

**New words**

- **Extract**: Copy data out of a source system without changing it.
- **VARCHAR(n)**: Text of up to n characters. Storing raw columns as text means nothing is converted by guesswork.
- **LIMIT**: Return only the first n rows.

### E2. One staging table with the same column names

**Why.** To clean the three sources with one set of rules, put them in **one table with the same column names**: a *staging table*. A second table, **etl_log**, records every fix and how many rows it touched: the audit trail of the ETL.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `CREATE TABLE stage (` | Make the staging table: the workbench of the ETL, where rows are cleaned before they go into the warehouse. |
| `row_id INT AUTO_INCREMENT PRIMARY KEY` | A running number 1, 2, 3, … that MySQL fills in by itself (AUTO_INCREMENT). It tells two identical-looking rows apart later. |
| `source VARCHAR(20)` | Which regional file the row came from, so each fix can be logged by source. |
| `CREATE TABLE etl_log (` | The data-quality log: one row per fix, with the source and the number of rows fixed. |
| `INSERT INTO stage (source, date_raw, …) SELECT 'pos_northwest', txn_date, … FROM raw_northwest` | Copy every North-West row into stage. The order of the columns lines up txn_date with date_raw, sales_rs_000 with sales_raw, and so on. |
| `UNION ALL SELECT 'pos_south', month, state_name, … FROM raw_south` | Stack the South rows underneath, lining up *their* column names (month, state_name, product_cat) with stage's. |
| `GROUP BY source ORDER BY source` | In the look query: one count per source, in A–Z order. |


**What to look for:** pos_east 241, pos_northwest 672, pos_south 252: all 1,165 raw rows are now in one table.

**New words**

- **staging table**: A working table where data is cleaned before it is loaded into the warehouse.
- **AUTO_INCREMENT**: MySQL fills the column with 1, 2, 3, … for each new row.
- **PRIMARY KEY**: A column whose value is different on every row and never empty.
- **INSERT … SELECT**: Insert the rows that a SELECT returns, instead of typing them.

### E3. Drop summary rows

**Why.** Accounting exports often end with a **Grand Total** line. Loaded as data, it would double every East total. The rule: delete any row whose date column contains the word *Total*, and write down how many rows that was.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `INSERT INTO etl_log (source, fix, n_rows) SELECT source, 'Grand Total row removed', COUNT(*)` | First log the fix: per source, how many rows are about to be removed. |
| `WHERE date_raw LIKE '%Total%'` | LIKE compares with a pattern: `%` means *any text*, so this matches any value with Total anywhere in it. |
| `DELETE FROM stage WHERE date_raw LIKE '%Total%';` | Then delete those rows. Always log before you delete: after the DELETE the rows are gone and cannot be counted. |


**What to look for:** rows_left = 1164.

**New words**

- **LIKE**: Text matching with a pattern; % stands for any run of characters.
- **DELETE**: Remove the rows that match the WHERE condition. Without WHERE it removes every row.

### E4. Dates: one month key, YYYYMM

**Why.** The three systems write the same month three ways: `01/10/2025`, `2025-10` and `Oct-25`. Turn each into one **date key**, the whole number 202510 (year then month), by telling MySQL the exact format of each source.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `ALTER TABLE stage ADD COLUMN date_key INT;` | Add an empty whole-number column to the staging table. |
| `UPDATE stage SET date_key = CASE source … END;` | Fill it for every row. CASE picks a different rule for each source, like an IF with several branches. |
| `STR_TO_DATE(date_raw, '%d/%m/%Y')` | Read text as a date, with the exact pattern: %d day, %m month, %Y four-digit year. So 01/10/2025 is 1 October 2025. |
| `CONCAT(date_raw, '-01')` | South has no day (2025-10), so add '-01' to make 2025-10-01 before reading it. |
| `STR_TO_DATE(CONCAT('01-', date_raw), '%d-%b-%y')` | East: '01-' + Oct-25 = 01-Oct-25; %b is a short month name, %y a two-digit year. |
| `DATE_FORMAT(…, '%Y%m')` | Write the date back out as year and month only: 202510. |
| `INSERT INTO etl_log … 'date converted to YYYYMM key'` | Log how many rows of each source were converted. |


**What to look for:** Three sample rows, one per source: 01/01/2025 → 202501, 2025-07 → 202507, Jul-25 → 202507.

**New words**

- **ALTER TABLE … ADD COLUMN**: Add a new column to an existing table.
- **UPDATE … SET**: Change values in existing rows.
- **CASE … WHEN … THEN … END**: Choose a value by condition: the first WHEN that is true wins.
- **STR_TO_DATE**: Turn text into a date using a pattern you give.
- **DATE_FORMAT**: Turn a date into text using a pattern you give.
- **date key**: A whole number that names a month, here YYYYMM: 202510 is October 2025.
- **NULL**: Empty: no value.

> **If it goes wrong.** If date_key comes out NULL, the pattern does not fit the text. Compare the pattern character by character with a raw value: `/` or `-`, `%Y` (2025) or `%y` (25), `%m` (10) or `%b` (Oct).

### E5. Units: everything in Rs lakh

**Why.** The sales column is in three units: North-West sends **Rs thousand**, South sends **Rs lakh**, East sends **rupees** written with Indian digit grouping (27,20,000). Convert everything to Rs lakh, as exact decimal numbers.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `ALTER TABLE stage ADD COLUMN sales_lakh DECIMAL(10,2);` | A new column for exact money amounts: up to 10 digits, 2 after the decimal point. |
| `CAST(sales_raw AS DECIMAL(12,2)) / 100` | North-West: turn the text 3676 into the number 3676.00, then ÷ 100, because 100 thousand = 1 lakh: 36.76 lakh. |
| `CAST(sales_raw AS DECIMAL(12,2))` | South is already in lakh: only change text to number. |
| `CAST(REPLACE(sales_raw, ',', '') AS DECIMAL(14,2)) / 100000` | East: REPLACE removes the commas (3,61,000 → 361000), then ÷ 1,00,000 rupees per lakh: 3.61. |
| `INSERT INTO etl_log … WHERE source IN ('pos_northwest', 'pos_east')` | Log the two sources whose numbers were changed. |


**What to look for:** 3676 → 36.76, 10.25 → 10.25, 3,61,000 → 3.61.

**New words**

- **DECIMAL(10,2)**: An exact number with 2 digits after the point. Money is stored as DECIMAL, never as an approximate floating-point number.
- **CAST(x AS type)**: Convert a value to another type, here text to number.
- **REPLACE(text, a, b)**: Replace every a in the text with b.
- **lakh**: 1,00,000 rupees. 100 lakh = 1 crore.

**Checkpoint 2.** In E4, why does each source get its own exact date pattern? What would `01/10/2025` become if MySQL read it the American way (month first)?

**Checkpoint 3.** In E5, why must the commas be removed *before* CAST? Try `SELECT CAST('3,61,000' AS DECIMAL(14,2));` and see.

## Part 3. ETL in SQL: spellings, duplicates, checks and the load (13 minutes)

### E6. Spellings: trim spaces, then a lookup table

**Why.** Names must be spelt one way, or GROUP BY makes separate groups for *Maharastra* and *Maharashtra*. First trim stray spaces, then fix every known misspelling with a **lookup table**: a small table of *wrong → correct* pairs, written once and reused every month.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `WHERE state <> TRIM(state)` | TRIM removes spaces at the start and end. A value that changes when trimmed had extra spaces: count those rows for the log. |
| `UPDATE stage SET state = TRIM(state), district = TRIM(district), category = TRIM(category);` | Trim all three name columns in every row. |
| `CREATE TABLE fix_spelling (col, wrong, correct)` | The lookup table: which column, the spelling found in a source, the one spelling the warehouse uses. |
| `INSERT INTO fix_spelling … ('state', 'Orissa', 'Odisha'), …` | 17 rules, including old names: Orissa became Odisha in 2011, Bangalore Urban is now Bengaluru Urban. |
| `s.state = f.wrong COLLATE utf8mb4_bin` | Compare **exactly**, capitals and all. MySQL's usual comparison ignores capitals, so without this 'Grocery' would match the rule for 'grocery' (see the error box). |
| `JOIN fix_spelling f ON (…) OR (…) OR (…) … GROUP BY s.source, f.col` | Log: per source and column, how many rows match a rule. |
| `UPDATE stage s JOIN fix_spelling f ON … SET s.state = f.correct;` | The fix itself: join each row to its rule and replace the wrong spelling with the correct one. One UPDATE per column. |
| `SELECT DISTINCT state COLLATE utf8mb4_bin AS state …` | Look: every different state name, compared exactly, so a wrong capital would show as a separate row. |


**What to look for:** Exactly **8 states** (Gujarat to West Bengal) and **4 categories** (Apparel, Electronics, Grocery, Home & Kitchen).

**New words**

- **TRIM**: Remove spaces at the start and end of a text.
- **lookup table**: A small table that maps codes or spellings to their standard form.
- **JOIN … ON**: Put rows of two tables side by side where the ON condition is true.
- **UPDATE … JOIN**: MySQL's way to change rows using values from a second table.
- **COLLATE utf8mb4_bin**: Compare text letter by letter, so capitals and small letters differ.
- **DISTINCT**: Show each different value once.

> **If it goes wrong.** Without `COLLATE utf8mb4_bin`, MySQL compares text ignoring capitals: the category rule 'grocery' also matches 'Grocery', so every row counts as a match (1,164 instead of 252) and the log is wrong. Keep the COLLATE on every comparison with `f.wrong`.

### E7. Duplicates: keep the first copy

**Why.** The South upload was retried, so some rows came twice. A **duplicate** here means the same district, month and category twice. Keep the first copy (the smaller row_id) and delete the later ones.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `FROM stage s JOIN stage t` | Join the staging table to itself: s and t are two names for the same table, so each row can be compared with every other row. |
| `ON t.date_key = s.date_key AND t.district = s.district AND t.category = s.category` | Pair rows with the same month, district and category: the key that must be unique. |
| `AND t.row_id < s.row_id` | …and t came earlier than s. So s is a *later copy* of t. |
| `INSERT INTO etl_log … 'duplicate row removed', COUNT(*)` | Log how many later copies there are, per source. |
| `DELETE s FROM stage s JOIN stage t ON …` | Delete the later copies (the s side), keeping the first of each pair. |


**What to look for:** rows_left = 1152.

**New words**

- **duplicate**: A second row for the same key (district, month, category).
- **self-join**: Joining a table to itself, with two short names, to compare its rows with each other.
- **DELETE s FROM … JOIN**: MySQL's way to delete rows of one table chosen by a join.

### E8. Checks before loading

**Why.** Before anything goes into the warehouse, **check** it. Head office's list of which region each state belongs to goes in a small table, state_region. Then five checks each say PASS or FAIL.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `CREATE TABLE state_region (state VARCHAR(30) PRIMARY KEY, region VARCHAR(10) NOT NULL)` | One row per state with its region. PRIMARY KEY means a state can appear only once; NOT NULL means every state must have a region. |
| `IF((SELECT COUNT(*) FROM stage WHERE date_key IS NULL OR …) = 0, 'PASS', 'FAIL')` | IF(condition, a, b) gives a when the condition is true, otherwise b. Here: are there zero rows with an empty value? |
| `WHERE state NOT IN (SELECT state FROM state_region)` | Any state that is not on head office's list? A misspelling we missed would show here. |
| `(SELECT MIN(sales_lakh) FROM stage) > 0` | The smallest sale is above zero: no negative or zero sales. |
| `COUNT(*) = COUNT(DISTINCT date_key, district, category)` | As many rows as different keys: no duplicates left. |
| `(SELECT COUNT(*) FROM stage) = 1152` | The grain says 24 districts × 12 months × 4 categories = 1,152 rows, no more and no fewer. |


**What to look for:** Five rows, all **PASS**.

**New words**

- **NOT NULL**: The column may not be left empty.
- **IF(cond, a, b)**: a if the condition is true, otherwise b.
- **subquery**: A SELECT inside another statement, in brackets.
- **IN / NOT IN**: Is the value on (not on) a list?
- **grain**: What one row of the fact table means: here one district, one month, one category.

### E9. Load the star schema

**Why.** **Load**, the L of ETL: build Monday's **star schema**, three dimension tables (when, what, where) and one fact table of sales, and fill them from the staging table. Dimensions are loaded **before** the fact table, because every fact must point to dimension rows that already exist.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `CREATE TABLE dim_date (date_key INT PRIMARY KEY, year, quarter, month_num, month_name)` | The time dimension: one row per month. |
| `product_key INT AUTO_INCREMENT PRIMARY KEY` | A **surrogate key**: a number made by the warehouse (1 to 4) to stand for each category. |
| `district VARCHAR(40) NOT NULL UNIQUE` | UNIQUE: no district may appear twice in dim_geography. |
| `sales_lakh DECIMAL(10,2) NOT NULL CHECK (sales_lakh > 0)` | The **measure**, the number you add up. CHECK is a rule every row must pass. |
| `PRIMARY KEY (date_key, product_key, geo_key)` | The grain written as a rule: only one row per month, category and district. |
| `FOREIGN KEY (geo_key) REFERENCES dim_geography(geo_key)` | Every fact's geo_key must exist in dim_geography. Written on its own line: MySQL ignores REFERENCES written inside a column line. |
| `INSERT INTO dim_date … SELECT DISTINCT date_key, date_key DIV 100, CONCAT('Q', QUARTER(…)), date_key MOD 100, DATE_FORMAT(…, '%b')` | One row per month: DIV 100 gives the year (2025), MOD 100 the month number (10), QUARTER gives 1–4, %b the name (Oct). |
| `INSERT INTO dim_geography … JOIN state_region r ON r.state = s.state ORDER BY s.state, s.district` | Each district once, with its state and region; the ORDER BY decides which district gets geo_key 1, 2, 3, … |
| `INSERT INTO fact_sales … JOIN dim_product p ON p.category = s.category JOIN dim_geography g ON g.district = s.district` | Swap each name for its surrogate key, and load the 1,152 facts. |
| `SELECT * FROM fact_sales LIMIT 3;` | Look: a fact row is only keys and a number. |


**What to look for:** dim_date 12, dim_product 4, dim_geography 24, fact_sales 1152; then three fact rows such as 202501 | 1 | 1 | 9.86.

**New words**

- **star schema**: One fact table in the middle, joined directly to flat dimension tables.
- **fact table**: The table of measures, one row per grain, with a key for each dimension.
- **dimension table**: A table that describes the facts: when, what, where.
- **measure**: A number in the fact table that you add up (sales_lakh).
- **surrogate key**: A plain number made by the warehouse to stand for a dimension row.
- **FOREIGN KEY … REFERENCES**: A rule: the value must exist in the other table's key column.
- **CHECK**: A rule every row must pass, or MySQL refuses it.
- **UNIQUE**: No two rows may have the same value in this column.
- **DIV / MOD**: Whole-number division and its remainder: 202510 DIV 100 = 2025, 202510 MOD 100 = 10.

> **If it goes wrong.** Loading the same facts twice breaks the grain, and MySQL refuses. If you ran E9 twice, start again from the setup file (or load the catch-up file), because CREATE TABLE also fails when the table exists. MySQL's message: `Duplicate entry '202510-3-24' for key 'fact_sales.PRIMARY'`

### E10. Reconcile with the reference extract

**Why.** An ETL is accepted only when its output agrees with an **independent source**. Head office's clean reference extract (ref_sales) was made separately. Match every one of its 1,152 cells to the warehouse and look for any difference.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `FROM ref_sales r JOIN dim_geography g ON g.district = r.district JOIN dim_product p ON p.category = r.category` | Turn the reference's names into the warehouse's keys. |
| `JOIN fact_sales f ON f.geo_key = g.geo_key AND f.product_key = p.product_key AND f.date_key = REPLACE(r.month, '-', '')` | Find the matching fact: same district, category and month ('2025-10' → 202510). |
| `COUNT(*) AS rows_matched` | How many reference cells found their fact. |
| `MAX(ABS(r.sales_lakh - f.sales_lakh)) AS largest_difference` | ABS is the size of a difference without its sign; MAX the largest one. 0 means every cell agrees. |
| `(SELECT SUM(sales_lakh) FROM ref_sales) AS reference_total` | Two totals side by side, computed separately. |


**What to look for:** rows_matched 1152, largest_difference 0, reference_total = warehouse_total = 13083 (DB Fiddle shows 13083.0, Workbench 13083.00).

**New words**

- **reconciliation**: Checking the warehouse against an independent source.
- **ABS**: The size of a number without its sign: ABS(-2) = 2.
- **MAX / SUM**: The largest value / the total of a column.

### E11. The data-quality log

**Why.** Read the **data-quality log**: every fix, by source, with the number of rows it touched. It is the audit trail that lets someone else trust (and repeat) your ETL.

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT source, fix, n_rows
FROM etl_log
ORDER BY log_id;
```

**Line by line**

| SQL | What it does |
| --- | --- |
| `SELECT source, fix, n_rows FROM etl_log ORDER BY log_id;` | Every log row, in the order the fixes were made (log_id counts up). |


**What to look for:** 14 rows, from 'pos_east | Grand Total row removed | 1' to 'pos_south | duplicate row removed | 12'.

**New words**

- **audit trail**: A record of what was changed, where and how often, so the work can be checked.
- **ORDER BY**: Sort the result; without it MySQL may return rows in any order.

> **Fallen behind?** Start again from the **catch-up file** `week02_star_mysql.sql` (setup plus every ETL step). Workbench: open it and click the lightning bolt. DB Fiddle: replace the whole Schema SQL box with it. Then go to Part 4.

**Checkpoint 4.** Why must duplicates be removed *after* the spellings are fixed, not before?

**Checkpoint 5.** Why does E6 compare with `COLLATE utf8mb4_bin`? What happens without it? (See the error box under E6.)

**Checkpoint 6.** What would happen to the East region's total if the Grand Total row were loaded as data?

**Checkpoint 7.** What is the grain of `fact_sales`? Which line of its `CREATE TABLE` makes MySQL refuse a second row for the same district, month and category? Why must the dimension tables be loaded before the fact table?

## Part 4. OLAP questions in SQL (24 minutes)

From here on, every step only **looks**: there is no box 1. On DB Fiddle, keep the Schema SQL box as it is and put each query in the Query SQL box.

### Q1. Roll-up to region (the star join)

**Why.** **Roll-up** to region: add the 1,152 facts up to four regional totals. This is the basic **star join**: the fact table joined to one dimension, then grouped.

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.region, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region
ORDER BY g.region;
```

**Line by line**

| SQL | What it does |
| --- | --- |
| `SELECT g.region, SUM(f.sales_lakh) AS sales_lakh` | Show each region and the total of its sales. AS gives the column a name. |
| `FROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key` | Give each fact its district's row from dim_geography (f and g are short names). The ON condition is essential: without it every fact pairs with all 24 districts. |
| `GROUP BY g.region` | One group per region; SUM adds up within each group. |
| `ORDER BY g.region;` | A to Z. |


**What to look for:** East 1982.58, North 2853.5, South 3330.64, West 4916.28.

**New words**

- **roll-up**: Add up to a coarser level of a hierarchy: district → state → region.
- **star join**: The fact table joined to its dimension tables on their keys.
- **GROUP BY**: Make one group per value; SUM, COUNT and AVG then work within each group.
- **alias (f, g)**: A short name for a table inside one query.

### Q2. State rows, region subtotals and a grand total (WITH ROLLUP)

**Why.** A report with **subtotals**: state rows, a subtotal for each region and a grand total, in one query. MySQL does this with `WITH ROLLUP`.

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT IF(GROUPING(g.region), '(all regions)', g.region) AS region,
       IF(GROUPING(g.state),  '(all states)',  g.state)  AS state,
       SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region, g.state WITH ROLLUP;
```

**Line by line**

| SQL | What it does |
| --- | --- |
| `GROUP BY g.region, g.state WITH ROLLUP;` | Group by region and state, then add a subtotal row for each region and a grand-total row at the end. |
| `GROUPING(g.state)` | 1 on a subtotal row where state has been added up, 0 on an ordinary row. |
| `IF(GROUPING(g.state), '(all states)', g.state) AS state` | On subtotal rows MySQL leaves state empty (NULL); this writes '(all states)' there instead. |
| `IF(GROUPING(g.region), '(all regions)', g.region) AS region` | The same for the grand-total row. |


**What to look for:** 13 rows: two states per region, each followed by its '(all states)' subtotal, and '(all regions) | (all states) | 13083.0' at the end.

**New words**

- **WITH ROLLUP**: Add subtotal rows, level by level, and a grand total to a GROUP BY.
- **GROUPING()**: Tells you whether a row is a subtotal for that column (1) or not (0).
- **subtotal**: The total of one group inside a bigger table.

### Q3. Drill-down: the districts of the West

**Why.** **Drill-down**: the opposite of roll-up. Open the West region to see its districts.

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.state, g.district, SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;
```

**Line by line**

| SQL | What it does |
| --- | --- |
| `WHERE g.region = 'West'` | Keep only West districts. |
| `GROUP BY g.state, g.district` | One row per district (with its state), a finer level than Q1. |
| `ORDER BY sales_lakh DESC;` | Largest first (DESC = descending). |


**What to look for:** 7 rows, from Mumbai Suburban 1197.52 down to Nashik 399.59.

**New words**

- **drill-down**: Go to a finer level of a hierarchy: region → state → district.
- **WHERE**: Keep only the rows that meet a condition, before grouping.
- **DESC**: Sort from largest to smallest.

> **If it goes wrong.** A column in SELECT that is neither in GROUP BY nor inside SUM, COUNT or AVG is refused by MySQL 8 (*only_full_group_by*). Add the column to GROUP BY. MySQL's message: `Expression #2 of SELECT list is not in GROUP BY clause and contains nonaggregated column 'week02.g.state' which is not functionally dependent on columns in GROUP BY clause; this is incompatible with sql_mode=only_full_group_by`

### Q4. Slice: October 2025

**Why.** **Slice**: fix one dimension at one value, here time = October 2025, and look at the rest.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `JOIN dim_date d ON d.date_key = f.date_key` | Bring in the time dimension, so you can filter by month name and year. |
| `WHERE d.month_name = 'Oct' AND d.year = 2025` | The slice: only October 2025. |
| `GROUP BY g.state ORDER BY sales_lakh DESC;` | October sales by state, largest first. |


**What to look for:** 8 rows, Maharashtra 331.11 first and Odisha 73.7 last.

**New words**

- **slice**: Fix one dimension at one value (one month) and look at the others.

### Q5. Dice: two states × two categories × four quarters

**Why.** **Dice**: keep a sub-block on two or more dimensions: two states × two categories, by quarter.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `WHERE g.state IN ('Maharashtra', 'Tamil Nadu')` | Keep two members of the geography dimension. |
| `AND p.category IN ('Apparel', 'Electronics')` | …and two members of the product dimension. |
| `GROUP BY g.state, p.category, d.quarter` | One row per state, category and quarter: 2 × 2 × 4 = 16 cells. |


**What to look for:** 16 rows, Maharashtra Apparel Q1 113.57 to Tamil Nadu Electronics Q4.

**New words**

- **dice**: Keep a sub-block on two or more dimensions.
- **quarter**: Three months: Q1 = Jan–Mar, …, Q4 = Oct–Dec.

### Q6. Pivot: a region × category cross-tab

**Why.** **Pivot** (cross-tab): regions down the side, categories across the top. SQL has no pivot button, so each column is written with `SUM(CASE WHEN …)`.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `SUM(CASE WHEN p.category = 'Apparel' THEN f.sales_lakh END) AS apparel` | For each region, add up only the Apparel sales (other rows give NULL, which SUM skips). |
| `…  AS electronics, … AS grocery, … AS home_kitchen` | One such column per category. |
| `SUM(f.sales_lakh) AS total` | The row total. |
| `GROUP BY g.region` | One row per region. |


**What to look for:** 4 rows × 6 columns; the total column repeats Q1's region totals.

**New words**

- **pivot**: Swap rows and columns, or spread one dimension across the columns.
- **cross-tab**: A table with one dimension down the side and another across the top.

### Q7. Shares: each region's category mix, %

**Why.** Big regions sell more of everything, so compare **shares**: each category's percent of its region's sales.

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

**Line by line**

| SQL | What it does |
| --- | --- |
| `100 * SUM(CASE WHEN p.category = 'Apparel' THEN f.sales_lakh END) / SUM(f.sales_lakh)` | Apparel sales ÷ all sales of the region × 100 = Apparel's share in percent. |
| `ROUND(…, 1)` | Round to one decimal place. |
| `GROUP BY g.region` | Each region's shares add up to 100 (give or take rounding). |


**What to look for:** 4 rows; East grocery 47.7%, South electronics 28.7%.

**New words**

- **share**: A part divided by its whole, usually in percent.
- **ROUND(x, n)**: Round x to n decimal places.

**Checkpoint 8.** Write down the grand total of Q1 (add the four regions), of Q2 (the last row) and of Q6 (add the total column). Why must they be equal?

**Checkpoint 9.** October's total from Q4 is how many percent above an average month? (An average month is the year's total ÷ 12.)

**Checkpoint 10.** Write one query that rolls up to **state** for **Q4 only** (October to December), largest first. Which state is first? (Hint: Q4's slice with `d.quarter = 'Q4'`.)

**Checkpoint 11.** In Q5, Maharashtra sells more than Tamil Nadu in every cell. Does that make Maharashtra "better"? What would you divide by to compare them fairly?

**Checkpoint 12.** Which region has the highest share of Electronics (Q7)? Remembering that the data is fictional, what real-world reasons could produce such a pattern, and how would you test one of them?

## Part 5. Save and hand in (5 minutes)

- [ ] **Workbench:** File > Save Script As… `week02_lab_yourname.sql` (all the steps you ran). **DB Fiddle:** copy the Schema SQL box and your Part 4 queries into one text file `week02_lab_yourname.sql`.
- [ ] A screenshot of E10's reconciliation (rows_matched 1152, largest_difference 0) and of Q2's ROLLUP table.
- [ ] Your answers to Checkpoints 1 to 12, in `week02_answers.md`.
- [ ] All of the above in your GitHub lab portfolio, folder `week02/`.

## If something goes wrong

Each error below was produced on purpose on MySQL 8.4, so you know exactly what it looks like.

| What you did | MySQL says | Why | What to do |
| --- | --- | --- | --- |
| Workbench blocks UPDATE or DELETE | Error Code: 1175: `You are using safe update mode and you tried to update a table without a WHERE that uses a KEY column. ` | Workbench's *safe update* mode refuses an UPDATE or DELETE whose WHERE does not use a key column. | Run `SET SQL_SAFE_UPDATES = 0;` (the setup file does this; Workbench forgets it when you reconnect). Or: Edit > Preferences > SQL Editor, untick *Safe Updates*, reconnect. |
| A spelling rule matches far too many rows | no error, wrong count | MySQL's usual text comparison ignores capitals, so 'grocery' = 'Grocery'. | Compare with `COLLATE utf8mb4_bin` when capitals matter. |
| date_key comes out empty (NULL) | no error, NULL | The STR_TO_DATE pattern does not fit the text, so MySQL returns NULL. | Match the pattern to the raw text exactly: `%d/%m/%Y`, `%Y-%m-%d` or `%d-%b-%y`. |
| Loading the same fact twice | Error Code: 1062: `Duplicate entry '202510-3-24' for key 'fact_sales.PRIMARY'` | The fact table's primary key (the grain) allows one row per month, category and district. | Do not run E9's INSERT twice. Start again from the setup file, or load the catch-up file. |
| A fact for a district that does not exist | Error Code: 1452: `` Cannot add or update a child row: a foreign key constraint fails (`week02`.`fact_sales`, CONSTRAINT `fact_sales_ibfk_3` FOREIGN KEY (`geo_key`) REFERENCES `dim_geography` (`geo_key`)) `` | The foreign key says every geo_key must exist in dim_geography; there is no district 99. | Load the dimensions before the facts, and use only keys that exist. |
| A negative sale | Error Code: 3819: `Check constraint 'fact_sales_chk_1' is violated.` | CHECK (sales_lakh > 0) is a rule every row must pass. | Find the transform that produced a negative or zero number (E5). |
| Emptying a dimension that facts still use | Error Code: 1451: `` Cannot delete or update a parent row: a foreign key constraint fails (`week02`.`fact_sales`, CONSTRAINT `fact_sales_ibfk_3` FOREIGN KEY (`geo_key`) REFERENCES `dim_geography` (`geo_key`)) `` | Facts point to dim_geography rows; deleting them would leave facts pointing at nothing. | Delete (or drop) the fact table first, then the dimensions: children before parents. |
| A column neither grouped nor added up | Error Code: 1055: `Expression #2 of SELECT list is not in GROUP BY clause and contains nonaggregated column 'week02.g.state' which is not functionally dependent on columns in GROUP BY clause; this is incompatible with sql_mode=only_full_group_by` | MySQL 8 refuses a SELECT column that is not in GROUP BY and not inside SUM/COUNT/AVG (*only_full_group_by*). | Add the column to GROUP BY, or remove it from SELECT. |


| Problem | Likely cause | What to do |
| --- | --- | --- |
| `Error Code: 1046. No database selected` (Workbench) | week02 is not the default database | Double-click **week02** in the Schemas panel, or run `USE week02;` |
| `Error Code: 1146. Table 'week02.stage' doesn't exist` | A step was skipped, or (DB Fiddle) a box 1 was put in the Query SQL box | Run the steps in order; on DB Fiddle box 1 goes at the bottom of Schema SQL |
| `Error Code: 1050. Table 'stage' already exists` | You ran a CREATE step twice | Run the setup file again, then the steps in order (or use the catch-up file) |
| `Error Code: 1060. Duplicate column name 'date_key'` | E4 or E5 ran twice | Same: start again from the setup file |
| DB Fiddle: *Schema Error* in red | One statement in the Schema SQL box failed; the message names it | Fix that statement; everything above it is fine |
| Workbench shows only one result | Only the statement at the cursor ran (the *lightning bolt with cursor*) | Use the plain lightning bolt (Execute all) |

## Optional homework: the same views as Calc pivot tables

LibreOffice Calc (libreoffice.org, free and open source) can make the OLAP views of Part 4 with pivot tables. Open `data/district_sales_2025.csv` with **File > Open…** (Text Import: Character set **Unicode (UTF-8)**, **Separated by Comma** only), and save it as `week02_pivots.ods`. Then, each time **Insert > Pivot Table… > Current selection > OK**:

| Pivot | Row Fields | Column Fields | Filters | Data Field | Compare with |
| --- | --- | --- | --- | --- | --- |
| P1 Detail | state, district | | | Sum - sales_lakh | |
| P2 Roll-up | state | | | Sum - sales_lakh | Q2's state rows |
| P3 Roll-up | region | | | Sum - sales_lakh | Q1 |
| P4 Drill-down | state, district | quarter | region = West | Sum - sales_lakh | Q3 |
| P5 Slice | state | category | month = 2025-10 | Sum - sales_lakh | Q4 |
| P6 Dice | state, category | quarter | (tick Maharashtra, Tamil Nadu; Apparel, Electronics in the field buttons) | Sum - sales_lakh | Q5 |
| P7 Pivot | region | category | | Sum - sales_lakh | Q6 |

The Data Field must read **Sum - sales_lakh**; if it says *Count*, double-click it and choose Sum. To change a pivot, right-click it > **Properties…** (or **Edit Layout…**). Every Total Result must be 13,083.00. The lab report shows each pivot's real numbers.
