# Teaching blocks for Week 2, inserted into each station of week02_warehouses_olap.html by build_week02.py.
# Each entry: points (revealed one by one in Teach mode), example (worked example, HTML allowed),
# ask (question for the class), answer, pitfall, takeaway, notes (teacher notes, Teach mode only).
# @@name@@ placeholders are replaced with numbers computed from the lab outputs.

TEACH = {
# ---------------- Monday ----------------
"s1": dict(
 points=[
  "Week 1's database records each event as it happens: a loan is issued, a sale is rung up. This is <b>OLTP</b>, online transaction processing.",
  "OLTP work is many tiny reads and writes, each touching a few rows, done by clerks, tills and apps. It must be fast and never lose a transaction.",
  "Head office asks different questions: total sales by state this year, Diwali month against last year. This is <b>OLAP</b>, online analytical processing: few queries, each reading lakhs of rows and adding them up.",
  "Running heavy OLAP queries on the live OLTP system slows the tills, and the OLTP system often keeps only current values. So firms copy the data into a separate <b>data warehouse</b> built for analysis.",
 ],
 example="Saathi Bazaar (a fictional chain) rings up thousands of bills a day in 24 districts: OLTP. At year end the CFO asks for 2025 sales by region and category: one OLAP query over @@fact_rows@@ fact rows that returns 16 numbers.",
 ask="A UPI payment, and NPCI's monthly table of UPI volumes by bank. Which is OLTP and which is OLAP?",
 answer="The payment is OLTP: one transaction, a few rows, done in seconds. The monthly table is OLAP: it adds up crores of payments by bank and month, and nobody edits it afterwards.",
 pitfall="Thinking a warehouse is just a bigger database. The difference is the job: OLTP records events, OLAP summarises history.",
 takeaway="OLTP runs the business; OLAP studies it. A data warehouse is the database built for OLAP.",
 notes=[
  "Hook (1 min): ask who has paid by UPI today. Every payment is an OLTP transaction; the RBI and NPCI summaries they read in the news are OLAP.",
  "Ring up three sales, then run the head-office query, so they see the difference in rows touched.",
  "Do the six classification cards as a quick show of hands.",
 ]),
"s2": dict(
 points=[
  "Bill Inmon, often called the father of the data warehouse, defined it in his 1992 book <i>Building the Data Warehouse</i> as a collection of data that is subject-oriented, integrated, time-variant and non-volatile, built to support management decisions.",
  "<b>Subject-oriented</b>: organised around the subjects the business analyses (sales, customers, loans), not around the applications that produce the data (billing, inventory).",
  "<b>Integrated</b>: data from many sources is made consistent: one spelling of each state, one unit (Rs lakh), one date format, one code for each product.",
  "<b>Time-variant</b>: every row carries a time stamp and history is kept, so you can compare 2025 with 2024. OLTP systems often overwrite old values.",
  "<b>Non-volatile</b>: once loaded, data is read, not edited. New data is added in scheduled loads; old rows stay as they were.",
 ],
 example="The RBI's <b>Database on Indian Economy (DBIE)</b> behaves like a public warehouse: it is organised by subject (prices, money and banking, external sector), brings together returns from many banks under common definitions, and keeps long time series that you download by period. You read it; you do not edit it.",
 ask="A store's billing system keeps only today's price of each product. Which warehouse property does it lack, and why does an economist care?",
 answer="Time-variant. Without dated prices you cannot build a price index or measure inflation in the store's basket. The warehouse keeps every month's price as a separate row.",
 pitfall="Reading 'non-volatile' as 'never changes'. The warehouse grows with every load; what does not happen is editing rows that are already loaded.",
 takeaway="Subject-oriented, integrated, time-variant, non-volatile: the four words that separate a warehouse from an operational database.",
 notes=[
  "Click the four property buttons in order and let the animation run before you explain.",
  "The 'integrated' animation uses the real spellings from Tuesday's raw files (Maharastra, U.P., Orissa). Tell them they will fix these themselves.",
  "Keep the Inmon versus Kimball debate (top-down versus bottom-up design) to one sentence; it is not examined.",
 ]),
"s3": dict(
 points=[
  "<b>ETL</b> is how data gets into the warehouse: <b>Extract</b> from the source systems, <b>Transform</b> into one clean consistent form, <b>Load</b> into the warehouse tables.",
  "Extract copies data without changing it. Sources disagree: different column names, spellings, units, date formats.",
  "Transform is where <b>data quality</b> is won or lost: drop non-data rows, standardise dates and units, fix spellings with lookup tables, remove duplicates, then check before loading.",
  "Load writes the clean rows into the fact and dimension tables, usually on a schedule (every night, every month).",
  "Keep a <b>data-quality log</b>: what was fixed, in which source, in how many rows. It is the audit trail for every number the warehouse reports.",
 ],
 example="One East-region row arrives as <code>@@etl_raw@@</code> (rupees, with Indian digit grouping). After transform it is <code>@@etl_clean@@</code> (Rs lakh). Tuesday's quality log records @@state_fixes@@ rows with a non-standard state name and @@dups@@ duplicate rows across the three sources.",
 ask="The South file has 12 rows that appear twice. What happens to the state totals if you load them without removing duplicates?",
 answer="Tamil Nadu and Karnataka are overstated by the value of the repeated rows, and every share, growth rate and ranking built on them is wrong. Nothing would look broken: duplicates are silent errors, so you check for them on the key (district, month, category).",
 pitfall="Fixing spellings by hand in a spreadsheet. Next month the same errors arrive again. Write the fix once as a lookup table in code, so every load is fixed the same way.",
 takeaway="Extract as is, transform with written rules, check, then load. Log every fix.",
 notes=[
  "Press Extract, then each Transform step one at a time; ask the class to spot the problem in the yellow cells before you press the next step.",
  "Point out ELT (load first, transform inside the warehouse) as a modern variant in one sentence.",
  "The counts in the quality log come from Tuesday's real ETL run.",
 ]),
"s4": dict(
 points=[
  "A warehouse is designed with <b>dimensional modelling</b> (Ralph Kimball, <i>The Data Warehouse Toolkit</i>, 1996): one central <b>fact table</b> surrounded by <b>dimension tables</b>.",
  "The fact table holds <b>measures</b>: numbers you add up, such as sales_lakh or units_sold. Each row also holds the keys of its dimensions.",
  "Dimension tables hold the descriptions you group and filter by: when (date, month, quarter), what (category, brand), where (district, state, region).",
  "The <b>grain</b> is what one fact row means. Here: one district, one month, one product category. Decide the grain first; everything else follows.",
  "Dimensions use <b>surrogate keys</b>: plain integers (geo_key = 1, 2, 3, ...) made by the warehouse, not codes from a source system that may change or clash.",
  "<b>Star schema</b>: each dimension is one flat table. <b>Snowflake schema</b>: dimensions are normalised into chains (district → state → region). Star is simpler and faster to query; snowflake stores less repetition.",
 ],
 example="fact_sales(date_key, product_key, geo_key, sales_lakh) has @@fact_rows@@ rows = 24 districts × 12 months × 4 categories. dim_geography has 24 rows; region 'West' is repeated on its 7 district rows. A snowflake would move region into its own table.",
 ask="Should 'state' be a column of the fact table?",
 answer="No. State describes where a sale happened, so it belongs in dim_geography. The fact row carries only geo_key; the join finds the state. Putting state in the fact table repeats it on every row, and Week 1 showed what repetition does.",
 pitfall="Putting a measure in a dimension, for example monthly sales in dim_geography. Then you cannot slice it by month or category. Numbers you add up live in the fact table.",
 takeaway="Facts are numbers at a stated grain; dimensions are the who, what, where and when; surrogate keys join them.",
 notes=[
  "Let students call out where each column goes before you click it into a box.",
  "When the builder is complete, press 'Show as snowflake' and ask what changed and what it costs (one more join per query).",
  "Link to econometrics: the grain is the unit of observation. Mixing grains is like regressing household data on state data without saying so.",
 ]),
"s5": dict(
 points=[
  "A <b>data cube</b> is the fact table seen as a block of numbers with one axis per dimension: geography × product × time. Each cell is a total.",
  "<b>Roll-up</b> climbs a hierarchy and adds up: district → state → region. Fewer, bigger numbers.",
  "<b>Drill-down</b> is the reverse: region → state → district, or quarter → month. More, smaller numbers.",
  "<b>Slice</b> fixes one dimension at one value (October 2025 only). <b>Dice</b> keeps a sub-block on two or more dimensions (two states × two categories).",
  "<b>Pivot</b> (rotate) swaps rows and columns. The numbers do not change, only the view.",
  "In SQL every operation is a change to GROUP BY (roll-up, drill-down) or WHERE (slice, dice). The term OLAP was coined by E. F. Codd and colleagues in 1993.",
 ],
 example="Roll geography up to region: West @@reg_West@@, South @@reg_South@@, North @@reg_North@@, East @@reg_East@@ (Rs lakh, 2025). Slice October 2025: total @@oct_total@@, the highest month for every region (Diwali fell in October in 2025).",
 ask="The cube shows region × category. The manager wants to know which districts drive the West's lead. Which operation, and what changes in SQL?",
 answer="Drill down on geography from region to district, keeping a WHERE region = 'West' filter (strictly, drill-down plus a slice). In SQL: GROUP BY district instead of region, with WHERE g.region = 'West'.",
 pitfall="Averaging averages when rolling up. Sales add up, so totals roll up safely. A ratio such as a growth rate or an average price must be recomputed from the summed parts, not averaged.",
 takeaway="Roll-up and drill-down move along a hierarchy; slice and dice cut the cube; pivot turns it.",
 notes=[
  "Run the sequence: start at region × category, drill down to state, slice October, dice two states × two categories, pivot. Ask for the operation's name before each click.",
  "Point at the SQL line under the table each time: it is Tuesday's lab.",
  "The cube drawing is region × category × quarter; highlighted blocks are the cells in the current view.",
 ]),
"s6": dict(
 points=[
  "A <b>retail chain</b>: store tills (OLTP) feed a sales warehouse; head office rolls up to regions and drills into weak districts.",
  "The <b>RBI's DBIE</b>: a public, warehouse-like source. Bank returns are integrated into time series you can slice by bank group, state and quarter.",
  "<b>GSTN</b>, the IT system behind GST (in force since 1 July 2017): filing a return is a transaction; studying collections by state and month is analysis on copies of that data.",
 ],
 example="An economist asks: did Odisha's retail sales grow faster than West Bengal's in the festive quarter? That is a slice (Q4), a dice (two states) and a comparison with the same slice a year earlier (time-variant data).",
 ask="An RBI analyst compares credit growth for public sector banks against private banks, quarter by quarter, from 2015. Name the dimensions and the measure.",
 answer="Dimensions: bank group (public, private, foreign...) and time (quarter). Measure: outstanding credit, from which growth is computed. Comparing the two groups is a dice; moving from quarters to years is a roll-up.",
 pitfall="Treating a public dashboard total as raw data. Know the grain and the definitions behind it before you compare.",
 takeaway="Indian economic data you will use (RBI, GST, retail) is warehouse-shaped: facts, dimensions and time.",
 notes=["Keep this to five minutes: three cards and the five-question matching quiz."]),
"s7": dict(
 points=["The exit ticket checks OLTP versus OLAP, the four properties, ETL, the grain and the five OLAP operations."],
 example="",
 ask="Which operation would you use first to explain a fall in national sales?",
 answer="Drill down: from national to region to state to district, until you find where the fall comes from. Then slice by month to see when.",
 pitfall="Leaving without trying the cube yourself. Ten minutes with it before Tuesday makes the pivot-table lab much faster.",
 takeaway="Tuesday: you build these pivots in LibreOffice Calc, write the ETL in Python and run the same queries in SQL. Install LibreOffice and check that Python runs.",
 notes=["Give 5 minutes for the six questions; take a show of hands on scores.", "Remind them that Wednesday is a theory session on the data mining process (CRISP-DM), with an in-class activity."]),

# ---------------- Tuesday ----------------
"t1": dict(
 points=["Today: the same OLAP questions three ways: a pivot table in LibreOffice Calc, an ETL script in Python, and SQL on a star schema.",
         "Work in pairs: one drives the keyboard, one reads the manual and checks the output. Swap at each part."],
 example="", ask="Why do the same pivot three ways?", answer="Calc is quick for a one-off look; Python makes the cleaning repeatable; SQL is how you ask a real warehouse. If all three give the same totals, you can trust them.",
 pitfall="Opening the CSV by double-clicking. Use File > Open so the Text Import dialog lets you check the separator and the number columns.", takeaway="Same data, same answers, three tools.",
 notes=["Before class: check LibreOffice Calc and the course Python (Anaconda or pip with pandas and matplotlib) on the lab PCs.",
        "Copy the lab folder labs/week02/tue_olap_etl to each PC or the shared drive."]),
"t2": dict(
 points=["Roll-up = take a field out of Row Fields (district → state → region). Drill-down = put a finer field back in."],
 example="", ask="After the roll-up to region, what should the Total Result be, compared with the state pivot?", answer="Exactly the same: @@total@@ Rs lakh. Rolling up changes how the total is split, never the total.",
 pitfall="Leaving 'Count - sales_lakh' as the data field. Double-click it and choose Sum.", takeaway="Check the grand total after every roll-up and drill-down.",
 notes=["Walk round after the first pivot: the most common error is a Count instead of a Sum."]),
"t4": dict(
 points=["Each transform step fixes one kind of problem and logs it. Read the log before trusting the warehouse."],
 example="", ask="Why read every column as text in the extract step?", answer="So nothing is changed silently on the way in: \"27,20,000\" or \"01/10/2025\" would otherwise be guessed at or mangled. You convert each column deliberately in Transform.",
 pitfall="Removing duplicates before fixing spellings. 'TN' and 'Tamil Nadu' rows would not look identical yet.", takeaway="Extract as text, transform on purpose, check, then load.",
 notes=["If a student's run stops at the checks with an AssertionError, that is the point: ask which check failed and which transform is missing."]),
"t5": dict(
 points=["Every OLAP operation is a GROUP BY or a WHERE on the star join. SQLite has no ROLLUP, so subtotals are stacked with UNION ALL."],
 example="", ask="How do you check the SQL is right?", answer="Compare it with the Calc pivot and the pandas pivot_table: Step 3 does this automatically and prints True.",
 pitfall="Joining the fact table to a dimension without the ON condition. Every fact row pairs with every dimension row and the totals explode.", takeaway="Same question, same totals, in all three tools.",
 notes=["The SQL boxes run in the browser on the same star schema; the Python script gives the same output on the lab PC."]),

# ---------------- Wednesday ----------------
"w1": dict(
 points=[
  "<b>Data mining</b> is finding useful patterns in large data: groups, rules, predictions and unusual cases.",
  "Fayyad, Piatetsky-Shapiro and Smyth (1996) called the whole process <b>knowledge discovery in databases (KDD)</b>: 'the nontrivial process of identifying valid, novel, potentially useful, and ultimately understandable patterns in data'. Data mining is the step in it that finds the patterns.",
  "The main tasks: <b>classification</b> (will this borrower default?), <b>regression</b> or prediction (next month's GST collections), <b>clustering</b> (groups of similar districts), <b>association rules</b> (items bought together), <b>anomaly detection</b> (suspicious invoices).",
  "<b>Data-driven decision making</b> means the decision uses evidence from data, checked on data it has not seen, instead of habit or the loudest opinion.",
 ],
 example="A bank deciding loans: rules of thumb (salary slip, collateral) against a score learned from 1,000 past loans and tested on new applicants. Wednesday's case does exactly this with the German Credit data.",
 ask="A district collector wants to know which villages are most like each other in income, schooling and water access. Which task?",
 answer="Clustering. There is no outcome to predict; the goal is to find groups of similar villages, for example to target a scheme.",
 pitfall="Thinking data mining is only prediction. Finding groups and rules with no outcome variable (unsupervised learning) is just as central.",
 takeaway="Data mining finds patterns; KDD is the full process around it, from question to action.",
 notes=["Do the six 'which task?' cards as a show of hands.", "Link back to Monday: the warehouse is where the data mining data usually comes from."]),
"w2": dict(
 points=[
  "1962 and 1977: John Tukey argues for data analysis as a field and publishes <i>Exploratory Data Analysis</i>: look at the data before you model it.",
  "1978 and 1983: Edward Leamer (<i>Specification Searches</i>; 'Let's Take the Con Out of Econometrics') and Michael Lovell ('Data Mining', 1983) warn that searching many models and reporting the best one makes the reported significance misleading.",
  "1989 to 1996: computer scientists build the KDD field: the first KDD workshop (1989) and Fayyad, Piatetsky-Shapiro and Smyth's 1996 process paper. Agrawal, Imieliński and Swami's 1993 paper on association rules starts market-basket analysis.",
  "1996 to 2000: a consortium of companies, including SPSS, NCR and Daimler-Benz, writes <b>CRISP-DM</b>, a standard process for data mining projects; version 1.0 appears in 2000.",
  "2001 onwards: Breiman's 'Two Cultures' (2001), Varian (2014), Mullainathan and Spiess (2017) and Athey (2018) bring machine learning into economics: use it for prediction tasks, and combine it carefully with causal inference.",
 ],
 example="Mullainathan and Spiess (2017) put it in one line: machine learning is built for <b>ŷ</b> (good predictions), while most econometrics is about <b>β̂ (beta-hat)</b> (the effect of one variable). Predicting crop yield from satellite images is a ŷ problem; the effect of MSP on sowing is a β̂ (beta-hat) problem.",
 ask="Why might an econometrician in 1983 call a colleague 'a data miner' as a criticism?",
 answer="Because it meant running many regressions, keeping the one with significant t-statistics and reporting it as if it were the only one tried. The p-values then overstate the evidence. That is Lovell's point.",
 pitfall="Reading the history as 'econometrics was wrong, machine learning is right'. Both sides were answering different questions: inference about effects versus prediction.",
 takeaway="Data mining began as an insult in econometrics and became a discipline in computer science; modern economics uses both lessons.",
 notes=["Press Play on the timeline and narrate each card in about a minute.",
        "Only the dates on the cards are examinable; the people are there to make the story concrete."]),
"w3": dict(
 points=[
  "In econometrics 'data mining' (also 'data dredging' or 'fishing') meant a <b>specification search</b>: try many variables or models and report the best fit as if it were planned.",
  "With k independent tries at the 5% level on pure noise, the chance that at least one looks significant is 1 − 0.95<sup>k</sup>: 40% for 10 tries, 64% for 20.",
  "Today the same problem is called <b>p-hacking</b>. The fix is the same in both fields: say in advance what you will test, or test the chosen model on <b>fresh data</b> it has not seen.",
  "Data mining as a discipline builds that fix in: split the data, choose the model on one part, and judge it only on the held-out part.",
 ],
 example="The Python simulation in the activity sheet ran 2,000 imaginary researchers, each trying 20 noise variables on 50 districts: @@spec20@@% 'found' a variable with p &lt; 0.05. Theory says 64.2%.",
 ask="A student tries 30 indicators to explain district literacy and finds 'mobile phone towers per lakh people' significant at 5%. What should she do before writing it up?",
 answer="Report that 30 variables were tried, and test the finding on data that was not used in the search (another year, other districts), or adjust the significance level for the number of tries. One hit in 30 is about what noise alone gives.",
 pitfall="Thinking a hold-out set lets you search forever. If you check the test set after every change, it becomes part of the search too.",
 takeaway="Searching is fine; hiding the search is not. Judge any searched-for pattern on fresh data.",
 notes=["Run the simulator at k = 1 and k = 20 and ask the class to predict the hit rate before each run.",
        "Mention that Leamer's and Lovell's papers are about econometric practice; nothing here is examinable beyond the idea and the 1 − 0.95^k calculation."]),
"w4": dict(
 points=[
  "Fayyad et al.'s KDD figure has five steps: <b>selection</b>, <b>preprocessing</b>, <b>transformation</b>, <b>data mining</b>, <b>interpretation/evaluation</b>.",
  "CRISP-DM has six phases: <b>business understanding</b>, <b>data understanding</b>, <b>data preparation</b>, <b>modelling</b>, <b>evaluation</b>, <b>deployment</b>.",
  "CRISP-DM adds what KDD leaves implicit: start from the business (or policy) question, and finish by putting the model to use.",
  "It is a cycle, not a line: evaluation often sends you back to business understanding, and modelling often sends you back to data preparation.",
 ],
 example="KDD's selection, preprocessing and transformation match CRISP-DM's data understanding and data preparation; KDD's data mining is CRISP-DM's modelling; interpretation/evaluation is evaluation. Business understanding and deployment have no KDD step of their own.",
 ask="Which CRISP-DM phase usually takes the most time in a real project?",
 answer="Data preparation. Practitioners often report that it takes more than half of the effort. Monday's ETL and Tuesday's lab are a taste of it.",
 pitfall="Starting with modelling because it is the exciting part. Without business understanding you can build an accurate model of the wrong thing.",
 takeaway="KDD names the steps; CRISP-DM wraps them in a project that starts with a question and ends with use.",
 notes=["Let the wheel run once, then click each phase and read one task aloud.", "Hover the KDD steps to show the mapping."]),
"w5": dict(
 points=["Eighteen cards, six phases, three cards each. Place them, then check."],
 example="", ask="'Compute the tree's accuracy on the test set' and 'Compare the model's cost of mistakes with the bank's current rule': same phase?",
 answer="No. Test-set accuracy is assessing the model (modelling). Comparing with the business goal is evaluation. Modelling asks 'is it a good model?', evaluation asks 'does it solve the business problem?'.",
 pitfall="Putting every 'check' card in Evaluation. Data quality checks belong to data understanding; model accuracy checks to modelling.", takeaway="Each phase has its own kind of checking.",
 notes=["Pairs sort on paper first (activity sheet, Task 2), then one pair places the cards on the projector.", "The two cards most often misplaced are 12 and 6."]),
"w6": dict(
 points=["Follow one bank's credit-scoring project through the six phases, with real numbers from the German Credit data (1,000 past applicants)."],
 example="", ask="Under the dataset's cost matrix, 'approve everyone' costs @@cost_approve@@ and 'reject everyone' costs @@cost_reject@@. Should the bank reject everyone?",
 answer="No. The matrix only prices mistakes; it leaves out the profit on good loans, and a bank that lends to nobody has no business. It shows why business understanding must define the goal fully before modelling starts.",
 pitfall="Judging a credit model by accuracy alone. With 70% good loans, 'approve everyone' is 70% accurate and useless.", takeaway="The business question decides what 'a good model' means.",
 notes=["Step through the six phases; at each one ask 'what would go wrong if we skipped this?'."]),
"w7": dict(
 points=["Exit ticket on KDD, CRISP-DM and the two meanings of data mining. Hand in the activity sheet."],
 example="", ask="One sentence: what is the difference between data mining and data dredging?", answer="Data mining searches for patterns and then tests them on fresh data; data dredging searches and reports the best result as if it had been the only one tried.",
 pitfall="Forgetting the fresh-data test when you start your own project next week.", takeaway="Next week: data cleaning and the project kick-off, where you write your own business understanding.",
 notes=["Collect the activity sheets or ask for a photo upload to the LMS."]),
}
