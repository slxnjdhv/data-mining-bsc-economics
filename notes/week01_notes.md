# Week 1 notes: databases and SQL

Data Mining · B.Sc. Economics · Module 1, Data foundations · CO1: retrieve and aggregate economic data with SQL

These notes cover all three sessions of Week 1: the Monday lecture and the Tuesday and Wednesday labs. Both labs run in **MySQL 8** (in MySQL Workbench on the lab PCs, or on DB Fiddle in the browser); section 8.7 lists what MySQL does its own way. Every example uses one small fictional dataset, the Deccan Teaching Credit Society, with 12 borrowers, 16 loans and 10 states. Each query in these notes was run on that data, and the output shown is the real output.

## 1. Why economists need databases

### 1.1 From spreadsheets to databases

A spreadsheet is a grid that one person edits. It works well for a small table that one person owns. It starts to fail when data grows, when several people edit it, or when one dataset describes several kinds of thing, such as borrowers and their loans.

Economists now work mostly with data that sits in databases: bank loan books, GST returns, UPI transactions, NSS and PLFS survey files, the RBI's Database on Indian Economy, and company financials from Prowess or CMIE. To use that data you must be able to ask a database questions. The language for that is **SQL** (Structured Query Language).

A warning from economics itself: in 2013, Thomas Herndon, Michael Ash and Robert Pollin found that an influential paper by Carmen Reinhart and Kenneth Rogoff, "Growth in a Time of Debt", had a spreadsheet error. Some countries were left out of an average. The paper had been quoted in debates on austerity. Data kept in a structure that checks itself, and analysis written as code that others can rerun, make such errors easier to catch.

### 1.2 Redundancy and the three anomalies

In a flat loan sheet, every loan row repeats the borrower's name and state:

| loan_id | name | state | amount |
| --- | --- | --- | --- |
| L101 | Asha Patil | Maharashtra | 150 |
| L102 | Asha Patil | Maharashtra | 220 |
| L103 | Ravi Kumar | Bihar | 80 |

Storing the same fact more than once is **redundancy**. It causes three kinds of error, called **anomalies**:

| Anomaly | What happens | Example |
| --- | --- | --- |
| Update anomaly | A change reaches only some copies of a fact | Asha moves to Karnataka; only row L101 is edited, so the sheet now says she lives in two states |
| Delete anomaly | Deleting one fact deletes another you wanted to keep | Ravi's only loan is written off and the row is deleted; the society no longer knows Ravi exists |
| Insert anomaly | You cannot record one fact without inventing another | A new member, Pooja, has no loan yet; she can only be added with a blank or fake loan ID |

### 1.3 The cure: one fact in one place

Split the sheet into two tables. Borrower facts go in `borrowers`, loan facts go in `loans`, and each loan carries the `borrower_id` of the person who took it.

- Asha's state is stored once. Change it once, and both loans see the new value.
- Deleting loan L103 removes one row of `loans`. Ravi stays in `borrowers`.
- Pooja is added to `borrowers` alone. A loan row is added when she borrows.

Designing tables so that each fact is stored once is called **normalisation**. You will meet its formal steps (first, second and third normal form) in later courses. For now, the rule is: **one fact, one place, linked by keys**.

**Economics link.** Survey data has the same shape. In NSS and PLFS files, household facts (district, sector, social group, monthly consumption) repeat on every member's row. A database keeps a households table and a members table, linked by the household ID.

## 2. Databases and database management systems

### 2.1 Definitions

- A **database** is an organised collection of related data.
- A **database management system (DBMS)** is the software that stores the data, checks it, controls who can see it, and answers questions about it. Examples: SQLite, MySQL, PostgreSQL, Oracle, Microsoft SQL Server.
- A **relational database** stores data in linked tables. Almost all business and government databases are relational.

Where you meet them: SQLite runs inside every Android and iPhone app and in many desktop programs. MySQL and PostgreSQL run most websites. Oracle and SQL Server run many core banking systems.

### 2.2 What a DBMS gives that a shared spreadsheet does not

| Need | Shared spreadsheet | DBMS |
| --- | --- | --- |
| Many users at once | Users overwrite each other | Concurrency control keeps edits apart |
| Who sees what | Everyone sees everything | Access rights by user and table |
| Bad data | Any typo is accepted | Rules (constraints) reject it |
| Crashes | A corrupted file loses work | Logs and backups recover it |
| Large data | Slows down past a few lakh rows | Handles billions of rows with indexes |
| Questions | Manual filters and formulas | SQL queries that anyone can rerun |

### 2.3 Transactions and ACID

A **transaction** is a group of changes that must happen together. A bank transfer debits one account and credits another. If the system fails between the two steps, money would vanish. A DBMS guarantees four properties, known as ACID:

| Property | Meaning | Transfer example |
| --- | --- | --- |
| Atomicity | All the steps happen, or none do | Debit and credit both happen, or neither |
| Consistency | Every rule still holds afterwards | Balances never break a rule such as "no negative balance" |
| Isolation | Transactions running at the same time do not see each other's half-done work | Two transfers from one account do not both spend the same money |
| Durability | Once committed, a change survives a crash | A confirmed transfer stays done after a power cut |

In MySQL a transaction is written between `START TRANSACTION;` and `COMMIT;` (SQLite and PostgreSQL also accept `BEGIN;`). `ROLLBACK;` cancels every change since the start. The Tuesday lab uses this to insert all 16 loans at once.

### 2.4 How a query is processed

1. **Application.** A loan officer's screen, a Python notebook or MySQL Workbench sends SQL text to the DBMS.
2. **Parser.** Checks the grammar and that every table and column exists.
3. **Optimiser.** Chooses a plan, for example whether to read every row or use an index.
4. **Executor.** Runs the plan: reads rows, applies filters, joins and groups.
5. **Storage manager.** Reads and writes pages on disk and keeps the transaction log.

SQL is **declarative**: you state what result you want, and the DBMS decides how to get it. Writing `WHERE state = 'Maharashtra'` does not say how to search; the optimiser decides.

### 2.5 The three-schema architecture

| Level | Describes | Example |
| --- | --- | --- |
| External | What each user or application sees | A loan officer sees names, phones and loan status; an RBI analyst sees state totals only |
| Conceptual | The whole design: tables, columns, keys, rules | `borrowers`, `loans`, `states`, their keys and the rule `amount > 0` |
| Internal | How data is stored | Files, pages, B-tree indexes |

Because the levels are separate, you can add an index (internal) without changing any query, and give a new user a view (external) without changing the tables. This is called **data independence**.

## 3. The relational model

### 3.1 Terms

E. F. Codd, a researcher at IBM, proposed the relational model in 1970. Its vocabulary maps directly onto the language of econometrics.

| Relational term | Everyday term | Econometrics term | In the society's data |
| --- | --- | --- | --- |
| Relation | Table | Dataset | `borrowers` |
| Tuple | Row | Observation | Meena Iyer's row |
| Attribute | Column | Variable | `income_lakh` |
| Domain | Allowed values | Range of a variable | `age`: whole numbers of at least 18 |
| Degree | Number of columns | k | 6 for `borrowers` |
| Cardinality | Number of rows | n | 12 for `borrowers` |
| Primary key | ID column | Unit identifier | `borrower_id` |

### 3.2 Properties of a relation

1. Every row is unique. No two rows are identical.
2. Rows have no order. "The third row" means nothing unless you ask for an order with `ORDER BY`.
3. Columns have unique names, and their order does not matter.
4. Each cell holds one atomic value. A cell containing "98220 11111, 97660 22222" breaks this rule; put phone numbers in their own table with one row per number. This rule is called **first normal form**.

## 4. Keys and constraints

### 4.1 Kinds of key

| Key | Definition | Example |
| --- | --- | --- |
| Superkey | Any set of columns whose values identify every row | (borrower_id, name) |
| Candidate key | A minimal superkey: drop any column and it stops identifying rows | borrower_id |
| Primary key | The candidate key you choose; unique and never NULL | borrower_id in `borrowers`, loan_id in `loans` |
| Composite key | A key made of two or more columns | (state, year) in a state panel |
| Foreign key | A column that must match a primary key in another table | loans.borrower_id → borrowers.borrower_id |
| Surrogate key | An invented ID with no meaning | B01, B02 … |
| Natural key | A real-world identifier | PAN, Aadhaar number, GSTIN |

**Choosing a primary key.** Prefer a short surrogate key that never changes. Names are a poor key: two members can both be called Ravi Kumar. National IDs such as Aadhaar are unique but are sensitive personal data under India's Digital Personal Data Protection Act, 2023. Copying them into every linked table spreads them, so keep them, if they are needed at all, in one protected column. You return to this in Week 14.

**Economics link.** In panel data the unit and the period together identify an observation, so the key is composite: (state, year), (firm, quarter) or (household, survey round). A merge in Stata or pandas on that key is a join on that key.

### 4.2 Constraints

A **constraint** is a rule that the DBMS checks on every insert, update and delete.

| Constraint | Rule | In the society's schema |
| --- | --- | --- |
| PRIMARY KEY | Unique and not NULL | `loan_id TEXT PRIMARY KEY` |
| NOT NULL | A value is required | `name TEXT NOT NULL` |
| UNIQUE | No two rows share the value; NULL is allowed | Could be used for a PAN column |
| CHECK | Every row must pass a condition | `CHECK (amount > 0)`, `CHECK (age >= 18)` |
| FOREIGN KEY | The value must exist in the referenced table | `FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)` |
| DEFAULT | Value used when none is given | `status VARCHAR(10) DEFAULT 'Active'` |

### 4.3 Referential integrity

**Referential integrity** means every foreign key value matches an existing primary key. It blocks two errors:

- an **orphan** row: a loan for borrower B99, who does not exist;
- a **dangling** reference: deleting borrower B01 while loans L101 and L102 still point to her.

When a referenced row is deleted, the foreign key can say what happens:

| Action | Effect when borrower B01 is deleted |
| --- | --- |
| RESTRICT or NO ACTION (default) | The delete is refused while loans point to B01 |
| CASCADE | B01's loans are deleted too |
| SET NULL | The loans stay, with borrower_id set to NULL |

For a loan book, RESTRICT is the safe choice: you should not lose loan history by deleting a person.

**MySQL note.** MySQL 8 always checks foreign keys, but only when the rule is written on its **own line**: `FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)`. Written inside the column line (`borrower_id VARCHAR(5) REFERENCES borrowers(borrower_id)`), MySQL 8 accepts the table and **ignores** the rule: the Tuesday lab report shows an orphan loan for B99 going in. MySQL names each rule (`loans_ibfk_1` for the first foreign key of `loans`), and its error messages use those names. (SQLite, the engine in the website's practice boxes, checks foreign keys only after `PRAGMA foreign_keys = ON;`.)

## 5. The society's database

### 5.1 Schema

The Tuesday lab builds it in MySQL 8:

```sql
CREATE DATABASE week01;
USE week01;

CREATE TABLE borrowers(
  borrower_id VARCHAR(5)   PRIMARY KEY,
  name        VARCHAR(40)  NOT NULL,
  state       VARCHAR(30)  NOT NULL,
  age         INT          CHECK (age >= 18),
  income_lakh DECIMAL(4,1),                          -- annual income, Rs lakh
  occupation  VARCHAR(40));

CREATE TABLE loans(
  loan_id     VARCHAR(5)   PRIMARY KEY,
  borrower_id VARCHAR(5)   NOT NULL,
  amount      INT          NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     VARCHAR(20),
  rate        DECIMAL(4,1),                               -- % a year
  status      VARCHAR(10)  CHECK (status IN ('Active','Repaid','Default')),
  FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id));

CREATE TABLE states(
  state  VARCHAR(30) PRIMARY KEY,
  region VARCHAR(20) NOT NULL);
```

### 5.2 The data

```sql
SELECT *
FROM borrowers;
```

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


```sql
SELECT *
FROM loans;
```

Output (16 rows):

| loan_id | borrower_id | amount | purpose | rate | status |
| --- | --- | --- | --- | --- | --- |
| L101 | B01 | 150 | Agriculture | 7 | Repaid |
| L102 | B01 | 220 | Agriculture | 7.5 | Active |
| L103 | B02 | 80 | MSME | 12.5 | Default |
| L104 | B03 | 400 | Housing | 8.6 | Active |
| L105 | B04 | 260 | MSME | 11 | Active |
| L106 | B04 | 120 | MSME | 11.5 | Repaid |
| L107 | B05 | 180 | Agriculture | 7.2 | Active |
| L108 | B06 | 650 | Agriculture | 6.8 | Repaid |
| L109 | B07 | 60 | MSME | 13 | Default |
| L110 | B08 | 300 | Vehicle | 9.8 | Active |
| L111 | B09 | 90 | MSME | 12 | Active |
| L112 | B10 | 520 | Housing | 8.4 | Active |
| L113 | B10 | 140 | Vehicle | 9.5 | Repaid |
| L114 | B11 | 350 | Education | 9.9 | Active |
| L115 | B08 | 110 | Education | 10.5 | Default |
| L116 | B05 | 95 | Agriculture | 7.4 | Default |


Units: `amount` is in ₹ thousand, so 150 means ₹1.5 lakh. `rate` is % a year. `income_lakh` is annual income in ₹ lakh. All names and figures are fictional.

### 5.3 SQL statement families

| Family | Purpose | Statements |
| --- | --- | --- |
| DDL (data definition) | Create and change structure | CREATE, ALTER, DROP |
| DML (data manipulation) | Add, change and remove rows | INSERT, UPDATE, DELETE |
| DQL (data query) | Ask questions | SELECT |
| TCL (transaction control) | Group changes | START TRANSACTION (or BEGIN), COMMIT, ROLLBACK |

### 5.4 Data types in MySQL

A **data type** says what kind of value a column may hold. The types the labs use:

| MySQL type | Holds | Example column |
| --- | --- | --- |
| `VARCHAR(n)` | Text of up to n characters | `name VARCHAR(40)`, keys such as `loan_id VARCHAR(5)` |
| `INT` | Whole numbers | `age`, `amount` (₹ thousand) |
| `DECIMAL(p,s)` | Exact decimals: up to p digits, s after the point | `income_lakh DECIMAL(4,1)` holds 12.0 |
| `DATE` | A calendar date, written `'2026-12-01'` | a loan's start date (not used in Week 1) |
| `TEXT` | Long text; cannot be a key without a length | comments, addresses |

Use `DECIMAL`, not `FLOAT`, for money and rates: it stores 4.8 exactly. MySQL 8 is **strict**: it refuses a value that does not fit the type (text in an `INT` column, or 12345.6 in a `DECIMAL(4,1)`). SQLite, the engine in the website's practice boxes, is loose: a declared type is only a preference (its *type affinity*), so it would store text in an INTEGER column unless a CHECK forbids it. In either system, add CHECK rules for anything that matters.

## 6. Retrieving rows: SELECT, WHERE and ORDER BY

### 6.1 The skeleton

```sql
SELECT column_list      -- which columns
FROM   table            -- which table
WHERE  condition        -- which rows
ORDER BY column [DESC]  -- in what order
LIMIT  n;               -- how many
```

```sql
SELECT name, state, income_lakh
FROM borrowers
WHERE income_lakh > 6
ORDER BY income_lakh DESC;
```

Output (6 rows):

| name | state | income_lakh |
| --- | --- | --- |
| Gurpreet Singh | Punjab | 12 |
| Kiran Joshi | Gujarat | 10.8 |
| Meena Iyer | Tamil Nadu | 9.5 |
| Deepak Nair | Kerala | 8.6 |
| Lakshmi Reddy | Telangana | 7.4 |
| Imran Shaikh | Maharashtra | 6.1 |


### 6.2 Conditions

| Operator | Meaning | Example |
| --- | --- | --- |
| = , <> | Equal, not equal | `status = 'Default'` |
| > , < , >= , <= | Comparisons | `amount >= 200` |
| BETWEEN a AND b | In a range, both ends included | `rate BETWEEN 8 AND 10` |
| IN (…) | In a list | `purpose IN ('MSME','Vehicle')` |
| LIKE | Text pattern; % is any text, _ is one character | `name LIKE 'A%'` |
| IS NULL, IS NOT NULL | Missing or present | `income_lakh IS NULL` |
| AND, OR, NOT | Combine conditions | `status = 'Active' AND amount > 200` |

Rules that catch beginners:

1. Text goes in **single** quotes: `'Default'`. In standard SQL, double quotes name a column. (MySQL also reads `"Default"` as text, but single quotes work in every database.)
2. In SQLite and PostgreSQL, `=` compares text exactly, so `'default'` does not match `'Default'`. **MySQL** ignores capitals by default (its *collation*, the rule for comparing text, is case-insensitive), so there `'maharashtra'` matches `'Maharashtra'`. Write text exactly as stored either way.
3. AND is evaluated before OR. Use brackets whenever you mix them.
4. NULL means "unknown". `x = NULL` is never true; write `x IS NULL`.

```sql
SELECT loan_id, purpose, amount
FROM loans
WHERE (purpose = 'MSME' OR purpose = 'Vehicle') AND amount > 100
ORDER BY amount DESC;
```

Output (4 rows):

| loan_id | purpose | amount |
| --- | --- | --- |
| L110 | Vehicle | 300 |
| L105 | MSME | 260 |
| L113 | Vehicle | 140 |
| L106 | MSME | 120 |


### 6.3 DISTINCT and LIMIT

`SELECT DISTINCT state FROM borrowers;` lists each state once. `LIMIT 3` after `ORDER BY` keeps the top three, which is how you ask for "the three largest loans".

```sql
SELECT loan_id, borrower_id, amount
FROM loans
ORDER BY amount DESC
LIMIT 3;
```

Output (3 rows):

| loan_id | borrower_id | amount |
| --- | --- | --- |
| L108 | B06 | 650 |
| L112 | B10 | 520 |
| L104 | B03 | 400 |


## 7. Summarising: aggregates, GROUP BY and HAVING

### 7.1 Aggregate functions

| Function | Returns | Treats NULL |
| --- | --- | --- |
| COUNT(*) | Number of rows | Counts every row |
| COUNT(col) | Number of non-NULL values | Skips NULLs |
| SUM(col) | Total | Skips NULLs |
| AVG(col) | Mean | Skips NULLs |
| MIN(col), MAX(col) | Smallest, largest | Skips NULLs |

```sql
SELECT COUNT(*) AS n_loans, SUM(amount) AS total_k, ROUND(AVG(amount), 1) AS avg_k, MAX(amount) AS max_k
FROM loans;
```

Output (1 row):

| n_loans | total_k | avg_k | max_k |
| --- | --- | --- | --- |
| 16 | 3725 | 232.8 | 650 |


### 7.2 GROUP BY

GROUP BY follows **split, apply, combine**: split the rows into groups that share a value, apply an aggregate to each group, and combine the results into one row per group.

```sql
SELECT purpose, COUNT(*) AS n_loans, ROUND(AVG(amount), 1) AS avg_k
FROM loans
GROUP BY purpose
ORDER BY avg_k DESC;
```

Output (5 rows):

| purpose | n_loans | avg_k |
| --- | --- | --- |
| Housing | 2 | 460 |
| Agriculture | 5 | 259 |
| Education | 2 | 230 |
| Vehicle | 2 | 220 |
| MSME | 5 | 122 |


**The grouping rule.** Every column in SELECT must be in GROUP BY or inside an aggregate. `SELECT purpose, loan_id, AVG(amount) … GROUP BY purpose` asks for one loan_id per group, which makes no sense. PostgreSQL refuses it, and so does MySQL 8 (its `ONLY_FULL_GROUP_BY` check: "… contains nonaggregated column …; this is incompatible with sql_mode=only_full_group_by"). SQLite quietly picks one, which is worse because the result looks fine.

**Economics link.** GROUP BY is a pivot table in Excel, `collapse (mean) amount, by(purpose)` in Stata, and `df.groupby("purpose")["amount"].mean()` in pandas.

**Read averages as an economist.** Agriculture's average loan is ₹259 thousand, yet four of its five loans are ₹220 thousand or less. One loan of ₹650 thousand pulls the mean up. Loan sizes are right-skewed, so report the count beside every average and look at the median or the largest values before drawing conclusions.

### 7.3 HAVING

WHERE filters rows before grouping. HAVING filters groups after grouping, so only HAVING can use an aggregate.

```sql
SELECT purpose, ROUND(AVG(amount), 1) AS avg_k
FROM loans
WHERE status <> 'Default'
GROUP BY purpose
HAVING AVG(amount) > 200
ORDER BY avg_k DESC;
```

Output (4 rows):

| purpose | avg_k |
| --- | --- |
| Housing | 460 |
| Education | 350 |
| Agriculture | 300 |
| Vehicle | 220 |


### 7.4 The order in which SQL runs

| Written order | Run order | What happens |
| --- | --- | --- |
| SELECT | 1. FROM | Take the table (or the joined tables) |
| FROM | 2. WHERE | Keep rows that pass the row condition |
| WHERE | 3. GROUP BY | Form groups |
| GROUP BY | 4. HAVING | Keep groups that pass the group condition |
| HAVING | 5. SELECT | Compute output columns and aliases |
| ORDER BY | 6. ORDER BY | Sort; aliases can be used here |

Two consequences: `WHERE AVG(amount) > 200` is an error (SQLite: "misuse of aggregate function"; MySQL: "Invalid use of group function"), and an alias defined in SELECT cannot be used in WHERE.

## 8. Combining tables: joins

### 8.1 Why joins

Normalised data is spread across tables. The state is in `borrowers` and the amount is in `loans`, so "average loan size by state" needs both. A **join** matches rows from two tables on a key.

### 8.2 Kinds of join

| Join | Keeps | Rows in the society's data |
| --- | --- | --- |
| INNER JOIN | Only pairs that match | 16 (every loan has a borrower) |
| LEFT JOIN | Every row of the left table; NULLs where no match | 17 (Pooja appears with NULLs) |
| RIGHT JOIN | Every row of the right table | Same as a LEFT JOIN with the tables swapped |
| FULL OUTER JOIN | Every row of both tables | Rare in analysis |
| CROSS JOIN | Every row paired with every row | 12 × 16 = 192, usually a mistake |

SQLite supports RIGHT and FULL OUTER joins from version 3.39; MySQL has RIGHT JOIN but no FULL OUTER JOIN. Most analysts write every outer join as a LEFT JOIN.

**Watch the ON.** In MySQL a `JOIN` written without `ON` is accepted and behaves as a CROSS JOIN, with no error. On Wednesday's Challenge 12, a missing `ON` after `JOIN states s` gives 160 rows and a total of 37,250 instead of 3,725.

```sql
SELECT l.loan_id, b.name, b.state, l.amount
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.status = 'Default';
```

Output (4 rows):

| loan_id | name | state | amount |
| --- | --- | --- | --- |
| L103 | Ravi Kumar | Bihar | 80 |
| L109 | Anita Das | West Bengal | 60 |
| L115 | Suresh Yadav | Uttar Pradesh | 110 |
| L116 | Lakshmi Reddy | Telangana | 95 |


### 8.3 Finding what is missing: the anti-join

A LEFT JOIN followed by `IS NULL` finds rows with no match. This is how you find borrowers with no loan, or districts missing from a second data source.

```sql
SELECT b.borrower_id, b.name
FROM borrowers b
LEFT JOIN loans l ON l.borrower_id = b.borrower_id
WHERE l.loan_id IS NULL;
```

Output (1 row):

| borrower_id | name |
| --- | --- |
| B12 | Pooja Sharma |


### 8.4 The manager's question: average loan size by state

```sql
SELECT b.state, COUNT(*) AS n_loans, ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC;
```

Output (9 rows):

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
| West Bengal | 1 | 60 |


Read it carefully. Punjab and Tamil Nadu top the table with one loan each, so their averages describe one borrower, not a state. Always show `n_loans` next to an average.

### 8.5 Three tables

```sql
SELECT s.region, COUNT(*) AS n_loans, SUM(l.amount) AS total_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN states s ON s.state = b.state
GROUP BY s.region
ORDER BY total_k DESC;
```

Output (5 rows):

| region | n_loans | total_k |
| --- | --- | --- |
| West | 6 | 1410 |
| South | 4 | 1025 |
| North | 1 | 650 |
| Central | 3 | 500 |
| East | 2 | 140 |


### 8.6 Joins multiply rows

Asha has two loans, so she appears twice in the join of borrowers and loans. Summing a borrower-level variable after the join counts her twice:

```sql
SELECT SUM(b.income_lakh) AS income_after_join
FROM borrowers b
JOIN loans l ON l.borrower_id = b.borrower_id;
```

Output (1 row):

| income_after_join |
| --- |
| 108.8 |


```sql
SELECT SUM(income_lakh) AS true_total_income
FROM borrowers;
```

Output (1 row):

| true_total_income |
| --- |
| 78.1 |


The first figure is wrong for "total income of our borrowers". Aggregate at the right level before joining, or use the table that holds that level.

### 8.7 The Week 1 labs in MySQL 8

Both Week 1 labs run in **MySQL 8**, the free database system behind many websites and reporting systems. On Tuesday you build the `week01` database (Steps 1–17); on Wednesday you query it with joins and HAVING. Two ways to run them:

- **MySQL Workbench** on the lab PCs (first choice). Connect to the local MySQL server, type each step into a query tab, and run it with the lightning bolt (**Ctrl+Shift+Enter**) or one statement with **Ctrl+Enter**. Workbench saves every change at once (*autocommit*), so Tuesday's database is still there on Wednesday. The setup script `week01_society_mysql.sql` (File → Open SQL Script, then the lightning bolt) rebuilds Steps 1–6 at any time.
- **DB Fiddle** (www.db-fiddle.com), **Database: MySQL v8**, at home or as the fallback. The left box (**Schema SQL**) builds the database, the right box (**Query SQL**) asks the question, and every **Run** rebuilds the database from the left box. Nothing to install.

The SQL in sections 6–8 is the same in MySQL, and every count and total is identical. What MySQL does its own way:

| Point | SQLite | MySQL 8 |
| --- | --- | --- |
| `WHERE state = 'maharashtra'` | 0 rows (capitals matter) | 2 rows (capitals ignored) |
| `WHERE status = "Default"` | Read as text by an old quirk, or fails with `no such column` | Works: double quotes are text |
| `JOIN` with no `ON` | Pairs every row with every row | Same: accepted, no error |
| `SELECT purpose, SUM(amount) FROM loans;` (no GROUP BY) | Runs, picks one purpose | Refused: `only_full_group_by` |
| `AVG(amount)` | `259.0` | `259.0000` (a DECIMAL); use `ROUND` |
| Key columns | `TEXT` is fine | Use `VARCHAR(n)` for keys |
| Foreign key | `REFERENCES` beside the column works | Write a separate line: `FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)`; beside the column it is ignored |
| Transaction | `BEGIN; … COMMIT;` | `START TRANSACTION; … COMMIT;`; a refused line does not cancel the transaction: use `ROLLBACK;` |
| Error messages | `UNIQUE constraint failed: loans.loan_id` | `Duplicate entry 'L101' for key 'loans.PRIMARY'` (error 1062) |

Both lab manuals explain every technical word where it first appears and end with a full glossary; the lab reports show MySQL's real output for every step and every error.

## 9. Common errors and how to fix them

In the website's practice boxes (SQLite):

| Message or symptom | Cause | Fix |
| --- | --- | --- |
| `no such table: loan` | Misspelt table name | Check the schema; the table is `loans` |
| `no such column: Default` | Text written in double quotes | Use single quotes: `'Default'` |
| `UNIQUE constraint failed: loans.loan_id` | Primary key value already used | Choose a new ID, or update the existing row |
| `FOREIGN KEY constraint failed` | The referenced borrower does not exist, or the row is still referenced | Insert the borrower first; do not delete referenced rows |
| `CHECK constraint failed` | A value breaks a rule, such as amount ≤ 0 | Correct the value |
| `misuse of aggregate function AVG()` | Aggregate in WHERE | Move the condition to HAVING |
| A query returns 0 rows | Case mismatch, or a stray space in text | Check the exact values with `SELECT DISTINCT col` |
| Far too many rows after a join | Missing or wrong ON condition | Check the ON clause; check the row count |
| Totals too large after a join | Join multiplied rows | Aggregate before joining |

The same mistakes in **MySQL 8** (Tuesday and Wednesday labs), with the error code Workbench shows:

| MySQL message | Cause | Fix |
| --- | --- | --- |
| `Duplicate entry 'L101' for key 'loans.PRIMARY'` (1062) | Primary key value already used | Choose a new ID; if you ran an INSERT step twice, the rows are already in |
| `Cannot add or update a child row: a foreign key constraint fails (… loans_ibfk_1 …)` (1452) | The borrower does not exist (or loans inserted before borrowers) | Insert the borrower first |
| `Check constraint 'loans_chk_1' is violated.` (3819) | A value breaks a CHECK rule, such as amount ≤ 0 | Correct the value |
| `Table 'borrowers' already exists` (1050) | A CREATE TABLE run twice | Harmless: go on |
| `No database selected` (1046) | Workbench does not know which database to use | `USE week01;` or double-click `week01` under SCHEMAS |
| `Table 'week01.loan' doesn't exist` (1146) | Misspelt table name | The table is `loans` |
| `Column 'borrower_id' in field list is ambiguous` (1052) | The column is in both joined tables | Write `l.borrower_id` or `b.borrower_id` |
| `Unknown column 'l.amount' in 'field list'` (1054) | Alias `l` used but never defined | Write `FROM loans l` |
| `Invalid use of group function` (1111) | Aggregate in WHERE | Move the condition to HAVING |
| `… incompatible with sql_mode=only_full_group_by` (1140) | A plain column next to an aggregate, without GROUP BY | Add the column to GROUP BY |
| `You have an error in your SQL syntax; … near '…'` (1064) | Grammar mistake, such as a missing `;` or comma | Look just before the text after "near" |

## 10. Glossary

| Term | Meaning |
| --- | --- |
| Aggregate function | A function that turns many values into one: COUNT, SUM, AVG, MIN, MAX. MySQL calls it a *group function* |
| Alias | A short nickname for a table (`loans l`) or a column (`AS total`), valid inside one query |
| Anti-join | Rows of one table with no match in another: LEFT JOIN, then `WHERE … IS NULL` |
| Anomaly | An error caused by storing a fact more than once (update, delete, insert) |
| Attribute | A column of a relation |
| Candidate key | A minimal set of columns that identifies every row |
| Cardinality | The number of rows in a relation |
| CASE | SQL's "if": `CASE WHEN test THEN a ELSE b END` |
| Collation | The rule for comparing and sorting text; MySQL's default ignores capitals |
| Constraint | A rule the DBMS enforces on the data |
| CROSS JOIN | Every row of one table paired with every row of another (the Cartesian product) |
| Data independence | Changing storage or views without changing queries |
| DBMS | Software that manages a database |
| Degree | The number of columns in a relation |
| Domain | The set of allowed values of an attribute |
| Foreign key | A column that must match a primary key in another table |
| GROUP BY | Split rows into groups that share a value, one result row per group |
| HAVING | A filter on groups, after GROUP BY; it can use aggregates |
| INNER JOIN | Keeps only pairs of rows that match the ON condition |
| Join | Combining rows of two tables on matching values |
| LEFT JOIN | Keeps every row of the left table; NULLs where the right table has no match |
| MySQL | A free, widely used DBMS; the Tuesday and Wednesday labs use MySQL 8 |
| MySQL Workbench | The free desktop program for typing SQL into MySQL |
| Normalisation | Designing tables so that each fact is stored once |
| NULL | A missing or unknown value; test it with IS NULL |
| ONLY_FULL_GROUP_BY | MySQL's check that every SELECT column is grouped or aggregated |
| Primary key | The chosen key of a table; unique and never NULL |
| Query | One question written in SQL, ending with `;` |
| Referential integrity | Every foreign key matches an existing primary key |
| Relation | A table with named columns and no duplicate rows |
| String literal | Fixed text inside a query, in single quotes: `'Default'` |
| Transaction | A group of changes that succeed or fail together |
| Tuple | A row of a relation |
| WHERE | A filter on single rows, before grouping; it cannot use aggregates |

## 11. Practice questions

**A. Concepts**

1. Give an example of each of the three anomalies using household survey data.
2. Why is `name` a poor primary key for `borrowers`? Suggest a better one.
3. What is the key of a dataset of quarterly results of listed firms?
4. Explain the difference between a database and a DBMS, with one example of each.
5. What would ON DELETE CASCADE do to the society's loan history if a borrower were deleted? Why is it a poor choice here?

**B. Queries** (try them in the Wednesday console)

6. List loans with an interest rate between 9% and 11%.
7. Count the loans in each status.
8. Find the purposes whose total lending exceeds ₹5 lakh.
9. Return each borrower's name with their number of loans, including borrowers with none.
10. Find the default rate (share of loans in default) for each region.

**C. Think like an economist**

11. Punjab has the highest average loan. What would you need before telling the manager that Punjab's borrowers borrow more?
12. A colleague joins borrowers to loans and reports total borrower income of ₹108.8 lakh. What went wrong?

### Answers

<details markdown="1"><summary>Show the answers</summary>

**A. Concepts**

1. Update: a household moves district, and the district is changed on only one member's row. Delete: deleting the last surveyed member's row also deletes the household's district and consumption. Insert: a household cannot be recorded until at least one member row exists.
2. Two members can share a name, and people change names (for example after marriage). Use a surrogate key such as `borrower_id`.
3. The firm and the quarter together: (firm_id, quarter), where firm_id is a stable code such as the CIN or an exchange symbol. It is a composite key.
4. The database is the data (the society's tables); the DBMS is the software (SQLite). "Our loan book" is a database; "MySQL" is a DBMS.
5. Deleting a borrower would silently delete all their loans, so repayment history, which credit analysis and audits need, would be lost. RESTRICT is safer.

**B. Queries**

**6.**

```sql
SELECT loan_id, rate
FROM loans
WHERE rate BETWEEN 9 AND 11
ORDER BY rate;
```

Output (5 rows):

| loan_id | rate |
| --- | --- |
| L113 | 9.5 |
| L110 | 9.8 |
| L114 | 9.9 |
| L115 | 10.5 |
| L105 | 11 |

**7.**

```sql
SELECT status, COUNT(*) AS n_loans
FROM loans
GROUP BY status;
```

Output (3 rows):

| status | n_loans |
| --- | --- |
| Active | 8 |
| Default | 4 |
| Repaid | 4 |

**8.**

```sql
SELECT purpose, SUM(amount) AS total_k
FROM loans
GROUP BY purpose
HAVING SUM(amount) > 500;
```

Output (3 rows):

| purpose | total_k |
| --- | --- |
| Agriculture | 1295 |
| Housing | 920 |
| MSME | 610 |

**9.**

```sql
SELECT b.name, COUNT(l.loan_id) AS n_loans
FROM borrowers b
LEFT JOIN loans l ON l.borrower_id = b.borrower_id
GROUP BY b.borrower_id
ORDER BY n_loans DESC, b.name;
```

Output (12 rows):

| name | n_loans |
| --- | --- |
| Asha Patil | 2 |
| Imran Shaikh | 2 |
| Kiran Joshi | 2 |
| Lakshmi Reddy | 2 |
| Suresh Yadav | 2 |
| Anita Das | 1 |
| Deepak Nair | 1 |
| Fatima Khan | 1 |
| Gurpreet Singh | 1 |
| Meena Iyer | 1 |
| Ravi Kumar | 1 |
| Pooja Sharma | 0 |

`COUNT(l.loan_id)` counts only matched loans, so Pooja gets 0. `COUNT(*)` would give her 1.
**10.**

```sql
SELECT s.region, ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 3) AS default_rate
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN states s ON s.state = b.state
GROUP BY s.region
ORDER BY default_rate DESC;
```

Output (5 rows):

| region | default_rate |
| --- | --- |
| East | 1 |
| Central | 0.333 |
| South | 0.25 |
| West | 0 |
| North | 0 |


**C. Think like an economist**

11. Punjab has one loan, so its average describes one borrower. You would need many loans per state, the same purpose mix in each state (farm loans versus housing loans), and borrower incomes, before comparing states.
12. Borrowers with two loans were counted twice. The join gives ₹108.8 lakh, but the true total income of the 12 borrowers is ₹78.1 lakh. Sum income from `borrowers` alone.

</details>


## 12. Readings and resources

- Han, J., Pei, J. and Tong, H. (2022). *Data Mining: Concepts and Techniques*, 4th ed. Morgan Kaufmann. Chapter 1.
- Ponniah, P. (2010). *Data Warehousing Fundamentals for IT Professionals*, 2nd ed. Wiley. Chapter 1, for the database background to Week 2.
- Kaggle Learn, Intro to SQL (free): https://www.kaggle.com/learn/intro-to-sql
- SQLite documentation, SELECT: https://www.sqlite.org/lang_select.html
- MySQL 8.4 Reference Manual, FOREIGN KEY constraints: https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html
- MySQL 8.4 Reference Manual, SELECT and JOIN: https://dev.mysql.com/doc/refman/8.4/en/select.html
- MySQL Workbench (free): https://dev.mysql.com/downloads/workbench/
- DB Fiddle (MySQL in the browser): https://www.db-fiddle.com
- Herndon, T., Ash, M. and Pollin, R. (2014). Does high public debt consistently stifle economic growth? A critique of Reinhart and Rogoff. *Cambridge Journal of Economics* 38(2), 257–279.
