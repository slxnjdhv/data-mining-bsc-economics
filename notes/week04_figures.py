"""Figures and small tables for the Week 4 notes that do not come from a lab script. Safe to re-run.
Run with the course venv (needs matplotlib):  d:\\LEctures\\Book\\.venv\\Scripts\\python.exe notes/week04_figures.py
Writes notes/week04_img/*.png and notes/week04_img/figures.json (numbers quoted in the notes)."""
import json, os, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "week04_img"); os.makedirs(IMG, exist_ok=True)
L1 = os.path.join(HERE, "..", "labs", "week04", "l1_eda_nfhs_dashboard", "outputs")
BLUE, GREY, RED, INK2 = "#2747a8", "#b8c2cc", "#b42318", "#4b5b66"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
OUT = {}

# ---- Anscombe's quartet (Anscombe 1973): four data sets with the same summary statistics
X = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
ANS = {"I": (X, [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]),
       "II": (X, [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
       "III": (X, [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]),
       "IV": ([8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8], [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89])}
rows = []
fig, axs = plt.subplots(1, 4, figsize=(13, 3.2), sharex=True, sharey=True)
for ax, (k, (x, y)) in zip(axs, ANS.items()):
    x, y = np.array(x, float), np.array(y)
    b, a = np.polyfit(x, y, 1)
    rows.append({"data set": k, "mean of x": round(x.mean(), 2), "mean of y": round(y.mean(), 2), "variance of x": round(x.var(ddof=1), 2),
                 "variance of y": round(y.var(ddof=1), 2), "correlation r": round(np.corrcoef(x, y)[0, 1], 3), "line": f"y = {a:.2f} + {b:.3f}x"})
    ax.scatter(x, y, color=BLUE, s=28, zorder=3)
    xs = np.array([3, 20]); ax.plot(xs, a + b * xs, color=RED, lw=1.5)
    ax.set_title(f"Data set {k}", loc="left"); ax.set_xlim(2, 21); ax.set_ylim(2, 14)
fig.suptitle("Anscombe's quartet: the same means, variances, correlation and line; four different pictures", x=0.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(IMG, "anscombe.png"), dpi=140, bbox_inches="tight"); plt.close(fig)
OUT["anscombe"] = rows
for r in rows:      # the defining property of the quartet: these agree to 2 decimals
    assert r["mean of x"] == 9 and abs(r["mean of y"] - 7.50) < 0.011 and abs(r["correlation r"] - 0.816) < 0.002, r

# ---- Simpson's paradox: FICTIONAL daily wages in two states, by education
S = pd.DataFrame([("State A", "No degree", 800, 400), ("State A", "Graduate", 200, 1000),
                  ("State B", "No degree", 300, 380), ("State B", "Graduate", 700, 950)], columns=["state", "group", "workers", "wage"])
agg = S.assign(pay=S.workers * S.wage).groupby("state").agg(workers=("workers", "sum"), pay=("pay", "sum"))
agg["average wage"] = agg["pay"] / agg["workers"]
OUT["simpson"] = {"rows": S.to_dict("records"), "overall": agg["average wage"].round(0).to_dict()}
fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw={"width_ratios": [1, 2]})
axs[0].bar(agg.index, agg["average wage"], color=[BLUE, GREY]); axs[0].set_title("All workers: B pays more", loc="left")
for i, v in enumerate(agg["average wage"]): axs[0].text(i, v + 15, f"Rs {v:,.0f}", ha="center")
w = 0.38
for j, (st, col) in enumerate([("State A", BLUE), ("State B", GREY)]):
    d = S[S.state == st]
    axs[1].bar(np.arange(2) + (j - .5) * w, d.wage, w, color=col, label=st)
    for i, v in enumerate(d.wage): axs[1].text(i + (j - .5) * w, v + 15, f"{v}", ha="center", fontsize=9)
axs[1].set_xticks([0, 1], ["No degree", "Graduate"]); axs[1].legend(frameon=False); axs[1].set_title("Within each group: A pays more", loc="left")
for ax in axs: ax.set_ylim(0, 1150); ax.set_ylabel("average daily wage (Rs)")
fig.text(0.01, -0.03, "Fictional numbers for teaching.", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(os.path.join(IMG, "simpson.png"), dpi=140, bbox_inches="tight"); plt.close(fig)

# ---- a truncated axis, on the lab's real state means
st = pd.read_csv(os.path.join(L1, "stunting_by_state.csv")).set_index("state_short")
pick = st.loc[["Bihar", "Gujarat", "Maharashtra", "Kerala"], "mean"]
base = 20
OUT["trunc"] = {"states": pick.round(1).to_dict(), "base": base, "true_ratio": round(pick["Bihar"] / pick["Kerala"], 2),
                "drawn_ratio": round((pick["Bihar"] - base) / (pick["Kerala"] - base), 1)}
fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
for ax, lo, t in [(axs[0], base, f"Axis starts at {base}: Bihar looks {OUT['trunc']['drawn_ratio']}× Kerala"), (axs[1], 0, f"Axis starts at 0: Bihar is {OUT['trunc']['true_ratio']}× Kerala")]:
    ax.bar(pick.index, pick.values, color=[RED, GREY, GREY, BLUE]); ax.set_ylim(lo, 46); ax.set_title(t, loc="left", fontsize=10)
    ax.set_ylabel("mean stunting (%)")
fig.text(0.01, -0.03, "Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only.", fontsize=7.5, color=INK2)
fig.tight_layout(); fig.savefig(os.path.join(IMG, "truncated_axis.png"), dpi=140, bbox_inches="tight"); plt.close(fig)

# ---- copy the lab charts the notes use
for k in ("chart1_stunting_distribution", "chart2_oop_log_scale", "chart3_scatter_school_stunting", "chart5_stunting_by_state", "dashboard_nfhs5_stunting"):
    shutil.copyfile(os.path.join(L1, k + ".png"), os.path.join(IMG, k + ".png"))
with open(os.path.join(IMG, "figures.json"), "w", encoding="utf-8") as fh:
    json.dump(OUT, fh, indent=1)
print(json.dumps(OUT, indent=1))
