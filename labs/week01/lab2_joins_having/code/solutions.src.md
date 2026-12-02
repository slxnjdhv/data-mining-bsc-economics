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

{{T:part1_row_counts.csv}}

1. **INNER JOIN: 16.** One row per matching (borrower, loan) pair. Every loan has exactly one borrower, so there is one row per loan. Pooja has no loan, so she is dropped.
2. **LEFT JOIN: 17.** The same 16 rows, plus Pooja with `NULL` in the loan columns, because a LEFT JOIN keeps every borrower.
3. **CROSS JOIN: 192.** Every borrower is paired with every loan: 12 × 16 = 192. This is what you get when you forget `ON`.
4. **Anti-join: 1.** After the LEFT JOIN, only Pooja's row has `loan_id` empty, so `WHERE l.loan_id IS NULL` keeps exactly her.

The 17 rows of the LEFT JOIN, so you can see Pooja's row at the bottom:

{{T:part1_left_join_rows.csv}}

Borrowers with two loans (B01, B04, B05, B08, B10) appear twice. That is why summing **borrower** columns, such as income, after a join counts those people twice.

If you reused Tuesday's `loans.db` and forgot to delete L119, Part 1 gives these numbers instead (Pooja then has a loan, and there are 17 loans):

{{T:part1_if_L119_kept.csv}}

**Checkpoint 1.** The LEFT JOIN keeps every row of the left table (borrowers). Pooja Sharma (B12) has no loan, so the INNER JOIN drops her but the LEFT JOIN keeps her once, with `NULL` loan columns: 16 + 1 = 17.

**Checkpoint 2.** 12 borrowers × 16 loans = 192. Each loan is paired with the wrong borrowers too, so any total or average computed on it is wrong, often by a factor of 12, and the query runs without any error message. A row count that is far too large is the warning sign.

## Part 2 · The twelve challenges

Each challenge shows one correct query, its real output, and what the output means.

### Challenge 1 · Borrowers in Maharashtra (Basic)

```sql
SELECT name, state FROM borrowers WHERE state = 'Maharashtra';
```

<!--web:ch-1-->

{{T:ch01_borrowers_in_maharashtra.csv}}

`WHERE` keeps the two borrowers whose state is exactly `'Maharashtra'`. Text goes in single quotes and must match exactly: `'maharashtra'` in lower case returns nothing.

<!--/web-->

### Challenge 2 · Loans above ₹2 lakh (Basic)

```sql
SELECT loan_id, amount FROM loans WHERE amount > 200;
```

<!--web:ch-2-->

{{T:ch02_loans_above_2_lakh.csv}}

Seven of the 16 loans are above ₹2 lakh. Amounts are in ₹ thousand, so the condition is `amount > 200`, not `> 2` and not `> 200000`. Getting units right is half of data work.

<!--/web-->

### Challenge 3 · Count the defaults (Basic)

```sql
SELECT COUNT(*) FROM loans WHERE status = 'Default';
```

<!--web:ch-3-->

{{T:ch03_count_the_defaults.csv}}

Four of 16 loans are in default (L103, L109, L115, L116): a quarter of the loan book by count. `WHERE` keeps the defaulted rows first, then `COUNT(*)` counts them.

<!--/web-->

**Checkpoint 3.** Add an alias: `SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';`

### Challenge 4 · Average loan by purpose (Intermediate)

```sql
SELECT purpose, AVG(amount) AS avg_amount FROM loans GROUP BY purpose ORDER BY avg_amount DESC;
```

<!--web:ch-4-->

{{T:ch04_average_loan_by_purpose.csv}}

Housing loans are the biggest on average (₹4.6 lakh) and MSME loans the smallest (₹1.22 lakh). The order matters here, so `ORDER BY avg_amount DESC` is required. **Careful with Agriculture:** its average of 259 is pulled up by one large loan of 650. Four of the five farm loans are 220 or less. (On Tuesday's 17-loan database Education averages 178.3, because Pooja's ₹75 thousand loan is added; here it is 230.)

<!--/web-->

**Checkpoint 4.** No. Sorted, the farm loans are 95, 150, 180, 220 and 650. The mean (259) is above four of the five loans because of the single 650 loan. The **median**, 180, describes a typical farm loan better; report both, with the number of loans.

### Challenge 5 · Big lending purposes (Intermediate)

```sql
SELECT purpose, SUM(amount) AS total FROM loans GROUP BY purpose HAVING SUM(amount) > 500;
```

<!--web:ch-5-->

{{T:ch05_big_lending_purposes.csv}}

Three purposes lend more than ₹5 lakh in total. Agriculture is the biggest line of business (₹12.95 lakh). Education (460) and Vehicle (440) fall below the cut. `HAVING` keeps or drops **whole groups** after their totals are known.

<!--/web-->

**Checkpoint 5.** `WHERE` runs **before** `GROUP BY`, on single loans, when no total exists yet. The total per purpose exists only after grouping, and `HAVING` is the filter that runs after grouping. Putting `SUM` in `WHERE` gives the error `misuse of aggregate: SUM()` (see *Common errors*).

### Challenge 6 · Repeat borrowers (Intermediate)

```sql
SELECT borrower_id, COUNT(*) AS n FROM loans GROUP BY borrower_id HAVING COUNT(*) > 1;
```

<!--web:ch-6-->

{{T:ch06_repeat_borrowers.csv}}

Five borrowers have two loans each: Asha Patil (B01), Imran Shaikh (B04), Lakshmi Reddy (B05), Suresh Yadav (B08) and Kiran Joshi (B10). These are the people who appear twice in a join. For a lender, repeat borrowers are a sign of a relationship, and also a concentration of risk in one household.

<!--/web-->

### Challenge 7 · Loans with names (Intermediate)

```sql
SELECT l.loan_id, b.name, l.amount FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;
```

<!--web:ch-7-->

{{T:ch07_loans_with_names.csv}}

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

{{T:ch08_default_rate_by_state.csv}}

`CASE WHEN … THEN 1.0 ELSE 0 END` turns each loan into 1 (default) or 0 (not), so the **average** of that column is the **share** of loans in default: the same trick as the mean of a dummy variable in econometrics. Rajasthan is missing: Pooja has no loan, so there is nothing to average. Write `1.0`, not `1`, so the result is a decimal.

The same result with the counts behind each rate (an extra query in the script):

{{T:ch08_extra_default_rate_with_n.csv}}

![Share of loans in default by state](outputs/default_rate_by_state.png)

<!--/web-->

**Checkpoint 7.** No. Bihar and West Bengal each have **one** loan, and it happens to be in default, so the "rate" of 1.0 is one event. Uttar Pradesh's 0.333 is 1 of 3. With so few loans these rates say almost nothing about the states; a credit officer would look at many more loans, and at the borrowers' purpose and income, before changing policy.

### Challenge 9 · Members with no loan (Advanced)

```sql
SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;
```

<!--web:ch-9-->

{{T:ch09_members_with_no_loan.csv}}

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

{{T:ch10_states_lending_over_4_lakh.csv}}

Four states pass. Tamil Nadu (400 exactly) does **not**, because the condition is strictly greater than 400. All the state totals, for comparison:

{{T:ch10_extra_all_state_totals.csv}}

<!--/web-->

**Checkpoint 9.** `WHERE` filters single rows before the groups exist, so it cannot use a group total. SQLite answers `misuse of aggregate: SUM()`. Group conditions go in `HAVING`.

### Challenge 11 · Risky purposes (Advanced)

```sql
SELECT purpose, COUNT(*) AS defaults FROM loans WHERE status = 'Default' GROUP BY purpose HAVING COUNT(*) >= 2;
```

<!--web:ch-11-->

{{T:ch11_risky_purposes.csv}}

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

{{T:ch12_lending_by_region.csv}}

Two joins: loans to borrowers (to get the state), then borrowers to states (to get the region). The West (Maharashtra and Gujarat) lends most, with 6 of the 16 loans. North's 650 is **one** loan, Gurpreet Singh's: Rajasthan, the other North state, has no loan on this database.

![Total lending by region](outputs/lending_by_region.png)

<!--/web-->

**Checkpoint 10.** Without `ON`, `JOIN states s` pairs every loan with all 10 states: 16 × 10 = 160 rows, and the total becomes 37,250 instead of 3,725, ten times too big. The script ran it:

{{T:ch12_mistake_missing_on.csv}}

## Part 3 · Reflection: an example

Students write their own question. One example, run by the script:

```sql
SELECT b.occupation, l.loan_id, l.amount, l.purpose
FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.status = 'Default'
ORDER BY l.amount DESC;
```

{{T:part3_example_reflection.csv}}

The four defaults are all small loans (₹60–110 thousand) to people in informal or low-income work: a driver, a dairy farmer, a shopkeeper and a weaver. A manager would ask whether the society's loan sizes and repayment schedules suit these borrowers' irregular incomes. A good reflection names the decision the query informs.

## Common errors (real output)

{{T:common_errors.csv}}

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
| 1 | INNER JOIN borrowers–loans | {{F:l2_p1:v}} |
| 2 | LEFT JOIN borrowers–loans | {{F:l2_p2:v}} |
| 3 | CROSS JOIN | {{F:l2_p3:v}} |
| 4 | LEFT JOIN … `WHERE l.loan_id IS NULL` | {{F:l2_p4:v}} |

The LEFT JOIN rows, to see where the 17th row comes from:

{{F:l2_p2rows}}

### Part 2 · The twelve challenges

**Challenge 1** (`SELECT name, state FROM borrowers WHERE state = 'Maharashtra';`)

{{F:l2_ch01}}

**Challenge 2** (`SELECT loan_id, amount FROM loans WHERE amount > 200;`)

{{F:l2_ch02}}

**Challenge 3**, with the alias of Checkpoint 3 (`SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';`)

{{F:l2_ch03}}

Without `AS n_default`, PostgreSQL calls the column `count`:

{{F:l2_ch03_noalias}}

**Challenge 4**, with `ROUND`:

```sql
SELECT purpose, ROUND(AVG(amount), 1) AS avg_amount
FROM loans
GROUP BY purpose
ORDER BY avg_amount DESC;
```

{{F:l2_ch04}}

The same query without `ROUND`: right numbers, long decimals.

{{F:l2_ch04_raw}}

**Challenge 5** (plus `ORDER BY purpose`)

{{F:l2_ch05}}

**Challenge 6** (plus `ORDER BY borrower_id`)

{{F:l2_ch06}}

**Challenge 7** (plus `ORDER BY l.loan_id`): 16 rows, one per loan.

{{F:l2_ch07}}

**Challenge 8**, with `ROUND(…, 2)` and `ORDER BY b.state`:

```sql
SELECT b.state,
       ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 2) AS default_rate
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY b.state;
```

{{F:l2_ch08}}

Bihar and West Bengal show a rate of 1.00 from **one** loan each (Checkpoint 7).

**Challenge 9**

{{F:l2_ch09}}

**Challenge 10** (plus `ORDER BY total DESC`)

{{F:l2_ch10}}

All the state totals, for comparison: Tamil Nadu's 400 is not *above* 400.

{{F:l2_ch10_all}}

**Challenge 11**

{{F:l2_ch11}}

**Challenge 12**

{{F:l2_ch12}}

### Common errors on DB Fiddle (real output)

**Unqualified `borrower_id` in a join:**

{{F:l2_e_ambiguous}}

**`SUM` in `WHERE`:**

{{F:l2_e_aggwhere}}

**An alias that was never defined** (`SELECT l.amount FROM loans;`):

{{F:l2_e_alias}}

**`= NULL` instead of `IS NULL`**: no error, and no rows. The silent mistake is the same in PostgreSQL.

{{F:l2_e_eqnull}}

**Lower-case text** (`WHERE state = 'maharashtra'`): no error, no rows.

{{F:l2_e_lower}}

**Checkpoint 10 on DB Fiddle.** In PostgreSQL, a `JOIN` with its `ON` left out is not run at all:

{{F:l2_e_joinnoon}}

That is safer than SQLite, which quietly pairs every row with every row. The trap still exists if you write `CROSS JOIN` (or list two tables with a comma and no condition). With `CROSS JOIN states s` in Challenge 12, each loan is counted once **per state in its region**:

{{F:l2_e_noon}}

These totals add up to 37,250, ten times the true 3,725, exactly as in the SQLite run: every loan was paired with all 10 states.
