# Lab L1 manual: the same data, two questions (OLS and a decision tree)

Week 5 · Tuesday · Lab L1 (guided) · 60 minutes

## 1. Aim

You will fit two models to the same real data: an **OLS linear regression** and a **decision tree**. The data are 341 Indian districts from the National Family Health Survey 2019–21 (NFHS-5). The target is the share of children under five who are **stunted** (too short for their age, a sign of long-term under-nutrition). The features are seven district conditions, such as women's schooling and sanitation.

You will read the regression the way an econometrician does (coefficients, standard errors, p-values), then use both models as **prediction machines**: fit them on a **training set**, predict a **test set** they have never seen, and compare their errors. You finish with a short written answer to three questions: which model answers a policy question, which predicts better, and what neither can tell us.

The data are **real** survey estimates. They cover only the **341 Phase 1 districts in 21 states and union territories**; Uttar Pradesh, Madhya Pradesh, Rajasthan and other Phase 2 states are not in the file. Never describe the results as "India".

## 2. Learning outcomes

By the end of the lab you can:

1. Reshape a long file into one row per unit, and choose a **target** and **features**.
2. Split data into a training and a test set with a fixed **random seed**, and explain why the test set is used only once.
3. Fit OLS with statsmodels and read a coefficient, its standard error, p-value and confidence interval.
4. Fit the same model with scikit-learn and use it to **predict** new districts.
5. Compute **RMSE** and **MAE** in-sample and out-of-sample, and compare them with a simple **baseline**.
6. Fit a **decision tree**, draw it, and read its split rules.
7. Show **overfitting** with a depth curve, and show that the test error itself depends on the split.
8. Explain the difference between a **ŷ question** (prediction) and a **β̂ question** (a causal effect).

## 3. Tools: open source only

| Tool | What for | How to get it |
| --- | --- | --- |
| Python 3 with pandas, numpy, matplotlib | Data and charts | Anaconda Distribution (free): anaconda.com/download |
| scikit-learn | Train/test split, LinearRegression, DecisionTreeRegressor, error measures | Included in Anaconda; otherwise `pip install scikit-learn` |
| statsmodels | OLS with standard errors and p-values, as in econometrics | Included in Anaconda; otherwise `pip install statsmodels` |
| Jupyter Notebook or JupyterLab | Run the code one step at a time | Included in Anaconda |
| LibreOffice Calc | Look at the CSV outputs by eye | libreoffice.org (free) |

**Install without Anaconda.** In a terminal (Command Prompt on Windows):

```text
pip install pandas numpy matplotlib scikit-learn statsmodels jupyterlab
```

**Check your installation.** In a notebook cell: `import sklearn, statsmodels; print(sklearn.__version__, statsmodels.__version__)`. Any scikit-learn from 1.2 and statsmodels from 0.13 works. Small differences in the last decimal place between versions are normal.

**Folder layout.** Copy the whole folder `l1_prediction_vs_inference` and keep this layout:

```text
l1_prediction_vs_inference/
  code/     lab_l1_predict_stunting.py  and  lab_l1_predict_stunting.ipynb   (you work here)
  data/     nfhs5_districts_long.csv  and  nfhs5_SOURCE.md
  outputs/  tables (CSV) and charts (PNG): the code fills this
```

## 4. Background recap

- **Supervised learning.** We have examples where we know the answer. The answer column is the **target** (y). The columns we use to guess it are the **features** (X). **Training** means letting the model learn from examples; **prediction** means applying it to new rows to get ŷ ("y-hat").
- **Regression vs classification.** A numeric target (percentage stunted, crop yield in tonnes) is a **regression** task. A category target (default or not) is a **classification** task. Today's target is numeric, so both models are regression models; the same ideas carry over to classification from Week 6, and Week 7 returns to trees in depth.
- **ŷ questions and β̂ questions.** A prediction question asks "what will y be for this new unit?". A causal question asks "how much would y change if we changed x?". OLS can be used for both, but it answers the second only with a research design (a randomised trial, a natural experiment) that rules out other explanations.
- **Errors.** For each test district the error is actual − predicted. **MAE** (mean absolute error) is the average size of the errors. **RMSE** (root mean squared error) squares the errors, averages them and takes the square root, so big misses count more. Both are in the units of y: here, percentage points (pp) of stunting.
- **R² in-sample vs out-of-sample.** R² on the training data measures fit to data the model has already seen. Error on the test set measures how well it predicts new data. Only the second tells you how good a predictor is.
- **Overfitting.** A model that is flexible enough can fit the noise in the training data. Its training error keeps falling while its test error rises.
- **Decision tree.** A tree asks yes/no questions ("is child marriage at most 21.1%?") and splits the data again and again. Each final box (a **leaf**) predicts the average target of the training rows in it. The **depth** is the number of questions on the longest path.

## 5. The data

`data/nfhs5_districts_long.csv`: 35,464 rows, one per district and indicator (341 districts × 104 indicators). You will use eight indicators:

| Short name | NFHS-5 indicator (number) | Role |
| --- | --- | --- |
| stunted_pct | Children under 5 years who are stunted, height-for-age (73) | target |
| women_school10_pct | Women with 10 or more years of schooling (15) | feature |
| sanitation_pct | Population in households with an improved sanitation facility (9) | feature |
| clean_fuel_pct | Households using clean fuel for cooking (10) | feature |
| electricity_pct | Population in households with electricity (7) | feature |
| child_marriage_pct | Women aged 20–24 married before age 18 (16) | feature |
| inst_births_pct | Institutional births (42) | feature |
| women_low_bmi_pct | Women whose body mass index is below normal (78) | feature |

All are percentages for the district. Source: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only. Each value is a survey estimate with sampling error.

## 6. Tasks

Work in pairs: one types, one checks. Swap every two steps. Time guide (60 minutes): Steps 1–2 in 6 minutes, 3–4 in 6, Step 5 in 10, 6–7 in 8, 8–10 in 10, Step 11 in 6, 12–13 in 6, Step 14 and the written comparison in 8.

### Step 1. Set up

Import the libraries and set the paths. `SEED = 42` fixes the random split, so everyone in the class gets the same training and test districts.

{{CODE:L1:1}}

**Look for:** the three version numbers.

**Checkpoint 1.** What would happen to your results, and to your classmates' ability to check them, if you did not fix the seed?

### Step 2. Load the long file and make one row per district

The file is **long**: one row per district and indicator. A model needs one row per district and one column per variable. `pivot_table` does that reshaping; the indicator number is taken from the start of the indicator text with `str.extract`.

{{CODE:L1:2}}

**Look for:** the shape before and after; that no values are missing.

**Checkpoint 2.** Why do we index by both State and District, and not by District alone? (Hint: Week 3.)

### Step 3. Look before you model

{{CODE:L1:3}}

**Look for:** the range of stunting across districts; which features go up with stunting (positive correlation) and which go down.

**Checkpoint 3.** Which single feature is most strongly associated with stunting? Does a correlation of −0.55 mean that schooling women reduces stunting? Give one other explanation.

### Step 4. Features, target, and the train/test split

`train_test_split` shuffles the districts (using the seed) and puts 25% of them aside as the **test set**. From here on, the test set is locked away: we use it only to measure prediction error.

{{CODE:L1:4}}

**Look for:** how many districts are in each set; the mean of stunting in each.

**Checkpoint 4.** Why must the test districts be kept out of the fitting? What would "testing" on the training districts tell you?

### Step 5. The econometric reading: OLS with statsmodels

This is the regression you know from econometrics. `sm.add_constant` adds the intercept. We also fit the same model with **heteroskedasticity-robust** standard errors (`cov_type="HC1"`), which economists usually report for cross-section data: they stay valid when the spread of the errors differs from district to district. Only the standard errors and p-values change, not the coefficients.

{{CODE:L1:5}}

**Look for:** the sign and size of each coefficient; which p-values are below 0.05; the R².

**Checkpoint 5.** Interpret the coefficient on `women_low_bmi_pct` in one sentence, with "holding the other features constant". Is this a causal effect?

**Checkpoint 6.** `clean_fuel_pct` has a correlation of about −0.43 with stunting in Step 3, but a coefficient close to zero and a p-value of about 0.93 here. How can both be true?

### Step 6. The same model as a prediction machine: scikit-learn

scikit-learn uses the same recipe for every model: create it, `fit(X_train, y_train)`, then `predict(X_new)`.

{{CODE:L1:6}}

**Look for:** `True`: scikit-learn and statsmodels estimate the same line; the six test districts and the size of their errors.

**Checkpoint 7.** Porbandar's prediction is off by about 12 percentage points. Does that mean the model is wrong? What else could explain a big miss for one district?

### Step 7. In-sample versus out-of-sample error

The **baseline** predicts the training mean for every district. Any useful model must beat it. The small function `scores` computes the same six numbers (R², RMSE and MAE, on the training and the test set) for any model, so that every model is measured the same way; `** 0.5` takes the square root.

{{CODE:L1:7}}

**Look for:** how much the linear model improves on the baseline; how training and test errors compare.

**Checkpoint 8.** Explain RMSE and MAE in words for a district officer. Why is RMSE always at least as large as MAE?

**Checkpoint 9.** The baseline's test R² is slightly negative. What does a negative R² mean on a test set?

### Step 8. A decision tree of depth 3

`max_depth=3` allows at most three questions on any path, so at most 8 leaves. `feature_importances_` tells you what share of the tree's total error reduction came from splits on each feature.

{{CODE:L1:8}}

**Look for:** the tree's training error compared with the linear model's, and then its test error; which features the tree uses.

**Checkpoint 10.** The tree fits the training districts slightly better than the linear model but predicts the test districts worse. What is this called?

### Step 9. Predicted versus actual on the test set

{{CODE:L1:9}}

Open `outputs/pred_vs_actual.png`. Points on the dashed line are perfect predictions.

**Checkpoint 11.** Why do the tree's predictions form horizontal rows of dots?

### Step 10. Draw the tree

{{CODE:L1:10}}

Open `outputs/tree_depth3.png`. Each box shows the rule, the number of training districts that reach it (`samples`) and their average stunting (`value`).

**Checkpoint 12.** Follow the tree for a district with child marriage 30%, sanitation 50% and women's schooling 25%. What does it predict?

### Step 11. Overfitting: grow the tree deeper

The loop fits ten trees, of depth 1 to 10, and records for each its number of leaves (`get_n_leaves()`) and its training and test RMSE.

{{CODE:L1:11}}

Open `outputs/depth_curve.png`.

**Look for:** the training error falling at every depth; the test error; the depth with the lowest test error.

**Checkpoint 13.** At depth 10 the training RMSE is very small. Why is that not good news?

**Checkpoint 14.** We picked the best depth by looking at the test error. Why is that a problem if we then report that test error as our final result? (Week 8 fixes this with cross-validation.)

### Step 12. How much does the test error depend on the split?

The loop repeats the whole split-fit-predict recipe 20 times, with seeds 0 to 19, and keeps the test RMSE of both models and the 7 linear coefficients from each run (`dict(zip(FEATURES, m.coef_))` stores each coefficient under its feature's name).

{{CODE:L1:12}}

**Look for:** the smallest and largest test RMSE across 20 splits; how often the linear model wins.

**Checkpoint 15.** Your classmate used a different seed and got a test RMSE of 5.1. Is her model better than yours?

### Step 13. Do the coefficients stay put across splits?

{{CODE:L1:13}}

**Look for:** which coefficients change sign across the 20 splits; their p-values in Step 5.

**Checkpoint 16.** Predictions hardly change from split to split, but some coefficients flip sign. What does this tell you about reading coefficients from a model built for prediction?

### Step 14. Put it together

{{CODE:L1:14}}

**Checkpoint 17 (the written comparison, 6–8 sentences).** Answer in your notebook, in a Markdown cell:

1. Which model would you use to **predict** stunting in districts not yet surveyed, and why? Quote the test errors.
2. Which model comes closer to answering a **policy question**, such as "would raising women's schooling reduce stunting?", and what exactly does it tell you?
3. What can **neither** model tell us, and what kind of study would be needed?

**Checkpoint 18.** A newspaper writes: "Model proves that child marriage causes stunting: it is the first split in the tree." Write two sentences in reply.

## 7. Before you leave

- [ ] `outputs/` contains `model_comparison.csv`, `depth_curve.csv`, `split_runs.csv`, `coef_stability.csv` and the four charts.
- [ ] Your notebook runs from top to bottom without errors (Kernel → Restart and Run All).
- [ ] The written comparison (Checkpoint 17) is in a Markdown cell at the end.
- [ ] Notebook and outputs pushed to your GitHub lab portfolio, folder `week05/`.
