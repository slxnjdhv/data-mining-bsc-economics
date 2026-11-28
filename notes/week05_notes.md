# Week 5 notes: the prediction task, and prediction versus causal inference

Data Mining (T3761) · B.Sc. Economics · Module 3 · CO3: build classification models and contrast ML prediction with econometric inference

You have spent a year learning regression as a way to estimate how one thing affects another. This week the same regression is used for a different job: **prediction**. These notes go slowly from the vocabulary to overfitting and decision trees, and every number in them comes from code that was run: the Tuesday lab on 341 NFHS-5 districts, or seeded simulations in `labs/week05/build_week05_labs.py`.

## 1. The prediction task: the vocabulary

**Supervised learning** means learning from past cases whose answer we know, so that we can give the answer for new cases.

| Term | Meaning | Econometrics name | Example (loan default) |
| --- | --- | --- | --- |
| **Target** (y) | The column we want to predict | Dependent variable | Defaulted: yes or no |
| **Features** (X) | The columns we use to predict it | Explanatory variables, regressors | Income, existing EMIs, age, loan amount |
| **Training data** | Past cases with known y, used to fit the model | The sample | 1,000 past borrowers |
| **Training** (fitting) | Letting the model learn its rule or coefficients from the training data | Estimation | Running OLS, growing a tree |
| **Prediction** (ŷ, "y-hat") | The model's output for a new case | Fitted or predicted value | "This applicant: likely to default" |
| **Test data** | Cases kept aside, never used for fitting, to measure prediction error | (rarely used) | 250 borrowers held back |

**Regression or classification?** The type of target decides the task, not the method.

- A **numeric** target (stunting %, crop yield in tonnes per hectare, loan amount) gives a **regression** task.
- A **category** target (default or not, bankrupt or not, which of three crops) gives a **classification** task.

Module 3 is about classification models (Naive Bayes, k-nearest neighbour and logistic regression in Week 6; trees, random forests and boosting in Week 7). This week uses a numeric target because you already know OLS, and every idea here (training, test error, overfitting, trees) carries over unchanged.

**One rule from the start: no information from the future.** A feature must be known at the moment of prediction. "Number of missed EMIs after the loan was given" predicts default very well, but a bank does not have it when the applicant walks in. Using it is called **leakage** (Week 8 returns to it).

## 2. ŷ problems and β̂ problems

Mullainathan and Spiess (2017), two economists, put the difference in one line: machine learning is good at **ŷ problems**, while most of applied econometrics is about **β̂ problems**.

| | ŷ problem (prediction) | β̂ problem (causal inference) |
| --- | --- | --- |
| The question | What will y be for this new case? | How much would y change if we changed x? |
| Example | Which applicants will default? | Does microcredit raise business profits? |
| Judged by | Error on new data (RMSE, MAE, accuracy) | Whether β̂ is unbiased for the causal effect |
| What makes it good | Flexible models, lots of data, honest testing | A research design: randomisation, a natural experiment, a credible comparison group |
| Coefficients | Means to an end; need not mean anything | The whole point |
| R² | Out-of-sample error matters; in-sample R² can mislead | Mostly irrelevant |

Some economic examples, sorted:

| Question | Type | Why |
| --- | --- | --- |
| Which borrowers are likely to default next year? | ŷ | Ranks new cases; success = few wrong calls |
| Does access to microfinance raise household income? | β̂ | Effect of a change; randomised evaluations, such as Banerjee, Duflo, Glennerster and Kinnan (2015) in Hyderabad, randomised where branches opened |
| What will this season's wheat yield be in each district? | ŷ | A forecast for planning procurement or insurance |
| Does a fertiliser subsidy raise yields? | β̂ | Needs farms that differ only in the subsidy |
| Which districts not yet surveyed probably have the most stunted children? | ŷ | Fill in the unknown from what is known |
| Would more women's schooling reduce stunting? | β̂ | Needs a design that separates schooling from income, diet and everything else |

**The same OLS can do both jobs**, but it is judged differently. Used for β̂, the question is "is the coefficient causal and precise?". Used for ŷ, the question is "how close are the predictions for new cases?".

## 3. Good predictions with meaningless coefficients, and the reverse

### 3.1 A good predictor can have meaningless coefficients

When features move together, there are many different combinations of coefficients that give almost the same predictions. The model predicts well, but the data cannot tell **which** feature deserves the credit. In Tuesday's lab, OLS was refitted on 20 different random 75% samples of the districts. The predictions stayed stable, but look at the coefficients:

| feature | coefficient (all 341) | smallest of 20 | largest of 20 | sign changes across 20 splits | p-value (training fit) |
| --- | --- | --- | --- | --- | --- |
| women_school10_pct | -0.059 | -0.108 | -0.037 | no | 0.128 |
| sanitation_pct | -0.046 | -0.080 | -0.003 | no | 0.049 |
| clean_fuel_pct | -0.008 | -0.023 | 0.016 | **yes** | 0.931 |
| electricity_pct | -0.142 | -0.262 | 0.198 | **yes** | 0.055 |
| child_marriage_pct | 0.064 | 0.035 | 0.118 | no | 0.076 |
| inst_births_pct | -0.130 | -0.162 | -0.066 | no | 0.001 |
| women_low_bmi_pct | 0.438 | 0.356 | 0.501 | no | 0.000 |


The coefficients on clean fuel and electricity **change sign** from one sample to the next. Their p-values in the full training fit were 0.93 and 0.06. Clean fuel is correlated 0.54 with electricity and 0.58 with women's schooling: richer districts have more of everything. Meanwhile the test error of the same 20 fits stayed in a band of 4.94 to 7.23 percentage points.

**Lesson:** never read the coefficients of a model chosen for prediction as if they were effects. Mullainathan and Spiess make this point with house-price models whose chosen variables change from one subsample to the next while the predictions hardly change.

### 3.2 A good causal estimate can predict badly

The reverse is also true. A simulated randomised trial (seeded): 2,000 households, half offered microcredit at random, monthly business profit with a lot of other variation (SD Rs 3,000).

| quantity | value |
| --- | --- |
| households | 2,000 |
| true effect on monthly profit (set in the simulation) | Rs 450 |
| estimated effect β̂ | Rs 382.2 |
| standard error | Rs 135.2 |
| R² of profit on the treatment dummy | 0.004 |


The trial measures the effect well: the estimate is more than twice its standard error and close to the true Rs 450. But R² is 0.004: the loan explains almost none of the variation in profits, because profits differ for hundreds of other reasons. As a predictor of a household's profit, this regression is nearly useless. As a measure of what the loan does, it is exactly right. **R² is not a test of a causal estimate.**

## 4. Linear regression as a prediction model

### 4.1 The recipe

1. **Split** the data into a training set and a test set, at random, with a fixed seed.
2. **Fit** the model on the training set only.
3. **Predict** the test set.
4. **Measure** the errors on the test set, and compare them with a **baseline**.

### 4.2 Measuring prediction error

For each test case, the error is actual − predicted.

- **MAE** (mean absolute error) = average of |error|. "On average we are off by this much."
- **RMSE** (root mean squared error) = √(average of error²). Squaring makes big misses count more, so RMSE ≥ MAE.
- Both are in the units of y (here, percentage points of stunting), which makes them easy to explain.
- **R²** on the test set = 1 − (sum of squared test errors) / (sum of squared deviations of the test y from its mean). It can be **negative** on a test set if the model is worse than guessing the mean.

**Worked example.** Four test districts have actual stunting 30, 40, 25, 45 and predicted 33, 36, 27, 40. Errors: -3, 4, -2, 5. MAE = (3 + 4 + 2 + 5) / 4 = **3.5 pp**. RMSE = √((9 + 16 + 4 + 25) / 4) = √13.5 = **3.67 pp**. RMSE is larger because the 5-point miss counts extra once squared.

### 4.3 In-sample R² versus out-of-sample error

**In-sample R²** measures fit to data the model has already seen. Adding any feature, even a column of random numbers, can only raise it. **Out-of-sample error** is the honest measure of prediction. From the lab (target: % of children stunted; 255 training and 86 test districts):

| model | R2_train | RMSE_train | MAE_train | R2_test | RMSE_test | MAE_test |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline: training mean | 0.00 | 8.01 | 6.43 | -0.02 | 8.61 | 7.27 |
| Linear regression | 0.49 | 5.71 | 4.44 | 0.51 | 5.97 | 4.49 |
| Decision tree, depth 3 | 0.51 | 5.60 | 4.43 | 0.29 | 7.20 | 5.64 |


Three things to read in this table:

1. The **baseline** (predict the training mean, 33.8%, for every district) misses by 8.61 pp on the test set. Any model must beat that.
2. The **linear regression** cuts the test RMSE to 5.97 pp. Its training and test errors are close, so it is not overfitting.
3. The **depth-3 tree** fits the training districts slightly better (5.6 against 5.71) but predicts the test districts clearly worse (7.2). Better in-sample, worse out-of-sample: overfitting.

![](week05_img/pred_vs_actual.png)

### 4.4 The econometric reading of the same regression

The lab also fitted the model with statsmodels, which gives what an econometrician expects:

| term | coef | std. error | p-value | p-value (robust HC1) |
| --- | --- | --- | --- | --- |
| const | 70.208 | 13.737 | 0.000 | 0.001 |
| women_school10_pct | -0.060 | 0.040 | 0.128 | 0.076 |
| sanitation_pct | -0.068 | 0.034 | 0.049 | 0.111 |
| clean_fuel_pct | 0.002 | 0.024 | 0.931 | 0.932 |
| electricity_pct | -0.275 | 0.142 | 0.055 | 0.177 |
| child_marriage_pct | 0.072 | 0.041 | 0.076 | 0.063 |
| inst_births_pct | -0.118 | 0.036 | 0.001 | 0.001 |
| women_low_bmi_pct | 0.396 | 0.061 | 0.000 | 0.000 |


Women's low BMI (0.40, p < 0.001) and institutional births (−0.12, p = 0.001) are the most precisely estimated. R² is 0.492. These are **conditional associations** across 341 Phase 1 districts: comparing districts that are alike on the other six features. They are not causal effects, because districts with more schooled or better-fed women differ in many unmeasured ways (income, diet, state programmes).

## 5. Overfitting

A model that is flexible enough can fit the **noise** in the training data, not only the pattern. Then:

- **training error** keeps falling as flexibility rises;
- **test error** falls at first, reaches a minimum, then **rises**.

Too little flexibility is **underfitting** (the model misses the pattern: high bias). Too much is **overfitting** (the model follows the noise: high variance). The **bias–variance trade-off** is the search for the middle.

### 5.1 A polynomial example

Simulated crop yields (seed 5): the true relation between monsoon rainfall and yield is an inverted U (too little rain is bad, too much is bad), plus random noise with SD 0.32 t/ha. Polynomials of rising degree are fitted to **14 training farms** and tested on **60 new farms**:

| degree | coefficients | training RMSE (t/ha) | test RMSE (t/ha) |
| --- | --- | --- | --- |
| 0 | 1 | 0.655 | 0.637 |
| 1 | 2 | 0.591 | 0.545 |
| 2 | 3 | 0.228 | 0.312 |
| 3 | 4 | 0.204 | 0.316 |
| 4 | 5 | 0.204 | 0.317 |
| 5 | 6 | 0.201 | 0.312 |
| 6 | 7 | 0.185 | 0.476 |
| 7 | 8 | 0.161 | 0.433 |
| 8 | 9 | 0.149 | 0.396 |
| 9 | 10 | 0.148 | 0.359 |
| 10 | 11 | 0.147 | 0.642 |
| 11 | 12 | 0.147 | 0.729 |
| 12 | 13 | 0.030 | 33.803 |


![](week05_img/poly_overfit.png)

Degree 1 (a straight line) underfits: it cannot bend. Degrees 2 to 5 have test errors close to the noise level (0.32): they have found the pattern. From degree 6 the test error rises; at degree 12, with 13 coefficients for 14 points, the curve almost passes through every training farm (training RMSE 0.03) and swings wildly at the edges (test RMSE 33.8).

### 5.2 The same thing with real data: tree depth

In the lab, a decision tree's **depth** plays the role of the polynomial degree:

| depth | leaves | RMSE_train | RMSE_test |
| --- | --- | --- | --- |
| 1 | 2 | 6.97 | 7.53 |
| 2 | 4 | 6.22 | 6.92 |
| 3 | 8 | 5.60 | 7.20 |
| 4 | 16 | 5.11 | 7.08 |
| 5 | 28 | 4.47 | 7.10 |
| 6 | 48 | 3.86 | 7.46 |
| 7 | 76 | 3.20 | 7.59 |
| 8 | 106 | 2.65 | 7.76 |
| 9 | 130 | 2.14 | 8.57 |
| 10 | 162 | 1.59 | 8.04 |


![](week05_img/depth_curve.png)

Training error falls at every depth. Test error is lowest at depth 2 and rises after that; at depth 10 the tree has 162 leaves for 255 districts and has nearly memorised them. No tree beats the plain linear regression on these data.

## 6. The train/test split, and touching the test set once

**How to split.** At random, before any modelling, usually 70–80% for training and 20–30% for testing. Fix the **random seed** (`random_state=42`) so the split, and every number that follows, can be reproduced.

**The test error is itself uncertain.** In the lab, the same linear model on the same data, split 20 different ways, gave test RMSEs from 4.94 to 7.23 pp (mean 5.83). The linear model beat the depth-3 tree in 19 of the 20 splits, so that comparison is robust; a gap of 0.2 pp on one split would not be.

**Touch the test set once.** The test set stands in for the future. If you look at it to choose a model, a tree depth or a set of features, you have fitted to it, and the reported error will be too optimistic. Choosing the best of ten tree depths by their test errors is like sitting the same exam ten times and reporting the best mark. Choices are made on the training data, with a separate **validation set** (a second part held back from the training data, used only for choosing) or **cross-validation** (Week 8). The test set is opened once, at the end, to report the final error.

**Other ways to peek, often by accident.** Scaling or imputing with means computed on all rows; dropping outliers after looking at test errors; choosing features by their correlation with y in the full data. Do all of these on the training data only.

## 7. A first decision tree

A **decision tree** predicts by asking a sequence of yes/no questions about the features. Each question splits a group in two. The final groups are **leaves**: a leaf predicts the **majority class** (classification) or the **average** (regression) of the training cases in it.

### 7.1 How a tree chooses its questions

At each step the tree tries every feature and every cut-off, and picks the one that makes the two resulting groups as **pure** as possible. For a category target, purity is usually measured by **Gini impurity**:

Gini = 1 − Σ pₖ², where pₖ is the share of class k in the group.

A group that is all "default" or all "no default" has Gini 0; a 50–50 group has Gini 0.5. A split is scored by the **weighted average** Gini of the two groups it creates. (For a numeric target, a regression tree uses the squared error around each group's mean instead.)

### 7.2 A worked example: 16 fictional loan applicants

| applicant | income (Rs '000 a month) | EMIs (% of income) | defaulted (1 = yes) |
| --- | --- | --- | --- |
| A01 | 18 | 55 | 1 |
| A02 | 22 | 30 | 0 |
| A03 | 25 | 62 | 1 |
| A04 | 30 | 48 | 1 |
| A05 | 34 | 20 | 0 |
| A06 | 38 | 58 | 1 |
| A07 | 42 | 35 | 0 |
| A08 | 45 | 66 | 1 |
| A09 | 52 | 28 | 0 |
| A10 | 58 | 52 | 0 |
| A11 | 64 | 15 | 0 |
| A12 | 70 | 45 | 0 |
| A13 | 76 | 60 | 1 |
| A14 | 85 | 25 | 0 |
| A15 | 95 | 38 | 0 |
| A16 | 110 | 22 | 0 |


Six of the 16 defaulted. The tree below was fitted with scikit-learn (`DecisionTreeClassifier(max_depth=2)`):

| node | question or leaf | applicants | defaulted | Gini | yes → node | no → node |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | EMI share (%) ≤ 46.5? | 16 | 6 | 0.469 | 1 | 2 |
| 1 | leaf: predict no default | 9 | 0 | 0.000 |  |  |
| 2 | income (Rs '000) ≤ 51.5? | 7 | 6 | 0.245 | 3 | 4 |
| 3 | leaf: predict default | 5 | 5 | 0.000 |  |  |
| 4 | leaf: a tie, predicts no default (the first class) | 2 | 1 | 0.500 |  |  |


**Step by step.** At the root, 6 of 16 defaulted: Gini = 1 − (6/16)² − (10/16)² = **0.469**. The best first question is "EMI share ≤ 46.5%?". The yes group has 9 applicants, 0 defaulted (Gini 0.000, pure); the no group has 7, 6 defaulted (Gini 0.245). Weighted Gini after the split = 9/16 × 0.000 + 7/16 × 0.245 = **0.107**, a big fall from 0.469. The left group is already pure, so only the right group is split again: "income ≤ 51.5?" gives 5 applicants who all defaulted (5 of 5) and 2 applicants of whom 1 defaulted, a tie that the tree settles as 'no default'.

The tree classifies 15 of the 16 training applicants correctly. A new applicant with income Rs 40,000 and EMIs at 55% of income goes right at the first question (55 > 46.5) and left at the second (40 ≤ 51.5), landing in a leaf where 5 of 5 past applicants defaulted: predicted **default**.

### 7.3 Strengths and weaknesses

| Strengths | Weaknesses |
| --- | --- |
| Easy to explain: a list of if-then rules | Unstable: a small change in the data can change the first split and the whole tree |
| Handles non-linear patterns and interactions without being told | Overfits easily if grown deep |
| No need to scale features | Predictions are step-shaped (a few leaf values) |
| | Split rules and importances are **not causal** |

In the lab, the depth-3 tree's first question was "child_marriage_pct <= 21.1". That means child marriage was the most useful single question for sorting these training districts by stunting. It does not mean child marriage causes stunting: districts with more child marriage are also poorer and less schooled, and a tree cannot separate those influences.

![](week05_img/tree_depth3.png)

## 8. Prediction policy problems

Kleinberg, Ludwig, Mullainathan and Obermeyer (2015) argued that some important policy decisions are **prediction policy problems**: the right decision depends mainly on a good prediction, not on a causal effect. Their illustration: whether to take an umbrella depends on a forecast of rain (ŷ); whether a rain dance brings rain is a causal question (β̂). One example they discuss is joint-replacement surgery for elderly patients: the benefit depends on how long the patient will live, so predicting who is likely to die soon anyway can help decide who benefits from surgery.

**Indian examples, described carefully.**

- **Loan default.** A bank or NBFC predicting which applicants are likely to default is a ŷ problem. Whether microcredit raises borrowers' incomes is a β̂ problem; randomised evaluations of microfinance (for example in Hyderabad) found more modest effects than early claims.
- **Crop yields.** Forecasting district yields from rainfall, sowing and satellite data helps plan procurement and settle crop-insurance claims: ŷ. Whether an irrigation scheme or a fertiliser subsidy raises yields: β̂.
- **Child nutrition.** Predicting which districts or villages are likely to have the most stunted children helps target a programme: ŷ. Whether the programme reduces stunting there: β̂, answered with an evaluation.

**Two warnings.** (1) A good prediction only tells you **where** to act; it does not tell you **what works**. (2) A prediction model trained on past decisions inherits their biases and only sees outcomes for cases that were acted on: a bank never observes whether the applicants it rejected would have repaid. Weeks 14 and 15 return to ethics and fairness.

## 9. Econometrics and machine learning side by side

| | Econometric inference | Machine-learning prediction |
| --- | --- | --- |
| Goal | β̂: an effect, with uncertainty | ŷ: accurate predictions for new cases |
| Typical model | OLS, IV, panel, DiD, RDD | Trees, forests, boosting, regularised regression, neural networks |
| Judged by | Identification, unbiasedness, standard errors | Test error, cross-validated error |
| Main danger | Omitted-variable bias, reverse causality | Overfitting, leakage |
| Data use | Usually all of it, to estimate | Split: train, validate, test |
| Coefficients | The answer | Often not even reported |
| Where they meet | Prediction steps inside causal methods (for example the first stage of IV, or propensity scores; beyond this course, double machine learning) | Causal questions about what a prediction-based policy will do |

## 10. Practice questions

1. For each, name the target, two features, and whether it is regression or classification: (a) next year's GDP growth of each state; (b) whether a firm will default on a bank loan; (c) the price of a flat in Pune.
2. Sort into ŷ or β̂: (a) does the PM-KISAN transfer raise farm investment? (b) which farmers are likely to miss their next Kisan Credit Card repayment? (c) what will onion prices be next month?
3. Four test districts have actual stunting 30, 40, 25, 45 and predictions 33, 36, 27, 40. Compute MAE and RMSE.
4. A model has training R² 0.92 and test R² −0.10. What has happened, and what would you try?
5. Why can the coefficient on clean fuel change sign across samples while the predictions stay the same?
6. A randomised trial reports β̂ = Rs 382 (SE 135) with R² = 0.004. A classmate says "the trial is useless because R² is tiny". Reply.
7. A group of 10 applicants has 4 defaulters. Compute its Gini impurity. A split creates groups of 6 (0 defaulters) and 4 (4 defaulters). What is the weighted Gini after the split?
8. You chose the tree depth with the lowest test error and reported that error. What is wrong, and what should you do instead?
9. Give one Indian policy decision that is a prediction policy problem, and the β̂ question that remains after the prediction is made.
10. Why can a bank that uses a default-prediction model never fully check it on the applicants it rejects?

### Answers

<details markdown="1"><summary>Show the answers</summary>

1. (a) Target: GDP growth (%); features: last year's growth, investment rate, rainfall; regression. (b) Target: default yes or no; features: leverage, profitability, past delays; classification. (c) Target: price in rupees; features: area, locality, floor, age of building; regression.
2. (a) β̂: the effect of a transfer. (b) ŷ: predicting who will miss a repayment. (c) ŷ: a forecast.
3. Errors −3, 4, −2, 5. MAE = 3.5; RMSE = √13.5 = 3.67.
4. Overfitting: it fits the training data closely and predicts new data worse than the test mean would. Use a simpler model (fewer features, a shallower tree, a lower degree) and choose its complexity with cross-validation on the training data.
5. Clean fuel moves together with electricity and schooling. Many combinations of their coefficients predict almost equally well, so small changes in the sample move the credit between them, while the predictions, which depend on the combination, barely change.
6. R² measures how much of the variation in profits the treatment explains, not whether the effect is measured well. Profits vary for many other reasons. The estimate is 2.8 standard errors from zero and the design is randomised, so it is a credible estimate of the effect; it is just a poor predictor of any one household's profit.
7. Before: 1 − 0.4² − 0.6² = 0.48. After: both groups are pure, so the weighted Gini is 6/10 × 0 + 4/10 × 0 = 0.
8. The test set was used to choose the model, so the reported error is the best of several noisy tries and too optimistic. Choose the depth with a validation set or cross-validation on the training data, then report the test error once.
9. For example: predicting which districts' crops will fail, to pre-position relief or speed up crop-insurance payments (ŷ); whether faster payment changes farmers' investment or borrowing (β̂).
10. It never sees what the rejected applicants would have done, because they received no loan. Its data only contain outcomes for approved applicants, so it cannot measure its errors on the people it turned away (the selective-labels problem).

</details>


## Further reading

- Mullainathan, S. and Spiess, J. (2017). Machine learning: an applied econometric approach. *Journal of Economic Perspectives*, 31(2), 87–106.
- Kleinberg, J., Ludwig, J., Mullainathan, S. and Obermeyer, Z. (2015). Prediction policy problems. *American Economic Review*, 105(5), 491–495.
- James, G., Witten, D., Hastie, T., Tibshirani, R. and Taylor, J. (2023). *An Introduction to Statistical Learning with Applications in Python* (ISLP), chapters 2–3 and 8.
- Banerjee, A., Duflo, E., Glennerster, R. and Kinnan, C. (2015). The miracle of microfinance? Evidence from a randomized evaluation. *American Economic Journal: Applied Economics*, 7(1), 22–53.
- Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0, Phase 1 districts only.
