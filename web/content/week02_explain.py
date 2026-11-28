# Plain-English explanations of every lab step's output. Used in two places, so they always agree:
# the lab reports (labs/week02/*/report.md) and the "Expected output and explanation" boxes on the website.
# Markdown-lite: **bold**, `code`. @@name@@ placeholders are numbers computed from the outputs by build_week02.py.

EXPLAIN = {
# ---------- Tuesday: data ----------
"make": "The clean file has 24 districts × 12 months × 4 categories = @@fact_rows@@ rows. The South file has 12 rows too many (duplicates) and the East file one (a Grand Total line). These are problems you fix in Part 4, so the raw files are bigger than the clean file on purpose.",
# ---------- Tuesday: pivots ----------
"p0": "Each row is one district, one month and one category: this is the **grain** of the data. Eight states, 24 districts, 12 months and 4 categories give @@fact_rows@@ rows, and the year's sales are @@total@@ lakh (about Rs @@total_crore@@ crore).",
"p1": "The most detailed geography: one row per district, grouped under its state. Calc also shows a subtotal under each state and a Total Result of @@total@@. pandas does not add subtotals here; Steps p2 and p3 show them as roll-ups.",
"p2": "Rolling up added each state's districts together: 24 numbers became 8, and the total is unchanged at @@total@@. Maharashtra is largest because it has four districts, including Mumbai Suburban, the biggest one. A bigger total does not mean a better-run state: it mostly reflects more stores.",
"p3": "Four regions. The West is largest at @@reg_West@@ lakh, @@west_share@@% of the chain. The total is still @@total@@: a roll-up changes how the total is split, never the total itself.",
"p4": "Drilling down splits the West's @@reg_West@@ into 7 districts and 4 quarters. Every district's best quarter is Q4, which holds October (Diwali fell in October in 2025) and November (the wedding season). This seasonal pattern is built into the fictional data on purpose; in real retail data you would test it, not assume it.",
"p5": "A slice fixes one dimension at one value: month = 2025-10. October's total is @@oct_total@@ lakh against an average month of @@avg_month@@, so the festive month is about @@oct_vs_avg@@% above average. Electronics and Apparel rise most in October, which is why retailers stock up before Diwali.",
"p6": "A dice keeps a sub-block on two or more dimensions: 2 states × 2 categories × 4 quarters = 16 cells. Maharashtra sells more of both, as a larger state should. To compare the two states fairly you would divide by the number of stores or by population.",
"p7": "The second table is the first turned on its side: the same 25 numbers, and pandas prints `same numbers, rotated: True`. Pivoting changes the view, never the numbers. Read across a row to compare categories within a region; read down a column to compare regions within a category.",
"p8": "October is the peak month in all four regions. The West line sits highest because it has the most and the largest districts. The chart is saved as `outputs/fig_region_month.png`.",
# ---------- Tuesday: ETL ----------
"e1": "Three files, three layouts: different column names, and the sales column is in Rs thousand, Rs lakh and rupees. Reading every column as text (`dtype=str`) means nothing is converted by guesswork on the way in. The South file has 252 rows for 240 district-month-category cells: a first sign of duplicates.",
"e2": "Renaming gives all three sources the same five column names, so they can be stacked into one table later. This is the cheapest transform and always comes first.",
"e3": "Exports from accounting systems often end with a total line. If it is loaded, every East total doubles. Removing it by a rule (any row whose period contains 'Total') is safer than deleting it by hand.",
"e4": "Each source writes dates its own way (`01/10/2025`, `2025-10`, `Oct-25`). Giving `pd.to_datetime` the exact format for each source avoids silent mistakes, such as reading 01/10/2025 as January 10. The result is one integer key, YYYYMM, the key of the date dimension.",
"e5": "All sales are now in Rs lakh: thousand ÷ 100, rupees ÷ 1,00,000. The East file writes rupees with Indian digit grouping (`27,20,000` = 27 lakh 20 thousand), so the commas are removed before converting.",
"e6": "Spaces are trimmed first, then misspellings are fixed with written lookup tables: MAHARASHTRA and Maharastra become Maharashtra, U.P. and UP become Uttar Pradesh, Orissa becomes Odisha (the state's name since 2011), Bangalore Urban becomes Bengaluru Urban. Every source now uses exactly 8 state names and 4 category names. Because the fix is code, next month's load is fixed the same way.",
"e7": "A duplicate is the same district, month and category twice. The check uses this key, not the whole row, so it would also catch a repeated row with a slightly different number. It runs after the spelling fix: before it, 'TN' and 'Tamil Nadu' rows would not look like duplicates.",
"e8": "Five checks run before anything is loaded. If any fails, `assert` stops the script, so a bad file can never reach the warehouse. The last check is the strongest: the grain says there must be exactly 24 × 12 × 4 = 1,152 rows.",
"e9": "The star schema: three small dimension tables (12 months, 4 categories, 24 districts) and one fact table with @@fact_rows@@ rows. The fact table holds only keys and the measure. The keys are **surrogate keys**, plain integers the warehouse makes (geo_key 1 to 24), and the fact table's primary key is the combination (date_key, product_key, geo_key), which is the grain.",
"e10": "Reconciliation: every one of the 1,152 cells in the warehouse matches the reference extract used in Calc, the largest difference is 0, and the totals agree. This is how an ETL is accepted: its output is checked against an independent source.",
"e11": "The data-quality log is the audit trail. It shows, for each source, what was fixed and in how many rows: @@state_fixes@@ rows with a non-standard state name, @@dups@@ duplicates, one Grand Total row, and the unit and date conversions. If a manager questions a number, the log shows what happened to the raw data.",
# ---------- Tuesday: SQL ----------
"q1": "The star join: the fact table is joined to dim_geography on geo_key, then grouped by region. The four numbers match Calc pivot P3 exactly.",
"q2": "A ROLLUP built by hand. The first SELECT gives state rows, the second the region subtotals ('(all states)'), the third the grand total. The `lvl` column only orders the rows so that each subtotal comes after its states, as in Calc.",
"q3": "Drill-down is a finer GROUP BY (state, district) with a WHERE on the region. Mumbai Suburban and Pune are the West's two biggest districts.",
"q4": "A slice is a WHERE on one dimension member: October 2025. The total of this column is @@oct_total@@, the same as Calc pivot P5.",
"q5": "A dice is a WHERE with IN lists on two dimensions. The 16 rows are the 16 cells of Calc pivot P6, in long format (one row per cell).",
"q6": "SQL has no pivot button, so the cross-tab is written with `SUM(CASE WHEN ... THEN ... END)`, one column per category. It is the same table as Calc pivot P7.",
"q7": "pandas `pivot_table` on the warehouse gives the same numbers as the SQL cross-tab and as the Step 1 pivot of the clean file. Three tools, one answer: the warehouse can be trusted.",
"q8": "Shares make regions of different sizes comparable. Grocery is the largest category everywhere, but the East has the highest grocery share (@@east_grocery@@%) and the South the highest electronics share (@@south_elec@@%). A difference in shares is about the mix of what people buy; a difference in totals is mostly about size.",
# ---------- Wednesday ----------
"g1": "1,000 past applicants: 700 repaid (good) and 300 did not (bad). The 70:30 split matters later: a model that approves everyone is already 70% accurate, so accuracy alone cannot judge a credit model.",
"g2": "The bad-loan rate falls from @@bad_A11@@% when the checking account is overdrawn (A11) to @@bad_A14@@% when there is no checking account (A14). A strong pattern, found by a simple group-by in data understanding. It is a pattern, not a cause: the account status stands in for many things about the applicant.",
"g3": "Bad loans were somewhat larger and longer: median 24 months against 18. Longer loans give more time for something to go wrong, so duration will matter in the model.",
"g4": "The dataset's cost matrix says approving a bad applicant costs 5 and rejecting a good one costs 1. 'Approve everyone' costs 300 × 5 = 1,500; 'reject everyone' costs 700 × 1 = 700. Rejecting everyone looks cheaper only because the matrix leaves out the profit from good loans. The business understanding phase must define the full goal before any model is built.",
"g5": "The chart shows the same numbers as g2, with the 30% average as a dashed line. Two groups sit above it and two below.",
"s1": "One researcher, 20 noise variables, 50 observations: the best variable has a small p-value even though y and all the x's are random. Reported alone, it would look like a finding.",
"s2": "The hit rate rises with the number of variables tried, close to the theory 1 − 0.95^k: about 5% for one planned test, @@spec10@@% for 10 tries, @@spec20@@% for 20 and @@spec50@@% for 50. This is the problem Lovell (1983) warned about. The simulated numbers differ from theory by sampling noise only.",
"s3": "Simulated (blue) and theoretical (orange) hit rates side by side. The dashed red line is the 5% that a single planned test promises.",
"c1": "Three cards per phase. The CRISP-DM 1.0 task name is given for each card, so you can see which generic task it is an example of.",
}
