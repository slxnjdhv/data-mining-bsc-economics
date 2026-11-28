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

```python
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                      # charts go to files, so the script also runs without a screen
import matplotlib.pyplot as plt
import sklearn
import statsmodels.api as sm
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor, plot_tree
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DATA = os.path.join(HERE, "..", "data", "nfhs5_districts_long.csv")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 120)
SEED = 42                                  # one fixed seed: everyone gets the same split
NOTE = "Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only."
print("pandas", pd.__version__, "| scikit-learn", sklearn.__version__, "| statsmodels", sm.__version__)
```

**Look for:** the three version numbers.

**Checkpoint 1.** What would happen to your results, and to your classmates' ability to check them, if you did not fix the seed?

### Step 2. Load the long file and make one row per district

The file is **long**: one row per district and indicator. A model needs one row per district and one column per variable. `pivot_table` does that reshaping; the indicator number is taken from the start of the indicator text with `str.extract`.

```python
long = pd.read_csv(DATA)
print("Long file:", long.shape, "(one row per district and indicator)")
VARS = {                                   # short name: indicator number in the NFHS-5 fact sheet
    "stunted_pct": 73,            # target: children under 5 who are stunted (%)
    "women_school10_pct": 15,     # women with 10 or more years of schooling (%)
    "sanitation_pct": 9,          # population in households with improved sanitation (%)
    "clean_fuel_pct": 10,         # households using clean cooking fuel (%)
    "electricity_pct": 7,         # population in households with electricity (%)
    "child_marriage_pct": 16,     # women 20-24 married before 18 (%)
    "inst_births_pct": 42,        # births in a health facility (%)
    "women_low_bmi_pct": 78,      # women whose BMI is below normal (%)
}
long["num"] = long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
pick = long[long["num"].isin(VARS.values())]
df = pick.pivot_table(index=["State", "District"], columns="num", values="NFHS-5", aggfunc="max")
df = df.rename(columns={n: k for k, n in VARS.items()})[list(VARS)].reset_index()
df.columns.name = None                     # drop the leftover label "num" above the column names
print("One row per district:", df.shape)
print("Missing values in the eight columns:", int(df[list(VARS)].isna().sum().sum()))
print(df[["State", "District", "stunted_pct", "women_school10_pct", "sanitation_pct", "women_low_bmi_pct"]].head(4).to_string(index=False))
```

**Look for:** the shape before and after; that no values are missing.

**Checkpoint 2.** Why do we index by both State and District, and not by District alone? (Hint: Week 3.)

### Step 3. Look before you model

```python
print(df[list(VARS)].describe().round(1).T[["count", "mean", "std", "min", "50%", "max"]].to_string())
corr = df[list(VARS)].corr()["stunted_pct"].drop("stunted_pct").sort_values()
print("\nCorrelation of each feature with stunting:")
print(corr.round(2).to_string())
```

**Look for:** the range of stunting across districts; which features go up with stunting (positive correlation) and which go down.

**Checkpoint 3.** Which single feature is most strongly associated with stunting? Does a correlation of −0.55 mean that schooling women reduces stunting? Give one other explanation.

### Step 4. Features, target, and the train/test split

`train_test_split` shuffles the districts (using the seed) and puts 25% of them aside as the **test set**. From here on, the test set is locked away: we use it only to measure prediction error.

```python
FEATURES = [c for c in VARS if c != "stunted_pct"]
X = df[FEATURES]
y = df["stunted_pct"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=SEED)
print("Training districts:", len(X_train), "| test districts:", len(X_test))
print(f"Mean stunting, training set: {y_train.mean():.2f}% | test set: {y_test.mean():.2f}%")
# From here on the test set is locked away. We touch it only to measure prediction error.
```

**Look for:** how many districts are in each set; the mean of stunting in each.

**Checkpoint 4.** Why must the test districts be kept out of the fitting? What would "testing" on the training districts tell you?

### Step 5. The econometric reading: OLS with statsmodels

This is the regression you know from econometrics. `sm.add_constant` adds the intercept. We also fit the same model with **heteroskedasticity-robust** standard errors (`cov_type="HC1"`), which economists usually report for cross-section data: they stay valid when the spread of the errors differs from district to district. Only the standard errors and p-values change, not the coefficients.

```python
ols = sm.OLS(y_train, sm.add_constant(X_train)).fit()
robust = sm.OLS(y_train, sm.add_constant(X_train)).fit(cov_type="HC1")   # heteroskedasticity-robust standard errors
coef = pd.DataFrame({"coef": ols.params, "std_err": ols.bse, "t": ols.tvalues, "p_value": ols.pvalues,
                     "ci_low": ols.conf_int()[0], "ci_high": ols.conf_int()[1], "p_robust": robust.pvalues})
print(coef.round(3).to_string())
print(f"\nn = {int(ols.nobs)} | R-squared = {ols.rsquared:.3f} | adjusted R-squared = {ols.rsquared_adj:.3f} | F p-value = {ols.f_pvalue:.1e}")
coef.round(4).to_csv(os.path.join(OUT, "ols_coefficients.csv"))
```

**Look for:** the sign and size of each coefficient; which p-values are below 0.05; the R².

**Checkpoint 5.** Interpret the coefficient on `women_low_bmi_pct` in one sentence, with "holding the other features constant". Is this a causal effect?

**Checkpoint 6.** `clean_fuel_pct` has a correlation of about −0.43 with stunting in Step 3, but a coefficient close to zero and a p-value of about 0.93 here. How can both be true?

### Step 6. The same model as a prediction machine: scikit-learn

scikit-learn uses the same recipe for every model: create it, `fit(X_train, y_train)`, then `predict(X_new)`.

```python
lin = LinearRegression()
lin.fit(X_train, y_train)                  # learn the coefficients from the training set only
same = np.allclose(lin.coef_, ols.params[FEATURES].to_numpy())
print("Same coefficients as statsmodels:", same, "| intercept", round(lin.intercept_, 3))
pred_lin_train = lin.predict(X_train)
pred_lin_test = lin.predict(X_test)        # predictions for districts the model has never seen
show = df.loc[X_test.index, ["State", "District", "stunted_pct"]].head(6).copy()
show["predicted"] = pred_lin_test[:6].round(1)
show["error"] = (show["stunted_pct"] - show["predicted"]).round(1)
print(show.to_string(index=False))
```

**Look for:** `True`: scikit-learn and statsmodels estimate the same line; the six test districts and the size of their errors.

**Checkpoint 7.** Porbandar's prediction is off by about 12 percentage points. Does that mean the model is wrong? What else could explain a big miss for one district?

### Step 7. In-sample versus out-of-sample error

The **baseline** predicts the training mean for every district. Any useful model must beat it. The small function `scores` computes the same six numbers (R², RMSE and MAE, on the training and the test set) for any model, so that every model is measured the same way; `** 0.5` takes the square root.

```python
def scores(model, y_true_train, p_train, y_true_test, p_test):
    rmse = lambda a, b: mean_squared_error(a, b) ** 0.5
    return {"model": model,
            "R2_train": r2_score(y_true_train, p_train), "RMSE_train": rmse(y_true_train, p_train), "MAE_train": mean_absolute_error(y_true_train, p_train),
            "R2_test": r2_score(y_true_test, p_test), "RMSE_test": rmse(y_true_test, p_test), "MAE_test": mean_absolute_error(y_true_test, p_test)}

base_train = np.full(len(y_train), y_train.mean())     # baseline: predict the training mean for every district
base_test = np.full(len(y_test), y_train.mean())
rows = [scores("Baseline: training mean", y_train, base_train, y_test, base_test),
        scores("Linear regression", y_train, pred_lin_train, y_test, pred_lin_test)]
print(pd.DataFrame(rows).round(2).to_string(index=False))
```

**Look for:** how much the linear model improves on the baseline; how training and test errors compare.

**Checkpoint 8.** Explain RMSE and MAE in words for a district officer. Why is RMSE always at least as large as MAE?

**Checkpoint 9.** The baseline's test R² is slightly negative. What does a negative R² mean on a test set?

### Step 8. A decision tree of depth 3

`max_depth=3` allows at most three questions on any path, so at most 8 leaves. `feature_importances_` tells you what share of the tree's total error reduction came from splits on each feature.

```python
tree = DecisionTreeRegressor(max_depth=3, random_state=SEED)
tree.fit(X_train, y_train)
pred_tree_train = tree.predict(X_train)
pred_tree_test = tree.predict(X_test)
rows.append(scores("Decision tree, depth 3", y_train, pred_tree_train, y_test, pred_tree_test))
results = pd.DataFrame(rows).round(2)
print(results.to_string(index=False))
results.to_csv(os.path.join(OUT, "model_comparison.csv"), index=False)
imp = pd.Series(tree.feature_importances_, index=FEATURES).sort_values(ascending=False)
print("\nFeature importance in the tree (share of the error reduction):")
print(imp.round(3).to_string())
```

**Look for:** the tree's training error compared with the linear model's, and then its test error; which features the tree uses.

**Checkpoint 10.** The tree fits the training districts slightly better than the linear model but predicts the test districts worse. What is this called?

### Step 9. Predicted versus actual on the test set

```python
fig, ax = plt.subplots(1, 2, figsize=(9.5, 4.2), sharex=True, sharey=True)
for a, p, name, col in [(ax[0], pred_lin_test, "Linear regression", "#2747a8"), (ax[1], pred_tree_test, "Decision tree, depth 3", "#0d7568")]:
    a.scatter(y_test, p, s=18, alpha=.75, color=col)
    a.plot([15, 60], [15, 60], color="#c1272d", lw=1, ls="--", label="perfect prediction")
    a.set_title(f"{name}: test RMSE {mean_squared_error(y_test, p) ** .5:.2f} pp", fontsize=10)
    a.set_xlabel("actual stunting (%)")
    a.legend(fontsize=8, loc="upper left")
ax[0].set_ylabel("predicted stunting (%)")
fig.text(0.01, 0.01, NOTE + f" {len(y_test)} test districts.", fontsize=6.5)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(OUT, "pred_vs_actual.png"), dpi=130)
plt.close(fig)
print("Saved pred_vs_actual.png")
```

Open `outputs/pred_vs_actual.png`. Points on the dashed line are perfect predictions.

**Checkpoint 11.** Why do the tree's predictions form horizontal rows of dots?

### Step 10. Draw the tree

```python
fig, a = plt.subplots(figsize=(13, 5.6))
plot_tree(tree, feature_names=FEATURES, filled=True, rounded=True, impurity=False, precision=1, fontsize=8, ax=a)
a.set_title(f"Decision tree of depth 3 for district stunting (%), fitted on {len(X_train)} training districts", fontsize=10)
fig.text(0.01, 0.01, NOTE, fontsize=6.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(OUT, "tree_depth3.png"), dpi=120)
plt.close(fig)
print("Saved tree_depth3.png")
print("The first split:", FEATURES[tree.tree_.feature[0]], "<=", round(tree.tree_.threshold[0], 1))
```

Open `outputs/tree_depth3.png`. Each box shows the rule, the number of training districts that reach it (`samples`) and their average stunting (`value`).

**Checkpoint 12.** Follow the tree for a district with child marriage 30%, sanitation 50% and women's schooling 25%. What does it predict?

### Step 11. Overfitting: grow the tree deeper

The loop fits ten trees, of depth 1 to 10, and records for each its number of leaves (`get_n_leaves()`) and its training and test RMSE.

```python
curve = []
for depth in range(1, 11):
    t = DecisionTreeRegressor(max_depth=depth, random_state=SEED).fit(X_train, y_train)
    curve.append({"depth": depth, "leaves": t.get_n_leaves(),
                  "RMSE_train": mean_squared_error(y_train, t.predict(X_train)) ** .5,
                  "RMSE_test": mean_squared_error(y_test, t.predict(X_test)) ** .5})
curve = pd.DataFrame(curve).round(2)
print(curve.to_string(index=False))
curve.to_csv(os.path.join(OUT, "depth_curve.csv"), index=False)
lin_test = results.loc[results["model"] == "Linear regression", "RMSE_test"].iloc[0]
fig, a = plt.subplots(figsize=(7, 4))
a.plot(curve["depth"], curve["RMSE_train"], "o-", color="#2747a8", label="training error (in-sample)")
a.plot(curve["depth"], curve["RMSE_test"], "o-", color="#c1272d", label="test error (out-of-sample)")
a.axhline(lin_test, color="#56606a", ls=":", label=f"linear regression, test ({lin_test:.2f})")
a.set_xlabel("tree depth (more depth = more complex model)")
a.set_ylabel("RMSE (percentage points of stunting)")
a.set_xticks(range(1, 11))
a.legend(fontsize=8)
a.set_title("Deeper trees fit the training districts better and new districts worse", fontsize=10)
fig.text(0.01, 0.01, NOTE, fontsize=6.5)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(OUT, "depth_curve.png"), dpi=130)
plt.close(fig)
print("Best test depth:", int(curve.loc[curve["RMSE_test"].idxmin(), "depth"]), "| saved depth_curve.png")
```

Open `outputs/depth_curve.png`.

**Look for:** the training error falling at every depth; the test error; the depth with the lowest test error.

**Checkpoint 13.** At depth 10 the training RMSE is very small. Why is that not good news?

**Checkpoint 14.** We picked the best depth by looking at the test error. Why is that a problem if we then report that test error as our final result? (Week 8 fixes this with cross-validation.)

### Step 12. How much does the test error depend on the split?

The loop repeats the whole split-fit-predict recipe 20 times, with seeds 0 to 19, and keeps the test RMSE of both models and the 7 linear coefficients from each run (`dict(zip(FEATURES, m.coef_))` stores each coefficient under its feature's name).

```python
runs = []
for s in range(20):                        # 20 different random splits, same model settings
    a_tr, a_te, b_tr, b_te = train_test_split(X, y, test_size=0.25, random_state=s)
    m = LinearRegression().fit(a_tr, b_tr)
    t = DecisionTreeRegressor(max_depth=3, random_state=SEED).fit(a_tr, b_tr)
    runs.append({"seed": s, "RMSE_test_linear": mean_squared_error(b_te, m.predict(a_te)) ** .5,
                 "RMSE_test_tree3": mean_squared_error(b_te, t.predict(a_te)) ** .5, **dict(zip(FEATURES, m.coef_))})
runs = pd.DataFrame(runs)
runs.round(4).to_csv(os.path.join(OUT, "split_runs.csv"), index=False)
print(runs[["RMSE_test_linear", "RMSE_test_tree3"]].describe().loc[["mean", "std", "min", "max"]].round(2).to_string())
print("Splits where the linear model beats the tree:", int((runs["RMSE_test_linear"] < runs["RMSE_test_tree3"]).sum()), "of 20")
fig, a = plt.subplots(figsize=(7, 2.8))
a.scatter(runs["RMSE_test_linear"], np.zeros(20) + 1, color="#2747a8", s=30, alpha=.7, label="linear regression")
a.scatter(runs["RMSE_test_tree3"], np.zeros(20), color="#0d7568", s=30, alpha=.7, label="tree, depth 3")
a.set_yticks([0, 1]); a.set_yticklabels(["tree, depth 3", "linear"]); a.set_ylim(-.6, 1.6)
a.set_xlabel("test RMSE (pp) in 20 different random splits")
fig.text(0.01, 0.01, NOTE, fontsize=6.5)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(os.path.join(OUT, "split_variation.png"), dpi=130)
plt.close(fig)
```

**Look for:** the smallest and largest test RMSE across 20 splits; how often the linear model wins.

**Checkpoint 15.** Your classmate used a different seed and got a test RMSE of 5.1. Is her model better than yours?

### Step 13. Do the coefficients stay put across splits?

```python
stab = pd.DataFrame({"full_sample_coef": LinearRegression().fit(X, y).coef_, "min": runs[FEATURES].min(), "max": runs[FEATURES].max()}, index=FEATURES)
stab["sign_changes"] = ((runs[FEATURES] > 0).sum() != 0) & ((runs[FEATURES] < 0).sum() != 0)
stab["p_value_train"] = ols.pvalues[FEATURES]
print(stab.round(3).to_string())
stab.round(4).to_csv(os.path.join(OUT, "coef_stability.csv"))
print("\nCorrelation of clean fuel with electricity and schooling:",
      round(df["clean_fuel_pct"].corr(df["electricity_pct"]), 2), round(df["clean_fuel_pct"].corr(df["women_school10_pct"]), 2))
```

**Look for:** which coefficients change sign across the 20 splits; their p-values in Step 5.

**Checkpoint 16.** Predictions hardly change from split to split, but some coefficients flip sign. What does this tell you about reading coefficients from a model built for prediction?

### Step 14. Put it together

```python
summary = pd.DataFrame([
    {"question": "Predict stunting in a district we have not seen", "linear regression": f"test RMSE {results.loc[1, 'RMSE_test']:.2f} pp, MAE {results.loc[1, 'MAE_test']:.2f} pp",
     "decision tree (depth 3)": f"test RMSE {results.loc[2, 'RMSE_test']:.2f} pp, MAE {results.loc[2, 'MAE_test']:.2f} pp"},
    {"question": "Which conditions go with stunting, holding the others fixed?", "linear regression": "coefficients, standard errors, p-values (associations, not causes)",
     "decision tree (depth 3)": "split rules and importances (no standard errors)"},
    {"question": "What would happen if a policy raised one feature?", "linear regression": "not answered: no research design for a causal effect",
     "decision tree (depth 3)": "not answered: not a causal model"},
])
for r in summary.itertuples(index=False):
    print(r.question)
    print("   linear regression :", r[1])
    print("   decision tree     :", r[2])
summary.to_csv(os.path.join(OUT, "what_each_answers.csv"), index=False)
df.to_csv(os.path.join(OUT, "districts_model_data.csv"), index=False)
print("Saved model_comparison.csv, depth_curve.csv, split_runs.csv, coef_stability.csv, what_each_answers.csv, districts_model_data.csv")
```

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
