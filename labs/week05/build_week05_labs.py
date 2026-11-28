"""Build the Week 5 lab documents and teaching data from real runs. Safe to re-run.

1. Runs every lab script cell by cell ("# %% Step ..."), capturing the printed output of each cell.
2. Fills manual.src.md / solution.src.md placeholders and writes manual.md / report.md:
     {{CODE:lab:n}}  code of cell n          {{OUT:lab:n}}  printed output of cell n
     {{CSV:lab:file:k}}  first k rows of outputs/file as a Markdown table (k = 0: all rows)
     {{K:name}}      a number from KEY (computed below from the lab's own variables)
3. Writes web_steps.json (code, output and explanation per step) and web_sims.json (seeded teaching
   simulations, the tiny tree dataset fitted with scikit-learn) for the website and notes builder,
   and a Jupyter notebook version of the L1 script.
Run with the course venv:  d:\\LEctures\\Book\\.venv\\Scripts\\python.exe labs/week05/build_week05_labs.py
"""
import contextlib, io, json, os, re, sys
import numpy as np
import pandas as pd

W = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.join(W, "l1_prediction_vs_inference")
P3 = os.path.join(W, "p3_data_story")
SCRIPTS = {
    "L1": os.path.join(L1, "code", "lab_l1_predict_stunting.py"),
    "A": os.path.join(P3, "code", "track_a_m2_eda_dashboard.py"),
    "BCD": os.path.join(P3, "code", "tracks_bcd_m2_snapshot.py"),
}
OUTDIR = {"L1": os.path.join(L1, "outputs"), "A": os.path.join(P3, "outputs"), "BCD": os.path.join(P3, "outputs")}


def cells(path):
    src = open(path, encoding="utf-8").read()
    parts = re.split(r"(?m)^# %% ", src)
    out = [("Header", parts[0].strip())]
    for p in parts[1:]:
        title, code = p.split("\n", 1)
        out.append((title.strip(), code.strip("\n")))
    return out


NS = {}


def run_cells(path):
    ns = NS.setdefault(path, {"__file__": path, "__name__": "__main__"})
    res = []
    cwd = os.getcwd(); os.chdir(os.path.dirname(path))
    try:
        for title, code in cells(path):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(compile(code, path, "exec"), ns)
            res.append({"title": title, "code": code, "out": buf.getvalue().rstrip()})
    finally:
        os.chdir(cwd)
    return res


RUNS = {}
for lab, path in SCRIPTS.items():
    print("running", os.path.basename(path)); RUNS[lab] = run_cells(path)

n = NS[SCRIPTS["L1"]]
res, curve, runs, ols = n["results"].set_index("model"), n["curve"], n["runs"], n["ols"]
lin, tree = res.loc["Linear regression"], res.loc["Decision tree, depth 3"]
base = res.loc["Baseline: training mean"]
KEY = {"n_dist": len(n["df"]), "n_train": len(n["X_train"]), "n_test": len(n["X_test"]), "n_feat": len(n["FEATURES"]),
       "r2_ols": round(ols.rsquared, 3), "r2_adj": round(ols.rsquared_adj, 3),
       "lin_rmse_tr": lin["RMSE_train"], "lin_rmse_te": lin["RMSE_test"], "lin_mae_tr": lin["MAE_train"], "lin_mae_te": lin["MAE_test"],
       "lin_r2_te": lin["R2_test"], "tree_rmse_tr": tree["RMSE_train"], "tree_rmse_te": tree["RMSE_test"], "tree_mae_te": tree["MAE_test"],
       "tree_r2_tr": tree["R2_train"], "tree_r2_te": tree["R2_test"], "base_rmse_te": base["RMSE_test"],
       "best_depth": int(curve.loc[curve["RMSE_test"].idxmin(), "depth"]), "best_depth_rmse": float(curve["RMSE_test"].min()),
       "d10_train": float(curve.loc[curve["depth"] == 10, "RMSE_train"].iloc[0]), "d10_test": float(curve.loc[curve["depth"] == 10, "RMSE_test"].iloc[0]),
       "d10_leaves": int(curve.loc[curve["depth"] == 10, "leaves"].iloc[0]),
       "split_lin_min": round(runs["RMSE_test_linear"].min(), 2), "split_lin_max": round(runs["RMSE_test_linear"].max(), 2),
       "split_lin_mean": round(runs["RMSE_test_linear"].mean(), 2), "split_tree_mean": round(runs["RMSE_test_tree3"].mean(), 2),
       "split_lin_wins": int((runs["RMSE_test_linear"] < runs["RMSE_test_tree3"]).sum()),
       "b_bmi": round(ols.params["women_low_bmi_pct"], 3), "p_bmi": round(ols.pvalues["women_low_bmi_pct"], 3),
       "b_fuel": round(ols.params["clean_fuel_pct"], 3), "p_fuel": round(ols.pvalues["clean_fuel_pct"], 3),
       "b_inst": round(ols.params["inst_births_pct"], 3), "b_elec": round(ols.params["electricity_pct"], 3),
       "r_fuel": round(n["df"]["clean_fuel_pct"].corr(n["df"]["stunted_pct"]), 2),
       "first_split": f'{n["FEATURES"][n["tree"].tree_.feature[0]]} <= {n["tree"].tree_.threshold[0]:.1f}'}
KEY = {k: (v.item() if hasattr(v, "item") else v) for k, v in KEY.items()}
json.dump(KEY, open(os.path.join(L1, "outputs", "key_numbers.json"), "w"), indent=1)


def csv_table(lab, name, k):
    df = pd.read_csv(os.path.join(OUTDIR[lab], name))
    df = df.head(int(k)) if int(k) > 0 else df
    df = df.astype(object).fillna("")
    def f(v):
        if isinstance(v, float):
            return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:g}"
        return str(v).replace("|", "/")
    return "| " + " | ".join(map(str, df.columns)) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n" + \
        "".join("| " + " | ".join(f(v) for v in r) + " |\n" for r in df.itertuples(index=False))


def kfmt(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    return f"{v:,}" if isinstance(v, int) else f"{v:g}"


def fill(text):
    text = re.sub(r"\{\{CODE:(\w+):(\d+)\}\}", lambda m: "```python\n" + RUNS[m.group(1)][int(m.group(2))]["code"] + "\n```", text)
    text = re.sub(r"\{\{OUT:(\w+):(\d+)\}\}", lambda m: "```text\n" + RUNS[m.group(1)][int(m.group(2))]["out"] + "\n```", text)
    text = re.sub(r"\{\{CSV:(\w+):([\w.]+):(\d+)\}\}", lambda m: csv_table(m.group(1), m.group(2), m.group(3)), text)
    text = re.sub(r"\{\{K:(\w+)\}\}", lambda m: kfmt(KEY[m.group(1)]), text)
    assert "{{" not in text, re.findall(r"\{\{.*?\}\}", text)[:3]
    return text


for folder in (L1, P3):
    for doc, srcname in (("manual", "manual.src.md"), ("report", "solution.src.md")):
        src = os.path.join(folder, srcname)
        if os.path.exists(src):
            md = fill(open(src, encoding="utf-8").read())
            open(os.path.join(folder, doc + ".md"), "w", encoding="utf-8").write(md)
            print("wrote", os.path.join(folder, doc + ".md"))

web = {}
for folder in (L1, P3):
    rp = os.path.join(folder, "report.md")
    if os.path.exists(rp):
        for lab, i, body in re.findall(r"<!--EXPLAIN (\w+):(\d+)-->(.*?)<!--/EXPLAIN-->", open(rp, encoding="utf-8").read(), flags=re.S):
            web.setdefault(lab, {})[i] = body.strip()
steps = {lab: [{"n": i, "title": c["title"], "code": c["code"], "out": c["out"], "explain": web.get(lab, {}).get(str(i), "")}
               for i, c in enumerate(RUNS[lab]) if i > 0] for lab in RUNS}
json.dump({"steps": steps, "key": KEY}, open(os.path.join(W, "web_steps.json"), "w", encoding="utf-8"), indent=1)

# ======================= teaching simulations (seeded; used by the website and the notes) =======================
from sklearn.tree import DecisionTreeClassifier
SIM = {}
# (a) overfitting: SIMULATED crop yield (tonnes per hectare) against monsoon rainfall (mm); inverted-U truth plus noise
rng = np.random.default_rng(5)
def truth(x):            # x in mm
    z = (x - 1000) / 450
    return 2.6 + 0.35 * z - 0.9 * z ** 2
x_tr = np.sort(rng.uniform(450, 1550, 14)); y_tr = truth(x_tr) + rng.normal(0, .32, 14)
x_te = np.sort(rng.uniform(450, 1550, 60)); y_te = truth(x_te) + rng.normal(0, .32, 60)
sc = lambda x: (x - 1000) / 550                       # scale rainfall to [-1, 1] before fitting
grid = np.linspace(450, 1550, 111)
poly = []
for deg in range(0, 13):
    c = np.polynomial.legendre.legfit(sc(x_tr), y_tr, deg)
    f = lambda x: np.polynomial.legendre.legval(sc(x), c)
    poly.append({"deg": deg, "rmse_tr": float(np.sqrt(np.mean((f(x_tr) - y_tr) ** 2))), "rmse_te": float(np.sqrt(np.mean((f(x_te) - y_te) ** 2))),
                 "curve": [round(float(v), 4) for v in f(grid)]})
SIM["poly"] = {"x_tr": x_tr.round(1).tolist(), "y_tr": y_tr.round(3).tolist(), "x_te": x_te.round(1).tolist(), "y_te": y_te.round(3).tolist(),
               "grid": grid.round(1).tolist(), "fits": poly, "noise_sd": 0.32}
# (b) a tiny FICTIONAL loan dataset for the tree-growing animation, fitted with scikit-learn
loans = pd.DataFrame({
    "applicant": [f"A{i:02d}" for i in range(1, 17)],
    "income_k": [18, 22, 25, 30, 34, 38, 42, 45, 52, 58, 64, 70, 76, 85, 95, 110],      # monthly income, Rs thousand
    "emi_pct":  [55, 30, 62, 48, 20, 58, 35, 66, 28, 52, 15, 45, 60, 25, 38, 22],      # existing EMIs as % of income
    "default":  [1,  0,  1,  1,  0,  1,  0,  1,  0,  0,  0,  0,  1,  0,  0,  0]})
clf = DecisionTreeClassifier(max_depth=2, random_state=0).fit(loans[["income_k", "emi_pct"]], loans["default"])
t = clf.tree_
nodes = [{"id": i, "feature": ["income_k", "emi_pct"][t.feature[i]] if t.children_left[i] != -1 else None,
          "threshold": float(t.threshold[i]) if t.children_left[i] != -1 else None, "left": int(t.children_left[i]), "right": int(t.children_right[i]),
          "n": int(t.n_node_samples[i]), "gini": round(float(t.impurity[i]), 3),
          "n_default": int(round(t.value[i][0][1] * t.n_node_samples[i]))} for i in range(t.node_count)]
SIM["loans"] = {"rows": loans.to_dict("records"), "nodes": nodes, "train_acc": float(clf.score(loans[["income_k", "emi_pct"]], loans["default"]))}
# (c) a SIMULATED randomised trial: a precise causal estimate with a tiny R-squared
rng = np.random.default_rng(17)
N = 2000
treat = rng.permutation(np.r_[np.ones(N // 2), np.zeros(N // 2)])
profit = 6000 + 450 * treat + rng.normal(0, 3000, N)                   # monthly business profit, Rs
X = np.c_[np.ones(N), treat]
b = np.linalg.lstsq(X, profit, rcond=None)[0]
e = profit - X @ b
se = np.sqrt(e @ e / (N - 2) * np.linalg.inv(X.T @ X)[1, 1])
SIM["rct"] = {"n": N, "true_effect": 450, "beta": round(float(b[1]), 1), "se": round(float(se), 1),
              "r2": round(float(1 - e @ e / ((profit - profit.mean()) @ (profit - profit.mean()))), 4), "sd_noise": 3000}
json.dump(SIM, open(os.path.join(W, "web_sims.json"), "w", encoding="utf-8"), indent=1)

# a figure of the overfitting simulation for the notes
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
IMG = os.path.join(os.path.dirname(os.path.dirname(W)), "notes", "week05_img")
os.makedirs(IMG, exist_ok=True)
fig, ax = plt.subplots(1, 4, figsize=(13, 3.3))
for a, deg in zip(ax[:3], (1, 2, 12)):
    a.scatter(x_te, y_te, s=10, color="#e8792b", alpha=.6, label="test farms")
    a.scatter(x_tr, y_tr, s=22, color="#2747a8", label="training farms")
    a.plot(grid, poly[deg]["curve"], color="#c1272d", lw=2)
    a.set_ylim(0, 4); a.set_xlabel("rainfall (mm)", fontsize=8); a.tick_params(labelsize=7.5)
    a.set_title(f"degree {deg}: train {poly[deg]['rmse_tr']:.2f}, test {poly[deg]['rmse_te']:.2f}", fontsize=9)
ax[0].set_ylabel("yield (t/ha)", fontsize=8); ax[0].legend(fontsize=7, loc="lower center")
degs = [d["deg"] for d in poly]
ax[3].plot(degs, [d["rmse_tr"] for d in poly], "o-", color="#2747a8", label="training")
ax[3].plot(degs, [min(d["rmse_te"], 1.0) for d in poly], "o-", color="#e8792b", label="test (capped at 1)")
ax[3].set_xlabel("polynomial degree", fontsize=8); ax[3].set_ylabel("RMSE (t/ha)", fontsize=8); ax[3].legend(fontsize=7); ax[3].tick_params(labelsize=7.5)
fig.text(0.01, 0.01, "Simulated data (seed 5): 14 training and 60 test farms; true curve is an inverted U plus noise with SD 0.32 t/ha.", fontsize=7)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(os.path.join(IMG, "poly_overfit.png"), dpi=120); plt.close(fig)
print("tree nodes:", [(d["feature"], d["threshold"], d["n"], d["n_default"]) for d in nodes], "acc", SIM["loans"]["train_acc"])
print("poly:", [(d["deg"], round(d["rmse_tr"], 3), round(d["rmse_te"], 3)) for d in poly])
print("rct:", SIM["rct"])

import nbformat
nb = nbformat.v4.new_notebook()
nb.cells.append(nbformat.v4.new_markdown_cell("# Week 5 · Lab L1: the same data, two questions\n\nNFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only. Run the cells in order; charts and tables are saved in `../outputs`."))
for c in cells(SCRIPTS["L1"])[1:]:
    nb.cells.append(nbformat.v4.new_markdown_cell("## " + c[0]))
    nb.cells.append(nbformat.v4.new_code_cell(c[1]))
nbformat.write(nb, os.path.join(L1, "code", "lab_l1_predict_stunting.ipynb"))
print("done")
