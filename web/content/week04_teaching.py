# Teaching blocks for Week 4, inserted into each station of week04_eda_dashboards.html by web/build_week04.py.
# Each entry: points (revealed one by one in Teach mode), example (worked example, HTML allowed),
# ask (question for the class), answer, pitfall, takeaway, notes (teacher notes, Teach mode only).

TEACH = {
"s1": dict(
 points=[
  "<b>Exploratory data analysis (EDA)</b> means looking at the data before you model it: pictures and simple summaries first.",
  "Four aims: <b>understand</b> each variable, <b>check</b> for problems, <b>find</b> patterns, and turn surprises into <b>questions</b>.",
  "A workflow: question → shape → one variable → two variables → groups → findings.",
  "A pattern found by looking is a <b>hypothesis</b>, not a result. Confirming it needs a model, new data or a better design.",
 ],
 example=[
  "NFHS-5 arrives as 35,464 rows.",
  "Shape: one row per district <i>and</i> indicator, so first pivot to 341 districts.",
  "One variable: stunting runs from 15.5% to 59.0%.",
  "Two variables: districts with more schooled women have less stunting.",
  "Groups: Bihar's median is 42.7%, Kerala's 22.4%.",
  "Finding: where a nutrition drive should start.",
 ],
 ask="Before any chart, what is the first question you ask about a new dataset?",
 answer=[
  "First ask: <b>what is one row?</b> A district, a household, an invoice line or a firm-year.",
  "Then ask: how many rows, which columns, which units.",
  "Every later number depends on it.",
 ],
 pitfall="Jumping straight to a model or a dashboard without looking at each variable first.",
 takeaway="Look first, model later, and write down what surprised you.",
 notes=[
  "Hook (1 min): show the hero animation: the same 341 districts as a histogram, a scatter and a ranked bar. Ask which picture answers 'where should we start?'.",
  "Click through the six workflow steps; each shows the real NFHS-5 result students will reproduce on Tuesday.",
 ]),
"s2": dict(
 points=[
  "A <b>histogram</b> counts values in bins; the number of bins changes the picture.",
  "A <b>density curve</b> is a smoothed histogram; a <b>box plot</b> shows the median, the quartiles and points beyond 1.5 × IQR.",
  "<b>Skewness</b>: near 0 symmetric; positive = long right tail, mean above median; negative = long left tail.",
  "Money is usually right-skewed: a <b>log scale</b> makes equal distances equal ratios and shows the middle of the data.",
 ],
 example=[
  "Out-of-pocket spending per delivery in a public facility: mean Rs 4,214, median Rs 3,671, skewness 1.84.",
  "The five most expensive districts are all in Manipur (up to Rs 18,578).",
  "On a log scale the skewness is −0.25.",
 ],
 ask=[
  "Mean district income is Rs 2.1 lakh and median Rs 1.6 lakh.",
  "Which way is the distribution skewed, and which number describes a typical district better?",
 ],
 answer=[
  "Right-skewed (mean above median): a few rich districts pull the mean up.",
  "The median is the better 'typical' value.",
 ],
 pitfall="Reading a density curve as data: it can draw stunting below 15% where no district exists.",
 takeaway="Show the shape, report the median, and use a log scale for skewed money.",
 notes=[
  "In the explorer: stunting with 5 bins, then 40 bins. Then switch to out-of-pocket spending and press Log scale.",
  "Ask a student to read Q1, the median and Q3 off the box plot.",
 ]),
"s3": dict(
 points=[
  "A <b>scatter plot</b> shows two numeric variables, one point per unit; add a <b>regression line</b> only if a straight line makes sense.",
  "The <b>correlation</b> r runs from −1 to +1 and measures how close points are to a straight line, nothing else.",
  "<b>Correlation is not causation</b>: confounders, reverse causation and the ecological fallacy (district averages say little about individuals).",
  "<b>Anscombe's quartet</b>: four data sets with the same means, variances, r = 0.816 and line, but four different pictures. Always plot.",
 ],
 example=[
  "Across 341 districts: stunted = 46.7 − 0.307 × women's schooling, r = −0.55.",
  "Correct: 'districts with more schooled women have less stunting'.",
  "Incorrect: 'schooling women cuts stunting by 3 points'.",
 ],
 ask=[
  "Districts with more mobile phones have less stunting.",
  "Should the nutrition mission hand out phones?",
 ],
 answer=[
  "No: phones and good nutrition are both signs of higher income, education and better services: a confounder drives both.",
  "The correlation says nothing about what a phone would do.",
 ],
 pitfall="Reporting r without the plot: an outlier or a curve can produce the same r as a clean line.",
 takeaway="Plot it, then describe it with 'goes with', not 'causes'.",
 notes=[
  "Press Play on the Anscombe animation and let the stats panel stay identical while the points move. Pause on IV.",
  "Ask: which of the four would you trust a regression line for? (Only I.)",
 ]),
"s4": dict(
 points=[
  "Compare groups on the <b>same axis</b>: side-by-side box plots, grouped bars or <b>small multiples</b>; order groups by the statistic and show group sizes.",
  "<b>Simpson's paradox</b>: a comparison of totals can reverse inside every group.",
  "It happens when groups have different <b>composition</b>: State B has more graduates, so its average wage is higher even though State A pays more in each group.",
  "Always ask: does the pattern hold <b>within</b> groups? In NFHS-5 it does, but it is weaker within states (r = −0.42) than overall (−0.55).",
 ],
 example=[
  "Fictional wages.",
  "State A: 800 non-graduates at Rs 400, 200 graduates at Rs 1,000 → average Rs 520.",
  "State B: 300 at Rs 380, 700 at Rs 950 → average Rs 779.",
  "A pays more in each group; B pays more overall.",
 ],
 ask=[
  "A bank's default rate is lower in Maharashtra than in Bihar for small loans and for large loans, but higher overall.",
  "How is that possible?",
 ],
 answer=[
  "Maharashtra's portfolio has many more large loans, which default more often than small ones.",
  "The mix of loan sizes drives the total, not the bank's performance within each size.",
 ],
 pitfall="Comparing averages of groups with very different mixes and reading the difference as performance.",
 takeaway="Before comparing totals, compare like with like.",
 notes=[
  "Toggle Aggregate → By group slowly; let the class say what changed before you explain.",
  "Link to Tuesday Step 10: the real within-state check.",
 ]),
"s5": dict(
 points=[
  "Start from the <b>question</b>, then pick the chart.",
  "Distribution → <b>histogram or box plot</b>; comparison of groups → <b>sorted bar</b>; relationship → <b>scatter</b>; change over time → <b>line</b>.",
  "Part of a whole → <b>stacked bar</b> or a pie with 2–4 slices; exact values → a <b>table</b>.",
 ],
 example=[
  "'Did online sales rise before Christmas?' is a time question: a line chart of monthly revenue.",
  "A bar chart of 25 months works, but the line shows the rhythm.",
 ],
 ask="Which chart for 'Is stunting higher where anaemia is higher?'",
 answer=[
  "A scatter plot of districts: anaemia on x, stunting on y, perhaps with a line.",
  "In NFHS-5 Phase 1 the correlation is r = 0.35.",
 ],
 pitfall="Choosing the chart because it looks impressive (3-D, radar, word cloud).",
 takeaway="Question first, chart second.",
 notes=["Run the chart-chooser quiz as a show of hands: count, then reveal."]),
"s6": dict(
 points=[
  "A bar's <b>length</b> carries its value, so a bar axis must start at <b>0</b>. A truncated axis can turn 1.8× into 6.8×.",
  "<b>Dual axes</b> let the author choose where two lines cross. Use two panels or index both series to 100.",
  "<b>3-D pies</b> enlarge front slices; any pie makes the eye judge angles badly. Use a sorted bar.",
  "Other tricks: a cherry-picked time window, missing units, bubbles scaled by radius.",
 ],
 example=[
  "Mean stunting: Bihar 42.6%, Kerala 23.3% (ratio 1.83).",
  "With the axis starting at 20, the bars are 22.6 and 3.3 units long: Bihar looks 6.8 times as high.",
 ],
 ask=[
  "A line chart of the inflation rate starts its y-axis at 4%.",
  "Is that misleading?",
 ],
 answer=[
  "Not by itself: a line encodes position, not length, so the axis may start near the data.",
  "Label it clearly.",
  "Bar charts are the ones that must start at 0.",
 ],
 pitfall="Fixing a misleading chart by adding more labels instead of fixing the scale.",
 takeaway="Lengths from 0, one axis per panel, no 3-D.",
 notes=["In 'Fix this chart', ask the class to estimate the ratio before you press 'Start the axis at 0'."]),
"s7": dict(
 points=[
  "<b>One dashboard, one decision</b>: the title is the decision question.",
  "<b>KPI tiles</b> first: 3–5 big numbers with labels and units; red only for the call to action.",
  "<b>Layout</b> follows reading order: top left first, main comparison next, detail and tables last.",
  "<b>Colour for meaning</b>: one highlight colour, grey for context; 4–6 elements; source and coverage on the page.",
 ],
 example=[
  "Tuesday's dashboard has the title 'Where should a nutrition drive start?'.",
  "KPI tiles: 341 districts, median 33.8%, 80 districts at 40%+ (the only red tile), r = −0.55.",
  "Main comparison: bars by state, with only the high states in blue.",
  "Detail: a scatter, the distribution and a top-10 table.",
 ],
 ask=[
  "A dashboard has 12 charts, each in a different colour.",
  "What would you cut first?",
 ],
 answer=[
  "Anything that does not help the one decision, then the colours: keep one highlight.",
  "If two decisions are mixed, split into two dashboards.",
 ],
 pitfall="Building the dashboard first and looking for the decision afterwards.",
 takeaway="Decision, KPIs, comparison, detail, source.",
 notes=["In the layout builder, let a volunteer place the components; the class calls out which checks fail."]),
"s8": dict(
 points=[
  "<b>Context</b>: who is the audience, what should they know or do, and how will they see it?",
  "<b>One big idea</b> in one sentence, with a point of view and what is at stake.",
  "<b>Declutter</b> and <b>focus attention</b>: one highlight, direct labels, no chart junk.",
  "Titles say the <b>so-what</b>; the story ends in a decision with its limits stated.",
 ],
 example=[
  "Descriptive title: 'Stunting by state, NFHS-5'.",
  "So-what title: 'Bihar has 27 of the 80 Phase 1 districts where 40% or more of children are stunted'.",
 ],
 ask="Write a so-what title for a chart of monthly online revenue that peaks every November.",
 answer="For example: 'Online revenue peaks in November every year: stock and staff must be in place by October.'",
 pitfall="A so-what that claims more than the data show, such as a cause.",
 takeaway="Context, big idea, clean chart, so-what title.",
 notes=["The ideas follow Knaflic, Storytelling with Data (2015), paraphrased; credit the book on slides."]),
"s9": dict(
 points=[
  "The exit ticket checks five ideas: skew, correlation vs cause, Simpson's paradox, axes and dashboards.",
  "Tomorrow: Lab L1 on real NFHS-5 data. Bring a laptop with Anaconda and check that seaborn imports.",
 ],
 ask="Which single habit from today would most improve the charts in your M1 page?",
 answer="Many answers work: a so-what title; starting bars at 0; one highlight colour; plotting before reporting r.",
 pitfall="Leaving installation to the start of the lab.",
 takeaway="Run import seaborn tonight.",
 notes=["Five minutes; show of hands for 4 or 5 correct."]),
# ---------------- Tuesday ----------------
"t1": dict(
 points=[
  "Real data today: NFHS-5 district fact sheets, Phase 1 only (341 districts, 21 states and UTs).",
  "Work in pairs; swap typing every two steps. Every chart goes to <b>outputs/</b>.",
  "Read the indicator wording: units and definitions matter more than code.",
 ],
 ask="Why must every chart from this file say 'Phase 1 districts only'?",
 answer="Uttar Pradesh, Madhya Pradesh, Rajasthan and other Phase 2 states are not in the file, so no result describes India as a whole.",
 pitfall="Opening Jupyter outside the code folder, so ../data is not found.",
 takeaway="State coverage with every number.",
 notes=["Check before class that seaborn imports on the lab PCs.", "Pairs without a laptop join a pair that has one."]),
"t3": dict(
 points=["Scatter plus line, then the heatmap: the predictors are correlated with each other, which is why one scatter cannot pick a cause."],
 ask="Out-of-pocket spending is negatively correlated with stunting (−0.39). Does spending more prevent stunting?",
 answer="No. Richer districts both pay more per delivery and have less stunting. It is a confounded association.",
 pitfall="Writing 'reduces' or 'causes' in a finding.",
 takeaway="Associations, with the confounder named.",
 notes=["Stop the class at Step 8 and read the heatmap row for stunting aloud."]),
"t4": dict(
 points=["Compare states on one axis, ordered by the median; then check the pattern inside states."],
 ask="Why are the boxes for Goa and Ladakh misleading?",
 answer="Each has only two districts: a box of two values looks solid but says almost nothing. Show the dots and the counts.",
 pitfall="Reading a state box as precise when it rests on 2–4 districts.",
 takeaway="Show group sizes.",
 notes=["Ask which state has the widest spread (Karnataka, 15.6% to 57.6%)."]),
"t6": dict(
 points=["One page: title = decision, subtitle = so-what, KPI tiles, state bars, scatter, distribution, ranked table, source line."],
 ask="Which element of the dashboard would a district collector look at first, and why?",
 answer="The ranked table or the red KPI tile: they say whether her district is among the 80 with 40% or more stunting.",
 pitfall="Labels cut off at the edge: check the PNG, not just the notebook.",
 takeaway="Open the saved file and read it as a stranger would.",
 notes=["Leave 15 minutes. Walk the room; the usual problem is long state names (use the short names)."]),
"t7": dict(
 points=["Export tidy CSVs; the same dashboard can be built in LibreOffice Calc from them (manual, Section 7). Streamlit is optional and not installed here."],
 ask="What number should Calc's =CORREL give for schooling and stunting?",
 answer="−0.55, the same as Python, because it uses the same 341 districts.",
 pitfall="Pivoting the long file by hand in Calc.",
 takeaway="One source of truth: export from code.",
 notes=["Last 2 minutes: Restart and Run All, then push to week04/."]),
# ---------------- Wednesday ----------------
"w1": dict(
 points=[
  "Today is CRISP-DM phase 3, <b>data preparation</b>: a clean, documented, reproducible file for M2.",
  "<b>Never edit the raw file</b>; clean in code; log every step with rows before, removed and after.",
  "Set aside, do not destroy: rows you remove may matter later (cancellations, flagged districts).",
 ],
 ask="Why does a cleaning log need rows before and rows after, not just a description?",
 answer="So anyone can check that the numbers add up from raw to clean, and spot a step that removed far more rows than intended.",
 pitfall="Cleaning by hand in a spreadsheet: nothing can be checked or rerun.",
 takeaway="If it is not in the code and the log, it did not happen.",
 notes=["Remind teams to open their M1 page: cleaning rules follow from the decision."]),
"w3": dict(
 points=[
  "Track B in six steps: duplicates (incl. the sheet overlap), cancellations set aside, write-offs, zero prices, service codes, missing customers.",
  "The log reconciles rows <b>and money</b>: clean sales are higher than the raw net value because cancellations were negative.",
 ],
 ask="Why does the job produce two clean files, not one?",
 answer="Lines without a Customer ID are real sales (13% of revenue) but cannot be linked to a customer: keep them for revenue questions, drop them for customer questions.",
 pitfall="Reading only the first Excel sheet and losing half the data, or stacking both and counting 1–9 Dec 2010 twice.",
 takeaway="The rule depends on the question.",
 notes=["Play the row waterfall; pause at Step 4 and ask where 34,335 duplicates came from."]),
"w4": dict(
 points=["Run your track's starter code, then add your own steps, one logged step at a time."],
 ask="Track D has 23,438 of 43,405 rows with a missing ratio. Drop them?",
 answer="No: that would lose more than half the firms. Decide per ratio: drop Attr37 (43.7% missing) or flag it; impute the rest with the median and add a flag.",
 pitfall="Dropping every row with any missing value.",
 takeaway="Decide per column, with a reason.",
 notes=["Visit Track D and Track C teams first: their problems are least obvious."]),
"w6": dict(
 points=["Run the nine checks; record the results; push code, log and checks to p2/. No file over 20 MB."],
 ask="Which check would have caught the double-counted December 2010 in Track B?",
 answer="The totals check (monthly revenue for Dec 2010 out of line) or the duplicates check (34,335 exact repeats).",
 pitfall="Committing the 17 MB clean file and the 45 MB workbook to GitHub.",
 takeaway="Commit code and logs; rebuild data.",
 notes=["Announce: Week 5 builds M2 (EDA report and dashboard) from today's clean file."]),
}
