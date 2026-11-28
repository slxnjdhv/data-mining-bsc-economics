# Lab L1 report: the same data, two questions (OLS and a decision tree)

Week 5 · Tuesday · Lab L1 solution manual · every output below is pasted from a real run

## 1. What this report contains

This is the worked solution of Lab L1. Every step shows the code, the **real output** of running it on `data/nfhs5_districts_long.csv`, and what the output means for an economist. The data are real NFHS-5 district estimates (IIPS/MoHFW, compiled by Pratap Vardhan, CC BY 4.0) for the **{{K:n_dist}} Phase 1 districts** only. The run used pandas 3.1, scikit-learn 1.9 and statsmodels 0.15.

Summary of the run: {{K:n_train}} training districts and {{K:n_test}} test districts, {{K:n_feat}} features. OLS on the training set has R² = {{K:r2_ols}}. On the test districts the linear regression has RMSE {{K:lin_rmse_te}} percentage points (pp) and MAE {{K:lin_mae_te}} pp; the depth-3 tree has RMSE {{K:tree_rmse_te}} pp; predicting the training mean for everyone gives RMSE {{K:base_rmse_te}} pp. Across 20 different splits the linear model has the lower test error in {{K:split_lin_wins}} of 20.

## 2. Step by step

### Step 1. Set up

{{CODE:L1:1}}

{{OUT:L1:1}}

<!--EXPLAIN L1:1-->
The libraries load and the versions print. `SEED = 42` is the one number that makes the random split reproducible: with it, every student gets the same 255 training and 86 test districts, and the same numbers as this report. `matplotlib.use("Agg")` sends charts to files.
<!--/EXPLAIN-->

### Step 2. Load the long file and make one row per district

{{CODE:L1:2}}

{{OUT:L1:2}}

<!--EXPLAIN L1:2-->
The long file has 35,464 rows (341 districts × 104 indicators). After the pivot there is one row per district: 341 rows, the two name columns and the eight chosen indicators. None of the eight has a missing value or a "based on 25–49 cases" note in this file, so no district has to be dropped. We index by State **and** District because "Aurangabad" is a district in both Bihar and Maharashtra.
<!--/EXPLAIN-->

### Step 3. Look before you model

{{CODE:L1:3}}

{{OUT:L1:3}}

<!--EXPLAIN L1:3-->
Stunting ranges from 15.5% to 59.0% of children under five, with a mean of 34.1% and a standard deviation of 8.2 pp. That SD matters: a model that predicts with an RMSE close to 8 pp has learned almost nothing. Electricity is above 97% in most districts, so it varies little. All seven features are associated with stunting in the expected direction: more schooling, sanitation, clean fuel, electricity and institutional births go with less stunting; more child marriage and more underweight women go with more. These are **correlations across districts**. Richer districts score well on almost everything at once, so any single correlation mixes many influences.
<!--/EXPLAIN-->

### Step 4. Features, target, and the train/test split

{{CODE:L1:4}}

{{OUT:L1:4}}

<!--EXPLAIN L1:4-->
255 districts (75%) are used to fit the models; 86 (25%) are held back. The two sets have similar average stunting (33.8% and 35.1%), as expected from a random split. The test set now plays the role of "districts the model has never seen".
<!--/EXPLAIN-->

### Step 5. The econometric reading: OLS with statsmodels

{{CODE:L1:5}}

{{OUT:L1:5}}

<!--EXPLAIN L1:5-->
Read it as an econometrician would. The coefficient on `women_low_bmi_pct` is 0.396 (p < 0.001): comparing districts with the same values of the other six features, a district with 1 pp more underweight women has, on average, 0.40 pp more stunted children. Institutional births have a coefficient of −0.118 (p = 0.001). Women's schooling, child marriage and electricity have p-values between 0.05 and 0.13; sanitation is just below 0.05 with ordinary standard errors (0.049) but not with robust ones (0.111). Clean fuel has a coefficient of 0.002 with p = 0.93: once the other six are held constant, it adds nothing.

R² = 0.492: the seven features account for about half of the variation in stunting across the training districts. **None of these coefficients is a causal effect.** The districts were not assigned their schooling or sanitation levels at random; income, state policies, diet, geography and many unmeasured conditions differ between them and are correlated with every feature. The coefficients describe **conditional associations** in Phase 1 districts.
<!--/EXPLAIN-->

### Step 6. The same model as a prediction machine: scikit-learn

{{CODE:L1:6}}

{{OUT:L1:6}}

<!--EXPLAIN L1:6-->
scikit-learn finds exactly the same coefficients as statsmodels (`True`): it is the same least-squares line. The difference is in what each library is built for. statsmodels reports uncertainty about the coefficients (β̂); scikit-learn reports none and is built for `predict` (ŷ). The six test districts show typical errors: Nandurbar is almost exact (0.4 pp), while Porbandar's stunting (18.2%) is 11.9 pp below the prediction. A single district can be far off because its stunting depends on many things the seven features do not capture, and because each district figure is itself a survey estimate with sampling error.
<!--/EXPLAIN-->

### Step 7. In-sample versus out-of-sample error

{{CODE:L1:7}}

{{OUT:L1:7}}

<!--EXPLAIN L1:7-->
The baseline (predict 33.8% for every district) misses by 8.61 pp (RMSE) on the test set. The linear regression cuts that to 5.97 pp RMSE and 4.49 pp MAE: a typical test district is predicted within about 4 to 6 percentage points. Training and test errors are close (5.71 and 5.97), so the linear model is **not overfitting**; with 8 coefficients and 255 districts it has little room to memorise noise. The test R² (0.51) happens to be slightly higher than the training R² (0.49) only because this particular test set is a little easier; Step 12 shows how much that depends on the split.
<!--/EXPLAIN-->

### Step 8. A decision tree of depth 3

{{CODE:L1:8}}

{{OUT:L1:8}}

<!--EXPLAIN L1:8-->
On the training districts the tree fits slightly better than the linear model (RMSE 5.60 against 5.71). On the test districts it is clearly worse (7.20 against 5.97; MAE 5.64 against 4.49). That gap between training and test error is **overfitting**: the tree's rules are tuned to the 255 training districts, and some of them do not carry over. The tree uses only five of the seven features; child marriage alone accounts for half of its error reduction. **Feature importance is not a causal ranking**: it tells you which questions the tree found useful for splitting these districts, and with correlated features it can pick one and ignore another that carries the same information.
<!--/EXPLAIN-->

### Step 9. Predicted versus actual on the test set

{{CODE:L1:9}}

{{OUT:L1:9}}

![](outputs/pred_vs_actual.png)

<!--EXPLAIN L1:9-->
The linear model's points spread around the dashed line, with a slope a little flatter than the line: it over-predicts the least-stunted districts and under-predicts the most stunted, a usual pattern called **regression towards the mean**. The tree's predictions lie on horizontal rows, because a tree of depth 3 can only predict one of its 8 leaf averages; all districts in the same leaf get the same number.
<!--/EXPLAIN-->

### Step 10. Draw the tree

{{CODE:L1:10}}

{{OUT:L1:10}}

![](outputs/tree_depth3.png)

<!--EXPLAIN L1:10-->
The first question is "is child marriage at most 21.1%?". Districts with lower child marriage (123 of them) average 29.7% stunting; those above (132) average 37.6%. Each later question splits a group again. The highest prediction, 55.2%, rests on only **2 training districts**: such a small leaf is a warning sign of overfitting. The tree is easy to explain to a district officer ("high child marriage and low sanitation: about 45% stunted"), which is one reason trees are popular, but its rules describe patterns in these districts, not levers.
<!--/EXPLAIN-->

### Step 11. Overfitting: grow the tree deeper

{{CODE:L1:11}}

{{OUT:L1:11}}

![](outputs/depth_curve.png)

<!--EXPLAIN L1:11-->
This is the overfitting curve with real data. Training error falls at every depth, down to {{K:d10_train}} pp at depth 10, where the tree has {{K:d10_leaves}} leaves for 255 districts: most leaves hold one or two districts, so the tree has nearly memorised them. Test error does not follow: it is lowest at depth {{K:best_depth}} ({{K:best_depth_rmse}} pp) and rises to {{K:d10_test}} pp at depth 10. No depth of tree beats the plain linear regression (5.97 pp) on these data. Flexible models are not automatically better; with 255 rows and a relationship that is roughly linear, the simple model wins.
<!--/EXPLAIN-->

### Step 12. How much does the test error depend on the split?

{{CODE:L1:12}}

{{OUT:L1:12}}

![](outputs/split_variation.png)

<!--EXPLAIN L1:12-->
With the same model and the same data, the test RMSE of the linear model ranges from {{K:split_lin_min}} to {{K:split_lin_max}} pp across 20 random splits, just because different districts land in the test set. Our seed-42 result (5.97) is close to the average ({{K:split_lin_mean}}). A single test error is therefore an estimate with its own uncertainty, and comparing two models on one split can mislead. Here the conclusion is robust: the linear model beats the depth-3 tree in {{K:split_lin_wins}} of 20 splits. Week 8 replaces this with **k-fold cross-validation**, which averages over several splits in a systematic way.
<!--/EXPLAIN-->

### Step 13. Do the coefficients stay put across splits?

{{CODE:L1:13}}

{{OUT:L1:13}}

<!--EXPLAIN L1:13-->
This is the key result of the lab. The predictions are stable across splits (Step 12), but two coefficients are not: clean fuel ranges from −0.023 to +0.016 and electricity from −0.262 to +0.198, so both change sign depending on which 255 districts are used. These are exactly the features with large p-values in Step 5. Clean fuel is correlated with electricity (0.54) and with women's schooling (0.58): the features overlap, so the model can share their influence among them in many ways that predict almost equally well. For **prediction** that does not matter. For **interpretation** it means these coefficients carry little information. This is what Mullainathan and Spiess (2017) mean when they warn against reading the coefficients of a prediction model as if they were β̂ estimates.
<!--/EXPLAIN-->

### Step 14. Put it together

{{CODE:L1:14}}

{{OUT:L1:14}}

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
13. At depth 10 the tree has 162 leaves for 255 districts, so it has almost memorised the training data, noise included. The test error ({{K:d10_test}} pp) is worse than at depth 2 and worse than the linear model: a small training error says nothing about prediction.
14. If we choose the depth because it gives the lowest test error, the test set has been used to make a modelling choice. The reported error is then the best of several tries and is too optimistic. The test set should be touched once, at the end; choices are made on the training data, for example with cross-validation (Week 8).
15. Not necessarily. With a different split, the same model gives test RMSEs between {{K:split_lin_min}} and {{K:split_lin_max}} pp (Step 12). A 5.1 on another split may simply be an easier test set. To compare models fairly, use the same split, or better, cross-validation.
16. A model can predict well while its individual coefficients are unstable, because correlated features can trade off against each other. The predictions are reliable; the coefficients of the less precise features are not. Coefficients from a model chosen for prediction should not be read as effects.
17. Model answer: (1) For predicting stunting in districts not yet surveyed I would use the linear regression: on the 86 test districts its RMSE is {{K:lin_rmse_te}} pp and MAE {{K:lin_mae_te}} pp, against {{K:tree_rmse_te}} and {{K:tree_mae_te}} pp for the depth-3 tree and {{K:base_rmse_te}} pp for the baseline, and it wins in {{K:split_lin_wins}} of 20 random splits. (2) OLS comes closer to a policy question because it gives conditional associations with standard errors: for example, districts with more underweight women have more stunting even at the same schooling and sanitation (0.40 pp per pp, p < 0.001). But it is still an association across districts. (3) Neither model can tell us what would happen to stunting if a policy raised women's schooling or sanitation, because the districts that have more of these differ in many other ways (income, diet, state programmes) that we do not observe. That needs a research design: a randomised programme, a natural experiment such as a phased roll-out, or panel data with a credible comparison group. Also, the results describe only the 341 Phase 1 districts, not India.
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
