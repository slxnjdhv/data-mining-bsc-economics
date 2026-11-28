# Teaching blocks for Week 3, inserted into each station of week03_data_cleaning.html by web/build_week03.py.
# Each entry: points (revealed one by one in Teach mode), example (worked example, HTML allowed),
# ask (question for the class), answer, pitfall, takeaway, notes (teacher notes, Teach mode only).

TEACH = {
"s1": dict(
 points=[
  "A model learns whatever is in the data, mistakes included: <b>garbage in, garbage out</b>.",
  "Data quality has six dimensions: <b>accuracy</b>, <b>completeness</b>, <b>consistency</b>, <b>timeliness</b>, <b>validity</b> and <b>uniqueness</b>.",
  "Each problem you will meet this week breaks at least one of them: a typo breaks accuracy, a blank breaks completeness, 'Maharastra' breaks consistency, an age of 210 breaks validity, a repeated household breaks uniqueness.",
  "Clean data are data <b>fit for the decision</b> they support, with every change written down.",
 ],
 example="One row of a survey file: <code>HH1135 | Tamil Nadu␣ | Rural | five | 12,450 | age 210 | land -99</code>. Count the problems: a hidden space (consistency), a number as a word and a number with a comma (type errors), an impossible age (validity), a code read as land (accuracy). Five problems in one row.",
 ask="'Maharastra' appears in 3 rows of a 300-household file. Which dimension does it break, and what goes wrong in a state-wise average?",
 answer="Consistency. The table shows a seventh 'state' with 3 households, and Maharashtra's own average leaves those households out. Any count by state is wrong too.",
 pitfall="Thinking cleaning means deleting every row that looks odd. Deleting is a decision with consequences: it can remove the poorest or the richest households and bias the result.",
 takeaway="Check every column against the six dimensions before you analyse anything.",
 notes=[
  "Hook (2 min): in 2019 the Ministry of Statistics did not release the 2017–18 Consumer Expenditure Survey, citing data-quality concerns. Poverty numbers rest on such surveys. Ask: who checks the data before a poverty number is published?",
  "Run 'Spot the problem' as a race: pairs call out cells; you click. Reveal the dimension each time.",
  "Board: write the six dimensions down the side; tick them as the clicker finds examples.",
 ]),
"s2": dict(
 points=[
  "First ask <b>why</b> a value is missing; the reason decides which fix is safe.",
  "<b>MCAR</b>, missing completely at random: a flood damaged some questionnaires at random. The observed data are a smaller but fair sample.",
  "<b>MAR</b>, missing at random given what we observe: urban households refuse the consumption module more often, and we know who is urban. Compare like with like.",
  "<b>MNAR</b>, missing not at random: the richest hide their spending because it is high. The data alone cannot fix this.",
  "Always measure missingness by group: if it differs across groups, it is not MCAR.",
 ],
 example="Five households spend 8, 10, 12, 30 and 60 (Rs thousand a month): the true mean is 24. If the two richest refuse (MNAR), the observed mean is (8 + 10 + 12) / 3 = <b>10</b>, less than half the truth.",
 ask="In a household survey, rich households refuse the consumption module more often. Which type of missingness is this, and which way is average consumption biased?",
 answer="If refusal depends on spending itself, it is MNAR, and average consumption is biased downwards; inequality looks smaller too. If refusal depends only on something recorded, such as living in a gated urban colony, it is MAR and can be partly corrected within groups.",
 pitfall="Assuming missing values are random because there are only a few. Five percent missing among the richest households can move the mean a lot.",
 takeaway="Before fixing missing values, find out who is missing.",
 notes=[
  "Run the simulator in the order MCAR, MAR, MNAR. Before each, ask the class to predict whether the observed mean will be too high, too low or about right.",
  "Link to Week 1: in SQL, AVG skips NULLs, so it silently computes the observed mean.",
 ]),
"s3": dict(
 points=[
  "<b>Deletion</b> drops rows with gaps: safe only if few are missing and MCAR.",
  "<b>Mean imputation</b> fills every gap with the mean: the mean stays the same but the <b>SD shrinks</b>, because the new values add count but no spread.",
  "<b>Median imputation</b> suits skewed variables but also shrinks the spread and can shift the mean.",
  "<b>Group-median imputation</b> fills a gap with the median of similar households, for example the same state and sector. It respects MAR patterns.",
  "Always add an <b>imputation flag</b> (1 = filled in) so results can be checked without the invented values.",
 ],
 example="Observed: 10, 12, 14, 16, 18. Mean 14, SD 3.16. Fill five gaps with 14: the mean is still 14, but the SD falls to <b>2.11</b>. The variance shrinks by the factor (n − 1)/(n + k − 1) = 4/9.",
 ask="A poverty study fills missing consumption with the mean. Will its estimate of inequality be too high or too low?",
 answer="Too low. Every filled household sits exactly at the mean, so the spread of consumption, and any inequality measure such as the Gini coefficient, is understated.",
 pitfall="Imputing the target variable of a model and then reporting how well the model predicts those invented values.",
 takeaway="Fill gaps with values from similar units, and flag every value you invent.",
 notes=[
  "In the playground: set 30% missing, show Mean, then Group median. Point at the SD read-out each time.",
  "Ask a student to explain why the mean bar becomes one tall spike.",
 ]),
"s4": dict(
 points=[
  "<b>Special codes</b> such as -99 (not reported) and 9999 (don't know) are labels, not numbers. Replace them with missing values before any arithmetic.",
  "<b>IQR rule</b>: flag values above Q3 + 1.5 × IQR or below Q1 − 1.5 × IQR.",
  "<b>z-score</b>: flag |z| > 3. Weakness: a huge outlier inflates the SD and hides itself (masking).",
  "A <b>domain rule</b> uses economic sense: a landless rural household cannot spend Rs 11.8 lakh a month.",
  "Rules only flag. You decide: an <b>error</b> is corrected or set missing; a <b>genuine extreme</b>, such as a crorepati, stays.",
 ],
 example="Lab data: MPCE has Q1 = Rs 2,720 and Q3 = Rs 6,186, so IQR = Rs 3,466 and the upper fence is 6,186 + 1.5 × 3,466 = <b>Rs 11,385</b>. That flags 15 households, mostly ordinary richer ones, because MPCE is right-skewed. On the log scale only 2 are flagged.",
 ask="A survey in Mumbai finds a household spending Rs 25 lakh a month. Delete it?",
 answer="Not on that fact alone. Check the other columns: urban, large house, graduate head, business income? If they fit, it is a genuine rich household and must stay; deleting it makes inequality look smaller. Use the median or logs so one household does not dominate.",
 pitfall="Deleting every flagged value. The IQR rule on a skewed variable flags many genuine households.",
 takeaway="Flag with rules, decide with evidence, log the decision.",
 notes=[
  "Drag the multiplier from 1.5 to 3 and back; then switch to log scale and watch the flags collapse.",
  "Show the -99 toggle: four values 10, 12, 14 and -99 have a mean of -15.75.",
 ]),
"s5": dict(
 points=[
  "<b>Units</b>: Rs, Rs thousand, Rs lakh (1,00,000) and Rs crore (100 lakh) get mixed, and so do monthly and annual figures. Look at the range of every column.",
  "<b>Inconsistent categories</b>: strip spaces, fix the case, then map the remaining spellings with a dictionary. Check with value_counts().",
  "<b>Duplicates</b>: remove exact copies, but standardise labels first, because some copies hide behind a spelling difference.",
  "<b>Type errors</b>: '12,450', 'Rs 9800' and 'five' make the whole column text. Clean the text, then convert.",
 ],
 example="17.9 in a column of rupee totals is Rs 17,900 typed in thousands. 3.6 lakh a year is 3,60,000 ÷ 12 = <b>Rs 30,000 a month</b>. In the lab file the six states were written 18 ways.",
 ask="One file has annual income in Rs lakh and another monthly income in rupees. A household has 3.6 in the first file. What is it in the second?",
 answer="3.6 lakh = Rs 3,60,000 a year; divided by 12, Rs 30,000 a month.",
 pitfall="Converting text to numbers with errors='coerce' before cleaning: '12,450' silently becomes missing.",
 takeaway="Same thing, same spelling, same unit, same type, once.",
 notes=[
  "Run the four fixes in order. Then press 'Wrong order' to show that deduplicating before standardising misses two copies.",
 ]),
"s6": dict(
 points=[
  "A <b>feature</b> is a new variable built from raw columns. Good features come from economics.",
  "<b>Per-capita</b>: MPCE = household consumption ÷ household size, the basis of India's poverty and inequality statistics.",
  "<b>Log transform</b>: pulls in the long right tail of income or consumption; differences in logs read as percentages.",
  "<b>Binning</b>: quintiles give five equal-sized groups from poorest to richest; equal-width bins give equal ranges.",
  "<b>Dummy variables</b> turn categories into 0/1 columns; use m − 1 dummies for m categories (the dummy-variable trap). Dates give month, quarter or festival-season features.",
 ],
 example="A household of 4 spends Rs 18,000 a month: MPCE = 18,000 ÷ 4 = Rs 4,500, and ln(4,500) = 8.41. A 10% richer household has ln(4,950) = 8.51: the log difference 0.095 is close to 10%.",
 ask="Why do economists regress log wages rather than wages on schooling?",
 answer="Wages are right-skewed; the log makes them closer to symmetric, reduces the pull of a few very high earners, and the coefficient reads as a percentage change in wages per extra year of schooling.",
 pitfall="Taking the log of zero or negative values (log 0 is minus infinity). Fix the values or use log(1 + x), and say so.",
 takeaway="Build features that an economist would recognise: per-capita, logs, shares, groups.",
 notes=[
  "Play the log animation slowly; ask what happens to the rich household on the right.",
  "Ask: should MPCE quintiles be computed before or after imputation? (After, with the flag kept.)",
 ]),
"s7": dict(
 points=[
  "<b>Never edit the raw file.</b> Read it, clean a copy in code, save the clean file under a new name.",
  "Keep a <b>cleaning log</b>: step, column, problem, action, rows affected.",
  "<b>Order matters</b>: standardise before deduplicating; replace codes before fixing units; clean before building features.",
  "<b>Reproducibility</b>: anyone with the raw file and your code gets the same clean file. Fixed seeds, no hand edits.",
 ],
 example="Tuesday's lab log has 16 entries and takes the file from 310 rows to 300 households. If units are fixed before codes, the -99 codes become <b>Rs -99,000</b>.",
 ask="You fixed one value by hand in LibreOffice and saved over the raw file. What is wrong with that?",
 answer="The change cannot be undone, nobody can see or check it, and rerunning your code on the 'raw' file no longer starts from the original data.",
 pitfall="Writing the log after the work, from memory. Log as you go, in code.",
 takeaway="If it is not in the code and the log, it did not happen.",
 notes=[
  "Replay the pipeline and stop at the unit step; press 'Swap steps' to show the -99,000 error.",
 ]),
"s8": dict(
 points=[
  "The exit ticket checks today's five big ideas: imputation, the IQR rule, codes, MAR and logs.",
  "Tomorrow: Quiz 1 on Module 1 (10 minutes), then Lab L1 in pandas. Install Anaconda tonight if you have not.",
 ],
 ask="Which cleaning mistake from today would do the most damage to a poverty estimate?",
 answer="Many answers work. Strong ones: mean imputation (understates inequality), deleting genuine rich or poor households, or mixing Rs thousand with rupees.",
 pitfall="Leaving the Anaconda installation to the start of the lab.",
 takeaway="Revise Module 1 for Quiz 1 and bring a laptop with Anaconda if you can.",
 notes=[
  "Give 5 minutes for the exit ticket. Show of hands for 4 or 5 correct.",
  "Remind: Quiz 1 covers databases, keys, SQL, warehouses, ETL and OLAP.",
 ]),
# ---------------- Tuesday ----------------
"t0": dict(
 points=[
  "Ten minutes, eight questions on Module 1. Work alone. The site scores you when you press Submit.",
 ],
 ask="Which two Module 1 ideas do most students mix up?",
 answer="WHERE and HAVING (rows versus groups), and roll-up versus drill-down (fewer, bigger groups versus more, smaller ones).",
 pitfall="Changing answers after Submit: the score is locked once you submit.",
 takeaway="Read each option fully before choosing.",
 notes=["Start the class timer at 00:00 with the quiz. At 10:00, ask everyone to submit and move to Part 1."]),
"t1": dict(
 points=[
  "Today you clean a fictional extract of 310 rows modelled on NSS and PLFS fields, in 14 steps.",
  "Work in pairs: one types, one checks. Swap every two steps.",
  "Every change goes into the cleaning log through the helper <b>record()</b>.",
 ],
 ask="Why do we keep raw = df.copy() at the start?",
 answer="To compare before and after at the end, without reloading the file, and to make sure the raw data are never changed.",
 pitfall="Opening the notebook outside the code folder, so the data path is wrong.",
 takeaway="Keep the folder layout: code, data, outputs.",
 notes=["Check before class that Anaconda and Jupyter open on the lab PCs.", "Students without a laptop pair with one who has."]),
"t3": dict(
 points=["Remove exact duplicates first, then standardise labels, then look for duplicates again: two more copies appear."],
 ask="Why did HH1008 and HH1249 survive Step 4?",
 answer="Their copies spelled the state differently ('Maharastra'), so the rows were not identical until the labels were fixed.",
 pitfall="Checking only exact duplicates and not the key (hh_id).",
 takeaway="After cleaning, the key must be unique.",
 notes=["Ask a pair to read the hh_id table aloud."]),
"t4": dict(
 points=["Text to numbers, then codes to missing, then units. The order protects you from -99 becoming -99,000."],
 ask="Why is Rs 500 a safe cut-off for 'typed in thousands' here?",
 answer="No household spends less than Rs 500 a month; the smallest genuine value is above Rs 1,500 and the largest value in thousands is 54.7, so the groups do not overlap.",
 pitfall="Running Step 8 before Step 7.",
 takeaway="Look at the range before choosing a rule.",
 notes=["Walk the room: the most common error is a typo in the STATE_FIX dictionary."]),
"t5": dict(
 points=["Flag with three rules, then decide with the other columns: HH1004 is an error, HH1048 is a genuine rich household."],
 ask="Which rule flags the most households, and why?",
 answer="The IQR rule on MPCE (15), because MPCE is right-skewed; on the log scale only 2 are flagged.",
 pitfall="Deleting all 15 flagged households.",
 takeaway="Keep the crorepati; fix the typo.",
 notes=["Spend two minutes on the evidence for each flagged household."]),
"t6": dict(
 points=["Missingness differs by sector, so it is not MCAR. Compare the SD under each imputation method, then impute by group with a flag."],
 ask="Which method gives the smallest SD?",
 answer="Mean imputation: 20 identical values at the mean add count but no spread.",
 pitfall="Imputing MPCE instead of household consumption.",
 takeaway="Group median plus a flag.",
 notes=["Link back to Monday's playground."]),
"t7": dict(
 points=["Build MPCE, log MPCE, quintiles, land classes and dummies; save the clean file and the log; compare before and after."],
 ask="By how much did cleaning change mean household consumption?",
 answer="From Rs 25,945 (282 raw numeric values) to Rs 23,537 (300 clean households).",
 pitfall="Running the feature step twice, which duplicates the dummy columns.",
 takeaway="Restart and Run All before you push.",
 notes=["Last 3 minutes: everyone runs Kernel → Restart and Run All."]),
# ---------------- Wednesday ----------------
"w1": dict(
 points=[
  "The project follows <b>CRISP-DM</b>: business understanding, data understanding, data preparation, modelling, evaluation, deployment.",
  "Today is business understanding: a <b>decision</b>, not a topic.",
  "Four tracks: A credit risk, B retail, C district development, D firm distress.",
 ],
 example="Topic: 'malnutrition in India'. Decision: 'a nutrition programme must choose 30 of 341 districts for an intensive drive before the next budget'.",
 ask="Turn 'customer behaviour in online retail' into a decision.",
 answer="For example: 'The marketing manager must choose which 500 customers get a retention offer before the Christmas season.' It names who decides, the choice, and when.",
 pitfall="Choosing a track for its data size rather than for a decision the team cares about.",
 takeaway="Who decides what, by when?",
 notes=["Show the Track C worked example briefly; do not let teams copy its decision statement."]),
"w3": dict(
 points=[
  "Fill the four CRISP-DM business-understanding tasks: objectives, situation, data-mining goals, project plan.",
  "Success criteria must be measurable, both for the business and for the model (a baseline to beat).",
 ],
 ask="What is a sensible baseline for Track A (German Credit)?",
 answer="Predict 'good' for everyone: right 70% of the time, because 700 of 1,000 applicants are good. A model must beat that, judged by expected cost with the 5:1 cost matrix.",
 pitfall="Success criteria like 'a good model' or 'useful insights'.",
 takeaway="If you cannot measure it, it is not a criterion.",
 notes=["Challenge vague statements: ask 'who', 'which choice', 'by when'."]),
"w4": dict(
 points=[
  "Pull a first extract with SQL or pandas and record its size and three data-quality problems.",
  "Track C: the NFHS file is long (one row per district and indicator); the SQL pivots it to one row per district.",
 ],
 ask="Why must the GROUP BY use state and district, not district alone?",
 answer="Aurangabad is a district in both Bihar and Maharashtra; grouping by name alone would merge two districts into one row.",
 pitfall="Quoting the extract as 'India': it covers only the 341 Phase 1 districts.",
 takeaway="State the coverage of your data every time you report a number.",
 notes=["Run the pivot query live in the page; then let teams change the indicator list."]),
}
