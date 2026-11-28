# Lab L1 report: the same data, two questions (OLS and a decision tree)

Week 5 · Tuesday · Lab L1 solution manual · every output below is pasted from a real run

## 1. What this report contains

This is the worked solution of Lab L1. Every step shows the code, the **real output** of running it on `data/nfhs5_districts_long.csv`, and what the output means for an economist. The data are real NFHS-5 district estimates (IIPS/MoHFW, compiled by Pratap Vardhan, CC BY 4.0) for the **341 Phase 1 districts** only. The run used pandas 3.1, scikit-learn 1.9 and statsmodels 0.15.

Summary of the run: 255 training districts and 86 test districts, 7 features. OLS on the training set has R² = 0.492. On the test districts the linear regression has RMSE 5.97 percentage points (pp) and MAE 4.49 pp; the depth-3 tree has RMSE 7.2 pp; predicting the training mean for everyone gives RMSE 8.61 pp. Across 20 different splits the linear model has the lower test error in 19 of 20.

## 2. Step by step

### Step 1. Set up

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

```text
pandas 3.1.1 | scikit-learn 1.9.1 | statsmodels 0.15.0
```

<!--EXPLAIN L1:1-->
The libraries load and the versions print. `SEED = 42` is the one number that makes the random split reproducible: with it, every student gets the same 255 training and 86 test districts, and the same numbers as this report. `matplotlib.use("Agg")` sends charts to files.
<!--/EXPLAIN-->

### Step 2. Load the long file and make one row per district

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

```text
Long file: (35464, 8) (one row per district and indicator)
One row per district: (341, 10)
Missing values in the eight columns: 0
                     State               District  stunted_pct  women_school10_pct  sanitation_pct  women_low_bmi_pct
Andaman and Nicobar Island                Nicobar         21.6                53.5            83.5                8.2
Andaman and Nicobar Island North & Middle Andaman         27.0                41.0            86.4                8.6
Andaman and Nicobar Island          South Andaman         21.1                57.5            89.3               10.0
            Andhra Pradesh              Anantapur         36.0                31.3            71.3               21.9
```

<!--EXPLAIN L1:2-->
The long file has 35,464 rows (341 districts × 104 indicators). After the pivot there is one row per district: 341 rows, the two name columns and the eight chosen indicators. None of the eight has a missing value or a "based on 25–49 cases" note in this file, so no district has to be dropped. We index by State **and** District because "Aurangabad" is a district in both Bihar and Maharashtra.
<!--/EXPLAIN-->

### Step 3. Look before you model

```python
print(df[list(VARS)].describe().round(1).T[["count", "mean", "std", "min", "50%", "max"]].to_string())
corr = df[list(VARS)].corr()["stunted_pct"].drop("stunted_pct").sort_values()
print("\nCorrelation of each feature with stunting:")
print(corr.round(2).to_string())
```

```text
                    count  mean   std   min   50%    max
stunted_pct         341.0  34.1   8.2  15.5  33.8   59.0
women_school10_pct  341.0  40.9  14.8  13.9  40.3   85.8
sanitation_pct      341.0  72.8  15.1  29.2  74.7   99.9
clean_fuel_pct      341.0  59.9  23.9   8.6  61.3   99.5
electricity_pct     341.0  97.5   3.2  75.4  98.8  100.0
child_marriage_pct  341.0  23.1  14.2   0.0  22.5   57.6
inst_births_pct     341.0  88.3  14.3  21.4  93.2  100.0
women_low_bmi_pct   341.0  17.3   7.7   2.0  17.3   39.1

Correlation of each feature with stunting:
women_school10_pct   -0.55
sanitation_pct       -0.49
clean_fuel_pct       -0.43
electricity_pct      -0.35
inst_births_pct      -0.33
child_marriage_pct    0.51
women_low_bmi_pct     0.58
```

<!--EXPLAIN L1:3-->
Stunting ranges from 15.5% to 59.0% of children under five, with a mean of 34.1% and a standard deviation of 8.2 pp. That SD matters: a model that predicts with an RMSE close to 8 pp has learned almost nothing. Electricity is above 97% in most districts, so it varies little. All seven features are associated with stunting in the expected direction: more schooling, sanitation, clean fuel, electricity and institutional births go with less stunting; more child marriage and more underweight women go with more. These are **correlations across districts**. Richer districts score well on almost everything at once, so any single correlation mixes many influences.
<!--/EXPLAIN-->

### Step 4. Features, target, and the train/test split

```python
FEATURES = [c for c in VARS if c != "stunted_pct"]
X = df[FEATURES]
y = df["stunted_pct"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=SEED)
print("Training districts:", len(X_train), "| test districts:", len(X_test))
print(f"Mean stunting, training set: {y_train.mean():.2f}% | test set: {y_test.mean():.2f}%")
# From here on the test set is locked away. We touch it only to measure prediction error.
```

```text
Training districts: 255 | test districts: 86
Mean stunting, training set: 33.83% | test set: 35.08%
```

<!--EXPLAIN L1:4-->
255 districts (75%) are used to fit the models; 86 (25%) are held back. The two sets have similar average stunting (33.8% and 35.1%), as expected from a random split. The test set now plays the role of "districts the model has never seen".
<!--/EXPLAIN-->

### Step 5. The econometric reading: OLS with statsmodels

```python
ols = sm.OLS(y_train, sm.add_constant(X_train)).fit()
robust = sm.OLS(y_train, sm.add_constant(X_train)).fit(cov_type="HC1")   # heteroskedasticity-robust standard errors
coef = pd.DataFrame({"coef": ols.params, "std_err": ols.bse, "t": ols.tvalues, "p_value": ols.pvalues,
                     "ci_low": ols.conf_int()[0], "ci_high": ols.conf_int()[1], "p_robust": robust.pvalues})
print(coef.round(3).to_string())
print(f"\nn = {int(ols.nobs)} | R-squared = {ols.rsquared:.3f} | adjusted R-squared = {ols.rsquared_adj:.3f} | F p-value = {ols.f_pvalue:.1e}")
coef.round(4).to_csv(os.path.join(OUT, "ols_coefficients.csv"))
```

```text
                      coef  std_err      t  p_value  ci_low  ci_high  p_robust
const               70.208   13.737  5.111    0.000  43.152   97.264     0.000
women_school10_pct  -0.060    0.040 -1.526    0.128  -0.138    0.018     0.076
sanitation_pct      -0.068    0.034 -1.981    0.049  -0.136   -0.000     0.111
clean_fuel_pct       0.002    0.024  0.087    0.931  -0.045    0.049     0.932
electricity_pct     -0.275    0.142 -1.930    0.055  -0.555    0.006     0.177
child_marriage_pct   0.072    0.041  1.785    0.076  -0.008    0.152     0.063
inst_births_pct     -0.118    0.036 -3.301    0.001  -0.189   -0.048     0.001
women_low_bmi_pct    0.396    0.062  6.443    0.000   0.275    0.517     0.000

n = 255 | R-squared = 0.492 | adjusted R-squared = 0.477 | F p-value = 4.8e-33
```

<!--EXPLAIN L1:5-->
Read it as an econometrician would. The coefficient on `women_low_bmi_pct` is 0.396 (p < 0.001): comparing districts with the same values of the other six features, a district with 1 pp more underweight women has, on average, 0.40 pp more stunted children. Institutional births have a coefficient of −0.118 (p = 0.001). Women's schooling, child marriage and electricity have p-values between 0.05 and 0.13; sanitation is just below 0.05 with ordinary standard errors (0.049) but not with robust ones (0.111). Clean fuel has a coefficient of 0.002 with p = 0.93: once the other six are held constant, it adds nothing.

R² = 0.492: the seven features account for about half of the variation in stunting across the training districts. **None of these coefficients is a causal effect.** The districts were not assigned their schooling or sanitation levels at random; income, state policies, diet, geography and many unmeasured conditions differ between them and are correlated with every feature. The coefficients describe **conditional associations** in Phase 1 districts.
<!--/EXPLAIN-->

### Step 6. The same model as a prediction machine: scikit-learn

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

```text
Same coefficients as statsmodels: True | intercept 70.208
           State  District  stunted_pct  predicted  error
     West Bengal   Birbhum         37.0       39.2   -2.2
         Gujarat Porbandar         18.2       30.1  -11.9
         Gujarat   Navsari         36.8       32.9    3.9
           Assam   Nalbari         27.5       34.8   -7.3
Himachal Pradesh    Chamba         42.6       31.6   11.0
     Maharashtra Nandurbar         45.8       45.4    0.4
```

<!--EXPLAIN L1:6-->
scikit-learn finds exactly the same coefficients as statsmodels (`True`): it is the same least-squares line. The difference is in what each library is built for. statsmodels reports uncertainty about the coefficients (β̂); scikit-learn reports none and is built for `predict` (ŷ). The six test districts show typical errors: Nandurbar is almost exact (0.4 pp), while Porbandar's stunting (18.2%) is 11.9 pp below the prediction. A single district can be far off because its stunting depends on many things the seven features do not capture, and because each district figure is itself a survey estimate with sampling error.
<!--/EXPLAIN-->

### Step 7. In-sample versus out-of-sample error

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

```text
                  model  R2_train  RMSE_train  MAE_train  R2_test  RMSE_test  MAE_test
Baseline: training mean      0.00        8.01       6.43    -0.02       8.61      7.27
      Linear regression      0.49        5.71       4.44     0.51       5.97      4.49
```

<!--EXPLAIN L1:7-->
The baseline (predict 33.8% for every district) misses by 8.61 pp (RMSE) on the test set. The linear regression cuts that to 5.97 pp RMSE and 4.49 pp MAE: a typical test district is predicted within about 4 to 6 percentage points. Training and test errors are close (5.71 and 5.97), so the linear model is **not overfitting**; with 8 coefficients and 255 districts it has little room to memorise noise. The test R² (0.51) happens to be slightly higher than the training R² (0.49) only because this particular test set is a little easier; Step 12 shows how much that depends on the split.
<!--/EXPLAIN-->

### Step 8. A decision tree of depth 3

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

```text
                  model  R2_train  RMSE_train  MAE_train  R2_test  RMSE_test  MAE_test
Baseline: training mean      0.00        8.01       6.43    -0.02       8.61      7.27
      Linear regression      0.49        5.71       4.44     0.51       5.97      4.49
 Decision tree, depth 3      0.51        5.60       4.43     0.29       7.20      5.64

Feature importance in the tree (share of the error reduction):
child_marriage_pct    0.499
sanitation_pct        0.211
clean_fuel_pct        0.183
women_low_bmi_pct     0.091
women_school10_pct    0.016
electricity_pct       0.000
inst_births_pct       0.000
```

<!--EXPLAIN L1:8-->
On the training districts the tree fits slightly better than the linear model (RMSE 5.60 against 5.71). On the test districts it is clearly worse (7.20 against 5.97; MAE 5.64 against 4.49). That gap between training and test error is **overfitting**: the tree's rules are tuned to the 255 training districts, and some of them do not carry over. The tree uses only five of the seven features; child marriage alone accounts for half of its error reduction. **Feature importance is not a causal ranking**: it tells you which questions the tree found useful for splitting these districts, and with correlated features it can pick one and ignore another that carries the same information.
<!--/EXPLAIN-->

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

```text
Saved pred_vs_actual.png
```

![](outputs/pred_vs_actual.png)

<!--EXPLAIN L1:9-->
The linear model's points spread around the dashed line, with a slope a little flatter than the line: it over-predicts the least-stunted districts and under-predicts the most stunted, a usual pattern called **regression towards the mean**. The tree's predictions lie on horizontal rows, because a tree of depth 3 can only predict one of its 8 leaf averages; all districts in the same leaf get the same number.
<!--/EXPLAIN-->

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

```text
Saved tree_depth3.png
The first split: child_marriage_pct <= 21.1
```

![](outputs/tree_depth3.png)

<!--EXPLAIN L1:10-->
The first question is "is child marriage at most 21.1%?". Districts with lower child marriage (123 of them) average 29.7% stunting; those above (132) average 37.6%. Each later question splits a group again. The highest prediction, 55.2%, rests on only **2 training districts**: such a small leaf is a warning sign of overfitting. The tree is easy to explain to a district officer ("high child marriage and low sanitation: about 45% stunted"), which is one reason trees are popular, but its rules describe patterns in these districts, not levers.
<!--/EXPLAIN-->

### Step 11. Overfitting: grow the tree deeper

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

```text
 depth  leaves  RMSE_train  RMSE_test
     1       2        6.97       7.53
     2       4        6.22       6.92
     3       8        5.60       7.20
     4      16        5.11       7.08
     5      28        4.47       7.10
     6      48        3.86       7.46
     7      76        3.20       7.59
     8     106        2.65       7.76
     9     130        2.14       8.57
    10     162        1.59       8.04
Best test depth: 2 | saved depth_curve.png
```

![](outputs/depth_curve.png)

<!--EXPLAIN L1:11-->
This is the overfitting curve with real data. Training error falls at every depth, down to 1.59 pp at depth 10, where the tree has 162 leaves for 255 districts: most leaves hold one or two districts, so the tree has nearly memorised them. Test error does not follow: it is lowest at depth 2 (6.92 pp) and rises to 8.04 pp at depth 10. No depth of tree beats the plain linear regression (5.97 pp) on these data. Flexible models are not automatically better; with 255 rows and a relationship that is roughly linear, the simple model wins.
<!--/EXPLAIN-->

### Step 12. How much does the test error depend on the split?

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

```text
      RMSE_test_linear  RMSE_test_tree3
mean              5.83             6.80
std               0.49             0.69
min               4.94             5.36
max               7.23             7.98
Splits where the linear model beats the tree: 19 of 20
```

![](outputs/split_variation.png)

<!--EXPLAIN L1:12-->
With the same model and the same data, the test RMSE of the linear model ranges from 4.94 to 7.23 pp across 20 random splits, just because different districts land in the test set. Our seed-42 result (5.97) is close to the average (5.83). A single test error is therefore an estimate with its own uncertainty, and comparing two models on one split can mislead. Here the conclusion is robust: the linear model beats the depth-3 tree in 19 of 20 splits. Week 8 replaces this with **k-fold cross-validation**, which averages over several splits in a systematic way.
<!--/EXPLAIN-->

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

```text
                    full_sample_coef    min    max  sign_changes  p_value_train
women_school10_pct            -0.059 -0.108 -0.037         False          0.128
sanitation_pct                -0.046 -0.080 -0.003         False          0.049
clean_fuel_pct                -0.008 -0.023  0.016          True          0.931
electricity_pct               -0.142 -0.262  0.198          True          0.055
child_marriage_pct             0.064  0.035  0.118         False          0.076
inst_births_pct               -0.130 -0.162 -0.066         False          0.001
women_low_bmi_pct              0.438  0.356  0.501         False          0.000

Correlation of clean fuel with electricity and schooling: 0.54 0.58
```

<!--EXPLAIN L1:13-->
This is the key result of the lab. The predictions are stable across splits (Step 12), but two coefficients are not: clean fuel ranges from −0.023 to +0.016 and electricity from −0.262 to +0.198, so both change sign depending on which 255 districts are used. These are exactly the features with large p-values in Step 5. Clean fuel is correlated with electricity (0.54) and with women's schooling (0.58): the features overlap, so the model can share their influence among them in many ways that predict almost equally well. For **prediction** that does not matter. For **interpretation** it means these coefficients carry little information. This is what Mullainathan and Spiess (2017) mean when they warn against reading the coefficients of a prediction model as if they were β̂ estimates.
<!--/EXPLAIN-->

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

```text
Predict stunting in a district we have not seen
   linear regression : test RMSE 5.97 pp, MAE 4.49 pp
   decision tree     : test RMSE 7.20 pp, MAE 5.64 pp
Which conditions go with stunting, holding the others fixed?
   linear regression : coefficients, standard errors, p-values (associations, not causes)
   decision tree     : split rules and importances (no standard errors)
What would happen if a policy raised one feature?
   linear regression : not answered: no research design for a causal effect
   decision tree     : not answered: not a causal model
Saved model_comparison.csv, depth_curve.csv, split_runs.csv, coef_stability.csv, what_each_answers.csv, districts_model_data.csv
```

<!--EXPLAIN L1:14-->
The table is the answer to the lab in one screen. For a ŷ question (predicting stunting in districts not yet surveyed), the linear regression is the better tool on these data. For a question about which conditions go with stunting, OLS gives associations with measured uncertainty; the tree gives rules and importances with none. For the β̂ question a policymaker cares about ("if we raise women's schooling, how much would stunting fall?"), neither model is enough, because neither has a research design that separates the effect of schooling from everything that comes with it.
<!--/EXPLAIN-->

## 3. Answers to the checkpoints

1. Every run would use a different split, so the coefficients, errors and charts would change slightly each time. Nobody, including you next week, could reproduce or check your numbers.
2. "Aurangabad" is a district in both Bihar and Maharashtra. Indexing by District alone would merge two different districts into one row.
3. Women with 10+ years of schooling (−0.55) and women with low BMI (+0.58) are the strongest. A correlation of −0.55 does not show that schooling reduces stunting: richer districts have both more schooled women and better-fed children, so household income (or state health spending, or diet) could drive both. Reverse links are also possible.
4. If the test districts were used to fit the model, the model would have "seen the answers", and its error on them would be too optimistic. Testing on training districts measures how well the model fits data it already knows (in-sample), not how well it predicts new districts.
5. "Comparing districts with the same values of the other six features, a district with 1 percentage point more women with below-normal BMI has, on average, 0.40 pp more stunted children." It is not a causal effect: maternal under-nutrition is plausibly part of the story, but poverty, food prices and diet affect both mothers' and children's nutrition, and the districts were not randomly assigned.
6. The correlation of −0.43 is a simple, one-variable association. In the multiple regression, clean fuel is compared among districts with the same schooling, electricity, sanitation and so on, and those features already carry most of what clean fuel tells us about stunting. The coefficient measures only what clean fuel adds on top, which here is almost nothing. A large p-value says the data cannot pin that extra part down.
7. Not necessarily. One district's stunting depends on many conditions outside the model, and the NFHS figure is a survey estimate with sampling error. A model is judged by its errors over many test districts (RMSE, MAE), not by one district.
8. MAE: "on average our prediction is about 4.5 percentage points away from the true stunting rate." RMSE: "a typical error, with big misses counted extra; about 6 pp." Squaring gives large errors more weight, so RMSE ≥ MAE always; they are equal only if all errors have the same size.
9. A negative test R² means the predictions are worse than simply predicting the test set's own mean. The baseline predicts the training mean (33.8%), while the test districts average 35.1%, so it does a little worse than the test mean would.
10. Overfitting: the model has learnt patterns specific to the training districts (partly noise), which do not carry over to new districts.
11. A tree predicts the average stunting of the training districts in each leaf. A depth-3 tree has at most 8 leaves, so it can only output 8 different values, and every test district in the same leaf gets the same prediction.
12. Child marriage 30% > 21.1 → go right; sanitation 50% ≤ 56.9 → go left; women's schooling 25% ≤ 28.5 → left leaf: predicted stunting **47.0%** (13 training districts).
13. At depth 10 the tree has 162 leaves for 255 districts, so it has almost memorised the training data, noise included. The test error (8.04 pp) is worse than at depth 2 and worse than the linear model: a small training error says nothing about prediction.
14. If we choose the depth because it gives the lowest test error, the test set has been used to make a modelling choice. The reported error is then the best of several tries and is too optimistic. The test set should be touched once, at the end; choices are made on the training data, for example with cross-validation (Week 8).
15. Not necessarily. With a different split, the same model gives test RMSEs between 4.94 and 7.23 pp (Step 12). A 5.1 on another split may simply be an easier test set. To compare models fairly, use the same split, or better, cross-validation.
16. A model can predict well while its individual coefficients are unstable, because correlated features can trade off against each other. The predictions are reliable; the coefficients of the less precise features are not. Coefficients from a model chosen for prediction should not be read as effects.
17. Model answer: (1) For predicting stunting in districts not yet surveyed I would use the linear regression: on the 86 test districts its RMSE is 5.97 pp and MAE 4.49 pp, against 7.2 and 5.64 pp for the depth-3 tree and 8.61 pp for the baseline, and it wins in 19 of 20 random splits. (2) OLS comes closer to a policy question because it gives conditional associations with standard errors: for example, districts with more underweight women have more stunting even at the same schooling and sanitation (0.40 pp per pp, p < 0.001). But it is still an association across districts. (3) Neither model can tell us what would happen to stunting if a policy raised women's schooling or sanitation, because the districts that have more of these differ in many other ways (income, diet, state programmes) that we do not observe. That needs a research design: a randomised programme, a natural experiment such as a phased roll-out, or panel data with a credible comparison group. Also, the results describe only the 341 Phase 1 districts, not India.
18. "Being the first split only means child marriage was the single most useful question for sorting these 255 training districts by stunting; it says nothing about cause, and a correlated feature could have been chosen instead. Districts with more child marriage also tend to be poorer and less schooled, and a tree cannot separate those influences."

## 4. Common errors and fixes

| Error message or symptom | Cause | Fix |
| --- | --- | --- |
| `FileNotFoundError: ...nfhs5_districts_long.csv` | The notebook is not in the `code` folder, or the folder layout was changed | Open Jupyter in `code/`, or set `DATA` to the full path of the file |
| `ModuleNotFoundError: No module named 'sklearn'` | scikit-learn not installed | `pip install scikit-learn` (the package name differs from the import name) |
| Your numbers differ from this report in every step | A different seed, `test_size`, or the cells were run out of order | Use `SEED = 42` and `test_size=0.25`; Kernel → Restart and Run All |
| `ValueError: could not convert string to float: 'Andhra Pradesh'` | State or District was left in `X` | `X = df[FEATURES]` with only the seven numeric features |
| Test error looks suspiciously small (close to the training error of a deep tree) | The model was fitted on all districts, or predicted the training set by mistake | Fit on `X_train, y_train`; predict `X_test`; compare with `y_test` |
| The tree picture is unreadable | Figure too small for the tree | Keep `max_depth=3` for the picture and `figsize=(13, 5.6)`; zoom in on the PNG |
| `InvalidParameterError` from `plot_tree` about `fontsize` | Newer scikit-learn wants a whole number | Use `fontsize=8`, not 7.5 |
| `KeyError: 'women_low_bmi_pct'` in Step 13 | Step 5 was not run, so `ols` does not exist | Run the steps in order |
