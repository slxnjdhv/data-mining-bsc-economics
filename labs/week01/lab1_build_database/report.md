# Lab report: build the loan database

Week 1 · Tuesday · Lab L1 (guided) · Solutions with real output · Deccan Teaching Credit Society (fictional data)

## About this report

This is the **solution manual** for the Tuesday lab. Every step of the lab manual was run, in order, by the script `code/lab1_build_database.py` (Python 3.12, its built-in SQLite 3.42.0, pandas). The tables below are the **real output** of that run, copied from the CSV files in `outputs/`. Nothing was typed by hand.

**Run order matters.** Step 10 adds Pooja Sharma's loan L119 (₹75 thousand, Education). From Step 10 on, the loans table has **17 loans**, not 16, and every result in Parts 5 to 7 includes Pooja's loan. If you ran the steps in a different order, or skipped Step 10, some of your numbers will differ: the report points out where.

To reproduce everything:

```
python labs/week01/lab1_build_database/code/lab1_build_database.py
python labs/week01/lab1_build_database/code/make_docs.py
```

The first command rebuilds `outputs/loans.db`, every CSV, the chart and `outputs/week01_lab1.sql` (all the SQL in one file, for DB Browser). The second fills this report with the outputs.

All names, places and amounts are **fictional**.

**Did the lab on DB Fiddle?** The whole lab was also run on **DB Fiddle with PostgreSQL 16** (www.db-fiddle.com, 1 December 2026). Its real outputs, step by step, are in the section *The same lab on DB Fiddle (PostgreSQL 16)* near the end. Every number agrees with the SQLite run below; only the error wording, decimals and row order differ, and that section explains each difference.

## Part 1 · Your empty database

A new database file has no tables. The script starts by deleting any old `loans.db`, connecting, and switching the foreign-key rule on:

```python
con = sqlite3.connect(DB, isolation_level=None)
con.execute("PRAGMA foreign_keys = ON")
```

**Why `PRAGMA foreign_keys = ON`?** For historical reasons SQLite does **not** check foreign keys unless you ask it to, on every new connection. DB Browser ticks this for you (Edit Pragmas tab); Python does not. The section *Common errors* below shows what goes wrong without it.

**Checkpoint 1.** The answer is your own folder, for example `C:\Users\<you>\Documents\week01\loans.db`. Knowing where the file is matters because the database **is** that one file: you copy it, hand it in and push it to GitHub.

On **DB Fiddle** there is no file on your computer. The database lives on DB Fiddle's server only while one Run lasts. Each new Run throws it away and builds it again from the Schema SQL box, so your real work is the **text in the two boxes** (and the link you get from **Save**).

## Part 2 · Create the tables (Steps 1–3)

### Step 1 · Create borrowers

```sql
CREATE TABLE borrowers(
  borrower_id TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  state       TEXT NOT NULL,
  age         INTEGER CHECK (age >= 18),
  income_lakh REAL,
  occupation  TEXT);
```

<!--web:create-0-->

A `CREATE TABLE` returns no rows. DB Browser says `Execution finished without errors.` SQLite stored this structure (DB Browser: **Database Structure** tab):

Output (6 rows):

| column_name | type | not_null | primary_key |
| --- | --- | --- | --- |
| borrower_id | TEXT | 0 | 1 |
| name | TEXT | 1 | 0 |
| state | TEXT | 1 | 0 |
| age | INTEGER | 0 | 0 |
| income_lakh | REAL | 0 | 0 |
| occupation | TEXT | 0 | 0 |


`primary_key = 1` marks `borrower_id`. `not_null = 1` marks the two columns that may never be blank. The primary key column shows `not_null = 0`: in SQLite a `TEXT PRIMARY KEY` is unique, but SQLite does not add `NOT NULL` to it automatically. That does not matter here because every borrower we insert has an ID. The CHECK rule on `age` is not listed in this view; it is stored with the table and tested on every insert.

**For an economist:** the table is a dataset with one row per borrower (one **observation** per unit). The types say what kind of variable each column is: categorical (`TEXT`), count (`INTEGER`) or continuous (`REAL`).

<!--/web-->

### Step 2 · Create loans, linked to borrowers

```sql
CREATE TABLE loans(
  loan_id     TEXT PRIMARY KEY,
  borrower_id TEXT NOT NULL REFERENCES borrowers(borrower_id),
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     TEXT,
  rate        REAL,                                  -- % a year
  status      TEXT CHECK (status IN ('Active','Repaid','Default')));
```

<!--web:create-1-->

No rows are returned. The stored structure:

Output (6 rows):

| column_name | type | not_null | primary_key |
| --- | --- | --- | --- |
| loan_id | TEXT | 0 | 1 |
| borrower_id | TEXT | 1 | 0 |
| amount | INTEGER | 1 | 0 |
| purpose | TEXT | 0 | 0 |
| rate | REAL | 0 | 0 |
| status | TEXT | 0 | 0 |


`borrower_id` here is a **foreign key**: `REFERENCES borrowers(borrower_id)` means every value must already exist in the borrowers table. Three rules guard the data: `NOT NULL` on `borrower_id` and `amount`, `CHECK (amount > 0)`, and a list of the only three statuses allowed. A loan book with a status like `'Closed?'` or a negative amount would break every later count and average.

<!--/web-->

### Step 3 · Create states

```sql
CREATE TABLE states(
  state  TEXT PRIMARY KEY,
  region TEXT NOT NULL);
```

<!--web:create-2-->

No rows are returned. The stored structure:

Output (2 rows):

| column_name | type | not_null | primary_key |
| --- | --- | --- | --- |
| state | TEXT | 0 | 1 |
| region | TEXT | 1 | 0 |


After Steps 1–3 the database has three empty tables:

Output (3 rows):

| table | rows |
| --- | --- |
| borrowers | 0 |
| loans | 0 |
| states | 0 |


`states` is a **lookup table**: the region is stored once per state, not typed again on every borrower. This is the "one fact in one place" idea from Monday.

<!--/web-->

**Checkpoint 2.** Two members can share a name (two "Asha Patil"s), people change names, and names get typed differently ("Asha Patil", "Asha  Patil"). `borrower_id` is assigned by the society, is different for every member and never changes, so it identifies a row safely.

**Checkpoint 3.** `loans.borrower_id`. `REFERENCES borrowers(borrower_id)` promises that every loan points to a borrower who exists in the borrowers table: no "orphan" loans.

**Checkpoint 4.** Many answers are right. `TEXT`: state, gender, sector of employment. `INTEGER`: age in years, household size, number of loans. `REAL`: income in lakh, interest rate, consumption per head.

## Part 3 · Insert the data (Steps 4–6)

### Step 4 · Insert the 12 borrowers

The script builds the 12 `INSERT` lines from `data/borrowers.csv`; they are exactly the lines in the manual, between `BEGIN;` and `COMMIT;`.

<!--web:insert-0-->

No rows are returned. Row counts afterwards:

Output (3 rows):

| table | rows |
| --- | --- |
| borrowers | 12 |
| loans | 0 |
| states | 0 |


`BEGIN` starts a **transaction** and `COMMIT` ends it: either all 12 borrowers are saved, or, if any line fails, none are. You never end up with a half-loaded table.

<!--/web-->

### Step 5 · Insert the 16 loans

<!--web:insert-1-->

No rows are returned. Row counts afterwards:

Output (3 rows):

| table | rows |
| --- | --- |
| borrowers | 12 |
| loans | 16 |
| states | 0 |


This works only because Step 4 came first: each loan's `borrower_id` (B01 to B11) already exists, so the foreign key is satisfied.

<!--/web-->

### Step 6 · Insert the 10 states

<!--web:insert-2-->

No rows are returned. Row counts afterwards:

Output (3 rows):

| table | rows |
| --- | --- |
| borrowers | 12 |
| loans | 16 |
| states | 10 |


12 + 16 + 10 = **38 rows** in three tables. Remember to click **Write Changes** in DB Browser.

<!--/web-->

**Checkpoint 5.** Each loan's `borrower_id` must point to an existing borrower. If the loans go in first, the very first loan (L101 for B01) breaks the foreign key and SQLite answers `FOREIGN KEY constraint failed` (see *Common errors*).

**Checkpoint 6.** From a **half-loaded** table. If one line of 16 has a typo, the whole transaction is undone, so the table holds either all the rows or none of them, never 11 out of 16. The *Common errors* section shows this happening: 11 loans went in, the 12th failed, and the table was left with 0 rows, not 11.

**Checkpoint 7.** 38 rows: 12 borrowers, 16 loans and 10 states.

## Part 4 · Try to break the rules (Steps 7–10)

Each insert was run on its own. Here is what SQLite did, and the exact error message. In DB Browser you see the same message after `Result:`.

### Step 7 · Reuse loan ID L101

```sql
INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');
```

<!--web:break-0-->

**Rejected.** SQLite's message: `UNIQUE constraint failed: loans.loan_id`. Loans before: 16, after: 16.

**Why:** `loan_id` is the **primary key**, and a primary key must be unique. L101 already belongs to Asha Patil's farm loan. SQLite reports a primary-key clash as a `UNIQUE constraint` because "unique" is the part of the rule that failed; `loans.loan_id` names the table and column. **For an economist:** two loans with the same ID would make one loan count twice in totals and let a repayment be booked against the wrong loan.

<!--/web-->

### Step 8 · A loan for borrower B99

```sql
INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');
```

<!--web:break-1-->

**Rejected.** SQLite's message: `FOREIGN KEY constraint failed`. Loans before: 16, after: 16.

**Why:** there is no borrower B99, so the loan would point to nobody. The **foreign key** refuses an "orphan" loan. SQLite's message does not say which key failed; you work it out from the statement (here the only foreign key is `borrower_id`). **For an economist:** a loan with no borrower is money that cannot be collected or traced: exactly the kind of "ghost" record that hides bad lending in audits.

<!--/web-->

### Step 9 · A negative amount

```sql
INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');
```

<!--web:break-2-->

**Rejected.** SQLite's message: `CHECK constraint failed: amount > 0`. Loans before: 16, after: 16.

**Why:** the column rule `CHECK (amount > 0)` fails for −20, and SQLite quotes the rule that failed. **For an economist:** one negative loan would pull down the average loan size and total lending without anyone noticing.

<!--/web-->

### Step 10 · Pooja's first loan

```sql
INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');
```

<!--web:break-3-->

**Accepted.** Loans before: 16, after: **17**.

**Why:** every rule passes. L119 is a new ID, B12 (Pooja Sharma) exists, 75 is positive and `'Active'` is an allowed status. Pooja had no loan before; now she has one, so **Rajasthan** will appear in today's state averages and the Education group now has three loans. **Every later step uses the 17-loan table.**

<!--/web-->

All four tests in one table (`python_exception` is the Python error type):

Output (4 rows):

| statement | result | sqlite_error | python_exception | loans_before | loans_after |
| --- | --- | --- | --- | --- | --- |
| INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active'); | Rejected | UNIQUE constraint failed: loans.loan_id | IntegrityError | 16 | 16 |
| INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active'); | Rejected | FOREIGN KEY constraint failed | IntegrityError | 16 | 16 |
| INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active'); | Rejected | CHECK constraint failed: amount > 0 | IntegrityError | 16 | 16 |
| INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active'); | Accepted | (no error) | (none) | 16 | 17 |


**Checkpoint 8.** A loan must be collectable from a real person. Refusing loans for unknown borrowers keeps the loan book honest: totals, default rates and provisions (money set aside for bad loans) are all computed per borrower. Ghost loans are also a classic route for fraud, so the rule is a control, not just tidiness.

## Part 5 · First queries (Steps 11–13)

### Step 11 · See every borrower

```sql
SELECT * FROM borrowers;
```

<!--web:select-0-->

Output (12 rows):

| borrower_id | name | state | age | income_lakh | occupation |
| --- | --- | --- | --- | --- | --- |
| B01 | Asha Patil | Maharashtra | 34 | 4.8 | Farmer |
| B02 | Ravi Kumar | Bihar | 29 | 3.2 | Shopkeeper |
| B03 | Meena Iyer | Tamil Nadu | 41 | 9.5 | Teacher |
| B04 | Imran Shaikh | Maharashtra | 38 | 6.1 | Tailoring unit |
| B05 | Lakshmi Reddy | Telangana | 45 | 7.4 | Dairy farmer |
| B06 | Gurpreet Singh | Punjab | 52 | 12 | Farmer |
| B07 | Anita Das | West Bengal | 27 | 3.9 | Weaver |
| B08 | Suresh Yadav | Uttar Pradesh | 36 | 4.2 | Driver |
| B09 | Fatima Khan | Uttar Pradesh | 31 | 5 | Beautician |
| B10 | Kiran Joshi | Gujarat | 47 | 10.8 | Trader |
| B11 | Deepak Nair | Kerala | 33 | 8.6 | Software tester |
| B12 | Pooja Sharma | Rajasthan | 24 | 2.6 | Student |


All 12 rows and all 6 columns, in the order they were inserted. `SELECT *` is good for a first look; in real work, name the columns you need. Pooja's new loan did not change this table: loans and borrowers are separate tables.

<!--/web-->

### Step 12 · Filter and sort

```sql
SELECT name, state, income_lakh
FROM borrowers
WHERE income_lakh > 6
ORDER BY income_lakh DESC;
```

<!--web:select-1-->

Output (6 rows):

| name | state | income_lakh |
| --- | --- | --- |
| Gurpreet Singh | Punjab | 12 |
| Kiran Joshi | Gujarat | 10.8 |
| Meena Iyer | Tamil Nadu | 9.5 |
| Deepak Nair | Kerala | 8.6 |
| Lakshmi Reddy | Telangana | 7.4 |
| Imran Shaikh | Maharashtra | 6.1 |


`WHERE` kept 6 of the 12 borrowers. `ORDER BY income_lakh DESC` puts the highest income first. Imran Shaikh (6.1) passes and Fatima Khan (5.0) does not: the condition is strictly greater than 6.

<!--/web-->

### Step 13 · Your turn: borrowers over 40

One correct query:

```sql
SELECT name, age
FROM borrowers
WHERE age > 40
ORDER BY age DESC;
```

<!--web:select-2-->

Output (4 rows):

| name | age |
| --- | --- |
| Gurpreet Singh | 52 |
| Kiran Joshi | 47 |
| Lakshmi Reddy | 45 |
| Meena Iyer | 41 |


Four borrowers are older than 40. On the website, **Check** compares your rows and their order with this answer, so the `ORDER BY` matters. Column names do not: `SELECT name AS borrower, age` also passes.

<!--/web-->

**Checkpoint 9.** Six borrowers earn more than ₹6 lakh a year. The highest is **Gurpreet Singh** (Punjab), ₹12 lakh.

**Checkpoint 10.** The same four rows come back, but in no guaranteed order. SQLite usually returns them in the order they were inserted (Meena, Lakshmi, Gurpreet, Kiran), but SQL promises no order without `ORDER BY`, so "oldest first" needs it.

## Part 6 · GROUP BY and the manager's question (Steps 14–16)

### Step 14 · Loans per purpose

```sql
SELECT purpose, COUNT(*) AS n_loans
FROM loans
GROUP BY purpose;
```

<!--web:group-0-->

Output (5 rows):

| purpose | n_loans |
| --- | --- |
| Agriculture | 5 |
| Education | 3 |
| Housing | 2 |
| MSME | 5 |
| Vehicle | 2 |


`GROUP BY purpose` makes one group per purpose and `COUNT(*)` counts the loans in each. The counts add up to 17: the 16 original loans plus Pooja's L119. **Education shows 3, not 2,** because of L119. (On the 16-loan database, as in Wednesday's lab, Education has 2.) Agriculture and MSME are the society's main lines, five loans each.

<!--/web-->

### Step 15 · Your turn: average income by state

One correct query:

```sql
SELECT state, AVG(income_lakh) AS avg_income_lakh
FROM borrowers
GROUP BY state;
```

<!--web:group-1-->

Output (10 rows):

| state | avg_income_lakh |
| --- | --- |
| Bihar | 3.2 |
| Gujarat | 10.8 |
| Kerala | 8.6 |
| Maharashtra | 5.45 |
| Punjab | 12 |
| Rajasthan | 2.6 |
| Tamil Nadu | 9.5 |
| Telangana | 7.4 |
| Uttar Pradesh | 4.6 |
| West Bengal | 3.9 |


One row per state (10 states). Maharashtra's 5.45 is the average of Asha (4.8) and Imran (6.1); Uttar Pradesh's 4.6 is the average of Suresh (4.2) and Fatima (5.0). The other states have one borrower each, so their "average" is just that person's income. The name `AS avg_income_lakh` is optional; without it the column is called `AVG(income_lakh)`. You may see 5.45 written as `5.449999999999999`: computers store decimals in binary, so tiny rounding like this is normal. Use `ROUND(AVG(income_lakh), 2)` for a clean number.

<!--/web-->

### Step 16 · The manager's question: average loan size by state

```sql
SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC;
```

<!--web:group-2-->

Output (10 rows):

| state | n_loans | avg_loan_k |
| --- | --- | --- |
| Punjab | 1 | 650 |
| Tamil Nadu | 1 | 400 |
| Kerala | 1 | 350 |
| Gujarat | 2 | 330 |
| Maharashtra | 4 | 187.5 |
| Uttar Pradesh | 3 | 166.7 |
| Telangana | 2 | 137.5 |
| Bihar | 1 | 80 |
| Rajasthan | 1 | 75 |
| West Bengal | 1 | 60 |


![Average loan size by state, with the number of loans](outputs/avg_loan_by_state.png)

The `JOIN` attaches each loan to its borrower's row, so every loan now knows its state. `GROUP BY b.state` then averages the loan amounts within each state. All 10 states appear because Pooja's loan brings in **Rajasthan** (1 loan, ₹75 thousand).

**Reading it as an economist:** Punjab tops the table with ₹650 thousand, but that is **one loan** (Gurpreet Singh's farm loan). Tamil Nadu and Kerala are also single loans. An average of one loan describes a person, not a state. Only Maharashtra (4 loans) and Uttar Pradesh (3) have even a few loans behind them. The averages also mix **purposes**: a state with a housing loan will look "bigger" than a state with only MSME loans. That is why the query shows `n_loans` next to every average, and why the chart writes n on every bar.

<!--/web-->

**Checkpoint 11.** Three. Step 5 inserted two Education loans (L114 and L115), and Step 10 added Pooja's L119, also Education.

**Checkpoint 12.** Punjab, ₹650 thousand. It does **not** mean Punjab's borrowers borrow the most: `n_loans = 1`, so the average is one farmer's loan. To compare states you would need many loans per state, the same mix of purposes, and borrowers' incomes.

**Checkpoint 13.** No. Before Step 10 Pooja had no loan, so the `JOIN` found no loan for the only Rajasthan borrower and the state would not appear: the table would have 9 rows. A `JOIN` keeps only rows that match on both sides.

## Part 7 · Change one thing (Step 17)

The manual offers three changes. All three were run on the 17-loan database.

<!--web:change-0-->

**(a) Active loans only:** add `WHERE l.status = 'Active'` before `GROUP BY`.

Output (7 rows):

| state | n_loans | avg_loan_k |
| --- | --- | --- |
| Gujarat | 1 | 520 |
| Tamil Nadu | 1 | 400 |
| Kerala | 1 | 350 |
| Maharashtra | 2 | 240 |
| Uttar Pradesh | 2 | 195 |
| Telangana | 1 | 180 |
| Rajasthan | 1 | 75 |


Three states disappear: **Punjab** (its only loan, L108, is Repaid), **Bihar** and **West Bengal** (their only loans are in Default). Gujarat moves to the top with ₹520 thousand because its smaller loan (L113, ₹140 thousand) is Repaid, leaving only the housing loan. `WHERE` filters rows **before** grouping, so a state with no active loan has no rows left to group.

**(b) MAX instead of AVG:** `MAX(l.amount) AS max_loan_k`, ordered by `max_loan_k`.

Output (10 rows):

| state | n_loans | max_loan_k |
| --- | --- | --- |
| Punjab | 1 | 650 |
| Gujarat | 2 | 520 |
| Tamil Nadu | 1 | 400 |
| Kerala | 1 | 350 |
| Uttar Pradesh | 3 | 300 |
| Maharashtra | 4 | 260 |
| Telangana | 2 | 180 |
| Bihar | 1 | 80 |
| Rajasthan | 1 | 75 |
| West Bengal | 1 | 60 |


The largest single loan in each state. Gujarat's biggest loan (520) is far above its average (330), and Uttar Pradesh moves above Maharashtra: UP's largest loan is ₹300 thousand, Maharashtra's is ₹260 thousand. The maximum shows the biggest single exposure in each state, which matters to a lender worried about one large default.

**(c) Group by purpose:** replace `b.state` with `l.purpose`.

Output (5 rows):

| purpose | n_loans | avg_loan_k |
| --- | --- | --- |
| Housing | 2 | 460 |
| Agriculture | 5 | 259 |
| Vehicle | 2 | 220 |
| Education | 3 | 178.3 |
| MSME | 5 | 122 |


Housing loans are the largest on average and MSME loans the smallest, which is what you expect: a house costs more than a tailoring machine. **Education averages 178.3, not 230,** because Pooja's small ₹75 thousand loan is now in that group: (350 + 110 + 75) / 3 = 178.3. On Wednesday's 16-loan database the Education average is 230.

<!--/web-->

**Checkpoint 14.** Punjab, Bihar and West Bengal. Each has only one loan and none of them is Active (Punjab's is Repaid; Bihar's and West Bengal's are in Default), so after the `WHERE` filter those states have no rows to group.

## Common errors (real output)

Each mistake below was made on a separate scratch database, so it does not touch `loans.db`.

Output (6 rows):

| mistake | result | sqlite_error | rows_in_loans_after |
| --- | --- | --- | --- |
| Insert the loans before the borrowers | error | FOREIGN KEY constraint failed | 0 |
| Borrower B10 missing when the 16 loans go in (L101-L111 succeed, then L112 fails) | error | FOREIGN KEY constraint failed | 0 |
| Forget PRAGMA foreign_keys = ON, then insert a loan for B99 | ran without error | (no error) | 1 |
| Run Step 1 twice | error | table borrowers already exists | no loans table |
| Run Step 4 twice | error | UNIQUE constraint failed: borrowers.borrower_id | no loans table |
| Misspell a table name (loan instead of loans) | error | no such table: loan | 0 |


What each row teaches:

1. **Loans before borrowers.** The first loan points to B01, who does not exist yet, so the foreign key fails at once.
2. **One borrower missing.** Loans L101 to L111 went in, then L112 (for the missing B10) failed. Because the inserts were inside `BEGIN … COMMIT`, the whole transaction was undone and the loans table holds **0** rows, not 11. This is the transaction doing its job.
3. **Forgetting `PRAGMA foreign_keys = ON`.** The orphan loan for B99 is **accepted** silently. This is the most dangerous mistake, because nothing warns you. In Python, run the PRAGMA every time you connect.
4. **Running a CREATE step twice** gives `table borrowers already exists`. Harmless: the table is there; go on.
5. **Running an INSERT step twice** gives a `UNIQUE constraint failed` error: the primary key blocks duplicate borrowers. Harmless, and a good sign.
6. **A misspelt table name** gives `no such table: loan`. Check the spelling: the table is `loans`.

A **silent** mistake: an aggregate without `GROUP BY`.

```sql
SELECT state, AVG(income_lakh) AS avg_income_lakh FROM borrowers;
```

Output (1 row):

| state | avg_income_lakh |
| --- | --- |
| Maharashtra | 6.508 |


SQLite returns **one row**: the average income of **all 12** borrowers (78.1 / 12 = 6.508), next to a state taken from one arbitrary row. It looks like "the average for Maharashtra", but it is not (Maharashtra's is 5.45, Step 15). Most other databases refuse this query; SQLite runs it, so always check that every column in `SELECT` that is not inside `COUNT`, `AVG`, `SUM`, `MIN` or `MAX` also appears in `GROUP BY`.

## The same lab on DB Fiddle (PostgreSQL 16)

Every step of the manual's DB Fiddle route was run on **www.db-fiddle.com** with **Database: PostgreSQL v16** (server version 16.11) on 1 December 2026. The answers below were copied from DB Fiddle's replies by a script and checked against them, not typed by hand. The PostgreSQL setup script (Steps 1–6 in one file) is `data/week01_society_postgres.sql`.

How each run was set up, exactly as the manual asks:

- the **Schema SQL** box held the building steps done so far (Steps 1–6, and from Step 10 on also Pooja's loan L119);
- the **Query SQL** box held only the step being tested;
- every Run started again from an empty database, so the test inserts of Steps 7–9 never stayed.

![The DB Fiddle screen during Step 16: Schema SQL on the left, Query SQL on the right, the answer in the Results panel.](img/dbfiddle_result.png)

### Steps 1–3 · Create the tables

In PostgreSQL the two decimal columns are `NUMERIC(4,1)` instead of `REAL` (see the manual, Step 1). After Step 1, with `SELECT * FROM borrowers;` in the Query SQL box:

Output: **0 rows** (only the column headings):

| borrower_id | name | state | age | income_lakh | occupation |
| --- | --- | --- | --- | --- | --- |


After Step 2, `SELECT * FROM loans;`:

Output: **0 rows** (only the column headings):

| loan_id | borrower_id | amount | purpose | rate | status |
| --- | --- | --- | --- | --- | --- |


After Step 3, the list of tables (`information_schema.tables` is PostgreSQL's own catalogue of tables):

Output (3 rows):

| table_name |
| --- |
| borrowers |
| loans |
| states |


### Steps 4–6 · Insert the data

The count query after each step, with the inserts added at the bottom of the Schema SQL box. `BEGIN … COMMIT` works in the Schema SQL box as it does in SQLite.

After Step 4:

Output (1 row):

| borrowers | loans | states |
| --- | --- | --- |
| 12 | 0 | 0 |


After Step 5:

Output (1 row):

| borrowers | loans | states |
| --- | --- | --- |
| 12 | 16 | 0 |


After Step 6:

Output (1 row):

| borrowers | loans | states |
| --- | --- | --- |
| 12 | 16 | 10 |


### Steps 7–10 · Try to break the rules

Each test ran alone in the Query SQL box.

**Step 7 · Reuse loan ID L101: rejected.**

DB Fiddle shows a red box: **Query Error:** `duplicate key value violates unique constraint "loans_pkey"`


`loans_pkey` is the name PostgreSQL gave the primary key of `loans`. SQLite's version of the same message is `UNIQUE constraint failed: loans.loan_id`.

**Step 8 · A loan for borrower B99: rejected.**

DB Fiddle shows a red box: **Query Error:** `insert or update on table "loans" violates foreign key constraint "loans_borrower_id_fkey"`


![The red Query Error box for Step 8.](img/dbfiddle_error.png)

PostgreSQL checks foreign keys **always**: no `PRAGMA` is needed, and you cannot forget to switch the rule on.

**Step 9 · A negative amount: rejected.**

DB Fiddle shows a red box: **Query Error:** `new row for relation "loans" violates check constraint "loans_amount_check"`


`loans_amount_check` is the name PostgreSQL gave the rule `CHECK (amount > 0)`.

**Step 10 · Pooja's first loan: accepted.** The insert, followed by a look at Pooja's loans, in the Query SQL box:

The statement ran without an error; it returns no rows.

Output (1 row):

| loan_id | borrower_id | amount | purpose | rate | status |
| --- | --- | --- | --- | --- | --- |
| L119 | B12 | 75 | Education | 10.0 | Active |


Then the insert line was moved to the bottom of the Schema SQL box, as the manual says, so it stays for Steps 11–17. The count query now gives:

Output (1 row):

| borrowers | loans | states |
| --- | --- | --- |
| 12 | 17 | 10 |


### Steps 11–13 · First queries

**Step 11** (`SELECT * FROM borrowers;`):

Output (12 rows):

| borrower_id | name | state | age | income_lakh | occupation |
| --- | --- | --- | --- | --- | --- |
| B01 | Asha Patil | Maharashtra | 34 | 4.8 | Farmer |
| B02 | Ravi Kumar | Bihar | 29 | 3.2 | Shopkeeper |
| B03 | Meena Iyer | Tamil Nadu | 41 | 9.5 | Teacher |
| B04 | Imran Shaikh | Maharashtra | 38 | 6.1 | Tailoring unit |
| B05 | Lakshmi Reddy | Telangana | 45 | 7.4 | Dairy farmer |
| B06 | Gurpreet Singh | Punjab | 52 | 12.0 | Farmer |
| B07 | Anita Das | West Bengal | 27 | 3.9 | Weaver |
| B08 | Suresh Yadav | Uttar Pradesh | 36 | 4.2 | Driver |
| B09 | Fatima Khan | Uttar Pradesh | 31 | 5.0 | Beautician |
| B10 | Kiran Joshi | Gujarat | 47 | 10.8 | Trader |
| B11 | Deepak Nair | Kerala | 33 | 8.6 | Software tester |
| B12 | Pooja Sharma | Rajasthan | 24 | 2.6 | Student |


PostgreSQL shows `NUMERIC(4,1)` values with their one decimal, so Gurpreet Singh's income is `12.0`, not `12`.

**Step 12** (income above ₹6 lakh, highest first):

Output (6 rows):

| name | state | income_lakh |
| --- | --- | --- |
| Gurpreet Singh | Punjab | 12.0 |
| Kiran Joshi | Gujarat | 10.8 |
| Meena Iyer | Tamil Nadu | 9.5 |
| Deepak Nair | Kerala | 8.6 |
| Lakshmi Reddy | Telangana | 7.4 |
| Imran Shaikh | Maharashtra | 6.1 |


**Step 13** (the solution: `SELECT name, age FROM borrowers WHERE age > 40 ORDER BY age DESC;`):

Output (4 rows):

| name | age |
| --- | --- |
| Gurpreet Singh | 52 |
| Kiran Joshi | 47 |
| Lakshmi Reddy | 45 |
| Meena Iyer | 41 |


### Steps 14–16 · GROUP BY and the manager's question

**Step 14**, with `ORDER BY purpose` added so the order is fixed (PostgreSQL does not promise any order for groups without it):

Output (5 rows):

| purpose | n_loans |
| --- | --- |
| Agriculture | 5 |
| Education | 3 |
| Housing | 2 |
| MSME | 5 |
| Vehicle | 2 |


**Step 15** written exactly like the SQLite solution, `SELECT state, AVG(income_lakh) FROM borrowers GROUP BY state` (plus `ORDER BY state`):

Output (10 rows):

| state | avg |
| --- | --- |
| Bihar | 3.2000000000000000 |
| Gujarat | 10.8000000000000000 |
| Kerala | 8.6000000000000000 |
| Maharashtra | 5.4500000000000000 |
| Punjab | 12.0000000000000000 |
| Rajasthan | 2.6000000000000000 |
| Tamil Nadu | 9.5000000000000000 |
| Telangana | 7.4000000000000000 |
| Uttar Pradesh | 4.6000000000000000 |
| West Bengal | 3.9000000000000000 |


The numbers are right; PostgreSQL just prints exact decimals, and calls an unnamed average `avg`. The tidy version, `SELECT state, ROUND(AVG(income_lakh), 2) AS avg_income_lakh FROM borrowers GROUP BY state ORDER BY state;`:

Output (10 rows):

| state | avg_income_lakh |
| --- | --- |
| Bihar | 3.20 |
| Gujarat | 10.80 |
| Kerala | 8.60 |
| Maharashtra | 5.45 |
| Punjab | 12.00 |
| Rajasthan | 2.60 |
| Tamil Nadu | 9.50 |
| Telangana | 7.40 |
| Uttar Pradesh | 4.60 |
| West Bengal | 3.90 |


**Step 16**, the manager's question. The query ran with `ORDER BY avg_loan_k DESC, b.state`: the extra `b.state` only decides the order of states with equal averages, and there are none here, so the result is the same as the manual's query.

Output (10 rows):

| state | n_loans | avg_loan_k |
| --- | --- | --- |
| Punjab | 1 | 650.0 |
| Tamil Nadu | 1 | 400.0 |
| Kerala | 1 | 350.0 |
| Gujarat | 2 | 330.0 |
| Maharashtra | 4 | 187.5 |
| Uttar Pradesh | 3 | 166.7 |
| Telangana | 2 | 137.5 |
| Bihar | 1 | 80.0 |
| Rajasthan | 1 | 75.0 |
| West Bengal | 1 | 60.0 |


The same ten states and the same averages as the SQLite run (Part 6): Punjab first with **one** loan.

### Step 17 · Change one thing

Change (a), `WHERE l.status = 'Active'` before `GROUP BY`:

Output (7 rows):

| state | n_loans | avg_loan_k |
| --- | --- | --- |
| Gujarat | 1 | 520.0 |
| Tamil Nadu | 1 | 400.0 |
| Kerala | 1 | 350.0 |
| Maharashtra | 2 | 240.0 |
| Uttar Pradesh | 2 | 195.0 |
| Telangana | 1 | 180.0 |
| Rajasthan | 1 | 75.0 |


Seven states, as in SQLite: Punjab, Bihar and West Bengal drop out because none of their loans is Active.

### Common errors on DB Fiddle (real output)

**Loans above borrowers in the Schema SQL box** (Step 5 pasted before Step 4). The count query still ran:

The Schema SQL box fails with the error `insert or update on table "loans" violates foreign key constraint "loans_borrower_id_fkey"`

The first statement that failed: `INSERT INTO loans VALUES('L101', 'B01', 150, 'Agriculture', 7.0, 'Repaid');`

Every later statement in the same transaction then fails with `current transaction is aborted, commands ignored until end of transaction block`.

Output (1 row):

| borrowers | loans | states |
| --- | --- | --- |
| 12 | 0 | 0 |


The first loan (L101, for B01) failed the foreign key because B01 was not there yet. Inside `BEGIN … COMMIT`, PostgreSQL then refuses everything until the transaction ends, so **no** loan went in (0 loans), while the borrowers, in their own transaction, did (12). The transaction protected the table from a half-load, exactly as in SQLite.

**A CREATE TABLE pasted twice** in the Schema SQL box:

The Schema SQL box fails with the error `relation "borrowers" already exists`

The first statement that failed: `CREATE TABLE borrowers(`

Output (1 row):

| borrowers | loans | states |
| --- | --- | --- |
| 12 | 16 | 10 |


Harmless: the first table is there and the rest of the box ran.

**A misspelt table name** (`SELECT * FROM loan;`):

DB Fiddle shows a red box: **Query Error:** `relation "loan" does not exist`


**Text in double quotes** (`WHERE status = "Default"`):

DB Fiddle shows a red box: **Query Error:** `column "Default" does not exist`


PostgreSQL reads `"Default"` as the name of a column. Text goes in single quotes.

**An aggregate without GROUP BY** (`SELECT state, AVG(income_lakh) AS avg_income_lakh FROM borrowers;`):

DB Fiddle shows a red box: **Query Error:** `column "borrowers.state" must appear in the GROUP BY clause or be used in an aggregate function`


This is the *silent* mistake of the SQLite section above. SQLite answers with a misleading row; PostgreSQL **refuses** the query and says why. A refusal is better than a wrong number.

**A missing semicolon** between two queries:

DB Fiddle shows a red box: **Query Error:** `syntax error at or near "SELECT"`


### Answers that change on DB Fiddle

The checkpoint answers above hold on DB Fiddle too, with these notes:

- **Checkpoint 4.** In PostgreSQL the decimal type for income or interest rates is `NUMERIC` (exact), not `REAL`.
- **Checkpoint 8.** Same answer. On DB Fiddle the rule cannot be switched off by mistake, because PostgreSQL always checks foreign keys.
- **Checkpoint 10.** Without `ORDER BY`, PostgreSQL may return the same four rows in a different order from SQLite, and the order can change between runs. Only `ORDER BY` fixes it.

## DB Browser, Jupyter and the website: what looks different

- **Messages.** DB Browser writes `Execution finished with errors.` then `Result: UNIQUE constraint failed: loans.loan_id`, then `At line 1:` and your statement. Python raises `sqlite3.IntegrityError: UNIQUE constraint failed: loans.loan_id`. The website writes `SQLite says: UNIQUE constraint failed: loans.loan_id`. The message itself is the same in all three.
- **Decimals.** `ROUND(AVG(l.amount), 1)` gives `650.0` in DB Browser and Python; this report prints it as `650`. Long decimals such as `5.449999999999999` are binary rounding, not an error.
- **Saving.** DB Browser keeps changes in memory until you click **Write Changes**; closing without it loses them. Python with `isolation_level=None` writes each committed change to `loans.db` at once.
- **The website** runs its own database inside your browser: **Start again with an empty database** wipes it. Your real work is the `loans.db` file.
- **DB Fiddle** runs PostgreSQL 16 on its server and starts from an empty database on every Run. Errors appear in a red **Query Error** box (or a schema error for the left box) with PostgreSQL's wording, and they hide the other results of that run. Averages print with 16 decimals unless you use `ROUND`. Your real work is the text in the two boxes and the link from **Save**.
