# Build the loan database

Week 1 · Tuesday · Lab L1 (guided) · 60 minutes · Deccan Teaching Credit Society (fictional data)

## Aim

You will build a small loan database for the **Deccan Teaching Credit Society** from an empty file: three linked tables, 38 rows of data, rules that refuse bad data, and the first queries a manager would ask. At the end you answer the manager's question: **what is the average loan size in each state?**

All names, states and amounts in this lab are **fictional** and for teaching only.

## Learning outcomes

By the end of this lab you can:

1. Create a table with column **types**, a **primary key**, a **foreign key**, `NOT NULL` and `CHECK` rules.
2. Insert rows inside a **transaction** (`BEGIN … COMMIT`) and explain why the order of inserts matters.
3. Read SQLite's error messages and say which rule a bad row broke.
4. Write `SELECT … WHERE … ORDER BY` queries and a `GROUP BY` summary.
5. Run a two-table `JOIN` to answer an economic question, and read the answer with care (small groups).

## Tools you need (all free and open source)

| Tool | What it is for | How to get it |
| --- | --- | --- |
| **DB Browser for SQLite** | A window program for SQLite databases. You type SQL and see tables. Installed on the lab PCs. | At home: download the Windows installer from sqlitebrowser.org (Download page), run it, accept the defaults. |
| **Python 3 with pandas** (optional) | The same steps as code, for students who prefer Jupyter. SQLite is built into Python as the `sqlite3` module. | Install **Anaconda** (anaconda.com, Individual edition) and open Jupyter Notebook, or with plain Python: `pip install pandas matplotlib jupyter` |
| **LibreOffice Calc** (optional) | Opening the CSV files you export | libreoffice.org |
| The course website | The same steps run in your browser: Week 1 page, **Tue · Lab** tab | Open `week01_databases_sql.html` |

You do the lab **once**, in DB Browser **or** in Jupyter. Both routes are given for every step. The SQL is the same.

## Background recap (from Monday)

- A **table** stores one kind of thing: one row (a **record**, an *observation* in econometrics) per borrower, or per loan.
- A **primary key** is a column whose value is different on every row and never empty, such as `loan_id`. It is how the database tells rows apart.
- A **foreign key** is a column that points to the primary key of another table. `loans.borrower_id` points to `borrowers.borrower_id`, so every loan must belong to a borrower who exists.
- A **CHECK** rule is a condition every row must pass, such as `amount > 0`.
- A **transaction** groups several changes so that **all of them happen or none of them do**.
- `GROUP BY` makes one group per value (one per state) and an **aggregate** (`COUNT`, `AVG`, `SUM`) turns each group into one number.
- A **JOIN** puts two tables side by side by matching a key.

The units: `amount` is in **₹ thousand** (150 means ₹1.5 lakh), `rate` is the interest rate in **% a year**, `income_lakh` is annual income in **₹ lakh**.

## The plan for the hour

| Minutes | Part | What you do |
| --- | --- | --- |
| 00–05 | 1 Your empty database | Open DB Browser, make `loans.db` (or open Jupyter) |
| 05–17 | 2 Create the tables | Steps 1–3 |
| 17–25 | 3 Insert the data | Steps 4–6 |
| 25–33 | 4 Try to break the rules | Steps 7–10: predict, then run |
| 33–43 | 5 First queries | Steps 11–13 |
| 43–55 | 6 Average loan size by state | Steps 14–16 |
| 55–60 | 7 Change one thing, save | Step 17, Write Changes, hand-in checklist |

Work in **pairs**: one types, one checks against this manual. Swap after each part.

## Part 1 · Your empty database (5 min)

### Route A: DB Browser for SQLite (lab PCs)

1. Open **DB Browser for SQLite** from the Start menu.
2. Click **New Database** on the toolbar (or **File → New Database**, or **Ctrl+N**).
3. In the Save dialog, go to your own folder (for example `Documents\week01`), type the file name `loans.db` and click **Save**.
4. A window called **Edit table definition** opens. Click **Cancel**: you will create the tables with SQL instead.
5. Click the **Edit Pragmas** tab, make sure **Foreign Keys** is ticked, and click **Save** if you changed it. (This switches on the foreign-key rule. It is ticked by default.)
6. Click the **Execute SQL** tab. You type every step into the big editor box at the top.
7. To run what is in the editor, click **Execute all** (the ▶ play button above the editor), or press **Ctrl+Return** (or **F5**).
8. The small pane at the bottom shows the message. `Execution finished without errors.` means it worked. A `SELECT` shows its result as a grid between the editor and the message pane.

Tip: clear the editor (Ctrl+A, then Delete) before you paste the next step, so you do not run old steps again.

### Route B: Python in Jupyter

Open Jupyter Notebook, make a new notebook in your `week01` folder, and run this in the first cell:

```python
import sqlite3
import pandas as pd

# isolation_level=None: Python does not start transactions on its own; our BEGIN/COMMIT do it
con = sqlite3.connect("loans.db", isolation_level=None)
con.execute("PRAGMA foreign_keys = ON")       # SQLite checks foreign keys only when this is ON

def run(sql):                                 # for CREATE and INSERT steps
    con.executescript(sql)
    print("Done.")

def show(sql):                                # for SELECT steps: the answer as a table
    return pd.read_sql_query(sql, con)
```

Python makes `loans.db` in the notebook's folder. In every step below, a DB Browser user pastes the SQL into Execute SQL; a Jupyter user puts the same SQL inside `run("""…""")` or `show("""…""")` as shown.

**Checkpoint 1.** Where on your computer is `loans.db`? Write the full folder path.

## Part 2 · Create the tables (12 min)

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

Jupyter: `run("""` + the SQL above + `""")`

What to look for: DB Browser shows `Execution finished without errors.` Click the **Database Structure** tab: `borrowers` is listed with six columns. Go back to **Execute SQL** for the next step.

Each column has a **type**: `TEXT` (words), `INTEGER` (whole numbers) or `REAL` (numbers with decimals).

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

`--` starts a **comment**: SQLite ignores the rest of the line. `REFERENCES borrowers(borrower_id)` makes `borrower_id` a foreign key.

### Step 3 · Create states

```sql
CREATE TABLE states(
  state  TEXT PRIMARY KEY,
  region TEXT NOT NULL);
```

A small **lookup table**: which region each state is in.

**Checkpoint 2.** Why is `borrower_id` a better primary key than `name`?

**Checkpoint 3.** Which column links `loans` to `borrowers`, and what does `REFERENCES` promise?

**Checkpoint 4.** Give one economic variable that you would store as `TEXT`, one as `INTEGER` and one as `REAL`.

## Part 3 · Insert the data (8 min)

**Do not type the 38 rows.** Copy each block below from this manual's PDF, or from the matching Step box in the website's Tue tab, and paste it. (The same rows are in the course file `data/week01_society.sql`, and the website's **Copy the full script for DB Browser** button copies Steps 1–6 in one go.) Paste one step at a time so you see each table fill, and read the rows as you paste: who borrows, how much, for what.

### Step 4 · Insert the 12 borrowers

```sql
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
```

Text goes in **single quotes**; numbers do not. The values go in the same order as the columns in Step 1.

### Step 5 · Insert the 16 loans

```sql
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
```

### Step 6 · Insert the 10 states

```sql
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

Now save: in DB Browser click **Write Changes** (toolbar, or **Ctrl+S**). Until you do, the rows exist only in DB Browser's memory. (Jupyter saves to `loans.db` straight away.)

Check the counts with one query:

```sql
SELECT (SELECT COUNT(*) FROM borrowers) AS borrowers,
       (SELECT COUNT(*) FROM loans)     AS loans,
       (SELECT COUNT(*) FROM states)    AS states;
```

Jupyter: `show("""…""")`. You can also open the **Browse Data** tab in DB Browser and pick each table from the **Table** list.

If DB Browser says `cannot start a transaction within a transaction`: DB Browser already wraps each run in its own transaction. Delete the `BEGIN;` and `COMMIT;` lines and run again; **Write Changes** then plays the part of `COMMIT`.

**Checkpoint 5.** Why must the borrowers go in before the loans?

**Checkpoint 6.** What does `BEGIN … COMMIT` protect you from if one row has a typo?

**Checkpoint 7.** How many rows does your database hold now, in all three tables together?

## Part 4 · Try to break the rules (8 min)

For each insert, **write your prediction first** (Accepted or Rejected, and which rule), then run it **on its own**. If it is rejected, copy SQLite's message.

### Step 7 · Reuse loan ID L101

```sql
INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');
```

### Step 8 · A loan for borrower B99

```sql
INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');
```

### Step 9 · A negative amount

```sql
INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');
```

### Step 10 · Pooja's first loan

```sql
INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');
```

In Jupyter, wrap each test so an error does not stop the notebook:

```python
try:
    con.execute("INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');")
    print("Accepted")
except sqlite3.Error as e:
    print("Rejected:", e)
```

| Step | My prediction | What SQLite did | SQLite's message |
| --- | --- | --- | --- |
| 7 |  |  |  |
| 8 |  |  |  |
| 9 |  |  |  |
| 10 |  |  |  |

**Important:** if Step 10 is accepted, your loans table now has one more loan. **Keep it.** Every later step in this lab uses the database *with* Pooja's loan. Click **Write Changes**.

**Checkpoint 8.** In economic terms, why does a lender want the database to refuse a loan for a borrower who does not exist?

## Part 5 · First queries (10 min)

### Step 11 · See every borrower

```sql
SELECT * FROM borrowers;
```

Jupyter: `show("SELECT * FROM borrowers;")`. `*` means "all columns".

### Step 12 · Filter and sort

```sql
SELECT name, state, income_lakh
FROM borrowers
WHERE income_lakh > 6
ORDER BY income_lakh DESC;
```

`WHERE` keeps only the rows that pass the condition. `ORDER BY … DESC` sorts from highest to lowest.

### Step 13 · Your turn: borrowers over 40

Write a query that returns the **name and age** of borrowers **older than 40**, **oldest first**. Start from Step 12 and change three things: the columns, the condition and the sort column.

**Checkpoint 9.** How many borrowers earn more than ₹6 lakh a year, and who earns the most?

**Checkpoint 10.** In Step 13, what would change if you left out `ORDER BY`?

## Part 6 · GROUP BY and the manager's question (12 min)

### Step 14 · Loans per purpose

```sql
SELECT purpose, COUNT(*) AS n_loans
FROM loans
GROUP BY purpose;
```

`AS n_loans` gives the result column a readable name.

### Step 15 · Your turn: average income by state

Write a query that returns each **state** and the **average `income_lakh`** of its borrowers. Hint: it looks like Step 14, on the `borrowers` table, with `AVG(…)` in place of `COUNT(*)`.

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

`loans l` gives the table a short name (an **alias**), so `l.amount` means "amount from loans". The state is in `borrowers` and the amount is in `loans`, so the query **joins** them on `borrower_id`. Wednesday's lab is all about joins; today, run it and read the answer.

**Checkpoint 11.** In Step 14, how many Education loans are there? Look at Step 5's list: why is the number not what you see there?

**Checkpoint 12.** Which state has the highest average loan? Does that mean borrowers in that state borrow the most? Use the `n_loans` column in your answer.

**Checkpoint 13.** Rajasthan appears in Step 16. Would it have appeared if you had run Step 16 before Step 10? Why?

## Part 7 · Change one thing, then save (5 min)

### Step 17 · Change one thing

Copy the Step 16 query and change it in **one** way. Pick one:

- (a) keep only Active loans: add `WHERE l.status = 'Active'` on a new line **before** `GROUP BY`;
- (b) use `MAX` instead of `AVG` (and change the column name and the `ORDER BY` to match);
- (c) group by purpose instead of state: replace `b.state` with `l.purpose` in the `SELECT` and the `GROUP BY`.

Run it and write one line: **what changed, and why?**

**Checkpoint 14.** With change (a), which states disappear from the table, and why?

### Save and hand in

1. DB Browser: click **Write Changes**. Then in **Execute SQL**, click the **Save SQL file** button (the disk icon above the editor) and save your steps as `week01_lab1.sql`. Jupyter: save the notebook; `loans.db` is already saved.
2. To keep a query result: in DB Browser, click the **Save the results view** button below the result grid and choose **Export to CSV**. Open the CSV in LibreOffice Calc.
3. Push `loans.db` and `week01_lab1.sql` (or your notebook) to your GitHub lab portfolio, folder `week01/`.
4. Write your one line from Step 17 in your reflection log.

## If something goes wrong

| You see | It means | Do this |
| --- | --- | --- |
| `table borrowers already exists` | You ran a CREATE step twice | Nothing to fix: go on to the next step |
| `UNIQUE constraint failed: borrowers.borrower_id` during Step 4 | The borrowers are already in | Go on; do not run Step 4 again |
| `FOREIGN KEY constraint failed` during Step 5 | Borrowers are missing | Run Step 4 first, then Step 5 |
| `no such table: loan` | A spelling mistake in a table name | The table is `loans` |
| B99's loan is **accepted** | Foreign keys are switched off | DB Browser: Edit Pragmas tab, tick Foreign Keys, Save. Jupyter: run `con.execute("PRAGMA foreign_keys = ON")`. Then delete the bad row: `DELETE FROM loans WHERE loan_id = 'L117';` |
| You want to start again | | DB Browser: Close Database without saving, delete `loans.db`, start Part 1 again. Jupyter: `con.close()`, delete `loans.db`, rerun from the first cell |
