# Week 5 · Lab L1 (guided): the same data, two questions.
# Fit a linear regression and a decision tree to NFHS-5 district data and compare what each one answers.
# Input : ../data/nfhs5_districts_long.csv  (NFHS-5 district fact sheets, IIPS/MoHFW, compiled by Pratap Vardhan,
#         CC BY 4.0; Phase 1 only: 341 districts in 21 states and UTs; see ../data/nfhs5_SOURCE.md)
# Output: ../outputs/  (tables as CSV, charts as PNG)
# Run   : python lab_l1_predict_stunting.py   or open lab_l1_predict_stunting.ipynb and run the cells in order

# %% Step 1: Set up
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

# %% Step 2: Load the long file and make one row per district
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

# %% Step 3: Look before you model
print(df[list(VARS)].describe().round(1).T[["count", "mean", "std", "min", "50%", "max"]].to_string())
corr = df[list(VARS)].corr()["stunted_pct"].drop("stunted_pct").sort_values()
print("\nCorrelation of each feature with stunting:")
print(corr.round(2).to_string())

# %% Step 4: Features, target, and the train/test split
FEATURES = [c for c in VARS if c != "stunted_pct"]
X = df[FEATURES]
y = df["stunted_pct"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=SEED)
print("Training districts:", len(X_train), "| test districts:", len(X_test))
print(f"Mean stunting, training set: {y_train.mean():.2f}% | test set: {y_test.mean():.2f}%")
# From here on the test set is locked away. We touch it only to measure prediction error.

# %% Step 5: The econometric reading: OLS with statsmodels on the training set
ols = sm.OLS(y_train, sm.add_constant(X_train)).fit()
robust = sm.OLS(y_train, sm.add_constant(X_train)).fit(cov_type="HC1")   # heteroskedasticity-robust standard errors
coef = pd.DataFrame({"coef": ols.params, "std_err": ols.bse, "t": ols.tvalues, "p_value": ols.pvalues,
                     "ci_low": ols.conf_int()[0], "ci_high": ols.conf_int()[1], "p_robust": robust.pvalues})
print(coef.round(3).to_string())
print(f"\nn = {int(ols.nobs)} | R-squared = {ols.rsquared:.3f} | adjusted R-squared = {ols.rsquared_adj:.3f} | F p-value = {ols.f_pvalue:.1e}")
coef.round(4).to_csv(os.path.join(OUT, "ols_coefficients.csv"))

# %% Step 6: The same model as a prediction machine: scikit-learn LinearRegression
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

# %% Step 7: In-sample versus out-of-sample error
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

# %% Step 8: A decision tree of depth 3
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

# %% Step 9: Predicted versus actual on the test set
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

# %% Step 10: Draw the tree
fig, a = plt.subplots(figsize=(13, 5.6))
plot_tree(tree, feature_names=FEATURES, filled=True, rounded=True, impurity=False, precision=1, fontsize=8, ax=a)
a.set_title(f"Decision tree of depth 3 for district stunting (%), fitted on {len(X_train)} training districts", fontsize=10)
fig.text(0.01, 0.01, NOTE, fontsize=6.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(OUT, "tree_depth3.png"), dpi=120)
plt.close(fig)
print("Saved tree_depth3.png")
print("The first split:", FEATURES[tree.tree_.feature[0]], "<=", round(tree.tree_.threshold[0], 1))

# %% Step 11: Overfitting: grow the tree deeper, depth 1 to 10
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

# %% Step 12: How much does the test error depend on the split?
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

# %% Step 13: Do the coefficients stay put across splits?
stab = pd.DataFrame({"full_sample_coef": LinearRegression().fit(X, y).coef_, "min": runs[FEATURES].min(), "max": runs[FEATURES].max()}, index=FEATURES)
stab["sign_changes"] = ((runs[FEATURES] > 0).sum() != 0) & ((runs[FEATURES] < 0).sum() != 0)
stab["p_value_train"] = ols.pvalues[FEATURES]
print(stab.round(3).to_string())
stab.round(4).to_csv(os.path.join(OUT, "coef_stability.csv"))
print("\nCorrelation of clean fuel with electricity and schooling:",
      round(df["clean_fuel_pct"].corr(df["electricity_pct"]), 2), round(df["clean_fuel_pct"].corr(df["women_school10_pct"]), 2))

# %% Step 14: Put it together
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
