# Model answers: the data mining process

Week 2 · Wednesday · In-class activity, model answers with real outputs · German Credit (UCI) and a seeded simulation · CO2

## How these answers were made

The numbers in Tasks 1 and 4 come from the three scripts in `code/`, run on the course Python. The code is copied from the scripts and every output, table and chart is pasted from that run. The German Credit data is the Statlog (German Credit Data) set by Hans Hofmann (1994), UCI Machine Learning Repository, CC BY 4.0. The simulation is seeded (seed 1983), so it gives the same numbers every time; the live simulator on the website uses fresh random numbers, so its results vary a little around these.

## Task 1. Searching noise

{{SETUP:step2_spec_search.py}}

### One researcher

{{CODE:s1}}

{{OUT:s1}}

{{EXPLAIN:s1}}

### 2,000 researchers for each k

{{CODE:s2}}

{{OUT:s2}}

{{EXPLAIN:s2}}

{{CODE:s3}}

![Specification search on pure noise](outputs/fig_spec_search.png)

{{EXPLAIN:s3}}

**Model answers.**

| Variables tried, k | 1 − 0.95^k | Simulated, out of 100 |
| --- | --- | --- |
@@spec_rows@@

1. A p-value of 0.01 from one planned test means a result this strong would appear by chance about once in 100 tries. From the best of 20 tries, you have had 20 chances, so a small p-value is much less surprising: the chance that at least one of 20 noise variables reaches p < 0.05 is about 64%. The reported p-value hides the search.
2. Any two of: report how many variables and models were tried; decide the test before seeing the data (a pre-analysis plan); test the chosen variable on fresh data (another year, other districts, a held-out sample); adjust the significance level for the number of tests (for example Bonferroni: 0.05 ÷ k).

## Task 2. Card sort

{{CODE:c1}}

{{OUT:c1}}

{{CODE:c2}}

{{OUT:c2}}

{{EXPLAIN:c1}}

| Card | Task | Phase | CRISP-DM 1.0 task |
| --- | --- | --- | --- |
@@cards_full@@

**The cards most often misplaced.**

- **Card 6** (list missing or oddly coded values) is *data understanding* (verify data quality), not data preparation. You first find and describe the problems; fixing them is preparation.
- **Card 10** (training and test split) is *modelling* in CRISP-DM 1.0 ("generate test design"). Many people put it in data preparation; the guide puts it with the model because the split is chosen to test the model.
- **Card 12** (test-set accuracy, choosing depth) is *modelling* (assess model): it judges the model technically. **Card 13** (cost against the bank's current rule) is *evaluation*: it judges the model against the business goal.
- **Card 17** (monthly drift report) is *deployment* (plan monitoring and maintenance), even though it checks accuracy.

## Task 3. KDD and CRISP-DM

| KDD step (Fayyad et al., 1996) | CRISP-DM phase |
| --- | --- |
| 1. Selection | Data understanding (collect and describe the data), with the choice of data also guided by business understanding |
| 2. Preprocessing | Data preparation (clean) |
| 3. Transformation | Data preparation (construct, integrate, format) |
| 4. Data mining | Modelling |
| 5. Interpretation / evaluation | Evaluation |

**Business understanding** and **deployment** have no KDD step of their own. They matter because a model of the wrong question is useless however accurate it is, and a model nobody uses (or that nobody monitors after launch) changes no decision. Fayyad et al. do mention understanding the domain and acting on the knowledge in their text; CRISP-DM makes them full phases with their own tasks.

## Task 4. The credit-scoring case

{{SETUP:step1_german_profile.py}}

### 4a. Data understanding

{{CODE:g1}}

{{OUT:g1}}

{{EXPLAIN:g1}}

{{CODE:g2}}

{{OUT:g2}}

{{EXPLAIN:g2}}

{{CODE:g3}}

{{OUT:g3}}

{{EXPLAIN:g3}}

{{CODE:g5}}

![Bad-loan rate by checking-account status](outputs/fig_bad_rate_checking.png)

{{EXPLAIN:g5}}

**Model answer 4a.** The riskiest group is A11, an overdrawn checking account (below 0 DM): @@bad_A11@@% of those loans went bad, against 30% overall. Checking-account status is not shown to be a cause: an overdrawn account is a sign of other things (low or unstable income, high spending), so it predicts default without explaining it. For approving loans a reliable predictor is enough; for a policy that changes account status you would need a causal design.

### 4b. Business understanding and evaluation

{{CODE:g4}}

{{OUT:g4}}

{{EXPLAIN:g4}}

**Model answer 4b.** Approve everyone: 300 bad loans approved × 5 = 1,500. Reject everyone: 700 good applicants rejected × 1 = 700. The cost matrix prices only mistakes; it leaves out the interest earned on good loans (the benefit of a correct approval) and the bank's purpose of lending. The business understanding phase should state the full objective, for example expected profit, or the default rate subject to approving a minimum share of applicants.

### 4c. The six phases

| Phase | What the bank does | What goes wrong if skipped |
| --- | --- | --- |
| Business understanding | Defines "bad", the cost of each mistake, the target (for example fewer defaults while approving at least 70%) | An accurate model of the wrong goal; no agreed way to judge success |
| Data understanding | Counts good and bad loans, explores amounts and durations, checks codes and missing values | Surprises later: odd codes, a 70:30 imbalance that makes accuracy misleading |
| Data preparation | Turns codes into dummies, joins tables, fixes coding, decides which columns may be used | Errors and leaks flow straight into the model |
| Modelling | Splits into training and test sets, fits logistic regression and a tree, assesses them on the test set | No score, or one judged on the data it was fitted to |
| Evaluation | Compares the model's cost of mistakes with the current rule, checks fairness, decides to deploy or iterate | A model that is technically good but does not help, or harms a group, goes live |
| Deployment | Puts the score on the loan screen, monitors drift monthly, writes a note for branch managers | The model sits unused, or decays without anyone noticing |

### 4d. Fairness

The decision belongs in **business understanding** (what is allowed and fair) and is carried out in **data preparation** (selecting the columns), then checked again in **evaluation** (does the model treat groups differently?). A sensible decision is to exclude sex and marital status and foreign-worker status as inputs, because using them risks unfair or unlawful discrimination, and then to check that other columns are not standing in for them. Note that the German data combines sex with marital status in one attribute, so dropping sex means dropping marital status too.

## Task 5. Exit reflection

1. To Lovell (1983), data mining meant searching over many regressors and reporting the best as if it had been planned, which overstates the evidence. To Fayyad, Piatetsky-Shapiro and Smyth (1996), data mining is a step in a disciplined process for finding valid, useful patterns in large databases.
2. ŷ (prediction): which districts will have the highest crop loss this kharif season; which GST invoices are likely to be fake. β̂ (beta-hat) (effect): how much did a minimum support price increase raise the area sown; what is the effect of a cash transfer on school enrolment.
3. Most students say data preparation (it takes the most time) or business understanding (turning a broad interest into a precise question). Either is a good answer if the reason is specific to the project.

## Common misconceptions

| Misconception | Correction |
| --- | --- |
| "Data mining" and "data dredging" mean the same thing | Dredging hides the search; data mining as a discipline tests the found pattern on fresh data |
| CRISP-DM is a straight line | It is a cycle with back-arrows: data understanding to business understanding, modelling to data preparation, evaluation to business understanding |
| KDD and data mining are the same | In Fayyad et al. (1996) data mining is one step of KDD |
| A high accuracy means a good credit model | With 70% good loans, "approve everyone" is 70% accurate; judge by the cost of mistakes against the business goal |
| A strong pattern in data understanding is a cause | It is a pattern; causal claims need a design, which is the β̂ (beta-hat) side of economics |
