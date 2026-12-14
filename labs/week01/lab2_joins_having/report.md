# Lab report: joins and HAVING practice (MySQL)

Week 1 · Wednesday · Lab L1 (guided) · Solutions with real MySQL output · Deccan Teaching Credit Society (fictional data)

## About this report

This is the **solution manual** for the Wednesday lab. Every query below was run on **MySQL 8.4** (server version 8.4.8) on **DB Fiddle** (www.db-fiddle.com, **Database: MySQL v8**) in December 2026. The Schema SQL box held `data/week01_society_mysql.sql`; the Query SQL box held one query at a time. The tables below are MySQL's **real replies**, copied by a script and checked against them, not typed by hand.

**Which database.** Tuesday's Steps 1–6: **12 borrowers, 16 loans and 10 states**, without Pooja's test loan L119 from Tuesday's Step 10. The check query `SELECT COUNT(*) AS n_loans FROM loans;` returned **16**. Pooja Sharma (B12) therefore has **no loan** today, and several answers turn on that.

**How to read each answer.** Every challenge shows one correct query, MySQL's output, what the output means, and a **line-by-line** reading of the query. The words in bold in those readings are explained in the manual's **Glossary**.

**Other correct queries.** A different query that returns the same rows is also correct. Some solutions have an extra `ORDER BY`, an `AS` name or a `ROUND`: MySQL does not promise any row order without `ORDER BY`, heads unnamed columns with the expression itself (`COUNT(*)`), and keeps four extra decimal places in averages. None of these changes a number. The website's **Check** button compares your rows with the model solution's rows, ignoring column names, and ignoring row order unless the task asks for an order (Challenges 4 and 12).

**Pictures.** The seven explanation pictures are the last frame of the animated pictures on the website's Wed tab (made by `code/make_pictures.py`); on the website each one plays step by step.

**Charts.** The two charts were drawn by `code/lab2_joins_having.py` (Python with pandas and matplotlib) from the same 16-loan data; every number in them equals the MySQL output shown next to them.

All names, places and amounts are **fictional**.

## Part 1 · Predict the row counts

| # | Query | MySQL returns |
| --- | --- | --- |
| 1 | INNER JOIN borrowers–loans | 16 |
| 2 | LEFT JOIN borrowers–loans | 17 |
| 3 | CROSS JOIN | 192 |
| 4 | LEFT JOIN … `WHERE l.loan_id IS NULL` | 1 |

1. **INNER JOIN: 16.** One row per matching (borrower, loan) pair. Every loan has exactly one borrower, so there is one row per loan. Pooja has no loan, so she is dropped.
2. **LEFT JOIN: 17.** The same 16 rows, plus Pooja with `NULL` in the loan columns, because a LEFT JOIN keeps every row of the left table, `borrowers`.
3. **CROSS JOIN: 192.** Every borrower is paired with every loan: 12 × 16 = 192. This is what MySQL does, silently, when you forget `ON`.
4. **Anti-join: 1.** After the LEFT JOIN, only Pooja's row has `loan_id` empty (`NULL`), so `WHERE l.loan_id IS NULL` keeps exactly her.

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

If Pooja's L119 is still in the database (for example, in Workbench you did not run the `DELETE` line, or the Schema SQL box held Tuesday's full script), Part 1 gives these numbers instead (Pooja then has a loan, and there are 17 loans):

| # | Query | MySQL returns with L119 |
| --- | --- | --- |
| 1 | INNER JOIN | 17 |
| 2 | LEFT JOIN | 17 |
| 3 | CROSS JOIN | 204 |
| 4 | Anti-join | 0 |

![INNER JOIN and LEFT JOIN](img/pic_w1a.png)

*Picture 1. INNER JOIN keeps matching pairs only; LEFT JOIN keeps every borrower, with NULL where there is no loan.*

![CROSS JOIN and the forgotten ON](img/pic_w1b.png)

*Picture 2. Every borrower × every loan = 192 rows. In MySQL a JOIN without ON does the same, silently.*

![Anti-join](img/pic_w1c.png)

*Picture 3. LEFT JOIN, then `IS NULL`: only Pooja is left.*

**Checkpoint 1.** The LEFT JOIN keeps every row of the left table (borrowers). Pooja Sharma (B12) has no loan, so the INNER JOIN drops her but the LEFT JOIN keeps her once, with `NULL` loan columns: 16 + 1 = 17.

**Checkpoint 2.** 12 borrowers × 16 loans = 192. Each loan is paired with the wrong borrowers too, so any total or average computed on it is wrong, often by a factor of 12. In MySQL the danger is greater than in some other systems: a `JOIN` written without `ON` is **accepted** and behaves as a CROSS JOIN, with **no error message** (see Checkpoint 10). A row count far larger than the number of loans is the warning sign.

## Part 2 · The twelve challenges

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


`WHERE` keeps the two borrowers whose state is `'Maharashtra'`. Text goes in single quotes.

**Line by line.** `SELECT name, state` = show these two **columns**. `FROM borrowers` = read the borrowers **table**. `WHERE state = 'Maharashtra'` = keep only the **rows** where this **condition** is true; `'Maharashtra'` is a **string literal** (fixed text in single quotes).

**MySQL note.** MySQL compares text **without** caring about capitals (its default **collation** is case-insensitive), so `'maharashtra'` returns the same two rows:

Output (2 rows):

| name | state |
| --- | --- |
| Asha Patil | Maharashtra |
| Imran Shaikh | Maharashtra |


Many other database systems compare text exactly and would return 0 rows for `'maharashtra'`. Write text exactly as stored, so your query works everywhere.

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

**Line by line.** `>` is a **comparison operator** meaning "greater than". `amount > 200` is true for 220, 400, 260, 650, 300, 520 and 350, and false for the rest. A loan of exactly 200 would **not** pass; `>=` would include it.

<!--/web-->

### Challenge 3 · Count the defaults (Basic)

```sql
SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';
```

<!--web:ch-3-->

Output (1 row):

| n_default |
| --- |
| 4 |


Four of 16 loans are in default (L103, L109, L115, L116): a quarter of the loan book by count.

**Line by line.** MySQL first applies `WHERE status = 'Default'` (4 rows survive), then `COUNT(*)` counts the surviving rows. `COUNT(*)` is an **aggregate function**: it turns many rows into one number. `AS n_default` gives the result column a name (an **alias**).

Without `AS n_default`, MySQL heads the column with the expression itself:

Output (1 row):

| COUNT(*) |
| --- |
| 4 |


<!--/web-->

**Checkpoint 3.** Add an alias with `AS`: `SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';`

### Challenge 4 · Average loan by purpose (Intermediate)

```sql
SELECT purpose, ROUND(AVG(amount), 1) AS avg_amount
FROM loans
GROUP BY purpose
ORDER BY avg_amount DESC;
```

<!--web:ch-4-->

Output (5 rows):

| purpose | avg_amount |
| --- | --- |
| Housing | 460.0 |
| Agriculture | 259.0 |
| Education | 230.0 |
| Vehicle | 220.0 |
| MSME | 122.0 |


Housing loans are the biggest on average (₹4.6 lakh) and MSME loans the smallest (₹1.22 lakh). The order matters here, so `ORDER BY avg_amount DESC` is required. **Careful with Agriculture:** its average of 259 is pulled up by one large loan of 650. Four of the five farm loans are 220 or less. (On Tuesday's 17-loan database Education averages 178.3, because Pooja's ₹75 thousand loan is added; here it is 230.)

**Line by line.** `GROUP BY purpose` splits the 16 loans into 5 groups (Agriculture, Education, Housing, MSME, Vehicle). `AVG(amount)` computes the **mean** of each group. `ROUND(…, 1)` keeps one decimal place. `ORDER BY avg_amount DESC` sorts the groups, largest average first; `ORDER BY` may use the alias because it runs after `SELECT` in the **logical run order**.

Without `ROUND`, MySQL returns a **DECIMAL** with four extra decimal places (Workbench prints `259.0000`; DB Fiddle prints it shorter). Same numbers:

Output (5 rows):

| purpose | avg_amount |
| --- | --- |
| Housing | 460.0 |
| Agriculture | 259.0 |
| Education | 230.0 |
| Vehicle | 220.0 |
| MSME | 122.0 |


<!--/web-->

**Checkpoint 4.** No. Sorted, the farm loans are 95, 150, 180, 220 and 650. The mean (259) is above four of the five loans because of the single 650 loan. The **median**, 180, describes a typical farm loan better; report both, with the number of loans.

### Challenge 5 · Big lending purposes (Intermediate)

```sql
SELECT purpose, SUM(amount) AS total
FROM loans
GROUP BY purpose
HAVING SUM(amount) > 500;
```

<!--web:ch-5-->

Output (3 rows):

| purpose | total |
| --- | --- |
| Agriculture | 1295 |
| MSME | 610 |
| Housing | 920 |


Three purposes lend more than ₹5 lakh in total. Agriculture is the biggest line of business (₹12.95 lakh). Education (460) and Vehicle (440) fall below the cut. `HAVING` keeps or drops **whole groups** after their totals are known. MySQL returned the groups in the order shown (not alphabetical): without `ORDER BY`, no order is promised.

**Line by line.** `GROUP BY purpose` makes 5 groups; `SUM(amount)` adds each group's loans; `HAVING SUM(amount) > 500` then drops the groups whose total is 500 or less. `HAVING` is a filter on **groups**, and it is the only filter that can use an aggregate.

<!--/web-->

![GROUP BY and HAVING, Challenge 5](img/pic_w2b.png)

*Picture 4. Challenge 5 as a picture: GROUP BY drops each loan into the tray for its purpose, SUM adds each tray, and HAVING keeps the three trays above 500.*

**Checkpoint 5.** `WHERE` runs **before** `GROUP BY`, on single loans, when no total exists yet. The total per purpose exists only after grouping, and `HAVING` is the filter that runs after grouping. Putting `SUM` in `WHERE` makes MySQL refuse the query with `Invalid use of group function` (see *Common errors*).

### Challenge 6 · Repeat borrowers (Intermediate)

```sql
SELECT borrower_id, COUNT(*) AS n
FROM loans
GROUP BY borrower_id
HAVING COUNT(*) > 1;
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

**Line by line.** One group per `borrower_id`; `COUNT(*)` counts the loans in each group; `HAVING COUNT(*) > 1` keeps the borrowers with more than one.

<!--/web-->

### Challenge 7 · Loans with names (Intermediate)

```sql
SELECT l.loan_id, b.name, l.amount
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
ORDER BY l.loan_id;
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

**Line by line.** `FROM loans l` reads loans and gives it the **alias** `l`. `JOIN borrowers b` adds the borrowers table, alias `b` (plain `JOIN` is an **INNER JOIN**). `ON l.borrower_id = b.borrower_id` is the **join condition**: a loan row and a borrower row go together when their `borrower_id` values are equal. `l.loan_id` and `b.name` are **qualified column names**: they say which table each column comes from.

<!--/web-->

**Checkpoint 6.** 16 rows, the number of loans. Every loan has exactly one borrower (the **foreign key** guarantees the borrower exists, and `borrower_id` is the **primary key** of borrowers, so it is unique), so each loan matches exactly one borrower row.

### Challenge 8 · Default rate by state (Advanced)

```sql
SELECT b.state,
       ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 2) AS default_rate
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY b.state;
```

<!--web:ch-8-->

Output (9 rows):

| state | default_rate |
| --- | --- |
| Bihar | 1.0 |
| Gujarat | 0.0 |
| Kerala | 0.0 |
| Maharashtra | 0.0 |
| Punjab | 0.0 |
| Tamil Nadu | 0.0 |
| Telangana | 0.5 |
| Uttar Pradesh | 0.33 |
| West Bengal | 1.0 |


`CASE WHEN … THEN 1.0 ELSE 0 END` turns each loan into 1 (default) or 0 (not), so the **average** of that column is the **share** of loans in default: the same trick as the mean of a dummy variable in econometrics. Rajasthan is missing: Pooja has no loan, so there is nothing to average. Writing `1.0` makes the decimal intent clear, so the query gives a rate between 0 and 1 in every database.

**Line by line.** The join attaches each loan's borrower, so each loan now has a `state`. `CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END` is SQL's "if": 1.0 for a defaulted loan, 0 otherwise. `GROUP BY b.state` makes one group per state; `AVG(…)` of the 1s and 0s is the default rate; `ROUND(…, 2)` keeps two decimals. Without `ROUND`, Uttar Pradesh shows 0.33333.

The same result with the counts behind each rate:

Output (9 rows):

| state | n_loans | n_default | default_rate |
| --- | --- | --- | --- |
| Bihar | 1 | 1 | 1.0 |
| West Bengal | 1 | 1 | 1.0 |
| Telangana | 2 | 1 | 0.5 |
| Uttar Pradesh | 3 | 1 | 0.33 |
| Maharashtra | 4 | 0 | 0.0 |
| Gujarat | 2 | 0 | 0.0 |
| Kerala | 1 | 0 | 0.0 |
| Punjab | 1 | 0 | 0.0 |
| Tamil Nadu | 1 | 0 | 0.0 |


![Share of loans in default by state](outputs/default_rate_by_state.png)

<!--/web-->

![CASE turns a status into a rate](img/pic_w2c.png)

*Picture 5. Challenge 8 for Uttar Pradesh: CASE turns each loan into 1 or 0, and the average of those is the default rate, 0.33.*

**Checkpoint 7.** No. Bihar and West Bengal each have **one** loan, and it happens to be in default, so the "rate" of 1.0 is one event. Uttar Pradesh's 0.33 is 1 of 3. With so few loans (a tiny **sample size**) these rates say almost nothing about the states; a credit officer would look at many more loans, and at the borrowers' purpose and income, before changing policy.

### Challenge 9 · Members with no loan (Advanced)

```sql
SELECT b.name
FROM borrowers b
LEFT JOIN loans l ON l.borrower_id = b.borrower_id
WHERE l.loan_id IS NULL;
```

<!--web:ch-9-->

Output (1 row):

| name |
| --- |
| Pooja Sharma |


The LEFT JOIN keeps every borrower; borrowers with no loan get `NULL` in the loan columns. `WHERE l.loan_id IS NULL` keeps only those. This pattern is called an **anti-join**. For the society, Pooja is a member who has never borrowed: a possible new customer, or a sign that young members do not find a suitable product.

**Line by line.** `FROM borrowers b` comes first, so borrowers is the **left** table. `LEFT JOIN loans l ON …` attaches every matching loan, and a row of `NULL`s where there is none. `WHERE l.loan_id IS NULL` keeps the rows where no loan was attached. `loan_id` is a good column to test because it is the primary key of loans and is never `NULL` for a real loan.

<!--/web-->

**Checkpoint 8.** In a LEFT JOIN, a borrower with no matching loan gets `NULL` in every loan column, and `IS NULL` tests for exactly that. `= NULL` never matches anything, because `NULL` means "unknown" and comparing anything with an unknown gives "unknown", not true. MySQL ran it: `= NULL` returns 0 rows and **no error**, which makes the mistake easy to miss.

Output: **0 rows** (only the column headings):

| name |
| --- |


### Challenge 10 · States lending over ₹4 lakh (Advanced)

```sql
SELECT b.state, SUM(l.amount) AS total
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
HAVING SUM(l.amount) > 400
ORDER BY total DESC;
```

<!--web:ch-10-->

Output (4 rows):

| state | total |
| --- | --- |
| Maharashtra | 750 |
| Gujarat | 660 |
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


**Line by line.** Join (to get each loan's state) → group by state → `SUM(l.amount)` per state → `HAVING` drops states with 400 or less → sort, largest first.

<!--/web-->

**Checkpoint 9.** `WHERE` filters single rows before the groups exist, so it cannot use a group total. MySQL answers `Invalid use of group function` (Workbench: Error Code 1111). Group conditions go in `HAVING`.

### Challenge 11 · Risky purposes (Advanced)

```sql
SELECT purpose, COUNT(*) AS defaults
FROM loans
WHERE status = 'Default'
GROUP BY purpose
HAVING COUNT(*) >= 2;
```

<!--web:ch-11-->

Output (1 row):

| purpose | defaults |
| --- | --- |
| MSME | 2 |


Only MSME has two or more defaults (L103 and L109). This query uses **both** filters: `WHERE` keeps defaulted loans (a row condition), and `HAVING` keeps purposes with at least two of them (a group condition). MSME loans are small, high-rate loans to micro, small and medium enterprises, which is where defaults usually cluster.

**Line by line.** `WHERE` first: 4 defaulted loans remain. `GROUP BY purpose`: MSME (2), Education (1), Agriculture (1). `HAVING COUNT(*) >= 2`: only MSME stays.

<!--/web-->

![The order MySQL runs Challenge 11](img/pic_w2a.png)

*Picture 6. Challenge 11 stage by stage, in MySQL's logical run order: FROM (16 rows) → WHERE (4 rows) → GROUP BY (3 groups) → HAVING (1 group) → SELECT → ORDER BY.*

### Challenge 12 · Lending by region (Advanced)

```sql
SELECT s.region, SUM(l.amount) AS total
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN states s ON s.state = b.state
GROUP BY s.region
ORDER BY total DESC;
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

**Line by line.** The first `JOIN … ON` gives each loan its borrower's `state`; the second `JOIN … ON s.state = b.state` gives each loan its `region`. Each `JOIN` has its **own** `ON`. Then group by region, sum, and sort.

The same result with the number of loans per region:

Output (5 rows):

| region | n_loans | total |
| --- | --- | --- |
| West | 6 | 1410 |
| South | 4 | 1025 |
| North | 1 | 650 |
| Central | 3 | 500 |
| East | 2 | 140 |


![Total lending by region](outputs/lending_by_region.png)

<!--/web-->

![Three tables in one query](img/pic_w2d.png)

*Picture 7. Challenge 12: loan L108 finds its borrower (B06, Punjab) through the first ON, and Punjab finds its region (North) through the second ON. GROUP BY region then adds the amounts.*

**Checkpoint 10.** MySQL does **not** stop you. Without `ON`, `JOIN states s` is accepted and pairs every loan with all 10 states: 16 × 10 = 160 rows, and the total becomes 37,250 instead of 3,725, ten times too big. MySQL ran it:

Output (1 row):

| n_rows | total |
| --- | --- |
| 160 | 37250 |


By region, each loan is counted once **per state in that region** (South has 3 states, so its total is 3 × 3,725):

Output (5 rows):

| region | total |
| --- | --- |
| South | 11175 |
| East | 7450 |
| North | 7450 |
| West | 7450 |
| Central | 3725 |


## Part 3 · Reflection: an example

Students write their own question. One example, run on MySQL:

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

## Common errors (real MySQL output)

Each query below has one deliberate mistake. DB Fiddle shows the message in a red **Query Error** box; MySQL Workbench shows the same message in the Output panel after an error code.

**1. Unqualified `borrower_id` in a join** (`SELECT borrower_id, name, amount FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;`). Error Code 1052.

MySQL refuses it with the error `Column 'borrower_id' in field list is ambiguous`


The column exists in both tables. Write `l.borrower_id` or `b.borrower_id`.

**2. `SUM` in `WHERE`** (`SELECT purpose, SUM(amount) FROM loans WHERE SUM(amount) > 500 GROUP BY purpose;`). Error Code 1111.

MySQL refuses it with the error `Invalid use of group function`


"Group function" is MySQL's name for an aggregate function. Move the condition to `HAVING`.

**3. An alias that was never defined** (`SELECT l.amount FROM loans;`). Error Code 1054.

MySQL refuses it with the error `Unknown column 'l.amount' in 'field list'`


Write `FROM loans l`.

**4. A misspelt table** (`SELECT * FROM loan;`). Error Code 1146.

MySQL refuses it with the error `Table 'week01.loan' doesn't exist`


`week01.loan` means "the table `loan` in the database `week01`". The table is `loans`.

**5. A plain column next to an aggregate, with no GROUP BY** (`SELECT purpose, SUM(amount) AS total FROM loans;`). Error Code 1140.

MySQL refuses it with the error `In aggregated query without GROUP BY, expression #1 of SELECT list contains nonaggregated column 'week01.loans.purpose'; this is incompatible with sql_mode=only_full_group_by`


MySQL 8's **ONLY_FULL_GROUP_BY** check: every column in `SELECT` must be in `GROUP BY` or inside an aggregate. Add `GROUP BY purpose`.

**6. A missing semicolon between two queries** (`SELECT name FROM borrowers WHERE state = 'Bihar'` then, on line 2, `SELECT name FROM borrowers;`). Error Code 1064.

MySQL refuses it with the error `You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near 'SELECT name FROM borrowers' at line 2`


A **syntax error**: MySQL read the two queries as one and got lost at the start of line 2. The mistake is just **before** the text after "near".

**7. `= NULL` instead of `IS NULL`**: no error, 0 rows (Checkpoint 8).

**8. A JOIN without ON**: no error, totals ten times too big (Checkpoint 10). Always check the row count after a join.

**9. Two things MySQL forgives that other databases do not.** Lower-case text matches (Challenge 1). Text in double quotes is read as text:

Output (1 row):

| n_default |
| --- |
| 4 |


Both run in MySQL. Many other database systems refuse `"Default"` (they read double quotes as a column name) and return no rows for `'maharashtra'`. Write text exactly as stored, in single quotes.
