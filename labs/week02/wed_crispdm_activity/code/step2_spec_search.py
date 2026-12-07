"""Week 2 Wednesday activity, Step 2: why "data mining" was an insult in econometrics.
A specification search: y is pure noise, and so are k candidate regressors. A researcher tries each
one in a simple regression and reports the best. How often does the best one look "significant" at 5%?
This is the problem Lovell (1983) warned about. Seeded, so every run gives the same numbers.
Run:  python code/step2_spec_search.py
"""
import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")   # save charts to files; no window opens
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()  # works as a script and in Jupyter
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1983)
N, REPS = 50, 2000      # 50 observations (say, 50 districts); 2,000 imaginary researchers

# [s1] One researcher, 20 noise variables
print("=== [s1] One researcher tries 20 unrelated variables ===")
def pvalues(y, X):
    """p-value of the slope in a simple regression of y on each column of X (two-sided t-test)."""
    r = np.array([np.corrcoef(y, X[:, j])[0, 1] for j in range(X.shape[1])])
    t = r * np.sqrt((len(y) - 2) / (1 - r ** 2))
    return 2 * stats.t.sf(np.abs(t), df=len(y) - 2)
y = rng.normal(size=N); X = rng.normal(size=(N, 20))
p = pvalues(y, X)
best = int(np.argmin(p))
print(f"best variable: x{best + 1}, p = {p[best]:.3f}; variables with p < 0.05: {int((p < 0.05).sum())} of 20\n")

# [s2] 2,000 researchers, each searching k variables and reporting the best
print("=== [s2] How often does the search 'find' something? ===")
rows = []
for k in [1, 5, 10, 20, 50]:
    hits = 0
    for _ in range(REPS):
        y = rng.normal(size=N); X = rng.normal(size=(N, k))
        hits += pvalues(y, X).min() < 0.05
    rows.append({"candidates_k": k, "simulated_pct": round(100 * hits / REPS, 1),
                 "theory_pct": round(100 * (1 - 0.95 ** k), 1)})
res = pd.DataFrame(rows)
res.to_csv(os.path.join(OUT, "s2_spec_search.csv"), index=False)
print(res.to_string(index=False))
print("theory: P(at least one p < 0.05 among k independent tests) = 1 - 0.95^k\n")

# [s3] Chart
print("=== [s3] Chart ===")
fig, ax = plt.subplots(figsize=(7, 3.4))
x = np.arange(len(res))
ax.bar(x - 0.18, res.simulated_pct, 0.36, color="#2747a8", label="simulated (2,000 searches)")
ax.bar(x + 0.18, res.theory_pct, 0.36, color="#a86400", label="theory, 1 - 0.95^k")
for i, v in enumerate(res.simulated_pct):
    ax.text(i - 0.18, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9)
ax.axhline(5, color="#b42318", ls="--", lw=1); ax.text(4.3, 7, "5%", color="#b42318", fontsize=9)
ax.set_xticks(x, [f"k = {k}" for k in res.candidates_k]); ax.set_ylim(0, 105)
ax.set_ylabel("searches that 'find' p < 0.05, %")
ax.set_title("Searching noise for significance: the more you try, the more you 'find'")
ax.legend(frameon=False, loc="upper left")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_spec_search.png"), dpi=150)
print("saved outputs/fig_spec_search.png")
