# Joins and HAVING practice

Week 1 · Wednesday · Lab L1 (guided) · 60 minutes · Deccan Teaching Credit Society (fictional data)

## Aim

Practise the two ideas that trip people up most in SQL: **joining tables** and **filtering groups with HAVING**. You first predict how many rows four joins return, then solve twelve challenges on the society's loan database, from one-table warm-ups to three-table joins, and finish by writing your own business question.

All names, states and amounts are **fictional** and for teaching only.

## Learning outcomes

By the end of this lab you can:

1. Predict the number of rows an **INNER JOIN**, a **LEFT JOIN** and a **CROSS JOIN** return, and explain the difference.
2. Find rows with **no match** using `LEFT JOIN … WHERE … IS NULL` (an **anti-join**).
3. Choose correctly between `WHERE` (filters rows, before grouping) and `HAVING` (filters groups, after grouping).
4. Turn a yes/no column into a **rate** with `AVG(CASE WHEN … THEN 1.0 ELSE 0 END)`.
5. Join **three** tables to summarise lending by region.

## Tools you need (all free and open source)

| Tool | What it is for | How to get it |
| --- | --- | --- |
| **DB Fiddle** (recommended) | A free website: paste the database once, then type each query and press **Run**. No installation, no sign-in | **www.db-fiddle.com**, **Database: PostgreSQL v16** (see below) |
| **The course website** | Week 1 page, **Wed · Lab** tab. The database is already loaded, and **Check** marks your answer | Open `week01_databases_sql.html` |
| **DB Browser for SQLite** | The same queries on the lab PCs | Installed on the lab PCs. At home: Windows installer from sqlitebrowser.org |
| **Python 3 with pandas** (optional) | The same queries in Jupyter | Anaconda (anaconda.com), or `pip install pandas jupyter` |

## Get the database ready (before the class starts)

Today's lab uses the society's database **as Tuesday's Steps 1–6 built it: 12 borrowers, 16 loans, 10 states.** It does **not** include Pooja's test loan L119 from Tuesday's Step 10. The row counts you predict in Part 1 depend on this: with L119, Pooja would have a loan and every count would change.

- **DB Fiddle (recommended):**
  1. Open **www.db-fiddle.com**. Click **Database:** (top left), scroll to **PostgreSQL** and click **16**.
  2. Open the course file `data/week01_society_postgres.sql` (it is also at the end of this manual), copy **all** of it and paste it into the left box, **Schema SQL**. This is Tuesday's Steps 1–6 for PostgreSQL, **without** Pooja's loan L119.
  3. In the right box, **Query SQL**, type `SELECT COUNT(*) FROM loans;` and press **Run**. The Results panel must say **16**.
  4. From now on, leave the Schema SQL box alone. Each query of this lab goes in the Query SQL box; replace it each time and press **Run** (or **Ctrl+Enter**). Every Run rebuilds the database from the Schema SQL box, so you cannot damage it.
  5. If a query has a mistake, DB Fiddle shows only a red **Query Error** box. Read the message (see *If something goes wrong*), fix the query and run again.
- **Website:** nothing to do. The Wed tab loads the 16-loan database for you.
- **DB Browser, fresh start (recommended):** click **New Database**, save it as `week01_wed.db`, click **Cancel** on the Edit table definition window, go to **Execute SQL**, open the course file `data/week01_society.sql` with the **Open SQL file** button (folder icon above the editor), click **Execute all** (▶ or **Ctrl+Return**), then **Write Changes** (**Ctrl+S**). The same script is what the Tue tab's **Copy the full script for DB Browser** button copies.
- **DB Browser, reusing Tuesday's `loans.db`:** open it (**Open Database**), then run `DELETE FROM loans WHERE loan_id = 'L119';` in Execute SQL and click **Write Changes**.
- **Jupyter:**

```python
import sqlite3
import pandas as pd

con = sqlite3.connect(":memory:")                   # a fresh database in memory
con.executescript(open("week01_society.sql", encoding="utf-8").read())
def show(sql):
    return pd.read_sql_query(sql, con)

show("SELECT COUNT(*) AS n_loans FROM loans;")      # must say 16
```

(Put `week01_society.sql` from the course `data/` folder next to your notebook, or give its full path.)

Check: `SELECT COUNT(*) FROM loans;` must return **16**.

## Background recap

- `FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id` puts each loan next to its borrower. `l` and `b` are short names (**aliases**) for the tables.
- **INNER JOIN** (plain `JOIN`) keeps only pairs that match. A borrower with no loan disappears.
- **LEFT JOIN** keeps **every row of the left table**, and fills the right side with `NULL` (empty) when nothing matches.
- **CROSS JOIN** pairs every row with every row. You get one by accident when you forget `ON`.
- SQL runs a query in this order: `FROM`/`JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY`. So `WHERE` sees single rows and `HAVING` sees groups.
- `NULL` means "no value". You test it with `IS NULL`, never `= NULL`.

The units: `amount` in **₹ thousand** (₹2 lakh = 200), `rate` in % a year.

## The plan for the hour

| Minutes | Part | What you do |
| --- | --- | --- |
| 00–08 | 1 Predict the row counts | Four joins: predict on paper, then run |
| 08–48 | 2 Join and HAVING challenges | Basic 1–3 and Intermediate 4–7 in class; Advanced 8–12 if you are fast, otherwise homework |
| 48–60 | 3 Reflect and hand in | Your own business question and query; save and push |

## Part 1 · Predict the row counts (8 min)

Write your prediction for each query **before** you run it. On the website, pick a number, then press **Run in SQLite**. On DB Fiddle, paste the query into Query SQL and press **Run** (the answer's column is called `count`).

| # | Query | My prediction | The database says |
| --- | --- | --- | --- |
| 1 | `SELECT COUNT(*) FROM borrowers b JOIN loans l ON l.borrower_id = b.borrower_id;` |  |  |
| 2 | `SELECT COUNT(*) FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id;` |  |  |
| 3 | `SELECT COUNT(*) FROM borrowers CROSS JOIN loans;` |  |  |
| 4 | `SELECT COUNT(*) FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;` |  |  |

To see where the extra row of query 2 comes from, run it without `COUNT(*)`:

```sql
SELECT b.borrower_id, b.name, l.loan_id, l.amount
FROM borrowers b
LEFT JOIN loans l ON l.borrower_id = b.borrower_id
ORDER BY b.borrower_id, l.loan_id;
```

**Checkpoint 1.** Why does the LEFT JOIN return one more row than the INNER JOIN? Which borrower is it?

**Checkpoint 2.** Where does the number in query 3 come from? Why is a forgotten `ON` dangerous in a report?

## Part 2 · Join and HAVING challenges (40 min)

On the website: pick a challenge on the left, write your query, press **Run** to see the result, then **Check**. Use **Hint** before **Show a solution**. On DB Fiddle, in DB Browser or in Jupyter, write each query and compare your result with a partner's.

**Three things that look different on DB Fiddle (PostgreSQL):**

- **Column names.** A column you do not name gets PostgreSQL's own name: `COUNT(*)` is called `count`, `AVG(amount)` is called `avg`. Give every computed column a name with `AS`.
- **Decimals.** `AVG(amount)` prints 16 decimal places, such as `259.0000000000000000`. The number is right. Write `ROUND(AVG(amount), 1)` to show one decimal.
- **Order.** Without `ORDER BY`, PostgreSQL may list rows and groups in any order, and the order may change. When order matters, or when you compare with a partner, add `ORDER BY`.

Save every query you write in one file, `week01_lab2.sql`, with a comment line above each: `-- Challenge 4`.

### Basic (one table)

**Challenge 1 · Borrowers in Maharashtra.** List the `name` and `state` of every borrower from Maharashtra.
Hint: `SELECT … FROM borrowers WHERE state = '…'`

**Challenge 2 · Loans above ₹2 lakh.** Show `loan_id` and `amount` for loans above ₹2 lakh. Amounts are in ₹ thousand, so ₹2 lakh is 200.
Hint: `WHERE amount > 200`

**Challenge 3 · Count the defaults.** How many loans are in default? Return one number.
Hint: `COUNT(*)` with `WHERE status = 'Default'`

**Checkpoint 3.** In Challenge 3 the result column is called `COUNT(*)` (on DB Fiddle, `count`). How would you give it the name `n_default`?

### Intermediate (GROUP BY, HAVING, a first join)

**Challenge 4 · Average loan by purpose.** For each purpose, return the purpose and the average amount, **highest average first**.
Hint: `GROUP BY purpose`, then `ORDER BY` the average `DESC`

**Challenge 5 · Big lending purposes.** Which purposes have total lending above ₹5 lakh (500)? Return purpose and total.
Hint: `GROUP BY purpose HAVING SUM(amount) > 500`

**Challenge 6 · Repeat borrowers.** Which borrowers have more than one loan? Return `borrower_id` and the number of loans.
Hint: `GROUP BY borrower_id HAVING COUNT(*) > 1`

**Challenge 7 · Loans with names.** Return `loan_id`, the borrower's `name` and `amount` for every loan.
Hint: `JOIN borrowers ON loans.borrower_id = borrowers.borrower_id`

**Checkpoint 4.** In Challenge 4, the agricultural loans are 150, 220, 180, 650 and 95. Is their average a good description of a "typical" farm loan? What would you report instead?

**Checkpoint 5.** In Challenge 5, why must the condition go in `HAVING` and not in `WHERE`?

**Checkpoint 6.** How many rows does Challenge 7 return, and why exactly that number?

### Advanced (CASE, anti-joins, three tables)

**Challenge 8 · Default rate by state.** For each state with loans, return the state and the **share** of its loans in default (a number between 0 and 1).
Hint: `AVG(CASE WHEN status = 'Default' THEN 1.0 ELSE 0 END)` after a `JOIN`, `GROUP BY state`

**Challenge 9 · Members with no loan.** Find the name of every borrower who has no loan.
Hint: `LEFT JOIN loans`, then `WHERE l.loan_id IS NULL`

**Challenge 10 · States lending over ₹4 lakh.** Return each state whose total lending is above ₹4 lakh (400), with the total.
Hint: `JOIN` loans to borrowers, `GROUP BY state`, then `HAVING SUM(amount) > 400`

**Challenge 11 · Risky purposes.** Return each purpose with at least 2 defaulted loans, and its number of defaults.
Hint: `WHERE status = 'Default'` first, then `GROUP BY purpose HAVING COUNT(*) >= 2`

**Challenge 12 · Lending by region.** Return each region and its total lending, using all three tables, largest first.
Hint: loans → borrowers on `borrower_id`, borrowers → states on `state`; `GROUP BY region`

**Checkpoint 7.** In Challenge 8 two states have a default rate of 1. Should a credit officer stop lending in those states? Look at how many loans each has.

**Checkpoint 8.** In Challenge 9, why does `WHERE l.loan_id IS NULL` find the borrower with no loan? What happens if you write `= NULL` instead?

**Checkpoint 9.** In Challenge 10, why can you not write `WHERE SUM(l.amount) > 400`?

**Checkpoint 10.** In Challenge 12, if you forget the `ON` after `JOIN states s`, how many rows go into the sum? Is the total too big or too small?

## Part 3 · Reflect and hand in (12 min)

Write **one business question** for the society's manager that a JOIN answers, and the query that answers it. Example of the format (make your own):

```
Question: Which occupations are behind our defaulted loans, and how big are those loans?
Query:    SELECT b.occupation, l.loan_id, l.amount, l.purpose
          FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id
          WHERE l.status = 'Default'
          ORDER BY l.amount DESC;
```

On the website, type it in the box and press **Run my query**. On DB Fiddle, put it in the Query SQL box and press **Run**. Then:

1. Check that all seven Basic and Intermediate challenges pass (on DB Fiddle: compare with a partner, or with the website's **Check**).
2. Save your queries as `week01_lab2.sql` (DB Browser: **Save SQL file** button above the editor; DB Fiddle: copy each query from the Query SQL box into one text file, with a `-- Challenge n` line above each) and push it to your GitHub lab portfolio, folder `week01/`.
   DB Fiddle: with your business question's query in the Query SQL box, click **Save** in the top bar and copy the new link from the address bar. Hand in that link with your file.
3. Add your business question and query to your reflection log.

## If something goes wrong

| You see | It means | Do this |
| --- | --- | --- |
| Part 1 gives 17, 17, 204, 0 | Your database still has Pooja's L119 from Tuesday | `DELETE FROM loans WHERE loan_id = 'L119';` or rebuild from `week01_society.sql` |
| `ambiguous column name: borrower_id` | Both tables have `borrower_id` and SQLite does not know which you mean | Write `l.borrower_id` or `b.borrower_id` |
| `misuse of aggregate: SUM()` | You put `SUM`, `COUNT` or `AVG` in `WHERE` | Move that condition to `HAVING`, after `GROUP BY` |
| `no such column: l.amount` | You used the alias `l` but did not define it | Write `FROM loans l` (the alias goes right after the table name) |
| A huge number of rows | A missing `ON` | Every `JOIN` needs its own `ON` |
| "The right rows, in the wrong order" on the website | Your `ORDER BY` is missing or reversed | Add `ORDER BY … DESC` |

**DB Fiddle (PostgreSQL) messages.** All of these were produced on DB Fiddle while testing this lab:

| DB Fiddle shows | It means | Do this |
| --- | --- | --- |
| Part 1 gives 17, 17, 204, 0 | Pooja's L119 is in your Schema SQL box | Delete that line from the Schema SQL box, or paste `week01_society_postgres.sql` again |
| **Query Error:** `column reference "borrower_id" is ambiguous` | Both tables have `borrower_id` | Write `l.borrower_id` or `b.borrower_id` |
| **Query Error:** `aggregate functions are not allowed in WHERE` | You put `SUM`, `COUNT` or `AVG` in `WHERE` | Move that condition to `HAVING`, after `GROUP BY` |
| **Query Error:** `missing FROM-clause entry for table "l"` | You used the alias `l` but did not define it | Write `FROM loans l` |
| `WHERE … = NULL` returns 0 rows, and no error | `= NULL` is never true | Write `IS NULL` |
| `WHERE state = 'maharashtra'` returns 0 rows | Text must match exactly, capitals too | Write `'Maharashtra'` |
| **Query Error:** `syntax error at or near "GROUP"` right after a `JOIN` | That `JOIN` has no `ON` (PostgreSQL refuses it) | Add `ON …` after the table |
| Totals far too big (for example West = 7450) | A `CROSS JOIN`, or two tables with a comma and no condition | Use `JOIN … ON …` |
| `259.0000000000000000` | PostgreSQL prints exact decimals | `ROUND(AVG(amount), 1)` |

## Appendix · `week01_society_postgres.sql` for DB Fiddle

Copy all of this into the **Schema SQL** box (Database: PostgreSQL v16).

```sql
-- week01_society_postgres.sql: Deccan Teaching Credit Society (FICTIONAL data, for teaching only)
-- PostgreSQL version for DB Fiddle (www.db-fiddle.com, choose Database: PostgreSQL v16).
-- Paste ALL of this into the left box, Schema SQL. 12 borrowers, 16 loans, 10 states.

CREATE TABLE borrowers(
  borrower_id TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  state       TEXT NOT NULL,
  age         INTEGER CHECK (age >= 18),
  income_lakh NUMERIC(4,1),
  occupation  TEXT);

CREATE TABLE loans(
  loan_id     TEXT PRIMARY KEY,
  borrower_id TEXT NOT NULL REFERENCES borrowers(borrower_id),
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     TEXT,
  rate        NUMERIC(4,1),                          -- % a year
  status      TEXT CHECK (status IN ('Active','Repaid','Default')));

CREATE TABLE states(
  state  TEXT PRIMARY KEY,
  region TEXT NOT NULL);

BEGIN;
INSERT INTO borrowers VALUES('B01', 'Asha Patil', 'Maharashtra', 34, 4.8, 'Farmer');
INSERT INTO borrowers VALUES('B02', 'Ravi Kumar', 'Bihar', 29, 3.2, 'Shopkeeper');
INSERT INTO borrowers VALUES('B03', 'Meena Iyer', 'Tamil Nadu', 41, 9.5, 'Teacher');
INSERT INTO borrowers VALUES('B04', 'Imran Shaikh', 'Maharashtra', 38, 6.1, 'Tailoring unit');
INSERT INTO borrowers VALUES('B05', 'Lakshmi Reddy', 'Telangana', 45, 7.4, 'Dairy farmer');
INSERT INTO borrowers VALUES('B06', 'Gurpreet Singh', 'Punjab', 52, 12.0, 'Farmer');
INSERT INTO borrowers VALUES('B07', 'Anita Das', 'West Bengal', 27, 3.9, 'Weaver');
INSERT INTO borrowers VALUES('B08', 'Suresh Yadav', 'Uttar Pradesh', 36, 4.2, 'Driver');
INSERT INTO borrowers VALUES('B09', 'Fatima Khan', 'Uttar Pradesh', 31, 5.0, 'Beautician');
INSERT INTO borrowers VALUES('B10', 'Kiran Joshi', 'Gujarat', 47, 10.8, 'Trader');
INSERT INTO borrowers VALUES('B11', 'Deepak Nair', 'Kerala', 33, 8.6, 'Software tester');
INSERT INTO borrowers VALUES('B12', 'Pooja Sharma', 'Rajasthan', 24, 2.6, 'Student');
COMMIT;

BEGIN;
INSERT INTO loans VALUES('L101', 'B01', 150, 'Agriculture', 7.0, 'Repaid');
INSERT INTO loans VALUES('L102', 'B01', 220, 'Agriculture', 7.5, 'Active');
INSERT INTO loans VALUES('L103', 'B02', 80, 'MSME', 12.5, 'Default');
INSERT INTO loans VALUES('L104', 'B03', 400, 'Housing', 8.6, 'Active');
INSERT INTO loans VALUES('L105', 'B04', 260, 'MSME', 11.0, 'Active');
INSERT INTO loans VALUES('L106', 'B04', 120, 'MSME', 11.5, 'Repaid');
INSERT INTO loans VALUES('L107', 'B05', 180, 'Agriculture', 7.2, 'Active');
INSERT INTO loans VALUES('L108', 'B06', 650, 'Agriculture', 6.8, 'Repaid');
INSERT INTO loans VALUES('L109', 'B07', 60, 'MSME', 13.0, 'Default');
INSERT INTO loans VALUES('L110', 'B08', 300, 'Vehicle', 9.8, 'Active');
INSERT INTO loans VALUES('L111', 'B09', 90, 'MSME', 12.0, 'Active');
INSERT INTO loans VALUES('L112', 'B10', 520, 'Housing', 8.4, 'Active');
INSERT INTO loans VALUES('L113', 'B10', 140, 'Vehicle', 9.5, 'Repaid');
INSERT INTO loans VALUES('L114', 'B11', 350, 'Education', 9.9, 'Active');
INSERT INTO loans VALUES('L115', 'B08', 110, 'Education', 10.5, 'Default');
INSERT INTO loans VALUES('L116', 'B05', 95, 'Agriculture', 7.4, 'Default');
COMMIT;

BEGIN;
INSERT INTO states VALUES('Maharashtra', 'West');
INSERT INTO states VALUES('Gujarat', 'West');
INSERT INTO states VALUES('Rajasthan', 'North');
INSERT INTO states VALUES('Punjab', 'North');
INSERT INTO states VALUES('Uttar Pradesh', 'Central');
INSERT INTO states VALUES('Bihar', 'East');
INSERT INTO states VALUES('West Bengal', 'East');
INSERT INTO states VALUES('Tamil Nadu', 'South');
INSERT INTO states VALUES('Telangana', 'South');
INSERT INTO states VALUES('Kerala', 'South');
COMMIT;
```
