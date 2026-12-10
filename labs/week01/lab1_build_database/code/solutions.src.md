# Lab report: build the loan database (MySQL)

Week 1 · Tuesday · Lab L1 (guided) · Solutions with real output · Deccan Teaching Credit Society (fictional data) · MySQL 8

## About this report

This is the **solution manual** for the Tuesday lab. Every step of the lab manual was run, in order, on **MySQL 8.4** (server version 8.4.8) on **www.db-fiddle.com** with **Database: MySQL v8**, in December 2026. The tables and messages below are the **real replies** of that server, copied by a script and checked against the page, not typed by hand. MySQL Workbench on the lab PCs talks to the same MySQL 8 server software, so it gives the same rows and the same messages; where Workbench *shows* something differently (error codes, decimals), the report says so.

**How the runs were set up.** DB Fiddle rebuilds the database on every Run, so each run had the building steps done so far in the Schema SQL box (Part 1's `CREATE DATABASE week01; USE week01;`, then Steps 1–6, and from Step 10 on also Pooja's loan L119) and only the step being tested in the Query SQL box. That gives exactly the database a Workbench student has at the same point.

**Run order matters.** Step 10 adds Pooja Sharma's loan L119 (₹75 thousand, Education). From Step 10 on, the loans table has **17 loans**, not 16, and every result in Parts 5 to 7 includes Pooja's loan. If you skipped Step 10, some of your numbers will differ: the report points out where.

The SQL for Steps 1–6 in one file is `data/week01_society_mysql.sql`. The runs are listed in `labs/week01/dbfiddle/make_runs_tue_mysql.py` and their replies are in `labs/week01/dbfiddle/results_tue_mysql.txt`.

**Pictures.** The drawings in this report (Pictures 1–6) are still frames of the animations on the course website's **Tue · Lab** tab, where they play step by step.

All names, places and amounts are **fictional**.

## Part 1 · Your empty database

```sql
CREATE DATABASE week01;
USE week01;
```

Checked with `SELECT DATABASE() AS current_database;` (DATABASE() *returns the name of the database now in use*):

{{M:t_p1}}

In Workbench the Output panel shows `CREATE DATABASE week01  1 row(s) affected` and `USE week01  0 row(s) affected`, each with a green tick.

**Checkpoint 1.** **Workbench:** in the Navigator, under **SCHEMAS** (after clicking refresh), `week01` is listed; its name in **bold** shows it is the default schema. The database lives in the MySQL server's data folder on that PC and **stays** there after you close Workbench: you come back to it on Wednesday. **DB Fiddle:** the database lives on DB Fiddle's server only while one Run lasts. Each new Run throws it away and builds it again from the Schema SQL box, so your real work is the **text in the two boxes** (and the link from **Save**).

## Part 2 · Create the tables (Steps 1–3)

![How to read CREATE TABLE](img/pic_t1.png)

*Picture 1. CREATE TABLE is a blueprint: a name, then one line per column with its data type and its rules.*

### Step 1 · Create borrowers

```sql
CREATE TABLE borrowers(
  borrower_id VARCHAR(5)   PRIMARY KEY,
  name        VARCHAR(40)  NOT NULL,
  state       VARCHAR(30)  NOT NULL,
  age         INT          CHECK (age >= 18),
  income_lakh DECIMAL(4,1),                          -- annual income, Rs lakh
  occupation  VARCHAR(40));
```

<!--web:create-0-->

A `CREATE TABLE` returns no rows; Workbench shows `0 row(s) affected` with a green tick. `DESCRIBE borrowers;` (*show the columns of a table*) and `SELECT * FROM borrowers;` then give:

{{M:t_s1}}

How to read the `DESCRIBE` result, column by column:

- `Field` is the column name and `Type` its data type: `varchar(5)` is text of up to 5 characters, `int` a whole number, `decimal(4,1)` an exact number with one decimal.
- `Null = NO` means a value **must** be given. `borrower_id` is `NO` although we did not write `NOT NULL`: a primary key is never allowed to be empty, so MySQL adds it.
- `Key = PRI` marks the **primary key**.
- `Default = NULL`: if you leave a column out, it is empty. `Extra` is blank (no automatic numbering).

The `CHECK (age >= 18)` rule is not shown by `DESCRIBE`; it is stored with the table and tested on every insert (see *Look inside* below). The `SELECT` shows the six headings and **0 rows**: the table exists and is empty.

**For an economist:** the table is a dataset with one row per borrower (one **observation** per unit). The data types say what kind of variable each column is: categorical (`VARCHAR`), count (`INT`) or continuous (`DECIMAL`).

<!--/web-->

### Step 2 · Create loans, linked to borrowers

```sql
CREATE TABLE loans(
  loan_id     VARCHAR(5)   PRIMARY KEY,
  borrower_id VARCHAR(5)   NOT NULL,
  amount      INT          NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     VARCHAR(20),
  rate        DECIMAL(4,1),                               -- % a year
  status      VARCHAR(10)  CHECK (status IN ('Active','Repaid','Default')),
  FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id));
```

<!--web:create-1-->

No rows are returned. `DESCRIBE loans;` gives:

{{M:t_s2}}

`borrower_id` shows `Key = MUL` (*multiple*): it is a **foreign key**, and many loans may share one borrower. The last line of the statement, `FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)`, means every value must already exist in `borrowers`. Rules guard the data: `NOT NULL` on `borrower_id` and `amount`, `CHECK (amount > 0)`, and a list of the only three statuses allowed. A loan book with a status like `'Closed?'` or a negative amount would break every later count and average.

**The trap: `REFERENCES` inside the column line.** Many books (and SQLite or PostgreSQL code) write the foreign key inside the column line: `borrower_id VARCHAR(5) NOT NULL REFERENCES borrowers(borrower_id),`. We built `loans` that way, with no separate `FOREIGN KEY` line, and tried Step 8's loan for borrower B99:

{{M:t_trap}}

The loan for a borrower who does not exist was **accepted**, with no warning. MySQL 8 reads `REFERENCES` inside a column line and **ignores** it. With the separate `FOREIGN KEY` line (the manual's version) the same insert is refused (Step 8). Always write the separate line.

<!--/web-->

![Two guards at the door of loans](img/pic_t2.png)

*Picture 2. Every new loan passes two guards: the primary key (is this `loan_id` new?) and the foreign key (does this `borrower_id` exist?).*

![The REFERENCES trap](img/pic_t3.png)

*Picture 3. The same rule written two ways; MySQL 8 enforces only the separate `FOREIGN KEY` line.*

### Step 3 · Create states

```sql
CREATE TABLE states(
  state  VARCHAR(30) PRIMARY KEY,
  region VARCHAR(20) NOT NULL);
```

<!--web:create-2-->

No rows are returned. `SHOW TABLES;` lists the three tables of `week01`:

{{M:t_s3}}

`states` is a **lookup table**: the region is stored once per state, not typed again on every borrower. This is the "one fact in one place" idea from Monday.

**Look inside** (optional query in the manual): the rules MySQL stored, with the names it gave them:

{{M:t_constraints}}

Every table has a `PRIMARY` key. `borrowers_chk_1` is `age >= 18`; `loans_chk_1` is `amount > 0`; `loans_chk_2` is the status list; `loans_ibfk_1` is the foreign key (*ibfk* = InnoDB foreign key; InnoDB is the part of MySQL that stores the tables). These names appear in the error messages of Part 4.

<!--/web-->

**Checkpoint 2.** Two members can share a name (two "Asha Patil"s), people change names, and names get typed differently ("Asha Patil", "Asha  Patil"). `borrower_id` is assigned by the society, is different for every member and never changes, so it identifies a row safely.

**Checkpoint 3.** `loans.borrower_id`. The line `FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)` makes it a rule: every loan must point to a borrower who exists. (Written inside the column line, MySQL 8 would ignore it: see the trap above.)

**Checkpoint 4.** Many answers are right. `VARCHAR`: state, gender, sector of employment. `INT`: age in years, household size, number of loans. `DECIMAL`: income in lakh, interest rate, consumption per head.

## Part 3 · Insert the data (Steps 4–6)

### Step 4 · Insert the 12 borrowers

The 12 `INSERT` lines of the manual, between `START TRANSACTION;` and `COMMIT;`.

<!--web:insert-0-->

No rows are returned; in Workbench each INSERT line shows `1 row(s) affected`. Row counts afterwards (the count query of the manual):

{{M:t_s4}}

`START TRANSACTION` opens a **transaction** and `COMMIT` saves all of its changes together. Until `COMMIT`, the new rows are not saved; `ROLLBACK` instead would throw them all away.

<!--/web-->

### Step 5 · Insert the 16 loans

<!--web:insert-1-->

Row counts afterwards:

{{M:t_s5}}

This works only because Step 4 came first: each loan's `borrower_id` (B01 to B11) already exists, so the foreign key is satisfied.

<!--/web-->

### Step 6 · Insert the 10 states

<!--web:insert-2-->

Row counts afterwards:

{{M:t_s6}}

12 + 16 + 10 = **38 rows** in three tables. In Workbench they are already saved on the PC (autocommit, and the `COMMIT` lines). On DB Fiddle they are rebuilt from the Schema SQL box on every Run.

<!--/web-->

![A transaction: all or nothing](img/pic_t4.png)

*Picture 4. The rows wait inside the transaction; `COMMIT` saves them together; `ROLLBACK` throws them all away.*

**The ROLLBACK test** (optional in the manual), run on the 16-loan database:

{{M:t_rollback}}

Inside the transaction the count is 17; after `ROLLBACK` it is back to 16. The test loan L120 was never saved.

**Checkpoint 5.** Each loan's `borrower_id` must point to an existing borrower. If the loans go in first, every loan breaks the foreign key and MySQL refuses it with error 1452 (see *Common errors*).

**Checkpoint 6.** From a **half-loaded** table that you cannot easily undo. The rows of a transaction are saved only at `COMMIT`, together. If one line has a typo, MySQL refuses that one line; in Workbench the script stops at the error, before `COMMIT`, so nothing is saved yet, and `ROLLBACK;` throws away the lines that did go in. You fix the typo and run the whole step again, and the table never holds 11 loans out of 16. (One MySQL detail: a refused line does **not** cancel the transaction by itself, as it would in PostgreSQL. You decide: `ROLLBACK` to start the step again, or fix the line and `COMMIT`.)

**Checkpoint 7.** 38 rows: 12 borrowers, 16 loans and 10 states.

## Part 4 · Try to break the rules (Steps 7–10)

Each insert was run on its own, on the 38-row database. Here is what MySQL did, and its exact message. Workbench shows the same message after the **error code** given in each step; DB Fiddle shows it in a red Query Error box, without the code.

### Step 7 · Reuse loan ID L101

```sql
INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');
```

<!--web:break-0-->

**Rejected** (Workbench: `Error Code: 1062`).

{{M:t_s7}}

**Why:** `loan_id` is the **primary key**, and a primary key must be unique. L101 already belongs to Asha Patil's farm loan. *Duplicate entry* names the value that clashed; `for key 'loans.PRIMARY'` names the rule: the primary key of `loans`. Nothing is added. **For an economist:** two loans with the same ID would make one loan count twice in totals and let a repayment be booked against the wrong loan.

<!--/web-->

### Step 8 · A loan for borrower B99

```sql
INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');
```

<!--web:break-1-->

**Rejected** (Workbench: `Error Code: 1452`).

{{M:t_s8}}

**Why:** there is no borrower B99, so the loan would point to nobody. The **foreign key** refuses an "orphan" loan. Read the message from the inside: a *child row* is a row of the table that points (`loans`); the *parent* is the table pointed to (`borrowers`). `CONSTRAINT loans_ibfk_1` is the rule's name and `FOREIGN KEY (borrower_id) REFERENCES borrowers (borrower_id)` repeats the line you wrote in Step 2. **For an economist:** a loan with no borrower is money that cannot be collected or traced: exactly the kind of "ghost" record that hides bad lending in audits.

<!--/web-->

### Step 9 · A negative amount

```sql
INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');
```

<!--web:break-2-->

**Rejected** (Workbench: `Error Code: 3819`).

{{M:t_s9}}

**Why:** the rule `CHECK (amount > 0)` fails for −20. MySQL names the rule, not the condition: `loans_chk_1` is the first CHECK rule of `loans` (the *Look inside* query in Step 3 lists them). **For an economist:** one negative loan would pull down the average loan size and total lending without anyone noticing.

<!--/web-->

### Step 10 · Pooja's first loan

```sql
INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');
```

<!--web:break-3-->

**Accepted** (Workbench: a green tick and `1 row(s) affected`). The insert, followed by `SELECT * FROM loans WHERE borrower_id = 'B12';`:

{{M:t_s10}}

**Why:** every rule passes. L119 is a new ID, B12 (Pooja Sharma) exists, 75 is positive and `'Active'` is an allowed status. Pooja had no loan before; now she has one, so **Rajasthan** will appear in today's state averages and the Education group now has three loans. With the loan kept (Workbench: already saved; DB Fiddle: moved to the bottom of the Schema SQL box), the count query gives:

{{M:t_s10b}}

**Every later step uses the 17-loan table.**

<!--/web-->

![The four tests at the door of loans](img/pic_t5.png)

*Picture 5. The four tests of Part 4: three rows refused by three different rules, one accepted.*

| Step | What MySQL did | Error code | Rule that refused it |
| --- | --- | --- | --- |
| 7 | Rejected | 1062 | primary key `loans.PRIMARY` |
| 8 | Rejected | 1452 | foreign key `loans_ibfk_1` |
| 9 | Rejected | 3819 | check `loans_chk_1` (`amount > 0`) |
| 10 | Accepted | none | all rules pass |

**Checkpoint 8.** A loan must be collectable from a real person. Refusing loans for unknown borrowers keeps the loan book honest: totals, default rates and provisions (money set aside for bad loans) are all computed per borrower. Ghost loans are also a classic route for fraud, so the rule is a control, not just tidiness.

## Part 5 · First queries (Steps 11–13)

### Step 11 · See every borrower

```sql
SELECT * FROM borrowers;
```

<!--web:select-0-->

{{M:t_s11}}

All 12 rows and all 6 columns. `SELECT *` is good for a first look; in real work, name the columns you need. `DECIMAL(4,1)` values keep their one decimal, so Gurpreet Singh's income is `12.0`. Pooja's new loan did not change this table: loans and borrowers are separate tables.

<!--/web-->

### Step 12 · Filter and sort

```sql
SELECT name, state, income_lakh
FROM borrowers
WHERE income_lakh > 6
ORDER BY income_lakh DESC;
```

<!--web:select-1-->

{{M:t_s12}}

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

{{M:t_s13}}

Four borrowers are older than 40. On the website, **Check** compares your rows and their order with this answer, so the `ORDER BY` matters. Column names do not: `SELECT name AS borrower, age` also passes.

<!--/web-->

**Checkpoint 9.** Six borrowers earn more than ₹6 lakh a year. The highest is **Gurpreet Singh** (Punjab), ₹12 lakh.

**Checkpoint 10.** The same four rows come back, but in no guaranteed order. MySQL usually returns them in primary-key order (B03 Meena, B05 Lakshmi, B06 Gurpreet, B10 Kiran), but SQL promises no order without `ORDER BY`, so "oldest first" needs it.

## Part 6 · GROUP BY and the manager's question (Steps 14–16)

### Step 14 · Loans per purpose

```sql
SELECT purpose, COUNT(*) AS n_loans
FROM loans
GROUP BY purpose
ORDER BY purpose;
```

<!--web:group-0-->

{{M:t_s14}}

`GROUP BY purpose` makes one group per purpose and `COUNT(*)` counts the loans in each. The counts add up to 17: the 16 original loans plus Pooja's L119. **Education shows 3, not 2,** because of L119. (On the 16-loan database, as in Wednesday's lab, Education has 2.) Agriculture and MSME are the society's main lines, five loans each.

<!--/web-->

### Step 15 · Your turn: average income by state

One correct query:

```sql
SELECT state, AVG(income_lakh)
FROM borrowers
GROUP BY state
ORDER BY state;
```

<!--web:group-1-->

{{M:t_s15raw}}

One row per state (10 states). Maharashtra's 5.45 is the average of Asha (4.8) and Imran (6.1); Uttar Pradesh's 4.6 is the average of Suresh (4.2) and Fatima (5.0). The other states have one borrower each, so their "average" is just that person's income. Without a name, the column is headed `AVG(income_lakh)`. **Workbench** shows more decimal places, such as `5.45000` and `12.00000`: MySQL gives the average of a `DECIMAL(4,1)` column 4 extra decimals. The number is the same. The tidy version, `SELECT state, ROUND(AVG(income_lakh), 2) AS avg_income_lakh … `:

{{M:t_s15}}

<!--/web-->

### Step 16 · The manager's question: average loan size by state

```sql
SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC, b.state;
```

<!--web:group-2-->

{{M:t_s16}}

![Average loan size by state, with the number of loans](outputs/avg_loan_by_state.png)

The `JOIN` attaches each loan to its borrower's row, so every loan now knows its state. `GROUP BY b.state` then averages the loan amounts within each state. All 10 states appear because Pooja's loan brings in **Rajasthan** (1 loan, ₹75 thousand).

**Reading it as an economist:** Punjab tops the table with ₹650 thousand, but that is **one loan** (Gurpreet Singh's farm loan). Tamil Nadu and Kerala are also single loans. An average of one loan describes a person, not a state. Only Maharashtra (4 loans) and Uttar Pradesh (3) have even a few loans behind them. The averages also mix **purposes**: a state with a housing loan will look "bigger" than a state with only MSME loans. That is why the query shows `n_loans` next to every average, and why the chart writes n on every bar.

<!--/web-->

![Average loan by state, with n](img/pic_t6.png)

*Picture 6. The JOIN gives every loan its state; GROUP BY makes one group per state; AVG and COUNT give one row per group. The tallest bar rests on a single loan.*

**Checkpoint 11.** Three. Step 5 inserted two Education loans (L114 and L115), and Step 10 added Pooja's L119, also Education.

**Checkpoint 12.** Punjab, ₹650 thousand. It does **not** mean Punjab's borrowers borrow the most: `n_loans = 1`, so the average is one farmer's loan. To compare states you would need many loans per state, the same mix of purposes, and borrowers' incomes.

**Checkpoint 13.** No. Before Step 10 Pooja had no loan, so the `JOIN` found no loan for the only Rajasthan borrower and the state would not appear: the table would have 9 rows. A `JOIN` keeps only rows that match on both sides.

## Part 7 · Change one thing (Step 17)

The manual offers three changes. All three were run on the 17-loan database.

<!--web:change-0-->

**(a) Active loans only:** add `WHERE l.status = 'Active'` before `GROUP BY`.

{{M:t_s17a}}

Three states disappear: **Punjab** (its only loan, L108, is Repaid), **Bihar** and **West Bengal** (their only loans are in Default). Gujarat moves to the top with ₹520 thousand because its smaller loan (L113, ₹140 thousand) is Repaid, leaving only the housing loan. `WHERE` filters rows **before** grouping, so a state with no active loan has no rows left to group.

**(b) MAX instead of AVG:** `MAX(l.amount) AS max_loan_k`, ordered by `max_loan_k`.

{{M:t_s17b}}

The largest single loan in each state. `MAX` of an `INT` column is a whole number, so no decimals. Gujarat's biggest loan (520) is far above its average (330), and Uttar Pradesh moves above Maharashtra: UP's largest loan is ₹300 thousand, Maharashtra's is ₹260 thousand. The maximum shows the biggest single exposure in each state, which matters to a lender worried about one large default.

**(c) Group by purpose:** replace `b.state` with `l.purpose` everywhere.

{{M:t_s17c}}

Housing loans are the largest on average and MSME loans the smallest, which is what you expect: a house costs more than a tailoring machine. **Education averages 178.3, not 230,** because Pooja's small ₹75 thousand loan is now in that group: (350 + 110 + 75) / 3 = 178.3. On Wednesday's 16-loan database the Education average is 230.

<!--/web-->

**Checkpoint 14.** Punjab, Bihar and West Bengal. Each has only one loan and none of them is Active (Punjab's is Repaid; Bihar's and West Bengal's are in Default), so after the `WHERE` filter those states have no rows to group.

## Common errors (real output)

Each mistake below was made on its own run, so it never touched the lab database. The Workbench error code is given with each one.

**1. Loans before borrowers** (Step 5 run when Step 4 had not been run). The count query afterwards (error 1452):

{{M:t_e_order}}

All 16 loans were refused, one by one, by the foreign key (B01, B02, … did not exist yet). Load the borrowers first, then run Step 5 again.

**2. A CREATE TABLE run twice** (error 1050):

{{M:t_e_twice}}

Harmless: the first table is there with its rows; go on. On DB Fiddle, delete the second copy from the Schema SQL box.

**3. CREATE DATABASE run twice** (error 1007):

{{M:t_e_dbtwice}}

Harmless: the database is there. Run `USE week01;` and go on. (The course script uses `CREATE DATABASE IF NOT EXISTS week01;`, which skips the step when the database exists.)

**4. A `TEXT` key, copied from SQLite code** (`CREATE TABLE t(borrower_id TEXT PRIMARY KEY);`, error 1170):

{{M:t_e_textkey}}

MySQL's `TEXT` type can be very long, and MySQL will not build a key on it without a length. Keys are short codes: use `VARCHAR(5)`.

**5. A status that is not on the list** (`'Closed'`, error 3819):

{{M:t_e_status}}

**6. A borrower under 18** (age 16, error 3819):

{{M:t_e_age}}

**7. A misspelt table name** (`SELECT * FROM loan;`, error 1146):

{{M:t_e_typo}}

MySQL writes the full name `week01.loan`: database, dot, table.

**8. Text in double quotes** (`WHERE status = "Default"`): no error.

{{M:t_e_dquote}}

MySQL accepts double quotes around text, so this works here. Most other databases (PostgreSQL, Oracle, SQL Server) read `"Default"` as a column name and refuse the query. Use single quotes for text and your SQL works everywhere.

**9. An aggregate without GROUP BY** (`SELECT state, AVG(income_lakh) AS avg_income_lakh FROM borrowers;`, error 1140):

{{M:t_e_nogroup}}

`state` is not inside an aggregate and not in a `GROUP BY`, so MySQL does not know which state to show next to one average of all 12 borrowers. It **refuses** rather than guess. (`only_full_group_by` is the MySQL setting that makes it refuse; it is on by default in MySQL 8. Older MySQL versions, and SQLite, return a misleading row instead.) Fix: add `GROUP BY state`.

**10. A missing semicolon** between two queries (error 1064):

{{M:t_e_semicolon}}

MySQL read both lines as one statement and stopped at the second `SELECT`: `near '…'` quotes where it got lost, and `line 2` says where.

**11. A missing comma** (`SELECT name state FROM borrowers WHERE age > 50;`): no error, a wrong-looking result.

{{M:t_e_comma}}

Without the comma, `state` became an **alias** for `name`: one column, headed `state`, holding a name. A silent mistake: always look at the headings.

**12. The REFERENCES trap** (foreign key written inside the column line): see Step 2. The orphan loan is accepted with no error. Fix: `DELETE FROM loans WHERE loan_id = 'L117';` and add the rule with `ALTER TABLE loans ADD FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id);`.

## Workbench, DB Fiddle and the website: what looks different

- **Messages.** Workbench's Output panel shows a red circle, then `Error Code: 1062. Duplicate entry 'L101' for key 'loans.PRIMARY'`. DB Fiddle shows the same text in a red **Query Error** box, without the code, and hides the other results of that run. The website shows MySQL's message for Steps 7–9.
- **Decimals.** An average of a `DECIMAL(4,1)` column: Workbench `5.45000`, DB Fiddle `5.45`. `ROUND(…, 2)` gives `5.45` on both.
- **Saving.** Workbench saves every statement at once (autocommit); your **script** is saved separately with File → Save Script. DB Fiddle keeps nothing between Runs; your work is the text in the boxes and the link from **Save**.
- **Row order.** Without `ORDER BY`, the order of rows (and of groups) is not promised. Every query in this report that needs an order has `ORDER BY`.
- **The website** runs a small database engine (SQLite) inside your browser. It accepts this lab's MySQL code (it skips `CREATE DATABASE` and `USE`, and treats `START TRANSACTION` like SQLite's `BEGIN`), and gives the same rows for Steps 11–17. **Start again with an empty database** wipes it.
