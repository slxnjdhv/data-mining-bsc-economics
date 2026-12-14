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
| `ref_sales` | @@fact_rows@@ | Head office's clean reference extract, used only to check your ETL (Step E10) |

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

{{STEP:s1}}

**Checkpoint 1.** The three raw tables hold 672 + 252 + 241 = 1,165 rows, but the clean reference has 1,152. Where could the 13 extra rows come from? (Guess now; Part 2 shows you.)

## Part 2. ETL in SQL: extract and the first transforms (12 minutes)

The staging table you build in Step E2 is where all the cleaning happens. Run the steps **in order**: each one needs the one before.

### E1. Extract: look at the three sources

{{STEP:e1}}

### E2. One staging table with the same column names

{{STEP:e2}}

### E3. Drop summary rows

{{STEP:e3}}

### E4. Dates: one month key, YYYYMM

{{STEP:e4}}

### E5. Units: everything in Rs lakh

{{STEP:e5}}

**Checkpoint 2.** In E4, why does each source get its own exact date pattern? What would `01/10/2025` become if MySQL read it the American way (month first)?

**Checkpoint 3.** In E5, why must the commas be removed *before* CAST? Try `SELECT CAST('3,61,000' AS DECIMAL(14,2));` and see.

## Part 3. ETL in SQL: spellings, duplicates, checks and the load (13 minutes)

### E6. Spellings: trim spaces, then a lookup table

{{STEP:e6}}

### E7. Duplicates: keep the first copy

{{STEP:e7}}

### E8. Checks before loading

{{STEP:e8}}

### E9. Load the star schema

{{STEP:e9}}

### E10. Reconcile with the reference extract

{{STEP:e10}}

### E11. The data-quality log

{{STEP:e11}}

> **Fallen behind?** Start again from the **catch-up file** `week02_star_mysql.sql` (setup plus every ETL step). Workbench: open it and click the lightning bolt. DB Fiddle: replace the whole Schema SQL box with it. Then go to Part 4.

**Checkpoint 4.** Why must duplicates be removed *after* the spellings are fixed, not before?

**Checkpoint 5.** Why does E6 compare with `COLLATE utf8mb4_bin`? What happens without it? (See the error box under E6.)

**Checkpoint 6.** What would happen to the East region's total if the Grand Total row were loaded as data?

**Checkpoint 7.** What is the grain of `fact_sales`? Which line of its `CREATE TABLE` makes MySQL refuse a second row for the same district, month and category? Why must the dimension tables be loaded before the fact table?

## Part 4. OLAP questions in SQL (24 minutes)

From here on, every step only **looks**: there is no box 1. On DB Fiddle, keep the Schema SQL box as it is and put each query in the Query SQL box.

### Q1. Roll-up to region (the star join)

{{STEP:q1}}

### Q2. State rows, region subtotals and a grand total (WITH ROLLUP)

{{STEP:q2}}

### Q3. Drill-down: the districts of the West

{{STEP:q3}}

### Q4. Slice: October 2025

{{STEP:q4}}

### Q5. Dice: two states × two categories × four quarters

{{STEP:q5}}

### Q6. Pivot: a region × category cross-tab

{{STEP:q6}}

### Q7. Shares: each region's category mix, %

{{STEP:q7}}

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

{{ERRTABLE}}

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

The Data Field must read **Sum - sales_lakh**; if it says *Count*, double-click it and choose Sum. To change a pivot, right-click it > **Properties…** (or **Edit Layout…**). Every Total Result must be @@total@@. The lab report shows each pivot's real numbers.
