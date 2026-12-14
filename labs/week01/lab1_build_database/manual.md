# Build the loan database (MySQL)

Week 1 · Tuesday · Lab L1 (guided) · 60 minutes · Deccan Teaching Credit Society (fictional data) · MySQL 8

## Aim

You will build a small loan database for the **Deccan Teaching Credit Society** from nothing: one database, three linked tables, 38 rows of data, rules that refuse bad data, and the first queries a manager would ask. At the end you answer the manager's question: **what is the average loan size in each state?**

You do the whole lab in **MySQL 8**, the database system used by most websites and by many banks' and government departments' reporting systems. You work in **MySQL Workbench** on the lab PCs (Route A), or **in the browser on DB Fiddle** (Route B) at home or if Workbench is not available. Wednesday's lab continues in the same database.

Every technical word is explained in plain language the first time it appears (in *italics after the word*), and again in the **Glossary** at the end. If a word stops you, look it up there before you ask.

All names, states and amounts in this lab are **fictional** and for teaching only.

## Learning outcomes

By the end of this lab you can:

1. Create a database and a table with column **data types**, a **primary key**, a **foreign key**, `NOT NULL` and `CHECK` rules.
2. Insert rows inside a **transaction** (`START TRANSACTION … COMMIT`) and explain why the order of inserts matters.
3. Read MySQL's error messages (with their error codes) and say which rule a bad row broke.
4. Write `SELECT … WHERE … ORDER BY` queries and a `GROUP BY` summary.
5. Run a two-table `JOIN` to answer an economic question, and read the answer with care (small groups).

## Words you need before you start

You met these on Monday. Read them once now; the Glossary has the full list.

| Word | What it means here |
| --- | --- |
| **Database** | An organised store of related tables. Today you make one called `week01`. In MySQL a database is also called a **schema**. |
| **Table** | A grid of data about one kind of thing: `borrowers`, `loans` or `states`. |
| **Row** (record) | One line of a table: one borrower or one loan. In econometrics, an *observation*. |
| **Column** (field) | One kind of information every row has, such as `amount`. In econometrics, a *variable*. |
| **MySQL** | A free, widely used *database management system (DBMS)*: the program that stores the tables and answers your questions. "MySQL 8" means version 8. |
| **SQL** | *Structured Query Language*, the language you type to talk to the DBMS. Said "S-Q-L" or "sequel". |
| **Statement** | One complete SQL instruction, such as `CREATE TABLE …` or `INSERT …`. It ends with a **semicolon** `;`. A statement that asks a question (`SELECT …`) is a **query**. |
| **Data type** | The kind of value a column may hold: text, whole number, decimal number. |
| **Primary key** | A column whose value is different on every row and never empty, such as `loan_id`. It is how MySQL tells rows apart. |
| **Foreign key** | A column that points to the primary key of another table. `loans.borrower_id` points to `borrowers.borrower_id`, so every loan must belong to a borrower who exists. |
| **Constraint** | A rule a table enforces on every row: primary key, foreign key, `NOT NULL`, `CHECK`. A row that breaks one is **refused**. |
| **Transaction** | A group of changes that are saved **all together, or not at all**. |

## Tools you need (all free)

| Tool | What it is for | How to get it |
| --- | --- | --- |
| **MySQL Workbench** (Route A, lab PCs) | The free desktop program from the makers of MySQL. You type SQL in a query tab and see the result in a grid. Your database **stays** on the PC after you close it | Installed on the lab PCs with MySQL Server 8. At home: MySQL Installer for Windows (dev.mysql.com/downloads), "Developer Default" |
| **DB Fiddle** (Route B, any browser) | A free website that runs a real MySQL 8 server for you. No installation, no sign-in | **www.db-fiddle.com**, set **Database: MySQL v8** (see Part 1) |
| **The course website** (Route C) | Week 1 page, **Tue · Lab** tab: the same steps with a **Run** button, for checking | Open `week01_databases_sql.html`. Its boxes run a small practice engine inside your browser (not a full MySQL server); it accepts the MySQL code of this lab, gives the same rows, and shows MySQL's messages with their error codes |
| **LibreOffice Calc** (optional) | Opening a result you export as CSV | libreoffice.org |

**Terms in this table.** A **server** is *a program that waits for requests and answers them*; the MySQL server is the part that holds the data. A **client** is *the program you type into* (Workbench, or the DB Fiddle page); it sends your SQL to the server and shows the reply.

You do the lab **once**, on **one** route. The SQL is the same on both. Where the two differ, the step has a line that starts with **Workbench:** or **DB Fiddle:**.

## Background recap (from Monday)

- A **table** stores one kind of thing: one row per borrower, or per loan.
- A **primary key** tells rows apart; a **foreign key** links a row to a row of another table.
- A **CHECK** rule is a condition every row must pass, such as `amount > 0`.
- A **transaction** groups several changes so that **all of them happen or none of them do**.
- `GROUP BY` makes one group per value (one per state) and an **aggregate** (`COUNT`, `AVG`, `SUM`, `MAX`) turns each group into one number.
- A **JOIN** puts two tables side by side by matching a key.

The units: `amount` is in **₹ thousand** (150 means ₹1.5 lakh), `rate` is the interest rate in **% a year**, `income_lakh` is annual income in **₹ lakh**.

## The plan for the hour

| Minutes | Part | What you do |
| --- | --- | --- |
| 00–05 | 1 Your empty database | Open Workbench (or DB Fiddle), create the database `week01` |
| 05–17 | 2 Create the tables | Steps 1–3 |
| 17–25 | 3 Insert the data | Steps 4–6 |
| 25–33 | 4 Try to break the rules | Steps 7–10: predict, then run |
| 33–43 | 5 First queries | Steps 11–13 |
| 43–55 | 6 Average loan size by state | Steps 14–16 |
| 55–60 | 7 Change one thing, save | Step 17, save your script (DB Fiddle: **Save** and copy the link), hand in |

Work in **pairs**: one types, one checks against this manual. Swap after each part.

## Part 1 · Your empty database (5 min)

### Route A · MySQL Workbench (lab PCs)

![The MySQL Workbench window: where to type, how to run, where the answers and errors appear](img/pic_twb.png)

*Picture 1. The four parts of the Workbench window you use today. (A drawing, not a screenshot: the colours and the connection name on your PC may differ.)*

1. Open **MySQL Workbench** from the Start menu. On the home screen, click the connection tile (on the lab PCs it is usually **Local instance MySQL80**). Type the password the lab in-charge gives you. A **connection** is *the link between Workbench (the client) and the MySQL server.* A query tab opens.
2. Type these two lines in the query tab, one under the other: `CREATE DATABASE week01;` and `USE week01;`
3. Click the **lightning bolt** button above the editor (**Execute the selected portion of the script or everything**, or press **Ctrl+Shift+Enter**). With nothing selected, it runs every statement in the tab, top to bottom.
4. The **Output** panel at the bottom shows one line per statement with a **green tick**, such as `CREATE DATABASE week01  1 row(s) affected`.
5. In the **Navigator** on the left, under **SCHEMAS**, click the small **refresh** arrows. `week01` appears. Double-click it: its name turns **bold**. Bold means it is the *default schema*: every table you name in this tab is inside `week01`.

`CREATE DATABASE week01;` makes an **empty database** called `week01`. `USE week01;` means "from now on, every table I name is inside `week01`".

**How you work in Workbench for the rest of the lab.** Keep **one** query tab. Type (or paste) each new step **below** the previous one, so the tab becomes your whole lab script. To run **only the new step**, select its lines with the mouse and press **Ctrl+Shift+Enter** (the lightning bolt runs only what is selected). To run **one statement**, put the cursor anywhere in it and press **Ctrl+Enter** (the lightning bolt with a cursor). A query's answer appears in the **Result Grid**; every statement also gets a line in the **Output** panel.

**Workbench saves every change straight away.** Workbench is in *autocommit* mode: each statement is saved to the database as soon as it runs. There is no "Save database" button, and your tables are still there tomorrow. (Your **script**, the text in the tab, is separate; you save it with **File → Save Script** in Part 7.)

If the Output panel shows a **red circle** and `Error Code: 1007. Can't create database 'week01'; database exists`, someone already made `week01` on this PC (perhaps another class). Ask the lab in-charge before you delete anything; if they agree, run `DROP DATABASE week01;` (this **deletes** that database and all its tables) and then run the two lines again.

### Route B · DB Fiddle (in the browser)

![How you build the database on DB Fiddle: each step goes below the previous one in the Schema SQL box](img/pic_tdf.png)

*Picture 2. On DB Fiddle the left box keeps all the building steps; the right box holds today's question; every Run rebuilds the database from the left box.*

1. Open **www.db-fiddle.com** in Chrome, Edge or Firefox. Close any pop-up box (the small ✕ in its corner).
2. Click **Database:** at the top left and choose **MySQL v8** in the list (it may say *MySQL v9* at first; this lab was tested on **v8**). The top bar must now say **Database: MySQL v8**.
3. You see two boxes. The left one, **Schema SQL**, is for the statements that **build** the database (CREATE and INSERT). *Schema* means *the structure of a database: its tables and columns*. The right one, **Query SQL**, is for the **question** you are asking now (SELECT, or one test INSERT).
4. Type the two lines `CREATE DATABASE week01;` and `USE week01;` into the **Schema SQL** box. In the **Query SQL** box type `SELECT DATABASE();` and click **Run** (top bar), or press **Ctrl+Enter**. The **Results** panel below shows `week01`: you are inside your new database.

**The one rule to remember: every Run starts again from nothing.** DB Fiddle does not remember earlier runs. Each time you press Run it builds the database from the whole **Schema SQL** box, top to bottom, and then runs the **Query SQL** box. So in this lab:

- you **add** each building step (Steps 1–6) **below** the previous ones in the Schema SQL box, and never delete them;
- you **replace** the Query SQL box with each new question (Steps 7–17).

When something is wrong, DB Fiddle shows a red **Query Error** box with MySQL's message, and **only** that message: the other results of that run are hidden. Fix the problem (or delete the test statement) and press Run again.

![A refused insert on DB Fiddle: the red Query Error box shows MySQL's message. This is Step 8.](img/mysql_error.png)

Tip: keep this manual and DB Fiddle side by side, or on two screens. Copy each code block from the manual's PDF and paste it into the right box.

### Route C · The course website

The **Tue · Lab** tab has a box for each step with a **Run** button. Use it to check your answer, or if neither Workbench nor DB Fiddle works. It starts with the database already created.

**Checkpoint 1.** Workbench: after Part 1, where do you see that `week01` exists, and how do you know it is the default schema? DB Fiddle: where does your database live, and what happens to it when you press Run again?

## Part 2 · Create the tables (12 min)

![CREATE TABLE is a blueprint: a name, then one line per column with its data type and its rules](img/pic_t1.png)

*Picture 3. How to read a CREATE TABLE statement: the table's name, then one line per column, each with a data type and, if needed, a rule.*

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

Each column has a **data type**:

| Data type | It holds | Example |
| --- | --- | --- |
| `VARCHAR(40)` | text (*variable-length characters*) of up to 40 characters | `'Asha Patil'` |
| `INT` | a whole number (*integer*) | `34` |
| `DECIMAL(4,1)` | an exact decimal number with up to 4 digits, 1 of them after the point | `12.0`, `4.8` |

And the rules: `PRIMARY KEY` (*different on every row, never empty*), `NOT NULL` (*a value must be given*), `CHECK (age >= 18)` (*every row must pass this test*). `--` starts a **comment**: MySQL ignores the rest of the line.

**Workbench:** paste it below Part 1's two lines, select it, press **Ctrl+Shift+Enter**. Then, on a new line, type `DESCRIBE borrowers;` and press **Ctrl+Enter**. The Result Grid lists the six columns with their types; the `Key` column shows `PRI` next to `borrower_id`. Refresh **SCHEMAS** and open `week01 → Tables`: `borrowers` is there.

**DB Fiddle:** paste it into the **Schema SQL** box **below** `USE week01;` (leave an empty line). Put `DESCRIBE borrowers;` in the Query SQL box and press **Run**: six rows, one per column.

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

The last line makes `borrower_id` a **foreign key**: MySQL will refuse any loan whose `borrower_id` is not already in `borrowers`. `CHECK (status IN (…))` allows only those three words.

![Two guards at the door of the loans table: the primary key and the foreign key](img/pic_t2.png)

*Picture 4. Every new loan passes two guards. The primary key guard checks that the `loan_id` is new; the foreign key guard checks that the `borrower_id` exists in `borrowers`.*

**Why a separate `FOREIGN KEY` line?** You may see books write the rule inside the column line: `borrower_id VARCHAR(5) NOT NULL REFERENCES borrowers(borrower_id),`. **MySQL 8 reads that and ignores it**, with no warning. We tested it: with that version, a loan for a borrower who does not exist was **accepted**. Always write the foreign key on its own line, as above; it works in every version of MySQL and in other database systems too.

![The trap: MySQL 8 ignores REFERENCES written inside a column line](img/pic_t3.png)

*Picture 5. The same rule written two ways. Only the separate `FOREIGN KEY` line is enforced by MySQL 8.*

**Workbench:** paste below Step 1, select, **Ctrl+Shift+Enter**. Then `DESCRIBE loans;` with **Ctrl+Enter**: `borrower_id` now shows `MUL` in the `Key` column (*multiple*: many loans may have the same borrower).

**DB Fiddle:** paste it into the Schema SQL box below Step 1. Query SQL: `DESCRIBE loans;`, **Run**.

### Step 3 · Create states

```sql
CREATE TABLE states(
  state  VARCHAR(30) PRIMARY KEY,
  region VARCHAR(20) NOT NULL);
```

A small **lookup table**: which region each state is in.

To list your tables, run `SHOW TABLES;` (Workbench: **Ctrl+Enter**; DB Fiddle: in the Query SQL box). You should see `borrowers`, `loans` and `states`.

**Look inside (optional, 1 minute).** MySQL gives every rule a name. You will see these names in error messages in Part 4. Run:

```sql
SELECT constraint_name, constraint_type, table_name
FROM information_schema.table_constraints
WHERE table_schema = 'week01'
ORDER BY table_name, constraint_type, constraint_name;
```

`information_schema` is *MySQL's own catalogue of every database, table and rule*. Note the names it gives: `loans_chk_1` is the first CHECK rule of `loans` (`amount > 0`), `loans_ibfk_1` is the first foreign key of `loans` (*ibfk* = InnoDB foreign key; InnoDB is MySQL's storage engine).

**Checkpoint 2.** Why is `borrower_id` a better primary key than `name`?

**Checkpoint 3.** Which column links `loans` to `borrowers`, and which line of Step 2 makes the link a rule?

**Checkpoint 4.** Give one economic variable that you would store as `VARCHAR`, one as `INT` and one as `DECIMAL`.

## Part 3 · Insert the data (8 min)

**Do not type the 38 rows.** Copy each block below from this manual's PDF, or from the matching Step box in the website's Tue tab, and paste it. (The same rows are in the course file `data/week01_society_mysql.sql`.) Paste one step at a time so you see each table fill, and read the rows as you paste: who borrows, how much, for what.

**Workbench:** paste each step below the previous one, select it, **Ctrl+Shift+Enter**. Each `INSERT` line gets `1 row(s) affected` in the Output panel. After each step, run the count query (just after Step 6) with **Ctrl+Enter**.

**DB Fiddle:** paste Steps 4, 5 and 6, one at a time, at the **bottom of the Schema SQL box**. After each one, put the count query in the Query SQL box and press **Run**. There is no save button for the database: the Schema SQL box *is* your saved work.

You should see 12 / 0 / 0 after Step 4, then 12 / 16 / 0, then 12 / 16 / 10.

### Step 4 · Insert the 12 borrowers

```sql
START TRANSACTION;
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

Text goes in **single quotes**; numbers do not. The values go in the same order as the columns in Step 1. `START TRANSACTION;` opens a transaction; `COMMIT;` saves all twelve rows together.

### Step 5 · Insert the 16 loans

```sql
START TRANSACTION;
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

MSME means *micro, small and medium enterprises*: loans for a small business.

### Step 6 · Insert the 10 states

```sql
START TRANSACTION;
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

Check the counts with one query:

```sql
SELECT (SELECT COUNT(*) FROM borrowers) AS borrowers,
       (SELECT COUNT(*) FROM loans)     AS loans,
       (SELECT COUNT(*) FROM states)    AS states;
```

Each `(SELECT COUNT(*) FROM …)` is a small query inside the big one (a *subquery*); `AS borrowers` names the result column. Workbench: you can also right-click a table under **SCHEMAS → week01 → Tables** and choose **Select Rows – Limit 1000** to see its rows.

![A transaction: all the rows are saved together at COMMIT, or none are saved](img/pic_t4.png)

*Picture 6. A transaction is all or nothing. The rows wait inside the transaction; `COMMIT` saves them together; `ROLLBACK` throws them all away.*

**See all-or-nothing for yourself (optional, 2 minutes).** `ROLLBACK` is the opposite of `COMMIT`: it *cancels every change since START TRANSACTION*. Run these five statements together (Workbench: select all five, **Ctrl+Shift+Enter**; DB Fiddle: Query SQL box):

```sql
START TRANSACTION;
INSERT INTO loans VALUES('L120','B03',100,'MSME',10.0,'Active');
SELECT COUNT(*) AS loans_inside FROM loans;
ROLLBACK;
SELECT COUNT(*) AS loans_after_rollback FROM loans;
```

Inside the transaction the count is one higher; after `ROLLBACK` the test loan is gone.

**Checkpoint 5.** Why must the borrowers go in before the loans?

**Checkpoint 6.** What does `START TRANSACTION … COMMIT` protect you from if one row has a typo?

**Checkpoint 7.** How many rows does your database hold now, in all three tables together?

## Part 4 · Try to break the rules (8 min)

For each insert, **write your prediction first** (Accepted or Rejected, and which rule), then run it **on its own**. If it is rejected, copy MySQL's message.

**Workbench:** paste each test on its own line, put the cursor in it and press **Ctrl+Enter**. A refused row gives a **red circle** in the Output panel with `Error Code: NNNN.` and the message. Nothing is added. An accepted row gives a green tick and `1 row(s) affected`, and **stays** in the database.

**DB Fiddle:** put each test, alone, in the **Query SQL** box (replace what was there) and press **Run**. A refused row gives a red **Query Error** box with MySQL's message (DB Fiddle does not show the error code). Because every Run starts again from the Schema SQL box, a test row in the Query SQL box is **forgotten at the next Run**.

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

| Step | My prediction | What MySQL did | Error code and message |
| --- | --- | --- | --- |
| 7 |  |  |  |
| 8 |  |  |  |
| 9 |  |  |  |
| 10 |  |  |  |

**How to read a MySQL error message.** It names the rule. `for key 'loans.PRIMARY'` is the primary key of `loans`; `CONSTRAINT 'loans_ibfk_1' FOREIGN KEY …` is the foreign key you wrote in Step 2; `Check constraint 'loans_chk_1'` is the first CHECK rule of `loans`. (The *Look inside* query in Step 3 lists them all.)

**Important:** if Step 10 is accepted, your loans table now has one more loan. **Keep it.** Every later step in this lab uses the database *with* Pooja's loan.

- **Workbench:** nothing to do; the row is saved. Check with the count query: 12 / **17** / 10.
- **DB Fiddle:** this is the one place where DB Fiddle needs an extra move. Pooja's loan is in the Query SQL box, so the next Run would forget it. **Cut** the line from the Query SQL box and **paste it at the very bottom of the Schema SQL box**. Check with the count query: it must now say 12 / **17** / 10.

**Checkpoint 8.** In economic terms, why does a lender want the database to refuse a loan for a borrower who does not exist?

## Part 5 · First queries (10 min)

From here on, every step is a question. **Workbench:** type it below the others and press **Ctrl+Enter** with the cursor in it. **DB Fiddle:** replace the Query SQL box and press **Run**.

### Step 11 · See every borrower

```sql
SELECT * FROM borrowers;
```

`*` means "all columns".

### Step 12 · Filter and sort

```sql
SELECT name, state, income_lakh
FROM borrowers
WHERE income_lakh > 6
ORDER BY income_lakh DESC;
```

`WHERE` keeps only the rows that pass the condition. `ORDER BY … DESC` sorts from highest to lowest (*descending*; `ASC`, *ascending*, is the default).

### Step 13 · Your turn: borrowers over 40

Write a query that returns the **name and age** of borrowers **older than 40**, **oldest first**. Start from Step 12 and change three things: the columns, the condition and the sort column.

**Checkpoint 9.** How many borrowers earn more than ₹6 lakh a year, and who earns the most?

**Checkpoint 10.** In Step 13, what would change if you left out `ORDER BY`?

## Part 6 · GROUP BY and the manager's question (12 min)

### Step 14 · Loans per purpose

```sql
SELECT purpose, COUNT(*) AS n_loans
FROM loans
GROUP BY purpose
ORDER BY purpose;
```

`GROUP BY purpose` makes one group per purpose; `COUNT(*)` counts the rows in each group. `AS n_loans` gives the result column a readable name (an *alias*); without it, the column is called `COUNT(*)`. MySQL may list groups in any order, so `ORDER BY purpose` sorts them A to Z.

### Step 15 · Your turn: average income by state

Write a query that returns each **state** and the **average `income_lakh`** of its borrowers. Hint: it looks like Step 14, on the `borrowers` table, with `AVG(…)` in place of `COUNT(*)`, and `ORDER BY state`.

The average of a `DECIMAL(4,1)` column comes back with extra decimal places: Workbench shows `5.45000` for Maharashtra, DB Fiddle shows `5.45`. The number is the same. `ROUND(AVG(income_lakh), 2)` shows 2 decimals.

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

`loans l` gives the table a short name (an **alias**), so `l.amount` means "amount from loans". The state is in `borrowers` and the amount is in `loans`, so the query **joins** them on `borrower_id`. `ROUND(…, 1)` keeps one decimal. `ORDER BY avg_loan_k DESC, b.state` sorts by the average, and breaks ties A to Z. Wednesday's lab is all about joins; today, run it and read the answer.

![DB Fiddle with Database: MySQL v8: the database built in the Schema SQL box (left), Step 16 in the Query SQL box (right) and the answer under Results](img/mysql_result.png)

**Checkpoint 11.** In Step 14, how many Education loans are there? Look at Step 5's list: why is the number not what you see there?

**Checkpoint 12.** Which state has the highest average loan? Does that mean borrowers in that state borrow the most? Use the `n_loans` column in your answer.

**Checkpoint 13.** Rajasthan appears in Step 16. Would it have appeared if you had run Step 16 before Step 10? Why?

## Part 7 · Change one thing, then save (5 min)

### Step 17 · Change one thing

Copy the Step 16 query and change it in **one** way. Pick one:

- (a) keep only Active loans: add `WHERE l.status = 'Active'` on a new line **before** `GROUP BY`;
- (b) use `MAX` instead of `AVG` (drop the `ROUND`, and change the column name and the `ORDER BY` to match);
- (c) group by purpose instead of state: replace `b.state` with `l.purpose` everywhere (`SELECT`, `GROUP BY` and `ORDER BY`).

Run it and write one line: **what changed, and why?**

**Checkpoint 14.** With change (a), which states disappear from the table, and why?

### Save and hand in

**Workbench:**

1. Your query tab holds the whole lab. Click **File → Save Script As…**, go to your own folder (for example `Documents\week01`) and save it as `week01_lab1.sql`. (A *script* is *a text file of SQL statements*.)
2. To keep a result: run the query, then in the Result Grid's toolbar click **Export** (the disk icon, *Export recordset to an external file*), choose **CSV**, and save it. Open it in LibreOffice Calc.
3. Push `week01_lab1.sql` to your GitHub lab portfolio, folder `week01/`, and write your one line from Step 17 in your reflection log.
4. Leave the `week01` database on the PC: Wednesday's lab uses it.

**DB Fiddle:**

1. Put your Step 17 query in the Query SQL box and press **Run** once more.
2. Click **Save** in the top bar. The address in your browser's address bar changes to a link for your fiddle. **Copy that link**: anyone who opens it sees your Schema SQL and your query and can press Run. That link is what you hand in. Do not put real personal data in a fiddle: a saved fiddle can be opened by anyone with the link.
3. Also copy both boxes into one text file, `week01_lab1.sql` (Schema SQL first, then your Step 11–17 queries), so you have your own copy.
4. To keep a result table: click **Copy as Markdown** (top right of the Results panel) and paste it into your notes.
5. Push `week01_lab1.sql` to your GitHub lab portfolio, folder `week01/`, and put the fiddle link in your reflection log with your one line from Step 17.

## If something goes wrong

Every message below was produced by **MySQL 8.4** on DB Fiddle while testing this lab. Workbench shows the same text after `Error Code: NNNN.`; the code is given in the first column.

| Code · MySQL says | It means | Do this |
| --- | --- | --- |
| **1062** `Duplicate entry 'L101' for key 'loans.PRIMARY'` | That primary key value is already used | Expected in Step 7. Elsewhere: you ran an INSERT step twice; the rows are already in. Go on |
| **1452** `Cannot add or update a child row: a foreign key constraint fails (… loans_ibfk_1 …)` | The loan points to a borrower who does not exist | Expected in Step 8. During Step 5: the borrowers are missing; run Step 4 first, then Step 5 |
| **3819** `Check constraint 'loans_chk_1' is violated.` | A `CHECK` rule failed (`loans_chk_1` is `amount > 0`) | Expected in Step 9 |
| **3819** `Check constraint 'loans_chk_2' is violated.` | A status other than Active, Repaid, Default (for example `'Closed'`) | Use one of the three words |
| **3819** `Check constraint 'borrowers_chk_1' is violated.` | A borrower younger than 18 | The age rule from Step 1 |
| **1050** `Table 'borrowers' already exists` | You ran a CREATE TABLE step twice | Nothing to fix: go on. DB Fiddle: delete the second copy from the Schema SQL box |
| **1007** `Can't create database 'week01'; database exists` | `CREATE DATABASE` ran twice, or another class made `week01` | Workbench: just run `USE week01;` and go on (or see Part 1). DB Fiddle: keep only one `CREATE DATABASE` line |
| **1046** `No database selected` (Workbench) | Workbench does not know which database to use | Double-click `week01` under SCHEMAS, or run `USE week01;` |
| **1146** `Table 'week01.loan' doesn't exist` | A spelling mistake in a table name | The table is `loans` |
| **1170** `BLOB/TEXT column 'borrower_id' used in key specification without a key length` | You used the type `TEXT` for a key column (as some books and websites do) | Use `VARCHAR(5)` for keys |
| **1140** `In aggregated query without GROUP BY, expression #1 of SELECT list contains nonaggregated column 'week01.borrowers.state' …` | `SELECT state, AVG(…)` without `GROUP BY state` | Add `GROUP BY state` |
| **1064** `You have an error in your SQL syntax; … near 'SELECT name FROM borrowers' at line 2` | A `;` is missing at the end of the statement before | End every statement with `;` |
| No error, but a column called `state` full of names | A missing comma: `SELECT name state` means "show `name` and call it `state`" | Write `SELECT name, state` |
| No error with `WHERE status = "Default"` | MySQL accepts double quotes for text; most other databases do not | Use single quotes for text: `'Default'` |
| Workbench: an error in the middle of Step 4, 5 or 6, and the script stopped | One line has a typo; Workbench stops at the error, **before** `COMMIT`, so the step is not saved yet | Run `ROLLBACK;` (throws away the lines of this step that went in), fix the line, run the whole step again |
| B99's loan is **accepted** in Step 8 | The foreign key was written inside the column line (the trap in Step 2), so MySQL ignored it | Run `DELETE FROM loans WHERE loan_id = 'L117';` then `ALTER TABLE loans ADD FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id);` |
| DB Fiddle: your earlier results vanished | Every Run starts again from the Schema SQL box | Keep all building steps in the Schema SQL box; only questions go in Query SQL |
| DB Fiddle: Step 10's loan is gone (count says 16) | Pooja's loan was only in the Query SQL box | Move it to the bottom of the Schema SQL box (Part 4) |
| Workbench: the connection tile asks for a password you do not have, or says it cannot connect | The MySQL server is not running, or the password is different on this PC | Ask the lab in-charge; meanwhile use DB Fiddle (Route B) |
| You want to start again | | Workbench: `DROP DATABASE week01;` (deletes the database and everything in it), then Part 1 again, or run the course file `data/week01_society_mysql.sql` to rebuild Steps 1–6 at once. DB Fiddle: reload the page and start Part 1 again |
| DB Fiddle is stuck or nothing happens on Run | A pop-up or the network | Close pop-ups, wait 10 seconds, press Run again; if it still fails, use the course website's Tue tab |

## Glossary

| Word | Meaning | Example in this lab |
| --- | --- | --- |
| **Aggregate** | A function that turns many values into one | `COUNT(*)`, `AVG(amount)`, `MAX(amount)` |
| **Alias** | A short or readable name given with `AS` (or just a space) | `COUNT(*) AS n_loans`, `loans l` |
| **Autocommit** | Workbench's default: every statement is saved as soon as it runs | Each INSERT is saved at once |
| **CHECK** | A rule every row must pass | `CHECK (amount > 0)` |
| **Client** | The program you type into, which sends SQL to the server | MySQL Workbench, the DB Fiddle page |
| **Column** | One kind of information every row has | `amount` |
| **Comment** | Text after `--` that MySQL ignores | `-- Rs thousand` |
| **COMMIT** | Save every change of the transaction | Last line of Steps 4–6 |
| **Connection** | The link between Workbench and the MySQL server | "Local instance MySQL80" |
| **Constraint** | A rule a table enforces; MySQL names each one | `loans_chk_1`, `loans_ibfk_1`, `PRIMARY` |
| **Database** (schema) | An organised store of related tables | `week01` |
| **Data type** | The kind of value a column holds | `VARCHAR(40)`, `INT`, `DECIMAL(4,1)` |
| **DBMS** | Database management system: the program that stores the tables and answers queries | MySQL 8 |
| **DECIMAL(p,s)** | An exact number with up to p digits, s of them after the point | `DECIMAL(4,1)` holds `12.0` |
| **Default schema** | The database Workbench uses when you name a table; shown in bold | `week01` |
| **DESCRIBE** | Show a table's columns, types and keys | `DESCRIBE loans;` |
| **Error code** | The number MySQL gives each kind of error; Workbench shows it | 1062 = duplicate entry |
| **Foreign key** | A column that must match the primary key of another table | `loans.borrower_id` |
| **GROUP BY** | Make one group per value, so an aggregate gives one number per group | `GROUP BY b.state` |
| **information_schema** | MySQL's own catalogue of databases, tables and rules | `information_schema.table_constraints` |
| **INSERT** | Add a row | `INSERT INTO loans VALUES(…);` |
| **INT** | A whole number | `amount` |
| **JOIN … ON** | Put rows of two tables side by side where the ON condition matches | `JOIN borrowers b ON l.borrower_id = b.borrower_id` |
| **NOT NULL** | A value must be given | `name VARCHAR(40) NOT NULL` |
| **NULL** | No value: unknown or missing (not zero) | An empty `occupation` |
| **ORDER BY** | Sort the result; `DESC` = highest first | `ORDER BY income_lakh DESC` |
| **Primary key** | A column that is different on every row and never empty | `loan_id` |
| **Query** | A statement that asks a question and returns a result | `SELECT * FROM loans;` |
| **Result Grid** | The table of answers in Workbench | Under the query tab |
| **ROLLBACK** | Cancel every change since `START TRANSACTION` | The optional test in Part 3 |
| **ROUND(x, n)** | Round x to n decimal places | `ROUND(AVG(l.amount), 1)` |
| **Row** (record) | One line of a table | One loan |
| **Script** | A text file of SQL statements, run one after another | `week01_lab1.sql` |
| **Server** | The program that holds the data and answers the client | The MySQL server |
| **START TRANSACTION** | Open a transaction | First line of Steps 4–6 |
| **Statement** | One complete SQL instruction, ending with `;` | `CREATE TABLE states(…);` |
| **Subquery** | A query inside another query, in brackets | `(SELECT COUNT(*) FROM loans)` |
| **Transaction** | A group of changes saved all together or not at all | Steps 4–6 |
| **USE** | Choose the database the next statements work in | `USE week01;` |
| **VARCHAR(n)** | Text of up to n characters | `name VARCHAR(40)` |
| **WHERE** | Keep only the rows that pass a condition | `WHERE income_lakh > 6` |

## Appendix · Steps 1–6 in one script

The course file `data/week01_society_mysql.sql` holds Steps 1–6 (without Pooja's loan). Use it if you fall behind: Workbench, **File → Open SQL Script…** and the lightning bolt; DB Fiddle, paste it all into the Schema SQL box. It starts with `CREATE DATABASE IF NOT EXISTS week01;` (*make it only if it is not there yet*) and `DROP TABLE IF EXISTS loans, borrowers, states;` (*delete old copies of the tables*), so it can be run again safely; it also **deletes** any rows you added yourself, such as Pooja's loan, so run Step 10 again afterwards. Wednesday's lab starts from the same file.
