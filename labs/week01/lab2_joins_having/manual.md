# Joins and HAVING practice (MySQL)

Week 1 · Wednesday · Lab L1 (guided) · 60 minutes · Deccan Teaching Credit Society (fictional data) · MySQL 8

## Aim

Practise the two ideas that trip people up most in SQL: **joining tables** (putting rows of two tables side by side when they share a value) and **filtering groups with HAVING** (keeping or dropping whole groups after they have been summed or counted). You first predict how many rows four joins return, then solve twelve challenges on the society's loan database, from one-table warm-ups to three-table joins, and finish by writing your own business question.

You do the whole lab in **MySQL 8**, the database system used by most websites and by many banks' and government departments' reporting systems. You run it in **MySQL Workbench** on the lab PCs, on the database you built on Tuesday, or **in the browser on DB Fiddle** (nothing to install).

Every technical word is explained in plain language the first time it appears (in *italics after the word*), and again in the **Glossary** at the end of this manual. If a word stops you, look it up there before you ask.

All names, states and amounts are **fictional** and for teaching only.

## Learning outcomes

By the end of this lab you can:

1. Predict the number of rows an **INNER JOIN**, a **LEFT JOIN** and a **CROSS JOIN** return, and explain the difference.
2. Find rows with **no match** using `LEFT JOIN … WHERE … IS NULL` (an **anti-join**).
3. Choose correctly between `WHERE` (filters single rows, before grouping) and `HAVING` (filters groups, after grouping).
4. Turn a yes/no column into a **rate** with `AVG(CASE WHEN … THEN 1.0 ELSE 0 END)`.
5. Join **three** tables to summarise lending by region.
6. Read MySQL's error messages and fix the query that caused them.

## Words you need before you start

You met most of these on Monday and Tuesday. Read them once now; the Glossary at the end has the full list.

| Word | What it means here |
| --- | --- |
| **Database** | An organised store of related tables. Today's database is called `week01`. |
| **Table** | A grid of data about one kind of thing: `borrowers`, `loans` or `states`. |
| **Row** (record) | One line of a table: one borrower, one loan or one state. |
| **Column** (field) | One kind of information that every row has, such as `amount` or `state`. |
| **MySQL** | A free, widely used *database management system (DBMS)*: the program that stores the tables and answers your questions. "MySQL 8" means version 8. |
| **SQL** | *Structured Query Language*, the language you type to ask the DBMS a question. Said "S-Q-L" or "sequel". |
| **Query** | One question written in SQL, such as `SELECT COUNT(*) FROM loans;`. It ends with a **semicolon** `;`. |
| **Keyword** | A word with a fixed meaning in SQL: `SELECT`, `FROM`, `WHERE`, `JOIN`, `GROUP BY`. Written in capitals by habit; MySQL accepts lower case too. |
| **Clause** | One part of a query that starts with a keyword: the `WHERE` clause is `WHERE amount > 200`. |
| **Result** (result set) | The small table MySQL sends back for a query. |
| **Primary key** | The column whose value is different on every row and identifies it: `borrower_id` in `borrowers`, `loan_id` in `loans`, `state` in `states`. |
| **Foreign key** | A column that points to the primary key of another table: `loans.borrower_id` says which borrower took the loan. Joins follow these pointers. |
| **NULL** | "No value here". Not zero and not an empty word: it means *unknown* or *missing*. |

**The three tables.**

- `borrowers`: `borrower_id`, `name`, `state`, `age`, `income_lakh` (annual income in ₹ lakh), `occupation`. 12 rows.
- `loans`: `loan_id`, `borrower_id`, `amount` (in **₹ thousand**, so ₹2 lakh = 200), `purpose`, `rate` (interest, % a year), `status` (`Active`, `Repaid` or `Default`). 16 rows.
- `states`: `state`, `region` (West, North, Central, East, South). 10 rows.

A loan is in **default** when the borrower has stopped repaying it. The **default rate** is the share of loans in default: 1 default out of 4 loans is a rate of 0.25 (25%).

## Tools you need (all free)

| Tool | What it is for | How to get it |
| --- | --- | --- |
| **MySQL Workbench** (lab PCs, first choice) | The free desktop program from the makers of MySQL. You type SQL in a query tab and see the result in a grid | Installed on the lab PCs with MySQL Server 8. At home: MySQL Installer for Windows (dev.mysql.com/downloads), "Developer Default" |
| **DB Fiddle** (at home, or if Workbench is not available) | A free website that runs a real MySQL 8 server for you. Paste the database once, then type each query and press **Run**. No installation, no sign-in | **www.db-fiddle.com**, set **Database: MySQL v8** (see below) |
| **The course website** | Week 1 page, **Wed · Lab** tab. **Check** marks your answer, **Hint** helps | Open `week01_databases_sql.html`. Its practice boxes run a small practice engine inside your browser (not a full MySQL server); every query in this lab gives the same answer there as in MySQL, and errors are shown in MySQL's words |

**Terms in this table.** A **server** is a program that waits for requests and answers them; the MySQL server is the part that holds the data. A **client** is the program you type into (Workbench, or DB Fiddle's page) that sends your SQL to the server and shows the reply.

## Get the database ready (before the class starts)

Today's lab uses the database you built on Tuesday, **as Steps 1–6 built it: 12 borrowers, 16 loans, 10 states.** It does **not** include Pooja's test loan L119 from Tuesday's Step 10. The row counts you predict in Part 1 depend on this: with L119, Pooja would have a loan and every count would change.

The course file `data/week01_society_mysql.sql` (also printed at the end of this manual) builds all of it. It is a **script**: *a text file holding many SQL statements that run one after another.* What its lines do:

| Line in the script | What it does, in plain words |
| --- | --- |
| `CREATE DATABASE IF NOT EXISTS week01;` | Make an empty database called `week01`, unless one already exists |
| `USE week01;` | "From now on, every table I name is inside `week01`" |
| `DROP TABLE IF EXISTS loans, borrowers, states;` | Delete old copies of the three tables, so the script can be run again safely |
| `CREATE TABLE borrowers( … );` | Make the empty table and say what each column holds (its **data type**, see below) and which rules it must follow |
| `START TRANSACTION; … COMMIT;` | A **transaction**: *a group of changes that are saved together, or not at all.* `COMMIT` means "save them now" |
| `INSERT INTO loans VALUES('L101', 'B01', 150, …);` | Add one row |

**Data types used** (*the kind of value a column may hold*): `VARCHAR(40)` is text of up to 40 characters; `INT` is a whole number; `DECIMAL(4,1)` is a number with up to 4 digits, 1 of them after the decimal point, such as `12.5`. The rules: `NOT NULL` (*a value must be given*), `CHECK (amount > 0)` (*the value must pass this test*), `PRIMARY KEY` and `FOREIGN KEY … REFERENCES …` (see *Words you need*).

### Route A · MySQL Workbench (lab PCs)

1. Open **MySQL Workbench**. On the home screen, click the connection tile (on the lab PCs it is usually **Local instance MySQL80**). Type the password the lab in-charge gives you. A **connection** is *the link between Workbench (the client) and the MySQL server.*
2. In the **Navigator** on the left, under **SCHEMAS**, click the refresh arrows. The `week01` database you built on Tuesday is there. Double-click it: its name turns **bold**, which means it is the *default schema* and every query in this tab uses it. (In MySQL, *schema* and *database* mean the same thing.)
3. Tuesday's Step 10 added Pooja's test loan L119, and Workbench saved it. Today's counts are for the **16** original loans, so delete it. In the query tab, type this line, put the cursor on it and press **Ctrl+Enter** (the lightning bolt with a cursor: *run only the statement under the cursor*): `DELETE FROM loans WHERE loan_id = 'L119';`. `DELETE FROM … WHERE …` *removes the rows that pass the condition*: here, exactly one loan. The **Output** panel says `1 row(s) affected` (or `0 row(s) affected` if you never added L119).
4. Type `SELECT COUNT(*) FROM loans;` and press **Ctrl+Enter**. The **Result Grid** must show **16**.
5. **No `week01` under SCHEMAS** (a different PC, or Tuesday did not finish)? **File → Open SQL Script…**, choose `week01_society_mysql.sql`, and click the **lightning bolt** above the script (**Execute the selected portion of the script or everything**, **Ctrl+Shift+Enter**). The Output panel lists one green tick per statement. Refresh SCHEMAS, double-click `week01`, and do step 4. Running the script again is always safe: it deletes and rebuilds the three tables (and removes anything else you put in them).
6. Open a new query tab for today's queries: **File → New Query Tab** (**Ctrl+T**). Errors appear in the Output panel with a red circle, an **error code** and the message, for example `Error Code: 1111. Invalid use of group function`. The message after the code is the same text DB Fiddle shows.

### Route B · DB Fiddle (in the browser)

![How DB Fiddle runs your MySQL](img/pic_wdf.png)

*Picture 1. How DB Fiddle works. The left box (Schema SQL) builds the database; the right box (Query SQL) asks your question; **Run** rebuilds the database and then answers under **Results**. A mistake gives a red Query Error box.*

1. Open **www.db-fiddle.com**. At the top left click **Database:** and choose **MySQL v8** in the list. The top bar must now say **Database: MySQL v8**.
2. Copy **all** of `data/week01_society_mysql.sql` and paste it into the left box, **Schema SQL**. (*Schema* means *the structure of a database: its tables and columns*. On DB Fiddle the Schema SQL box is the place for everything that builds the database.)
3. In the right box, **Query SQL**, type `SELECT COUNT(*) FROM loans;` and press **Run** (top bar) or **Ctrl+Enter**. The **Results** panel below must show one column called `COUNT(*)` with the value **16**.

![DB Fiddle with Database: MySQL v8. Left: the Schema SQL box with the setup script. Right: the Query SQL box with a query. Below: the Results panel](img/mysql_result.png)

4. From now on, leave the Schema SQL box alone. Each query of this lab goes in the Query SQL box; replace it each time and press **Run**. Every Run rebuilds the database from the Schema SQL box, so you cannot damage it.
5. If a query has a mistake, DB Fiddle shows a red **Query Error** box with MySQL's message, and a red note at the top right. Read the message (see *If something goes wrong*), fix the query and run again.

![A query with a mistake: DB Fiddle shows "Query Error: Invalid use of group function"](img/mysql_error.png)

You can put **several** queries in the Query SQL box, each ending with `;`. DB Fiddle then shows one result per query, labelled Query #1, Query #2 and so on.

### Route C · The course website

Nothing to do. The **Wed** tab loads the 16-loan database for you. Use it for **Check** and **Hint**; use Workbench or DB Fiddle to see MySQL's own answers and messages.

**Check (every route):** `SELECT COUNT(*) FROM loans;` must return **16**. If you see 17, Pooja's test loan L119 is still in your database: run the `DELETE` line of Route A, step 3 (DB Fiddle: rebuild from the script).

## Background recap

Each idea, with the words it uses:

- **Alias** (*a short nickname for a table or a column, valid only inside one query*). `FROM loans l` lets you write `l.amount` instead of `loans.amount`. `COUNT(*) AS n_default` names a result column `n_default`. The word **AS** introduces a column alias.
- **Qualified column name** (*`table.column` or `alias.column`*). `l.borrower_id` means "the `borrower_id` column of the table I called `l`". You need it when two tables have a column with the same name.
- **Join** (*combine two tables into one wider table, row by row, wherever a condition is true*). `FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id` puts each loan next to its borrower. **ON** gives the **join condition** (*the test that decides which rows belong together*).
- **INNER JOIN** (plain `JOIN` means the same): keeps only **pairs that match**. A borrower with no loan disappears.
- **LEFT JOIN** (also written `LEFT OUTER JOIN`): keeps **every row of the left table** (the one named first), and fills the right side with `NULL` when nothing matches.
- **CROSS JOIN**: pairs **every row with every row** (also called the **Cartesian product**). 12 borrowers × 16 loans = 192 rows. In MySQL you get one by accident when you forget `ON`: MySQL accepts `JOIN` without `ON` and treats it as a CROSS JOIN, **with no error**.
- **Aggregate function** (*a function that turns many values into one*): `COUNT(*)` counts rows, `SUM(amount)` adds, `AVG(amount)` takes the mean, `MIN` and `MAX` find the smallest and largest.
- **GROUP BY** (*split the rows into groups that share a value, then compute one aggregate per group*). `GROUP BY purpose` gives one result row per purpose.
- **HAVING** (*a filter on groups, written after GROUP BY*). `HAVING SUM(amount) > 500` keeps only groups whose total is above 500.
- **WHERE** (*a filter on single rows, before any grouping*). `WHERE status = 'Default'` keeps only defaulted loans.
- **ORDER BY** (*sort the result*). `ASC` means smallest first (the default); `DESC` means largest first.
- **Logical run order.** You write `SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY`, but MySQL works through it in this order: `FROM`/`JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY`. So `WHERE` sees single rows and `HAVING` sees groups. That is the whole reason both exist.
- **NULL tests.** You test for "no value" with `IS NULL` (or `IS NOT NULL`), never with `= NULL`. Comparing anything with an unknown gives "unknown", which is not true, so `= NULL` matches nothing.

The units: `amount` in **₹ thousand** (₹2 lakh = 200), `rate` in % a year.

![The order MySQL runs a query](img/pic_w2a.png)

*Picture 2. The logical run order, using Challenge 11. FROM takes all 16 loans; WHERE keeps the 4 defaults (a row filter); GROUP BY makes groups; HAVING keeps the groups with at least 2 (a group filter); only then SELECT and ORDER BY. That is why WHERE can never use SUM or COUNT.*

## Four things MySQL does its own way

Other database systems behave differently on these points, so it is worth knowing them. Every one was checked on DB Fiddle with MySQL 8.4.

1. **Capitals in text do not matter.** `WHERE state = 'maharashtra'` finds the two Maharashtra borrowers. MySQL's default **collation** (*the rule for comparing and sorting text*) is **case-insensitive** (*ignores the difference between capital and small letters*). Many other database systems return 0 rows here, so still write text exactly as it is stored.
2. **Double quotes make text.** `WHERE status = "Default"` works in MySQL. In standard SQL, double quotes name a column, so write text in **single** quotes `'Default'`: your query then works in every database.
3. **A JOIN without ON is accepted** and pairs every row with every row (a CROSS JOIN). Totals become far too big, and there is **no error** (Checkpoint 10).
4. **Columns in SELECT must be grouped.** `SELECT purpose, SUM(amount) FROM loans;` is refused with a message that ends `this is incompatible with sql_mode=only_full_group_by`. **sql_mode** is *a MySQL setting that switches strict checks on or off*; `ONLY_FULL_GROUP_BY` (on by default in MySQL 8) means: every column in `SELECT` must be in `GROUP BY` or inside an aggregate function. The fix is to add `GROUP BY purpose`.

**What looks different on the screen.**

- **Column headings.** A result column you do not name is headed with the expression itself: `COUNT(*)`, `AVG(amount)`. Give every computed column a name with `AS`.
- **Decimals.** `AVG` of whole numbers gives a **DECIMAL** with four extra places: Workbench shows `259.0000`, DB Fiddle shows `259.0`. The number is the same. **ROUND** (*round to a number of decimal places*) tidies it: `ROUND(AVG(amount), 1)`.
- **Order.** Without `ORDER BY`, MySQL may list groups in any order (Challenge 5 comes back Agriculture, MSME, Housing). When order matters, or when you compare with a partner, add `ORDER BY`.

## The plan for the hour

| Minutes | Part | What you do |
| --- | --- | --- |
| 00–08 | 1 Predict the row counts | Four joins: predict on paper, then run |
| 08–48 | 2 Join and HAVING challenges | Basic 1–3 and Intermediate 4–7 in class; Advanced 8–12 if you are fast, otherwise homework |
| 48–60 | 3 Reflect and hand in | Your own business question and query; save and push |

## Part 1 · Predict the row counts (8 min)

Write your prediction for each query **before** you run it. A wrong prediction is where a join bug hides. On the website, pick a number, then press **Run**. In Workbench or on DB Fiddle, run the query; the answer is in a column headed `COUNT(*)`.

`COUNT(*)` counts the rows that the rest of the query produces, so here it tells you how many rows each join makes.

| # | Query | My prediction | MySQL says |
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

Read it line by line: take every borrower (`FROM borrowers b`); attach each of their loans, or `NULL` if they have none (`LEFT JOIN … ON …`); sort by borrower and then by loan (`ORDER BY`, two columns); show four columns (`SELECT`).

**Checkpoint 1.** Why does the LEFT JOIN return one more row than the INNER JOIN? Which borrower is it?

**Checkpoint 2.** Where does the number in query 3 come from? Why is a forgotten `ON` dangerous in a report, especially in MySQL?

**After you have run the four queries** (not before: they show the answers), these three pictures explain them. On the website, the same pictures move step by step below the prediction boxes.

![INNER JOIN and LEFT JOIN](img/pic_w1a.png)

*Picture 3. INNER JOIN keeps only the pairs that match, so Pooja (no loan) disappears. LEFT JOIN keeps every borrower of the left table and fills Pooja's loan columns with NULL. Asha appears twice because she has two loans.*

![CROSS JOIN and the forgotten ON](img/pic_w1b.png)

*Picture 4. A CROSS JOIN pairs every borrower with every loan: 12 × 16 = 192 rows. In MySQL a JOIN with no ON does the same, without any error: in Challenge 12 it would make the total ten times too big.*

![Anti-join: who has no loan?](img/pic_w1c.png)

*Picture 5. The anti-join: after the LEFT JOIN, `WHERE l.loan_id IS NULL` keeps only the rows that found no loan. `= NULL` is never true, so it returns 0 rows.*

## Part 2 · Join and HAVING challenges (40 min)

On the website: pick a challenge on the left, write your query, press **Run** to see the result, then **Check**. Use **Hint** before **Show a solution**. In Workbench or on DB Fiddle, write each query and compare your result with a partner's.

Save every query you write in one file, `week01_lab2.sql`, with a **comment** line above each: `-- Challenge 4`. A comment is *text MySQL ignores*: everything after `--` and a space, to the end of the line.

### Basic (one table)

**Challenge 1 · Borrowers in Maharashtra.** List the `name` and `state` of every borrower from Maharashtra.
Hint: `SELECT … FROM borrowers WHERE state = '…'`. Text such as `'Maharashtra'` is a **string literal**: *a fixed piece of text inside the query*, written in single quotes.

**Challenge 2 · Loans above ₹2 lakh.** Show `loan_id` and `amount` for loans above ₹2 lakh. Amounts are in ₹ thousand, so ₹2 lakh is 200.
Hint: `WHERE amount > 200`. `>` is a **comparison operator** (*a symbol that compares two values*): `=` equal, `<>` not equal, `>` greater, `<` smaller, `>=` at least, `<=` at most.

**Challenge 3 · Count the defaults.** How many loans are in default? Return one number.
Hint: `COUNT(*)` with `WHERE status = 'Default'`

**Checkpoint 3.** In Challenge 3 MySQL heads the result column `COUNT(*)`. How would you give it the name `n_default`?

### Intermediate (GROUP BY, HAVING, a first join)

**Challenge 4 · Average loan by purpose.** For each purpose, return the purpose and the average amount, **highest average first**.
Hint: `GROUP BY purpose`, then `ORDER BY` the average `DESC`. Wrap the average in `ROUND(…, 1)` for a tidy result.

**Challenge 5 · Big lending purposes.** Which purposes have total lending above ₹5 lakh (500)? Return purpose and total.
Hint: `GROUP BY purpose HAVING SUM(amount) > 500`

**Challenge 6 · Repeat borrowers.** Which borrowers have more than one loan? Return `borrower_id` and the number of loans.
Hint: `GROUP BY borrower_id HAVING COUNT(*) > 1`

**Challenge 7 · Loans with names.** Return `loan_id`, the borrower's `name` and `amount` for every loan.
Hint: `FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id`

**Checkpoint 4.** In Challenge 4, the agricultural loans are 150, 220, 180, 650 and 95. Is their average (the **mean**: *add them up and divide by how many there are*) a good description of a "typical" farm loan? What would you report instead? (Hint: the **median** is *the middle value when the numbers are sorted*.)

**Checkpoint 5.** In Challenge 5, why must the condition go in `HAVING` and not in `WHERE`? Try `WHERE SUM(amount) > 500` and read MySQL's message.

**Checkpoint 6.** How many rows does Challenge 7 return, and why exactly that number?

### Advanced (CASE, anti-joins, three tables)

**Challenge 8 · Default rate by state.** For each state with loans, return the state and the **share** of its loans in default (a number between 0 and 1).
Hint: `AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END)` after a `JOIN`, `GROUP BY b.state`. **CASE** is *SQL's "if": `CASE WHEN test THEN value1 ELSE value2 END` gives value1 when the test is true and value2 otherwise.* Here it turns each loan into 1 (default) or 0 (not), and the average of those 1s and 0s is the share of defaults.

**Challenge 9 · Members with no loan.** Find the name of every borrower who has no loan.
Hint: `LEFT JOIN loans l …`, then `WHERE l.loan_id IS NULL`. This pattern is an **anti-join**: *keep the rows of one table that have no match in the other.*

**Challenge 10 · States lending over ₹4 lakh.** Return each state whose total lending is above ₹4 lakh (400), with the total.
Hint: `JOIN` loans to borrowers, `GROUP BY b.state`, then `HAVING SUM(l.amount) > 400`

**Challenge 11 · Risky purposes.** Return each purpose with at least 2 defaulted loans, and its number of defaults.
Hint: `WHERE status = 'Default'` first, then `GROUP BY purpose HAVING COUNT(*) >= 2`

**Challenge 12 · Lending by region.** Return each region and its total lending, using all three tables, largest first.
Hint: loans → borrowers on `borrower_id`, borrowers → states on `state`; `GROUP BY s.region`. Every `JOIN` needs its own `ON`.

**Checkpoint 7.** In Challenge 8 two states have a default rate of 1. Should a credit officer stop lending in those states? Look at how many loans each has (the **sample size**, *the number of cases behind a figure*).

**Checkpoint 8.** In Challenge 9, why does `WHERE l.loan_id IS NULL` find the borrower with no loan? What happens if you write `= NULL` instead?

**Checkpoint 9.** In Challenge 10, why can you not write `WHERE SUM(l.amount) > 400`? What does MySQL say?

**Checkpoint 10.** In Challenge 12, if you forget the `ON` after `JOIN states s`, does MySQL stop you? How many rows go into the sum, and is the total too big or too small?

## Part 3 · Reflect and hand in (12 min)

Write **one business question** for the society's manager that a JOIN answers, and the query that answers it. Example of the format (make your own):

```
Question: Which occupations are behind our defaulted loans, and how big are those loans?
Query:    SELECT b.occupation, l.loan_id, l.amount, l.purpose
          FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id
          WHERE l.status = 'Default'
          ORDER BY l.amount DESC;
```

On the website, type it in the box and press **Run my query**. On DB Fiddle, put it in the Query SQL box and press **Run**; in Workbench, press **Ctrl+Enter**. Then:

1. Check that all seven Basic and Intermediate challenges are right (compare with a partner, or with the website's **Check**).
2. Save your queries as `week01_lab2.sql` and push it to your GitHub lab portfolio, folder `week01/`.
   - **Workbench:** **File → Save Script As…**.
   - **DB Fiddle:** copy each query into one text file, with a `-- Challenge n` line above each. Then, with your business question's query in the Query SQL box, click **Save** in the top bar and copy the new link from the address bar. Hand in that link with your file.
3. Add your business question and query to your reflection log.

## If something goes wrong

Every message below was produced by MySQL 8.4 on DB Fiddle while testing this lab. Workbench shows the same text after an error code.

| MySQL shows | It means | Do this |
| --- | --- | --- |
| Part 1 gives 17, 17, 204, 0 | Pooja's L119 is in your database | Rebuild from `week01_society_mysql.sql` (DB Fiddle: paste it into Schema SQL again) |
| `Column 'borrower_id' in field list is ambiguous` (Error Code 1052) | Both tables have `borrower_id`, and MySQL does not know which you mean. The **field list** is *the list of columns after SELECT* | Write `l.borrower_id` or `b.borrower_id` |
| `Invalid use of group function` (Error Code 1111) | You put `SUM`, `COUNT` or `AVG` in `WHERE`. A **group function** is MySQL's name for an aggregate function | Move that condition to `HAVING`, after `GROUP BY` |
| `Unknown column 'l.amount' in 'field list'` (Error Code 1054) | You used the alias `l` but did not define it | Write `FROM loans l` (the alias goes right after the table name) |
| `Table 'week01.loan' doesn't exist` (Error Code 1146) | A misspelt table name (`loan` instead of `loans`) | Check the spelling; the tables are `borrowers`, `loans`, `states` |
| `… contains nonaggregated column 'week01.loans.purpose'; this is incompatible with sql_mode=only_full_group_by` (Error Code 1140) | A plain column in SELECT next to an aggregate, with no `GROUP BY` | Add `GROUP BY purpose` |
| `You have an error in your SQL syntax; … near 'SELECT name FROM borrowers' at line 2` (Error Code 1064) | A **syntax error**: *MySQL could not read the query's grammar*. Here a `;` was missing at the end of line 1, so two queries ran together | Look just **before** the text after "near": end each query with `;` |
| `WHERE … = NULL` returns 0 rows, and no error | `= NULL` is never true | Write `IS NULL` |
| Totals far too big (for example West = 7450, 160 rows) | A `JOIN` without `ON`, or a `CROSS JOIN` | Give every `JOIN` its own `ON …` |
| `259.0000` | MySQL keeps four extra decimal places in an average | `ROUND(AVG(amount), 1)` |
| "The right rows, in the wrong order" on the website | Your `ORDER BY` is missing or reversed | Add `ORDER BY … DESC` |
| Workbench: `Error Code: 1046. No database selected` | Workbench does not know which database to use | Double-click `week01` under SCHEMAS, or run `USE week01;` first |

## Glossary

Every technical word used in this lab, in plain language, in alphabetical order.

| Word | Plain meaning | Example from this lab |
| --- | --- | --- |
| **Aggregate function** | A function that turns many values into one value. MySQL also calls it a *group function* | `COUNT(*)`, `SUM(amount)`, `AVG(amount)`, `MIN`, `MAX` |
| **Alias** | A short nickname for a table or a column, valid only inside one query | `FROM loans l`; `COUNT(*) AS n_default` |
| **Ambiguous column** | A column name that exists in two joined tables, so MySQL cannot tell which one you mean | `borrower_id` in `loans` and `borrowers` |
| **Anti-join** | Keeping the rows of one table that have **no** match in another: `LEFT JOIN` + `WHERE … IS NULL` | Borrowers with no loan (Challenge 9) |
| **AS** | The keyword that gives a column (or table) an alias | `SUM(amount) AS total` |
| **ASC / DESC** | Sort smallest first (ascending, the default) / largest first (descending) | `ORDER BY total DESC` |
| **AVG** | The mean: add the values and divide by how many there are. Skips NULLs | `AVG(amount)` ≈ 232.8 for all 16 loans |
| **CASE WHEN … THEN … ELSE … END** | SQL's "if": gives one value when a test is true and another when it is not | `CASE WHEN status = 'Default' THEN 1.0 ELSE 0 END` |
| **Cartesian product** | Every row of one table paired with every row of another; another name for a CROSS JOIN result | 12 × 16 = 192 rows |
| **CHECK** | A rule a value must pass before MySQL stores it | `CHECK (amount > 0)` |
| **Clause** | One part of a query, starting with a keyword | the `WHERE` clause, the `GROUP BY` clause |
| **Client** | The program you type into, which sends SQL to the server | DB Fiddle's web page, MySQL Workbench |
| **Collation** | The rule MySQL uses to compare and sort text. MySQL 8's default ignores capitals | `'maharashtra'` = `'Maharashtra'` in MySQL |
| **Column** (field) | One kind of information that every row of a table has | `amount`, `state` |
| **Comment** | Text in a SQL file that MySQL ignores; starts with `-- ` (two dashes and a space) | `-- Challenge 4` |
| **COMMIT** | Save every change made since `START TRANSACTION` | end of each block in the setup script |
| **Comparison operator** | A symbol that compares two values: `=`, `<>`, `>`, `<`, `>=`, `<=` | `amount > 200` |
| **Condition** | A test that is true or false for each row (or group) | `status = 'Default'` |
| **Connection** | The link between a client (Workbench) and the MySQL server | "Local instance MySQL80" |
| **COUNT(\*)** | The number of rows. `COUNT(col)` counts only the non-NULL values of `col` | `COUNT(*)` = 16 loans |
| **CROSS JOIN** | Pair every row of one table with every row of another; no condition | `borrowers CROSS JOIN loans` → 192 rows |
| **Data type** | The kind of value a column may hold | `INT`, `VARCHAR(40)`, `DECIMAL(4,1)` |
| **Database** | An organised store of related tables. In MySQL also called a *schema* | `week01` |
| **DBMS** | Database management system: the software that stores the data and answers SQL | MySQL |
| **DB Fiddle** | A free website that runs MySQL (and other DBMSs) in your browser | www.db-fiddle.com |
| **DECIMAL(p,s)** | An exact number with `p` digits in all, `s` of them after the point | `DECIMAL(4,1)` holds `12.5` |
| **Default** (loan status) | The borrower has stopped repaying | 4 of the 16 loans |
| **Default rate** | The share of loans in default: defaults ÷ loans | Uttar Pradesh 1 ÷ 3 = 0.33 |
| **Error code** | The number MySQL gives each kind of error; Workbench shows it | 1111 = invalid use of group function |
| **Field list** | MySQL's name for the list of columns after `SELECT` | `SELECT loan_id, amount` |
| **Foreign key** | A column whose values must exist as the primary key of another table | `loans.borrower_id` → `borrowers.borrower_id` |
| **FROM** | Says which table (or joined tables) the query reads | `FROM loans` |
| **GROUP BY** | Split the rows into groups sharing a value; one result row per group | `GROUP BY purpose` → 5 groups |
| **HAVING** | A filter on **groups**, after GROUP BY; it can use aggregates | `HAVING SUM(amount) > 500` |
| **INNER JOIN** (`JOIN`) | Keep only the pairs of rows that match the ON condition | loans with their borrowers: 16 rows |
| **INT** | A whole number | `amount`, `age` |
| **IS NULL / IS NOT NULL** | The only correct tests for "no value" / "has a value" | `WHERE l.loan_id IS NULL` |
| **Join** | Combine two tables into one wider table wherever a condition is true | loans + borrowers |
| **Join condition** | The test after `ON` that decides which rows belong together | `l.borrower_id = b.borrower_id` |
| **Keyword** | A word with a fixed meaning in SQL | `SELECT`, `WHERE`, `JOIN` |
| **LEFT JOIN** | Keep every row of the left (first-named) table; NULLs where the right table has no match | borrowers + loans: 17 rows |
| **Logical run order** | The order MySQL works through a query: FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY | why WHERE cannot use SUM |
| **Mean** | The average: total ÷ number of values. Pulled up by one very large value | farm loans: 259 |
| **Median** | The middle value after sorting. Not pulled by one extreme value | farm loans: 180 |
| **MySQL** | A free, widely used DBMS. Version 8 is used in this lab | MySQL 8.4 on DB Fiddle |
| **MySQL Workbench** | The free desktop client for MySQL, installed on the lab PCs | query tab, Result Grid, Output panel |
| **NOT NULL** | A rule: this column must always have a value | `name VARCHAR(40) NOT NULL` |
| **NULL** | No value: unknown or missing. Not 0 and not empty text | Pooja's loan columns after a LEFT JOIN |
| **ON** | Introduces the join condition | `JOIN states s ON s.state = b.state` |
| **ONLY_FULL_GROUP_BY** | A MySQL strict check: every SELECT column must be in GROUP BY or inside an aggregate | Error Code 1140 |
| **ORDER BY** | Sort the result by one or more columns | `ORDER BY total DESC` |
| **Primary key** | The column whose value identifies each row; unique and never NULL | `loan_id` |
| **Qualified column name** | `table.column` or `alias.column`, to say exactly which table a column comes from | `l.amount`, `b.state` |
| **Query** | One question written in SQL, ending with `;` | `SELECT COUNT(*) FROM loans;` |
| **Rate** (in this lab) | A share between 0 and 1, such as the default rate | 0.5 = half the loans |
| **Result** (result set) | The table MySQL returns for a query | the grid under Results |
| **ROUND(x, n)** | Round `x` to `n` decimal places | `ROUND(259.0000, 1)` = 259.0 |
| **Row** (record) | One line of a table: one borrower, one loan, one state | `L101, B01, 150, …` |
| **Sample size** | The number of cases behind a figure; small samples give unreliable rates | Bihar: 1 loan |
| **Schema** | The structure of a database (tables, columns, rules). In MySQL, also simply another word for a database | Schema SQL box; SCHEMAS panel |
| **Script** | A text file of many SQL statements run one after another | `week01_society_mysql.sql` |
| **SELECT** | Says which columns (or computed values) the result shows | `SELECT name, state` |
| **Semicolon** `;` | Marks the end of one SQL statement | after every query |
| **Server** | The program that holds the data and answers queries | the MySQL server |
| **SQL** | Structured Query Language, the language for asking a DBMS questions | everything you type today |
| **sql_mode** | A MySQL setting that turns strict checks on or off | `only_full_group_by` |
| **START TRANSACTION** | Begin a group of changes that are saved together with `COMMIT` | setup script |
| **Statement** | One complete SQL command, such as a query, a CREATE or an INSERT | `INSERT INTO loans VALUES(…);` |
| **String literal** | A fixed piece of text in a query, in single quotes | `'Default'`, `'Maharashtra'` |
| **SUM** | Add up the values. Skips NULLs | `SUM(amount)` = 3725 for all loans |
| **Syntax error** | MySQL cannot read the query's grammar (a missing comma, quote or `;`) | Error Code 1064 |
| **Table** | A grid of rows and columns about one kind of thing | `borrowers`, `loans`, `states` |
| **Transaction** | A group of changes that succeed or fail together | `START TRANSACTION; … COMMIT;` |
| **USE** | Choose the database the following statements work in | `USE week01;` |
| **VARCHAR(n)** | Text of up to `n` characters | `name VARCHAR(40)` |
| **WHERE** | A filter on single **rows**, before any grouping; it cannot use aggregates | `WHERE amount > 200` |

## Appendix · `week01_society_mysql.sql`

Copy all of this into DB Fiddle's **Schema SQL** box (Database: MySQL v8), or open it in MySQL Workbench and run it all with the lightning bolt.

```sql
-- week01_society_mysql.sql: Deccan Teaching Credit Society (FICTIONAL data, for teaching only)
-- MySQL 8. 12 borrowers, 16 loans, 10 states (Tuesday's Steps 1-6, without Pooja's test loan L119).
-- DB Fiddle (www.db-fiddle.com, Database: MySQL v8): paste ALL of this into the left box, Schema SQL.
-- MySQL Workbench: open this file (File > Open SQL Script) and run it all (the lightning-bolt button).

CREATE DATABASE IF NOT EXISTS week01;
USE week01;
DROP TABLE IF EXISTS loans, borrowers, states;   -- start clean if you run the file again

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
