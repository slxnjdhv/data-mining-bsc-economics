# Lab report: joins and HAVING practice

Week 1 · Wednesday · Lab L1 (guided) · Solutions with real output · Deccan Teaching Credit Society (fictional data)

## About this report

This is the **solution manual** for the Wednesday lab. Every query was run by the script `code/lab2_joins_having.py` (Python 3.12, its built-in SQLite 3.42.0, pandas), and the tables below are the **real output**, copied from the CSV files in `outputs/`.

**Which database.** The script builds the database from `data/week01_society.sql`: Tuesday's Steps 1–6, so **12 borrowers, 16 loans and 10 states**, without Pooja's test loan L119 from Tuesday's Step 10. This is the same database the website's Wed tab loads. Pooja Sharma (B12) therefore has **no loan** today, and that is what several answers turn on. The script stops with an error if the loans table does not have exactly 16 rows.

To reproduce everything:

```
python labs/week01/lab2_joins_having/code/lab2_joins_having.py
python labs/week01/lab2_joins_having/code/make_docs.py
```

The website's **Check** button compares your rows with the model solution's rows, ignoring column names, and ignoring row order unless the task asks for an order (Challenges 4 and 12). So a different query that returns the same rows also passes.

All names, places and amounts are **fictional**.

**Did the lab on DB Fiddle?** Every query was also run on **DB Fiddle with PostgreSQL 16** (www.db-fiddle.com, 1 December 2026), on the same 16-loan database. Those real outputs are in the section *The same lab on DB Fiddle (PostgreSQL 16)* near the end. Every count, total and rate agrees with the SQLite run; only column names, decimals, row order and error wording differ.

## Part 1 · Predict the row counts

Output (4 rows):

| question | join | sql | rows_returned |
| --- | --- | --- | --- |
| 1 | INNER JOIN borrowers and loans | SELECT COUNT(*) AS n_rows FROM borrowers b JOIN loans l ON l.borrower_id = b.borrower_id; | 16 |
| 2 | LEFT JOIN from borrowers to loans | SELECT COUNT(*) AS n_rows FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id; | 17 |
| 3 | CROSS JOIN (the ON is forgotten) | SELECT COUNT(*) AS n_rows FROM borrowers CROSS JOIN loans; | 192 |
| 4 | Anti-join: LEFT JOIN, then WHERE l.loan_id IS NULL | SELECT COUNT(*) AS n_rows FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL; | 1 |


1. **INNER JOIN: 16.** One row per matching (borrower, loan) pair. Every loan has exactly one borrower, so there is one row per loan. Pooja has no loan, so she is dropped.
2. **LEFT JOIN: 17.** The same 16 rows, plus Pooja with `NULL` in the loan columns, because a LEFT JOIN keeps every borrower.
3. **CROSS JOIN: 192.** Every borrower is paired with every loan: 12 × 16 = 192. This is what you get when you forget `ON`.
4. **Anti-join: 1.** After the LEFT JOIN, only Pooja's row has `loan_id` empty, so `WHERE l.loan_id IS NULL` keeps exactly her.

The 17 rows of the LEFT JOIN, so you can see Pooja's row at the bottom:

Output (17 rows):

| borrower_id | name | loan_id | amount |
| --- | --- | --- | --- |
| B01 | Asha Patil | L101 | 150 |
| B01 | Asha Patil | L102 | 220 |
| B02 | Ravi Kumar | L103 | 80 |
| B03 | Meena Iyer | L104 | 400 |
| B04 | Imran Shaikh | L105 | 260 |
| B04 | Imran Shaikh | L106 | 120 |
| B05 | Lakshmi Reddy | L107 | 180 |
| B05 | Lakshmi Reddy | L116 | 95 |
| B06 | Gurpreet Singh | L108 | 650 |
| B07 | Anita Das | L109 | 60 |
| B08 | Suresh Yadav | L110 | 300 |
| B08 | Suresh Yadav | L115 | 110 |
| B09 | Fatima Khan | L111 | 90 |
| B10 | Kiran Joshi | L112 | 520 |
| B10 | Kiran Joshi | L113 | 140 |
| B11 | Deepak Nair | L114 | 350 |
| B12 | Pooja Sharma | NULL | NULL |


Borrowers with two loans (B01, B04, B05, B08, B10) appear twice. That is why summing **borrower** columns, such as income, after a join counts those people twice.

If you reused Tuesday's `loans.db` and forgot to delete L119, Part 1 gives these numbers instead (Pooja then has a loan, and there are 17 loans):

Output (4 rows):

| join | rows_with_L119 |
| --- | --- |
| INNER JOIN borrowers and loans | 17 |
| LEFT JOIN from borrowers to loans | 17 |
| CROSS JOIN (the ON is forgotten) | 204 |
| Anti-join: LEFT JOIN, then WHERE l.loan_id IS NULL | 0 |


**Checkpoint 1.** The LEFT JOIN keeps every row of the left table (borrowers). Pooja Sharma (B12) has no loan, so the INNER JOIN drops her but the LEFT JOIN keeps her once, with `NULL` loan columns: 16 + 1 = 17.

**Checkpoint 2.** 12 borrowers × 16 loans = 192. Each loan is paired with the wrong borrowers too, so any total or average computed on it is wrong, often by a factor of 12, and the query runs without any error message. A row count that is far too large is the warning sign.

## Part 2 · The twelve challenges

Each challenge shows one correct query, its real output, and what the output means.

### Challenge 1 · Borrowers in Maharashtra (Basic)

```sql
SELECT name, state FROM borrowers WHERE state = 'Maharashtra';
```

<!--web:ch-1-->

Output (2 rows):

| name | state |
| --- | --- |
| Asha Patil | Maharashtra |
| Imran Shaikh | Maharashtra |


`WHERE` keeps the two borrowers whose state is exactly `'Maharashtra'`. Text goes in single quotes and must match exactly: `'maharashtra'` in lower case returns nothing.

<!--/web-->

### Challenge 2 · Loans above ₹2 lakh (Basic)

```sql
SELECT loan_id, amount FROM loans WHERE amount > 200;
```

<!--web:ch-2-->

Output (7 rows):

| loan_id | amount |
| --- | --- |
| L102 | 220 |
| L104 | 400 |
| L105 | 260 |
| L108 | 650 |
| L110 | 300 |
| L112 | 520 |
| L114 | 350 |


Seven of the 16 loans are above ₹2 lakh. Amounts are in ₹ thousand, so the condition is `amount > 200`, not `> 2` and not `> 200000`. Getting units right is half of data work.

<!--/web-->

### Challenge 3 · Count the defaults (Basic)

```sql
SELECT COUNT(*) FROM loans WHERE status = 'Default';
```

<!--web:ch-3-->

Output (1 row):

| COUNT(*) |
| --- |
| 4 |


Four of 16 loans are in default (L103, L109, L115, L116): a quarter of the loan book by count. `WHERE` keeps the defaulted rows first, then `COUNT(*)` counts them.

<!--/web-->

**Checkpoint 3.** Add an alias: `SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';`

### Challenge 4 · Average loan by purpose (Intermediate)

```sql
SELECT purpose, AVG(amount) AS avg_amount FROM loans GROUP BY purpose ORDER BY avg_amount DESC;
```

<!--web:ch-4-->

Output (5 rows):

| purpose | avg_amount |
| --- | --- |
| Housing | 460 |
| Agriculture | 259 |
| Education | 230 |
| Vehicle | 220 |
| MSME | 122 |


Housing loans are the biggest on average (₹4.6 lakh) and MSME loans the smallest (₹1.22 lakh). The order matters here, so `ORDER BY avg_amount DESC` is required. **Careful with Agriculture:** its average of 259 is pulled up by one large loan of 650. Four of the five farm loans are 220 or less. (On Tuesday's 17-loan database Education averages 178.3, because Pooja's ₹75 thousand loan is added; here it is 230.)

<!--/web-->

**Checkpoint 4.** No. Sorted, the farm loans are 95, 150, 180, 220 and 650. The mean (259) is above four of the five loans because of the single 650 loan. The **median**, 180, describes a typical farm loan better; report both, with the number of loans.

### Challenge 5 · Big lending purposes (Intermediate)

```sql
SELECT purpose, SUM(amount) AS total FROM loans GROUP BY purpose HAVING SUM(amount) > 500;
```

<!--web:ch-5-->

Output (3 rows):

| purpose | total |
| --- | --- |
| Agriculture | 1295 |
| Housing | 920 |
| MSME | 610 |


Three purposes lend more than ₹5 lakh in total. Agriculture is the biggest line of business (₹12.95 lakh). Education (460) and Vehicle (440) fall below the cut. `HAVING` keeps or drops **whole groups** after their totals are known.

<!--/web-->

**Checkpoint 5.** `WHERE` runs **before** `GROUP BY`, on single loans, when no total exists yet. The total per purpose exists only after grouping, and `HAVING` is the filter that runs after grouping. Putting `SUM` in `WHERE` gives the error `misuse of aggregate: SUM()` (see *Common errors*).

### Challenge 6 · Repeat borrowers (Intermediate)

```sql
SELECT borrower_id, COUNT(*) AS n FROM loans GROUP BY borrower_id HAVING COUNT(*) > 1;
```

<!--web:ch-6-->

Output (5 rows):

| borrower_id | n |
| --- | --- |
| B01 | 2 |
| B04 | 2 |
| B05 | 2 |
| B08 | 2 |
| B10 | 2 |


Five borrowers have two loans each: Asha Patil (B01), Imran Shaikh (B04), Lakshmi Reddy (B05), Suresh Yadav (B08) and Kiran Joshi (B10). These are the people who appear twice in a join. For a lender, repeat borrowers are a sign of a relationship, and also a concentration of risk in one household.

<!--/web-->

### Challenge 7 · Loans with names (Intermediate)

```sql
SELECT l.loan_id, b.name, l.amount FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;
```

<!--web:ch-7-->

Output (16 rows):

| loan_id | name | amount |
| --- | --- | --- |
| L101 | Asha Patil | 150 |
| L102 | Asha Patil | 220 |
| L103 | Ravi Kumar | 80 |
| L104 | Meena Iyer | 400 |
| L105 | Imran Shaikh | 260 |
| L106 | Imran Shaikh | 120 |
| L107 | Lakshmi Reddy | 180 |
| L108 | Gurpreet Singh | 650 |
| L109 | Anita Das | 60 |
| L110 | Suresh Yadav | 300 |
| L111 | Fatima Khan | 90 |
| L112 | Kiran Joshi | 520 |
| L113 | Kiran Joshi | 140 |
| L114 | Deepak Nair | 350 |
| L115 | Suresh Yadav | 110 |
| L116 | Lakshmi Reddy | 95 |


The join looks up each loan's `borrower_id` in the borrowers table and brings back the name. 16 rows: one per loan. Names repeat for the five repeat borrowers; Pooja does not appear because she has no loan.

<!--/web-->

**Checkpoint 6.** 16 rows, the number of loans. Every loan has exactly one borrower (the foreign key guarantees it exists, and `borrower_id` is unique in borrowers), so each loan matches exactly one borrower row.

### Challenge 8 · Default rate by state (Advanced)

```sql
SELECT b.state, AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END) AS default_rate
FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state;
```

<!--web:ch-8-->

Output (9 rows):

| state | default_rate |
| --- | --- |
| Bihar | 1 |
| Gujarat | 0 |
| Kerala | 0 |
| Maharashtra | 0 |
| Punjab | 0 |
| Tamil Nadu | 0 |
| Telangana | 0.5 |
| Uttar Pradesh | 0.333 |
| West Bengal | 1 |


`CASE WHEN … THEN 1.0 ELSE 0 END` turns each loan into 1 (default) or 0 (not), so the **average** of that column is the **share** of loans in default: the same trick as the mean of a dummy variable in econometrics. Rajasthan is missing: Pooja has no loan, so there is nothing to average. Write `1.0`, not `1`, so the result is a decimal.

The same result with the counts behind each rate (an extra query in the script):

Output (9 rows):

| state | n_loans | n_default | default_rate |
| --- | --- | --- | --- |
| Bihar | 1 | 1 | 1 |
| West Bengal | 1 | 1 | 1 |
| Telangana | 2 | 1 | 0.5 |
| Uttar Pradesh | 3 | 1 | 0.333 |
| Maharashtra | 4 | 0 | 0 |
| Gujarat | 2 | 0 | 0 |
| Kerala | 1 | 0 | 0 |
| Punjab | 1 | 0 | 0 |
| Tamil Nadu | 1 | 0 | 0 |


![Share of loans in default by state](outputs/default_rate_by_state.png)

<!--/web-->

**Checkpoint 7.** No. Bihar and West Bengal each have **one** loan, and it happens to be in default, so the "rate" of 1.0 is one event. Uttar Pradesh's 0.333 is 1 of 3. With so few loans these rates say almost nothing about the states; a credit officer would look at many more loans, and at the borrowers' purpose and income, before changing policy.

### Challenge 9 · Members with no loan (Advanced)

```sql
SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;
```

<!--web:ch-9-->

Output (1 row):

| name |
| --- |
| Pooja Sharma |


The LEFT JOIN keeps every borrower; borrowers with no loan get `NULL` in the loan columns. `WHERE l.loan_id IS NULL` keeps only those. This pattern is called an **anti-join**. For the society, Pooja is a member who has never borrowed: a possible new customer, or a sign that young members do not find a suitable product.

<!--/web-->

**Checkpoint 8.** In a LEFT JOIN, a borrower with no matching loan gets `NULL` in every loan column, and `IS NULL` tests for exactly that. `= NULL` never matches anything, because `NULL` means "unknown" and comparing anything with an unknown gives "unknown", not true. The script ran it: `= NULL` returns 0 rows and no error, which makes the mistake easy to miss.

### Challenge 10 · States lending over ₹4 lakh (Advanced)

```sql
SELECT b.state, SUM(l.amount) AS total
FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state HAVING SUM(l.amount) > 400;
```

<!--web:ch-10-->

Output (4 rows):

| state | total |
| --- | --- |
| Gujarat | 660 |
| Maharashtra | 750 |
| Punjab | 650 |
| Uttar Pradesh | 500 |


Four states pass. Tamil Nadu (400 exactly) does **not**, because the condition is strictly greater than 400. All the state totals, for comparison:

Output (9 rows):

| state | total |
| --- | --- |
| Maharashtra | 750 |
| Gujarat | 660 |
| Punjab | 650 |
| Uttar Pradesh | 500 |
| Tamil Nadu | 400 |
| Kerala | 350 |
| Telangana | 275 |
| Bihar | 80 |
| West Bengal | 60 |


<!--/web-->

**Checkpoint 9.** `WHERE` filters single rows before the groups exist, so it cannot use a group total. SQLite answers `misuse of aggregate: SUM()`. Group conditions go in `HAVING`.

### Challenge 11 · Risky purposes (Advanced)

```sql
SELECT purpose, COUNT(*) AS defaults FROM loans WHERE status = 'Default' GROUP BY purpose HAVING COUNT(*) >= 2;
```

<!--web:ch-11-->

Output (1 row):

| purpose | defaults |
| --- | --- |
| MSME | 2 |


Only MSME has two or more defaults (L103 and L109). This query uses **both** filters: `WHERE` keeps defaulted loans (a row condition), and `HAVING` keeps purposes with at least two of them (a group condition). MSME loans are small, high-rate loans to small businesses, which is where defaults usually cluster.

<!--/web-->

### Challenge 12 · Lending by region (Advanced)

```sql
SELECT s.region, SUM(l.amount) AS total
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN states s ON s.state = b.state
GROUP BY s.region ORDER BY total DESC;
```

<!--web:ch-12-->

Output (5 rows):

| region | total |
| --- | --- |
| West | 1410 |
| South | 1025 |
| North | 650 |
| Central | 500 |
| East | 140 |


Two joins: loans to borrowers (to get the state), then borrowers to states (to get the region). The West (Maharashtra and Gujarat) lends most, with 6 of the 16 loans. North's 650 is **one** loan, Gurpreet Singh's: Rajasthan, the other North state, has no loan on this database.

![Total lending by region](outputs/lending_by_region.png)

<!--/web-->

**Checkpoint 10.** Without `ON`, `JOIN states s` pairs every loan with all 10 states: 16 × 10 = 160 rows, and the total becomes 37,250 instead of 3,725, ten times too big. The script ran it:

Output (1 row):

| n_rows | total |
| --- | --- |
| 160 | 37250 |


## Part 3 · Reflection: an example

Students write their own question. One example, run by the script:

```sql
SELECT b.occupation, l.loan_id, l.amount, l.purpose
FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.status = 'Default'
ORDER BY l.amount DESC;
```

Output (4 rows):

| occupation | loan_id | amount | purpose |
| --- | --- | --- | --- |
| Driver | L115 | 110 | Education |
| Dairy farmer | L116 | 95 | Agriculture |
| Shopkeeper | L103 | 80 | MSME |
| Weaver | L109 | 60 | MSME |


The four defaults are all small loans (₹60–110 thousand) to people in informal or low-income work: a driver, a dairy farmer, a shopkeeper and a weaver. A manager would ask whether the society's loan sizes and repayment schedules suit these borrowers' irregular incomes. A good reflection names the decision the query informs.

## Common errors (real output)

Output (4 rows):

| mistake | sql | result | sqlite_error |
| --- | --- | --- | --- |
| Column name in both tables, no alias | SELECT borrower_id, name FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id; | error | ambiguous column name: borrower_id |
| Aggregate inside WHERE | SELECT b.state, SUM(l.amount) FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id WHERE SUM(l.amount) > 400 GROUP BY b.state; | error | misuse of aggregate: SUM() |
| Alias used but not defined | SELECT l.amount FROM loans; | error | no such column: l.amount |
| = NULL instead of IS NULL | SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id = NULL; | ran: 0 rows | (no error) |


1. **`ambiguous column name: borrower_id`**: the column exists in both tables. Write `l.borrower_id` or `b.borrower_id`.
2. **`misuse of aggregate: SUM()`**: `SUM` in `WHERE`. Move the condition to `HAVING`. (Other SQLite versions word it `misuse of aggregate function SUM()`.)
3. **`no such column: l.amount`**: the alias `l` was used but never defined. Write `FROM loans l`.
4. **`= NULL`** runs with no error but returns 0 rows. Use `IS NULL`.
5. **Forgetting an `ON`** runs with no error and inflates every total (Checkpoint 10). Always check the row count after a join.

## The same lab on DB Fiddle (PostgreSQL 16)

Every query below ran on **www.db-fiddle.com**, **Database: PostgreSQL v16** (server 16.11), on 1 December 2026. The Schema SQL box held `data/week01_society_postgres.sql` (12 borrowers, 16 loans, 10 states, **no** L119); the Query SQL box held one query at a time. The answers were copied from DB Fiddle's replies by a script and checked against them, not typed by hand.

Some solutions have an extra `ORDER BY`, an `AS` name or a `ROUND`: PostgreSQL does not promise any row order without `ORDER BY`, names unnamed columns `count` or `avg`, and prints averages with 16 decimals. None of these changes a number.

### Part 1 · Predict the row counts

| # | Query | DB Fiddle |
| --- | --- | --- |
| 1 | INNER JOIN borrowers–loans | 16 |
| 2 | LEFT JOIN borrowers–loans | 17 |
| 3 | CROSS JOIN | 192 |
| 4 | LEFT JOIN … `WHERE l.loan_id IS NULL` | 1 |

The LEFT JOIN rows, to see where the 17th row comes from:

Output (17 rows):

| borrower_id | name | loan_id | amount |
| --- | --- | --- | --- |
| B01 | Asha Patil | L101 | 150 |
| B01 | Asha Patil | L102 | 220 |
| B02 | Ravi Kumar | L103 | 80 |
| B03 | Meena Iyer | L104 | 400 |
| B04 | Imran Shaikh | L105 | 260 |
| B04 | Imran Shaikh | L106 | 120 |
| B05 | Lakshmi Reddy | L107 | 180 |
| B05 | Lakshmi Reddy | L116 | 95 |
| B06 | Gurpreet Singh | L108 | 650 |
| B07 | Anita Das | L109 | 60 |
| B08 | Suresh Yadav | L110 | 300 |
| B08 | Suresh Yadav | L115 | 110 |
| B09 | Fatima Khan | L111 | 90 |
| B10 | Kiran Joshi | L112 | 520 |
| B10 | Kiran Joshi | L113 | 140 |
| B11 | Deepak Nair | L114 | 350 |
| B12 | Pooja Sharma | NULL | NULL |


### Part 2 · The twelve challenges

**Challenge 1** (`SELECT name, state FROM borrowers WHERE state = 'Maharashtra';`)

Output (2 rows):

| name | state |
| --- | --- |
| Asha Patil | Maharashtra |
| Imran Shaikh | Maharashtra |


**Challenge 2** (`SELECT loan_id, amount FROM loans WHERE amount > 200;`)

Output (7 rows):

| loan_id | amount |
| --- | --- |
| L102 | 220 |
| L104 | 400 |
| L105 | 260 |
| L108 | 650 |
| L110 | 300 |
| L112 | 520 |
| L114 | 350 |


**Challenge 3**, with the alias of Checkpoint 3 (`SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';`)

Output (1 row):

| n_default |
| --- |
| 4 |


Without `AS n_default`, PostgreSQL calls the column `count`:

Output (1 row):

| count |
| --- |
| 4 |


**Challenge 4**, with `ROUND`:

```sql
SELECT purpose, ROUND(AVG(amount), 1) AS avg_amount
FROM loans
GROUP BY purpose
ORDER BY avg_amount DESC;
```

Output (5 rows):

| purpose | avg_amount |
| --- | --- |
| Housing | 460.0 |
| Agriculture | 259.0 |
| Education | 230.0 |
| Vehicle | 220.0 |
| MSME | 122.0 |


The same query without `ROUND`: right numbers, long decimals.

Output (5 rows):

| purpose | avg_amount |
| --- | --- |
| Housing | 460.0000000000000000 |
| Agriculture | 259.0000000000000000 |
| Education | 230.0000000000000000 |
| Vehicle | 220.0000000000000000 |
| MSME | 122.0000000000000000 |


**Challenge 5** (plus `ORDER BY purpose`)

Output (3 rows):

| purpose | total |
| --- | --- |
| Agriculture | 1295 |
| Housing | 920 |
| MSME | 610 |


**Challenge 6** (plus `ORDER BY borrower_id`)

Output (5 rows):

| borrower_id | n |
| --- | --- |
| B01 | 2 |
| B04 | 2 |
| B05 | 2 |
| B08 | 2 |
| B10 | 2 |


**Challenge 7** (plus `ORDER BY l.loan_id`): 16 rows, one per loan.

Output (16 rows):

| loan_id | name | amount |
| --- | --- | --- |
| L101 | Asha Patil | 150 |
| L102 | Asha Patil | 220 |
| L103 | Ravi Kumar | 80 |
| L104 | Meena Iyer | 400 |
| L105 | Imran Shaikh | 260 |
| L106 | Imran Shaikh | 120 |
| L107 | Lakshmi Reddy | 180 |
| L108 | Gurpreet Singh | 650 |
| L109 | Anita Das | 60 |
| L110 | Suresh Yadav | 300 |
| L111 | Fatima Khan | 90 |
| L112 | Kiran Joshi | 520 |
| L113 | Kiran Joshi | 140 |
| L114 | Deepak Nair | 350 |
| L115 | Suresh Yadav | 110 |
| L116 | Lakshmi Reddy | 95 |


**Challenge 8**, with `ROUND(…, 2)` and `ORDER BY b.state`:

```sql
SELECT b.state,
       ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 2) AS default_rate
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY b.state;
```

Output (9 rows):

| state | default_rate |
| --- | --- |
| Bihar | 1.00 |
| Gujarat | 0.00 |
| Kerala | 0.00 |
| Maharashtra | 0.00 |
| Punjab | 0.00 |
| Tamil Nadu | 0.00 |
| Telangana | 0.50 |
| Uttar Pradesh | 0.33 |
| West Bengal | 1.00 |


Bihar and West Bengal show a rate of 1.00 from **one** loan each (Checkpoint 7).

**Challenge 9**

Output (1 row):

| name |
| --- |
| Pooja Sharma |


**Challenge 10** (plus `ORDER BY total DESC`)

Output (4 rows):

| state | total |
| --- | --- |
| Maharashtra | 750 |
| Gujarat | 660 |
| Punjab | 650 |
| Uttar Pradesh | 500 |


All the state totals, for comparison: Tamil Nadu's 400 is not *above* 400.

Output (9 rows):

| state | total |
| --- | --- |
| Maharashtra | 750 |
| Gujarat | 660 |
| Punjab | 650 |
| Uttar Pradesh | 500 |
| Tamil Nadu | 400 |
| Kerala | 350 |
| Telangana | 275 |
| Bihar | 80 |
| West Bengal | 60 |


**Challenge 11**

Output (1 row):

| purpose | defaults |
| --- | --- |
| MSME | 2 |


**Challenge 12**

Output (5 rows):

| region | total |
| --- | --- |
| West | 1410 |
| South | 1025 |
| North | 650 |
| Central | 500 |
| East | 140 |


### Common errors on DB Fiddle (real output)

**Unqualified `borrower_id` in a join:**

DB Fiddle shows a red box: **Query Error:** `column reference "borrower_id" is ambiguous`


**`SUM` in `WHERE`:**

DB Fiddle shows a red box: **Query Error:** `aggregate functions are not allowed in WHERE`


**An alias that was never defined** (`SELECT l.amount FROM loans;`):

DB Fiddle shows a red box: **Query Error:** `missing FROM-clause entry for table "l"`


**`= NULL` instead of `IS NULL`**: no error, and no rows. The silent mistake is the same in PostgreSQL.

Output: **0 rows** (only the column headings):

| name |
| --- |


**Lower-case text** (`WHERE state = 'maharashtra'`): no error, no rows.

Output: **0 rows** (only the column headings):

| name |
| --- |


**Checkpoint 10 on DB Fiddle.** In PostgreSQL, a `JOIN` with its `ON` left out is not run at all:

DB Fiddle shows a red box: **Query Error:** `syntax error at or near "GROUP"`


That is safer than SQLite, which quietly pairs every row with every row. The trap still exists if you write `CROSS JOIN` (or list two tables with a comma and no condition). With `CROSS JOIN states s` in Challenge 12, each loan is counted once **per state in its region**:

Output (5 rows):

| region | total |
| --- | --- |
| South | 11175 |
| East | 7450 |
| West | 7450 |
| North | 7450 |
| Central | 3725 |


These totals add up to 37,250, ten times the true 3,725, exactly as in the SQLite run: every loan was paired with all 10 states.
