# Plain-English explanations of every lab step's output. Used in two places, so they always agree:
# the lab reports (labs/week02/*/report.md) and the "Expected output and explanation" boxes on the website.
# Markdown-lite: **bold**, `code`. @@name@@ placeholders are numbers computed from the outputs by build_week02.py.

EXPLAIN = {
# Tuesday's lab is in MySQL: its explanations live in labs/week02/tue_olap_etl/mysql/lab_steps.py.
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
