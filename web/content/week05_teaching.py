# Teaching blocks for Week 5, inserted into each station of week05_prediction_vs_causation.html by web/build_week05.py.
# Each entry: points (revealed one by one in Teach mode), example (worked example, HTML allowed),
# ask (question for the class), answer, pitfall, takeaway, notes (teacher notes, Teach mode only).
# Numbers in {K:...} braces are filled from the lab run (labs/week05/web_steps.json) by the builder.

TEACH = {
"s1": dict(
 points=[
  "<b>Supervised learning</b>: we have past examples where the answer is known, and we want the answer for new cases.",
  "The answer column is the <b>target</b> (y). The columns used to guess it are the <b>features</b> (X). Econometrics calls them the dependent and the explanatory variables.",
  "<b>Training</b>: the model learns a rule from the examples. <b>Prediction</b>: it applies the rule to a new row and gives <b>ŷ</b> (\"y-hat\").",
  "A numeric target (stunting %, crop yield, loan amount) is a <b>regression</b> task. A category target (default or not, bankrupt or not) is a <b>classification</b> task.",
  "Module 3 (CO3) builds classification models. Today we start with the shared ideas, using a numeric target, because you already know OLS.",
 ],
 example="A bank has 1,000 past borrowers with income, existing EMIs, age and whether they repaid. <b>Target</b>: repaid or defaulted (classification). <b>Features</b>: income, EMIs, age. <b>Training</b>: learn from the 1,000. <b>Prediction</b>: a new applicant arrives; the model gives ŷ = \"likely to default\" or a probability such as 0.35.",
 ask="A state government wants next year's rice yield in each district from rainfall, irrigation and fertiliser use. Name the target, the features, and the type of task.",
 answer="Target: rice yield (tonnes per hectare). Features: rainfall, irrigated share, fertiliser use. A numeric target, so a regression task.",
 pitfall="Putting the target, or something computed from it, among the features. A model that 'predicts' default from 'number of missed payments after the loan' has seen the answer.",
 takeaway="Target y, features X, train on the past, predict ŷ for the new.",
 notes=[
  "Hook (2 min): ask who has had a loan or UPI credit offer decided 'instantly'. Some model predicted something about them.",
  "Click the two target buttons in the simulation: the same table becomes a classification or a regression task.",
  "Link to their OLS course: y and X are the same objects; only the purpose changes.",
 ]),
"s2": dict(
 points=[
  "Mullainathan and Spiess (2017) split empirical questions into two kinds: <b>ŷ problems</b> and <b>β̂ problems</b>.",
  "A <b>ŷ problem</b> asks: what will y be for this new unit? Success is measured by <b>prediction error on new data</b>.",
  "A <b>β̂ problem</b> asks: how much would y change if we changed x? Success needs an <b>unbiased, causal estimate</b> of β, which comes from the research design, not from fit.",
  "Econometrics has mostly been about β̂. Machine learning is built for ŷ. Both use data and regressions; they are judged by different standards.",
  "Many policy decisions need only a good ŷ: who is likely to default, where will yields fall, which district has most stunted children.",
 ],
 example="Microfinance: <b>\"Which applicants are likely to default?\"</b> is a ŷ problem; a model is good if it ranks new applicants well. <b>\"Does access to microcredit raise household business profits?\"</b> is a β̂ problem; randomised evaluations, such as Banerjee, Duflo, Glennerster and Kinnan (2015) in Hyderabad, randomised where branches opened to answer it.",
 ask="'What happens to school enrolment if the mid-day meal scheme adds eggs?' ŷ or β̂?",
 answer="β̂: it asks for the effect of changing the scheme. A model that predicts enrolment well from district features cannot answer it without a design such as a randomised or phased roll-out.",
 pitfall="Judging a causal study by its R², or a prediction model by the p-values of its coefficients.",
 takeaway="Ask first: do I need a prediction (ŷ) or an effect (β̂)?",
 notes=[
  "Run the sorting quiz as a class vote: hands up for ŷ, hands down for β̂, then click.",
  "The Monday homework in the session plan: write one economics question that needs a cause and one that needs a prediction.",
 ]),
"s3": dict(
 points=[
  "A model can <b>predict well while its coefficients mean little</b>: when features are correlated, many different combinations of coefficients give almost the same predictions.",
  "In Tuesday's lab, the clean-fuel and electricity coefficients <b>change sign</b> across 20 random splits, while the test error stays between {K:split_lin_min} and {K:split_lin_max} pp.",
  "A good causal estimate can <b>predict badly</b>: a randomised trial can measure a programme's effect precisely while the treatment explains almost none of the variation in outcomes (a tiny R²).",
  "So R² is not a test of a causal estimate, and stable predictions are not a test of meaningful coefficients.",
 ],
 example="A simulated microcredit trial with {K:rct_n} households: the true effect on monthly profit is Rs {K:rct_true}; the estimate is Rs {K:rct_beta} (SE {K:rct_se}), clearly different from zero, yet <b>R² = {K:rct_r2}</b>. Profits vary for many reasons besides the loan, so the treatment dummy predicts almost nothing, but it measures the effect well.",
 ask="Two coefficients flip sign across splits, but the predictions barely move. Should we drop the model?",
 answer="Not if the job is prediction: its test error is stable. But we must not read those two coefficients as effects; their sign is not even pinned down by the data.",
 pitfall="Reporting 'clean fuel increases stunting' because its coefficient was positive in one fit.",
 takeaway="Fit is not cause, and cause is not fit.",
 notes=[
  "Press Resample several times; ask the class to watch the electricity coefficient dot cross the zero line.",
  "Then point at the RCT box: small R², precise effect. Ask: would you reject the trial because R² is 0.004?",
 ]),
"s4": dict(
 points=[
  "Linear regression used for prediction: <b>fit on the training data</b>, then <b>predict the test data</b> the model has never seen.",
  "<b>In-sample R²</b> measures fit to data already seen. It always rises when you add features, even useless ones.",
  "<b>Out-of-sample error</b> measures prediction. <b>MAE</b>: the average size of the errors. <b>RMSE</b>: the square root of the average squared error, so big misses count more. Both are in the units of y.",
  "Always compare with a <b>baseline</b>, such as predicting the training mean for everyone.",
  "On NFHS-5 districts: baseline test RMSE {K:base_rmse_te} pp; linear regression with 7 features {K:lin_rmse_te} pp.",
 ],
 example="Four test districts have stunting 30, 40, 25 and 45; the model predicts 33, 36, 27 and 40. Errors: −3, 4, −2, 5. <b>MAE</b> = (3 + 4 + 2 + 5) / 4 = 3.5 pp. <b>RMSE</b> = √((9 + 16 + 4 + 25) / 4) = √13.5 = 3.67 pp.",
 ask="A model has training R² = 0.95 and test RMSE larger than the baseline's. Good model?",
 answer="No. It fits the data it has seen but predicts new data worse than simply guessing the average: it has overfitted.",
 pitfall="Quoting in-sample R² as evidence that a model predicts well.",
 takeaway="Judge a predictor on data it has not seen.",
 notes=[
  "Use the scatter: choose women's low BMI, press New split a few times, and read the train and test RMSE tiles.",
  "Students know R² from OLS. Stress that nothing is wrong with R²; it just answers a different question.",
 ]),
"s5": dict(
 points=[
  "<b>Overfitting</b>: a flexible model fits the noise of the training data, not just the pattern.",
  "As complexity rises, <b>training error always falls</b>. <b>Test error</b> falls at first, then <b>rises</b>.",
  "Too simple: <b>underfitting</b> (bias). Too flexible: <b>overfitting</b> (variance). The best model is in between.",
  "Complexity can be the polynomial degree, the depth of a tree, or the number of features.",
 ],
 example="Simulated yields for 14 training farms: degree 1 (a straight line) misses the inverted U (test RMSE {K:poly1_te} t/ha); degree 2 gets it ({K:poly2_te}); degree 12 almost passes through every training point (training RMSE {K:poly12_tr}) but its test RMSE is {K:poly12_te} t/ha.",
 ask="Training error at degree 12 is almost zero. Why is the test error so large?",
 answer="With 13 coefficients for 14 points the curve can bend to hit each training point, noise included. Between and beyond the points it swings wildly, so new farms are predicted badly.",
 pitfall="Choosing the model with the smallest training error.",
 takeaway="Training error always rewards complexity; test error tells the truth.",
 notes=[
  "Press Play and let the degree run from 0 to 12; pause at 2 and at 12.",
  "Link to Tuesday: tree depth plays the same role as polynomial degree.",
 ]),
"s6": dict(
 points=[
  "Split the data once, at random, before any modelling: a <b>training set</b> (often 70–80%) and a <b>test set</b> (20–30%).",
  "Fix the <b>random seed</b> so the split, and every number after it, can be reproduced.",
  "The <b>test error itself varies</b> with the split: in the lab, from {K:split_lin_min} to {K:split_lin_max} pp across 20 seeds for the same model.",
  "<b>Touch the test set once</b>, at the end. If you use it to choose a model or a setting, it stops being new data and the reported error is too optimistic.",
  "Choices such as tree depth are made on the training data, with a validation set or cross-validation (Week 8).",
 ],
 example="You try 10 tree depths and report the best test RMSE. That number is the minimum of 10 noisy estimates, so it is biased downwards, like a student who sits the same exam ten times and reports the best mark.",
 ask="Why not use all 341 districts to fit the model and also to measure its error?",
 answer="Then the error measures fit to data the model has seen (in-sample). It says nothing about districts the model has not seen, which is what prediction is for.",
 pitfall="Looking at the test set during cleaning or feature choice, for example scaling with the mean of all rows.",
 takeaway="Split first, seal the test set, open it once.",
 notes=[
  "Press Run 30 splits and watch the dots spread; ask what this means for a classmate who reports a lower RMSE with another seed.",
 ]),
"s7": dict(
 points=[
  "A <b>decision tree</b> asks a yes/no question about one feature, splits the data, and repeats inside each part.",
  "It picks each question to make the groups as <b>pure</b> as possible. For a category target the usual measure is <b>Gini impurity</b>: 1 − Σ pₖ², zero when everyone in a group has the same outcome.",
  "Each final group is a <b>leaf</b>: it predicts the majority class (classification) or the average (regression).",
  "<b>Depth</b> controls complexity: a deeper tree has more, smaller leaves and can overfit.",
  "Trees are easy to read and handle non-linear patterns, but they are unstable and their rules are not causal.",
 ],
 example="16 fictional applicants, 6 defaulted. Root Gini = 1 − (6/16)² − (10/16)² = <b>{K:gini_root}</b>. Split \"EMI share ≤ {K:split1}%\": the left group (9) has no defaults (Gini 0); the right group (7) has 6 (Gini {K:gini_right}). Weighted Gini after the split = 7/16 × {K:gini_right} = {K:gini_after}: a big drop.",
 ask="A tree's first split is on 'existing EMIs as a share of income'. Does that mean high EMIs cause default?",
 answer="No. It means that, in these data, that question sorted defaulters from non-defaulters best. High EMIs may go with low or unstable income, or with other debts, which the tree cannot separate.",
 pitfall="Growing the tree until every leaf is pure: it will fit the training data perfectly and predict new applicants badly.",
 takeaway="A tree is a sequence of questions; depth is its complexity dial.",
 notes=[
  "Press Grow one split at a time; before each, ask the class which line they would draw.",
  "Then press Predict: follow the new applicant down the tree.",
 ]),
"s8": dict(
 points=[
  "Kleinberg, Ludwig, Mullainathan and Obermeyer (2015) called some policy questions <b>prediction policy problems</b>: the decision depends mainly on predicting an outcome, not on a causal effect.",
  "Their image: deciding whether to take an umbrella needs a forecast of rain (ŷ); deciding whether a rain dance works needs a causal effect (β̂).",
  "Indian examples: flagging likely loan defaults; forecasting crop yields to plan procurement and crop insurance; finding districts where stunting is likely highest.",
  "Prediction can only rank and target. Whether the programme <b>works</b> for the people it targets is still a β̂ question.",
 ],
 example="A crop-insurance agency predicts district yields from rainfall and satellite greenness to settle claims faster: a ŷ problem. Whether a fertiliser subsidy raises yields: a β̂ problem that needs an experiment or a natural experiment.",
 ask="A bank's model predicts default well. The bank stops lending to everyone predicted risky. What could go wrong?",
 answer="Applicants who would have repaid are refused, the model may encode past bias, and the bank stops observing what happens to risky applicants, so it can never check the model on them. Prediction alone does not tell the bank what lending would do to these borrowers.",
 pitfall="Using a prediction model to answer 'what would happen if we changed the policy'.",
 takeaway="Prediction tells you where to look; causal inference tells you what works.",
 notes=[
  "Keep the Kleinberg et al. examples short and descriptive; the point is the type of question, not the details of their study.",
  "Give 4 minutes for the exit ticket; show of hands for 4 or 5 correct.",
 ]),
# ---------------- Tuesday ----------------
"t1": dict(
 points=[
  "Today: one dataset, two models, two kinds of question. 341 real districts from NFHS-5 Phase 1.",
  "Work in pairs: one types, one checks. Swap every two steps.",
  "Fix the seed (42) so everyone gets the same split and the same numbers as the report.",
 ],
 ask="Why do we need State and District together to identify a row?",
 answer="Aurangabad is a district in both Bihar and Maharashtra.",
 pitfall="Opening the notebook outside the code folder, so the data path is wrong.",
 takeaway="Same folder layout, same seed, same numbers.",
 notes=["Check before class that scikit-learn and statsmodels import on the lab PCs."]),
"t3": dict(
 points=["Read the OLS table as in econometrics: sign, size, standard error, p-value, 'holding the others constant'. Then say clearly why none of it is causal here."],
 ask="Clean fuel correlates −0.43 with stunting but has a coefficient near zero. How?",
 answer="Holding schooling, electricity and sanitation fixed, clean fuel adds almost nothing: those features already carry its information.",
 pitfall="Writing 'women's low BMI causes stunting' from a cross-district regression.",
 takeaway="Conditional association, not effect.",
 notes=["Spend the full 10 minutes here: this is the econometric half of the lab."]),
"t4": dict(
 points=["Same coefficients, different job: scikit-learn fits and predicts. Compare test RMSE and MAE with the baseline."],
 ask="Why is the linear model's training error close to its test error?",
 answer="Eight coefficients for 255 districts leave little room to memorise noise, so it does not overfit.",
 pitfall="Predicting X_train when you meant X_test.",
 takeaway="Always compare with the baseline.",
 notes=["Ask a pair to read the comparison table aloud."]),
"t5": dict(
 points=["The depth-3 tree fits training data a little better and predicts test data worse: overfitting in one table."],
 ask="Why do the tree's predictions form horizontal rows in the chart?",
 answer="Every district in a leaf gets the leaf's average, and depth 3 allows at most 8 leaves.",
 pitfall="Reading feature importance as a causal ranking.",
 takeaway="A tree is easy to read, not easy to trust.",
 notes=["Follow one district down the tree picture with the class."]),
"t6": dict(
 points=["Grow the tree from depth 1 to 10: training error falls every time; test error is lowest at depth {K:best_depth}."],
 ask="Can we report the depth-{K:best_depth} test error as our final result?",
 answer="Not honestly: we chose the depth by looking at the test set. Week 8 uses cross-validation for such choices.",
 pitfall="Choosing depth 10 because its training error is smallest.",
 takeaway="Complexity is chosen on training data, never on the test set.",
 notes=["Link back to Monday's overfitting slider."]),
"t7": dict(
 points=["Twenty splits: test errors vary, predictions are stable, but two coefficients flip sign."],
 ask="What does a sign flip across splits tell you about that coefficient?",
 answer="The data cannot pin down even its direction once the correlated features are included; do not interpret it.",
 pitfall="Comparing two models on different splits.",
 takeaway="Stable predictions, unstable coefficients: ŷ is not β̂.",
 notes=["This is the moment Mullainathan and Spiess's point becomes concrete."]),
"t8": dict(
 points=["Write 6–8 sentences: which model predicts better, which comes closer to a policy question, what neither can tell us."],
 ask="What study design could tell us whether raising women's schooling reduces stunting?",
 answer="A randomised programme (for example, scholarships for girls), a natural experiment such as a phased roll-out, or panel data with a credible comparison group.",
 pitfall="Concluding 'the tree is useless'. It is easy to explain and may predict better on other data.",
 takeaway="Choose the model for the question.",
 notes=["Last 3 minutes: Restart and Run All, then push."]),
# ---------------- Wednesday ----------------
"w1": dict(
 points=[
  "M2 is CRISP-DM phase 2, <b>data understanding</b>: what do the data say, and what can they not say?",
  "Three parts: an <b>EDA notebook</b>, a <b>one-page dashboard</b>, and <b>three findings</b> for your decision maker.",
  "Monday's lesson applies: your data are observational, so your findings describe <b>associations</b>.",
 ],
 example="Track A: 'Applicants with a negative checking balance defaulted on 49% of loans (135 of 274), against 30% overall.' A number, a group size, a comparison, and no causal verb.",
 ask="Why does M2 come before modelling?",
 answer="You need to know the base rate, the data problems, the small groups and the limits of coverage before you can judge whether a model's predictions make sense.",
 pitfall="Treating the dashboard as decoration made at the end.",
 takeaway="Understand the data before you model it.",
 notes=["Show the Track A dashboard for one minute; do not let teams copy its wording."]),
"w2": dict(
 points=[
  "Follow the eight EDA sections in order: coverage, quality, target, single variables, feature against target, two features together, limits, findings.",
  "Every percentage gets its <b>n</b>; every rate by group gets a <b>95% interval</b>.",
 ],
 ask="Purpose 'retraining' has a default rate of 11% from 9 applicants. Report it as the safest purpose?",
 answer="No. One default in nine; the interval runs from about 0 to 32%. Too few applicants to say anything.",
 pitfall="Percentages without n.",
 takeaway="No n, no claim.",
 notes=["Use the explorer: switch to Purpose and point at the width of the small-group intervals."]),
"w3": dict(
 points=[
  "One page, one message: a title that says it, at most four tiles and four charts, a source line.",
  "Same scale for charts that are compared; n in every label; no 3-D, no pie charts with many slices.",
 ],
 ask="What is wrong with the title 'German Credit EDA dashboard'?",
 answer="It names the topic, not the message. 'Who defaults? A first look at 1,000 past applicants' tells the reader what to look for.",
 pitfall="Ten charts on one page.",
 takeaway="If the manager cannot find the message in 10 seconds, cut.",
 notes=["Walk the room: check axis labels and source lines first."]),
"w4": dict(
 points=[
  "Each finding: what we see (number and n), compared with what, so what for the decision, caveat.",
  "Replace causal verbs (causes, leads to, reduces, drives) with descriptive ones (went with, was higher among).",
 ],
 example="Causal: 'Long loans lead to default.' Descriptive: 'Default was 52% for loans of 37–72 months (n = 87) against 21% for loans of up to a year (n = 359).'",
 ask="Rewrite 'Savings reduce default risk' descriptively.",
 answer="'Applicants with savings of 1,000 DM or more defaulted on 12.5% of loans (n = 48), against 36% for those with under 100 DM (n = 603).'",
 pitfall="Hiding a causal claim in a soft word: 'the impact of', 'the effect of', 'drives'.",
 takeaway="Describe what you see; claim only what your design supports.",
 notes=["Run the 'causal or descriptive?' sorter as a quick class vote first."]),
}
