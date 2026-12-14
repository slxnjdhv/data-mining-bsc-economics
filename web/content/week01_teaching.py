# Teaching blocks for Week 1, inserted into each station of week01_databases_sql.html.
# Each entry: points (revealed one by one in Teach mode), example (worked example, HTML allowed),
# ask (question for the class), answer, pitfall, takeaway, notes (teacher notes, Teach mode only).

TEACH = {
"s1": dict(
 points=[
  "A spreadsheet keeps everything in one grid. That is fine for one person and one table.",
  "In a loan sheet, facts about a <b>borrower</b> (name, state) are typed again on every <b>loan</b> row. That repetition is called <b>redundancy</b>.",
  "Redundancy causes three <b>anomalies</b>: an update reaches only some copies, a delete removes facts you wanted to keep, and an insert needs data that does not exist yet.",
  "The cure is one fact in one place: a borrowers table and a loans table, linked by borrower_id. Designing tables this way is called <b>normalisation</b>.",
 ],
 example="Flat sheet: <code>L101 | Asha Patil | Maharashtra | 150</code> and <code>L102 | Asha Patil | Maharashtra | 220</code>. Asha's state is stored twice. In the database it is stored once, in <code>borrowers</code>, and both loans point to <code>B01</code>.",
 ask="In NSS or PLFS survey data, which facts are repeated on every member's row of a household?",
 answer="Household-level facts: district, sector (rural or urban), household size, religion and social group, monthly consumption expenditure. In a database they belong in a households table, linked to a members table by the household ID.",
 pitfall="Thinking a database is just a bigger spreadsheet. The difference is not size: it is structure (linked tables) and rules the system enforces.",
 takeaway="Store each fact once and link tables with keys. Repetition is where data errors come from.",
 notes=[
  "Hook (2 min): in 2013 Herndon, Ash and Pollin found a spreadsheet error in Reinhart and Rogoff's 'Growth in a Time of Debt'. Rows were left out of an average, and the paper had been cited in austerity debates. Ask: who checks a spreadsheet?",
  "Run the three anomaly buttons live. Let a student predict what happens before you click.",
  "Board: draw the flat sheet, then split it into two boxes with an arrow from loans.borrower_id to borrowers.borrower_id.",
 ]),
"s2": dict(
 points=[
  "A <b>database</b> is an organised collection of related data. A <b>DBMS</b> is the software that manages it. This course uses <b>MySQL 8</b>; others are PostgreSQL, Oracle, SQL Server and SQLite.",
  "Users and programs never open the data file. They send <b>SQL</b>, and the DBMS decides how to get the answer. SQL is <b>declarative</b>: you say what you want, not how to fetch it.",
  "A DBMS gives what a shared spreadsheet cannot: many users at once, access rights, rules that block bad data, and recovery after a crash.",
  "It also protects <b>transactions</b>. A transfer debits one account and credits another: both happen, or neither does (atomicity, the A in ACID).",
  "Three levels separate users from storage: external views, the conceptual design, and internal storage. You can change storage without rewriting queries (data independence).",
 ],
 example="Where you meet MySQL: it runs a large share of the world's websites, online shops and government portals, and many banks use it for reporting. You will use it on Tuesday in MySQL Workbench, or in the browser on DB Fiddle.",
 ask="Why can't 500 branches of a bank all edit one shared Excel file?",
 answer="Two clerks would overwrite each other (concurrency), anyone could see every customer (no access control), nothing stops a typo like a negative balance (no integrity rules), and one corrupted file loses everything (no recovery).",
 pitfall="Mixing up the database (the data) with the DBMS (the software). 'We use MySQL' names the software, not the data.",
 takeaway="You ask the DBMS in SQL; it checks, plans and fetches. You never touch the files.",
 notes=[
  "Click 'Send the query' and narrate each box as it lights up.",
  "Ask who has booked a ticket or paid a bill online: the website almost certainly sent SQL to a DBMS such as MySQL.",
  "Keep ACID to one example (the transfer). The full idea returns in later courses.",
 ]),
"s3": dict(
 points=[
  "E. F. Codd at IBM proposed the relational model in 1970. Almost every business database today follows it.",
  "A <b>relation</b> is a table. Each <b>tuple</b> (row) is one entity, and each <b>attribute</b> (column) has a name and a <b>domain</b> of allowed values.",
  "Rows have no meaningful order, and no two rows may be identical. You never rely on 'the third row'.",
  "Each cell holds one value. A cell with 'B01, B02' or two phone numbers breaks the rule (first normal form).",
 ],
 example="borrowers has <b>degree</b> 6 (columns) and <b>cardinality</b> 12 (rows). In regression language: k = 6 variables, n = 12 observations.",
 ask="Is a column phone_numbers with the value '98220 11111, 97660 22222' allowed in a relation?",
 answer="No. Each cell must hold one atomic value. Put phone numbers in their own table (borrower_id, phone) with one row per number.",
 pitfall="Relying on row order, for example 'the first row is the latest loan'. A relation has no order unless you ask for one with ORDER BY.",
 takeaway="Table = relation, row = tuple (an observation), column = attribute (a variable).",
 notes=[
  "Click each of the seven words; ask the class to give the econometrics word before you reveal it.",
  "Link to their econometrics course: a well-formed relation is a tidy dataset.",
 ]),
"s4": dict(
 points=[
  "A <b>candidate key</b> is any minimal set of columns that identifies every row. The one you choose is the <b>primary key</b>: unique and never NULL.",
  "A <b>composite key</b> uses more than one column, as in panel data: (state, year).",
  "A <b>foreign key</b> is a column that must match a primary key in another table. The rule that it always matches is <b>referential integrity</b>.",
  "Other <b>constraints</b>: NOT NULL, UNIQUE, CHECK (a condition every row must pass), and a default value.",
  "The DBMS checks every rule on every insert, update and delete, so bad data is stopped at the door instead of found later in your regression.",
 ],
 example="loans.borrower_id REFERENCES borrowers.borrower_id. Inserting a loan for B99 fails; deleting B01 fails while her loans still point to her.",
 ask="Aadhaar numbers are unique. Should the society use Aadhaar as the primary key of borrowers?",
 answer="Better not. It is sensitive personal data under the DPDP Act 2023, so copying it into every linked table spreads it; not every member may share it; and keys should carry no meaning. Use a surrogate key such as borrower_id and keep Aadhaar, if needed at all, in one protected column. You return to this in Week 14.",
 pitfall="Using a name as a key. Two members can both be called Ravi Kumar, and people change names.",
 takeaway="Primary keys identify; foreign keys link; constraints keep bad data out.",
 notes=[
  "Let students call out values to insert: L101 (duplicate), B99 (no such borrower), −50 (negative). Each rule lights up.",
  "The Aadhaar question usually splits the room: let two students argue each side before revealing.",
  "Panel picker: (state, year) is the key; state alone and year alone are not.",
 ]),
"s5": dict(
 points=[
  "Every query has the same skeleton: <code>SELECT columns FROM table WHERE condition ORDER BY column;</code>",
  "WHERE uses comparisons (= &lt;&gt; &gt; &lt; &gt;= &lt;=), ranges (BETWEEN 100 AND 300), lists (IN ('MSME','Housing')), patterns (LIKE 'A%') and missing values (IS NULL).",
  "Text goes in single quotes: <code>'Default'</code>. Numbers do not.",
  "AND binds tighter than OR. Use brackets: <code>WHERE (purpose = 'MSME' OR purpose = 'Vehicle') AND amount &gt; 100</code>.",
  "ORDER BY sorts; DESC means largest first. LIMIT 5 keeps the top five.",
 ],
 example="<code>SELECT loan_id, amount FROM loans WHERE status = 'Active' AND amount &gt; 200 ORDER BY amount DESC;</code> returns six rows, from L112 (520) down to L102 (220). Write it on the board, ask how many rows it returns, then run it.",
 ask="What does <code>WHERE status = 'default'</code> (lower case) return in MySQL?",
 answer="The 4 defaulted loans. MySQL ignores capitals when it compares text (its default <i>collation</i> is case-insensitive), so 'default' matches 'Default'. Many other databases would return no rows, so write text exactly as it is stored.",
 pitfall="Writing text in double quotes. In standard SQL \"Default\" means a column called Default, not the text.",
 takeaway="SELECT picks columns, WHERE picks rows, ORDER BY sorts what is left.",
 notes=[
  "Build three queries with the controls, and ask the class to predict the row count before each run.",
  "Press 'Check with the database' once to show the animation and the real query agree.",
 ]),
"s6": dict(
 points=[
  "GROUP BY follows split, apply, combine: split rows into groups, apply an aggregate to each group, combine the results into one row per group.",
  "Aggregates: COUNT(*) counts rows, COUNT(col) counts non-missing values, SUM, AVG, MIN, MAX. Aggregates skip NULLs.",
  "Rule: every selected column is either listed in GROUP BY or wrapped in an aggregate.",
  "Grouping is how analysts make summary tables: lending by purpose, default rate by state, average rate by year.",
 ],
 example="<code>SELECT purpose, COUNT(*), AVG(amount) FROM loans GROUP BY purpose;</code> gives 5 rows, one per purpose. Agriculture: 5 loans, average ₹259 thousand.",
 ask="Agriculture's average loan is ₹259 thousand, but four of its five loans are ₹220 thousand or less. Why is the average misleading here?",
 answer="Gurpreet Singh's ₹650 thousand loan pulls the mean up. Loan sizes are right-skewed, so report the median too, or the mean without the largest loan. This is the mean-versus-median point from statistics, now in SQL.",
 pitfall="Selecting a column that is not grouped, such as <code>SELECT purpose, loan_id, AVG(amount) … GROUP BY purpose</code>. Which loan_id should one group show? MySQL 8 refuses it (error 1055: <i>this is incompatible with sql_mode=only_full_group_by</i>). Add the column to GROUP BY or drop it.",
 takeaway="GROUP BY turns many rows into one row per group; aggregates decide what that row says.",
 notes=[
  "Run 'Group the rows' with AVG(amount) by purpose, then switch to COUNT(*) and status.",
  "Point at the Agriculture bucket and ask the skewness question.",
 ]),
"s7": dict(
 points=[
  "SQL is written as SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, but it runs as FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY.",
  "WHERE filters <b>rows</b> before grouping, so it cannot use AVG or COUNT.",
  "HAVING filters <b>groups</b> after grouping, so it can.",
  "SELECT runs late, so an alias like avg_amount is not known yet in WHERE. ORDER BY runs last and can use it.",
 ],
 example="Purposes with an average loan above ₹2 lakh, counting only loans not in default: <code>WHERE status &lt;&gt; 'Default'</code> (row filter), then <code>GROUP BY purpose HAVING AVG(amount) &gt; 200</code> (group filter).",
 ask="Can you write <code>WHERE AVG(amount) &gt; 200</code>?",
 answer="No. MySQL answers 'Invalid use of group function' (error 1111). Averages do not exist when WHERE runs; move the condition to HAVING.",
 pitfall="Putting a row condition in HAVING. It may work, but it filters after the expensive grouping and confuses readers. Row conditions belong in WHERE.",
 takeaway="WHERE filters rows, HAVING filters groups.",
 notes=[
  "Step through all six stages, then move the HAVING slider from 150 to 300 and ask which purposes survive before clicking.",
  "The four WHERE-or-HAVING cards make a 1-minute pair quiz.",
 ]),
"s8": dict(
 points=[
  "Normalised data is split across tables; a JOIN puts it back together on a key.",
  "INNER JOIN keeps only rows that match on both sides. LEFT JOIN keeps every row of the left table and fills missing values with NULL.",
  "RIGHT JOIN exists too (MySQL has no FULL OUTER JOIN); most analysts write every outer join as a LEFT JOIN.",
  "A join can multiply rows: a borrower with two loans appears twice. Forgetting ON pairs every row with every row (a cross join).",
  "Always alias tables (loans l, borrowers b) and say which table each column comes from.",
 ],
 example="<code>SELECT b.name, l.amount FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id;</code> returns 17 rows: 16 loans plus Pooja with NULL.",
 ask="Asha has two loans. How many rows does she get in the INNER JOIN, and what happens to her income if you then SUM(income_lakh)?",
 answer="Two rows, so her income is counted twice. Summing a borrower-level variable after joining to loans double-counts; aggregate before joining, or use the borrowers table alone.",
 pitfall="Using INNER JOIN when you meant to keep everyone. Members with no loan silently disappear from your counts.",
 takeaway="Join on keys; INNER keeps matches only, LEFT keeps every row on the left.",
 notes=[
  "Play the INNER join, then the LEFT join, and ask what changed (one extra row: Pooja).",
  "The Asha double-counting question is the most useful single idea for their projects; spend a minute on it.",
 ]),
"s10": dict(
 points=[
  "The exit ticket checks today's ideas: anomalies, keys, HAVING, LEFT JOIN, and the vocabulary.",
  "The diagnostic quiz is ungraded. It shows what to revise from the pre-course bridge before the labs get harder.",
 ],
 example="",
 ask="Before you leave: which idea from today would you explain to a friend first?",
 answer="Most people pick 'one fact, one place' or 'WHERE filters rows, HAVING filters groups'. Both are the right starting points.",
 pitfall="Skipping the diagnostic because it is ungraded. It is the fastest way to find your gaps.",
 takeaway="Tuesday you build this database yourself in MySQL. Bring the lab PC login; at home, DB Fiddle (MySQL v8) needs only a browser.",
 notes=[
  "Give 5 minutes for the exit ticket and 5 for the diagnostic. Ask for a show of hands on who got 4 or 5 out of 5.",
  "Ask students who see Python or Excel in their revision plan to finish the Kaggle Learn courses before Tuesday.",
 ]),
"t1": dict(
 points=["Today you build the society's database from nothing: 3 tables, 38 rows, and one answer for the manager.",
         "Work in pairs: one types, one checks. Swap after each part."],
 example="", ask="What has to exist before you can insert a loan?", answer="The loans table, the borrowers table, and the borrower that the loan points to.",
 pitfall="Running steps out of order. Each step depends on the one before.", takeaway="Run every step in order and watch the panel.",
 notes=["Before class, check that MySQL Workbench opens and connects (Local instance) on every lab PC, and that no old week01 database is left from another class. Keep DB Fiddle (MySQL v8) ready as the fallback.",
        "Students who finish early try the optional ROLLBACK test (Part 3) and the REFERENCES trap (Step 2) on DB Fiddle."]),
"t4": dict(
 points=["Predict before you run. A wrong prediction is the moment you learn the rule."],
 example="", ask="Which of the four inserts do you expect to succeed?", answer="Only the last one, Pooja's first loan. The other three break the primary key, the foreign key and the CHECK rule.",
 pitfall="Thinking an error means you did something wrong. Here the error is the database doing its job.", takeaway="Constraints stop bad data at the door. Read the error code: 1062 primary key, 1452 foreign key, 3819 CHECK.",
 notes=["Ask pairs to write their four predictions on paper before running anything."]),
"t6": dict(
 points=["The manager's question needs data from two tables: state is in borrowers and amount is in loans.",
         "Read the answer as an economist: which states borrow most per loan, and is that because of loan purpose?"],
 example="", ask="Punjab tops the table with an average loan of ₹650 thousand. Does that mean Punjab's borrowers borrow most?",
 answer="Not from this table. Punjab has one loan: Gurpreet Singh's ₹650 thousand farm loan. An average of one loan says nothing about a state. Tamil Nadu (one housing loan) is second for the same reason. This is a small-sample and composition warning.",
 pitfall="Reading a group average from 1 or 2 loans as a fact about a whole state.", takeaway="Always show n_loans next to an average.",
 notes=["Spend the last 3 minutes discussing the Punjab question; it previews Module 3's prediction-vs-causation theme."]),
"w1": dict(
 points=["Predicting the row count of a join is the habit that catches join bugs before they reach a report."],
 example="", ask="Why does a join with a missing ON return 192 rows?", answer="Every borrower is paired with every loan: 12 × 16 = 192.",
 pitfall="Not checking row counts after a join.", takeaway="After every join, check the row count against what you expect.",
 notes=["Do the four predictions as a whole-class vote: hands up for each option, then run."]),
"w2": dict(
 points=["Basic: one table. Intermediate: GROUP BY, HAVING and a first join. Advanced: CASE, LEFT JOIN with IS NULL, and three tables."],
 example="", ask="Which challenge needs a LEFT JOIN, and why?", answer="'Members with no loan': only a LEFT JOIN keeps borrowers who have no matching loan.",
 pitfall="Pressing 'Show a solution' too early. Use Hint first.", takeaway="Hint first, solution last.",
 notes=["Walk the room. The most common errors: double quotes around text, a missing GROUP BY column, and a forgotten ON."]),
}
