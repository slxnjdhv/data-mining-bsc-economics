"""Build Week 5: notes (Markdown + Notes tab) and the website web/week05_prediction_vs_causation.html. Safe to re-run.

Run the labs first (they produce every number used here) with the course venv, then this file with the
system Python (it needs pandas and markdown):
    d:\\LEctures\\Book\\.venv\\Scripts\\python.exe labs/week05/build_week05_labs.py
    python web/build_week05.py
Every number, table and chart in the notes comes from the lab outputs, from the seeded simulations in
labs/week05/web_sims.json, or from code in this file."""
import base64, html, json, os, re, sys
import numpy as np
import pandas as pd
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "content"))
from week05_teaching import TEACH

W5DIR = os.path.join(ROOT, "labs", "week05")
L1 = os.path.join(W5DIR, "l1_prediction_vs_inference")
P3 = os.path.join(W5DIR, "p3_data_story")
PAGE = os.path.join(HERE, "week05_prediction_vs_causation.html")
SRC = os.path.join(ROOT, "notes", "week05_notes.src.md")
OUT_MD = os.path.join(ROOT, "notes", "week05_notes.md")
OUT_FRAG = os.path.join(ROOT, "notes", "week05_notes.fragment.html")
IMG_DIR = os.path.join(ROOT, "notes", "week05_img")
os.makedirs(IMG_DIR, exist_ok=True)

STEPS = json.load(open(os.path.join(W5DIR, "web_steps.json"), encoding="utf-8"))
SIM = json.load(open(os.path.join(W5DIR, "web_sims.json"), encoding="utf-8"))
KEY = STEPS["key"]
lo = lambda n: pd.read_csv(os.path.join(L1, "outputs", n))
po = lambda n: pd.read_csv(os.path.join(P3, "outputs", n))


def md_table(df, fmt=None):
    def f(v):
        if fmt and isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool):
            return fmt(v)
        if isinstance(v, (float, np.floating)):
            if pd.isna(v): return ""
            return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:g}"
        return str(v).replace("|", "/")
    return ("| " + " | ".join(map(str, df.columns)) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n" +
            "".join("| " + " | ".join(f(v) for v in r) + " |\n" for r in df.itertuples(index=False)))


V, T = {}, {}
V.update({k: (f"{v:g}" if isinstance(v, float) else str(v)) for k, v in KEY.items()})
# ---- section 3: coefficient stability and the simulated trial
cs = lo("coef_stability.csv").rename(columns={"Unnamed: 0": "feature"})
cs["sign changes across 20 splits"] = cs["sign_changes"].map({True: "**yes**", False: "no"})
T["coef_stability"] = md_table(cs[["feature", "full_sample_coef", "min", "max", "sign changes across 20 splits", "p_value_train"]]
                               .rename(columns={"full_sample_coef": "coefficient (all 341)", "min": "smallest of 20", "max": "largest of 20", "p_value_train": "p-value (training fit)"}),
                               fmt=lambda v: f"{v:.3f}")
R = SIM["rct"]
T["rct"] = md_table(pd.DataFrame({"quantity": ["households", "true effect on monthly profit (set in the simulation)", "estimated effect β̂", "standard error", "R² of profit on the treatment dummy"],
                                  "value": [f"{R['n']:,}", f"Rs {R['true_effect']}", f"Rs {R['beta']}", f"Rs {R['se']}", f"{R['r2']}"]}))
V["rct_r2"] = str(R["r2"])
# ---- section 4: a worked MAE / RMSE example, and the lab tables
act, pred = np.array([30, 40, 25, 45.]), np.array([33, 36, 27, 40.])
err = act - pred
V["mae_example"] = (f"Four test districts have actual stunting {', '.join(f'{a:g}' for a in act)} and predicted {', '.join(f'{p:g}' for p in pred)}. "
                    f"Errors: {', '.join(f'{e:g}' for e in err)}. MAE = ({' + '.join(f'{abs(e):g}' for e in err)}) / 4 = **{np.abs(err).mean():g} pp**. "
                    f"RMSE = √(({' + '.join(f'{e*e:g}' for e in err)}) / 4) = √{(err**2).mean():g} = **{np.sqrt((err**2).mean()):.2f} pp**. "
                    f"RMSE is larger because the 5-point miss counts extra once squared.")
mc = lo("model_comparison.csv")
T["model_comparison"] = md_table(mc, fmt=lambda v: f"{v:.2f}")
ols = lo("ols_coefficients.csv").rename(columns={"Unnamed: 0": "term"})
T["ols"] = md_table(ols[["term", "coef", "std_err", "p_value", "p_robust"]].rename(columns={"std_err": "std. error", "p_value": "p-value", "p_robust": "p-value (robust HC1)"}),
                    fmt=lambda v: f"{v:.3f}")
# ---- section 5: overfitting tables
T["poly"] = md_table(pd.DataFrame([{"degree": d["deg"], "coefficients": d["deg"] + 1, "training RMSE (t/ha)": d["rmse_tr"], "test RMSE (t/ha)": d["rmse_te"]} for d in SIM["poly"]["fits"]]),
                     fmt=lambda v: f"{v:.3f}" if isinstance(v, float) else str(v))
PF = SIM["poly"]["fits"]
V.update(poly1_te=f"{PF[1]['rmse_te']:.2f}", poly2_te=f"{PF[2]['rmse_te']:.2f}", poly12_tr=f"{PF[12]['rmse_tr']:.2f}", poly12_te=f"{PF[12]['rmse_te']:.1f}")
dc = lo("depth_curve.csv")
T["depth_curve"] = md_table(dc, fmt=lambda v: f"{v:.2f}" if isinstance(v, float) else str(v))
# ---- section 7: the tiny tree
LO = SIM["loans"]; N = LO["nodes"]
loans = pd.DataFrame(LO["rows"]).rename(columns={"income_k": "income (Rs '000 a month)", "emi_pct": "EMIs (% of income)", "default": "defaulted (1 = yes)"})
T["loans"] = md_table(loans)
FL = {"income_k": "income (Rs '000)", "emi_pct": "EMI share (%)"}
def node_desc(n):
    if n["feature"]: return f"{FL[n['feature']]} ≤ {n['threshold']:g}?"
    share = n["n_default"] / n["n"]
    return "leaf: predict default" if share > .5 else ("leaf: a tie, predicts no default (the first class)" if share == .5 else "leaf: predict no default")
T["tree_nodes"] = md_table(pd.DataFrame([{"node": n["id"], "question or leaf": node_desc(n), "applicants": n["n"], "defaulted": n["n_default"], "Gini": f"{n['gini']:.3f}",
                                          "yes → node": n["left"] if n["feature"] else "", "no → node": n["right"] if n["feature"] else ""} for n in N]))
g = lambda d, k: 1 - (d / k) ** 2 - (1 - d / k) ** 2
root, n1, n2 = N[0], N[N[0]["left"]], N[N[0]["right"]]
assert abs(g(root["n_default"], root["n"]) - root["gini"]) < 1e-3 and root["feature"] == "emi_pct" and root["threshold"] == 46.5
after = (n1["n"] * n1["gini"] + n2["n"] * n2["gini"]) / root["n"]
s2 = N[n2["id"]]; c3, c4 = N[s2["left"]], N[s2["right"]]
V["gini_text"] = (f"At the root, {root['n_default']} of {root['n']} defaulted: Gini = 1 − ({root['n_default']}/{root['n']})² − ({root['n'] - root['n_default']}/{root['n']})² = **{root['gini']:.3f}**. "
                  f"The best first question is \"EMI share ≤ {root['threshold']:g}%?\". The yes group has {n1['n']} applicants, {n1['n_default']} defaulted (Gini {n1['gini']:.3f}, pure); "
                  f"the no group has {n2['n']}, {n2['n_default']} defaulted (Gini {n2['gini']:.3f}). Weighted Gini after the split = {n1['n']}/{root['n']} × {n1['gini']:.3f} + {n2['n']}/{root['n']} × {n2['gini']:.3f} = **{after:.3f}**, "
                  f"a big fall from {root['gini']:.3f}. The left group is already pure, so only the right group is split again: \"income ≤ {s2['threshold']:g}?\" gives "
                  f"{c3['n']} applicants who all defaulted ({c3['n_default']} of {c3['n']}) and {c4['n']} applicants of whom {c4['n_default']} defaulted, a tie that the tree settles as 'no default'.")
V["tree_acc"] = str(round(LO["train_acc"] * len(LO["rows"])))
KT = dict(KEY)
KT.update(rct_n=f"{R['n']:,}", rct_true=R["true_effect"], rct_beta=R["beta"], rct_se=R["se"], rct_r2=R["r2"],
          poly1_te=V["poly1_te"], poly2_te=V["poly2_te"], poly12_tr=V["poly12_tr"], poly12_te=V["poly12_te"],
          gini_root=f"{root['gini']:.3f}", split1=f"{root['threshold']:g}", gini_right=f"{n2['gini']:.3f}", gini_after=f"{after:.3f}")

q3 = np.abs(err).mean(), np.sqrt((err ** 2).mean())
gq = 1 - .4 ** 2 - .6 ** 2
ANSWERS = f"""### Answers

<details markdown="1"><summary>Show the answers</summary>

1. (a) Target: GDP growth (%); features: last year's growth, investment rate, rainfall; regression. (b) Target: default yes or no; features: leverage, profitability, past delays; classification. (c) Target: price in rupees; features: area, locality, floor, age of building; regression.
2. (a) β̂: the effect of a transfer. (b) ŷ: predicting who will miss a repayment. (c) ŷ: a forecast.
3. Errors −3, 4, −2, 5. MAE = {q3[0]:g}; RMSE = √13.5 = {q3[1]:.2f}.
4. Overfitting: it fits the training data closely and predicts new data worse than the test mean would. Use a simpler model (fewer features, a shallower tree, a lower degree) and choose its complexity with cross-validation on the training data.
5. Clean fuel moves together with electricity and schooling. Many combinations of their coefficients predict almost equally well, so small changes in the sample move the credit between them, while the predictions, which depend on the combination, barely change.
6. R² measures how much of the variation in profits the treatment explains, not whether the effect is measured well. Profits vary for many other reasons. The estimate is {R['beta']/R['se']:.1f} standard errors from zero and the design is randomised, so it is a credible estimate of the effect; it is just a poor predictor of any one household's profit.
7. Before: 1 − 0.4² − 0.6² = {gq:.2f}. After: both groups are pure, so the weighted Gini is 6/10 × 0 + 4/10 × 0 = 0.
8. The test set was used to choose the model, so the reported error is the best of several noisy tries and too optimistic. Choose the depth with a validation set or cross-validation on the training data, then report the test error once.
9. For example: predicting which districts' crops will fail, to pre-position relief or speed up crop-insurance payments (ŷ); whether faster payment changes farmers' investment or borrowing (β̂).
10. It never sees what the rejected applicants would have done, because they received no loan. Its data only contain outcomes for approved applicants, so it cannot measure its errors on the people it turned away (the selective-labels problem).

</details>
"""

src = open(SRC, encoding="utf-8").read()
md_out = re.sub(r"\{\{T:(\w+)\}\}", lambda mm: T[mm.group(1)], src)
md_out = re.sub(r"\{\{V:(\w+)\}\}", lambda mm: V[mm.group(1)], md_out)
md_out = md_out.replace("{{ANSWERS}}", ANSWERS)
assert "{{" not in md_out, re.findall(r"\{\{.*?\}\}", md_out)
open(OUT_MD, "w", encoding="utf-8").write(md_out)
IMGS = {"pred_vs_actual": os.path.join(L1, "outputs", "pred_vs_actual.png"), "depth_curve": os.path.join(L1, "outputs", "depth_curve.png"),
        "tree_depth3": os.path.join(L1, "outputs", "tree_depth3.png"), "split_variation": os.path.join(L1, "outputs", "split_variation.png"),
        "poly_overfit": os.path.join(IMG_DIR, "poly_overfit.png"), "trackA_dashboard": os.path.join(P3, "outputs", "trackA_dashboard.png")}
for k in ("pred_vs_actual", "depth_curve", "tree_depth3"):
    open(os.path.join(IMG_DIR, k + ".png"), "wb").write(open(IMGS[k], "rb").read())
IMG64 = {k: "data:image/png;base64," + base64.b64encode(open(v, "rb").read()).decode() for k, v in IMGS.items()}

# ---- Notes tab fragment: one station per "## " section
def md2html(text):
    h = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html"])
    h = h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
    return re.sub(r'<img alt="([^"]*)" src="week05_img/(\w+)\.png"\s*/?>', r'<img alt="\1" data-img="\2" style="max-width:100%;height:auto">', h)
body = md_out.split("\n", 1)[1]
parts = re.split(r"(?m)^## ", body)
secs = []
for i, ptxt in enumerate(parts[1:], 1):
    title, rest = ptxt.split("\n", 1)
    secs.append(f'<section class="station wrap notes-sec" id="n{i}" data-min="0"><div class="st-head"><h2>{html.escape(title.strip())}</h2></div><div class="notes-body">{md2html(rest)}</div></section>')
frag = (f'<div class="wrap dayhead"><div class="eyebrow">Week 5 · detailed notes</div><h2>Prediction versus causal inference: notes</h2>'
        f'<div class="notes-body">{md2html(parts[0])}</div></div>\n' + "\n".join(secs))
open(OUT_FRAG, "w", encoding="utf-8").write(frag)

# ======================= website =======================
def kfill(s):
    return re.sub(r"\{K:(\w+)\}", lambda mm: str(KT[mm.group(1)]), s)

def teach_html(sid, t):
    pts = "".join(f"<li>{kfill(p)}</li>" for p in t["points"])
    exm = f'<div class="ex"><b>Worked example.</b> {kfill(t["example"])}</div>' if t.get("example") else ""
    notes = "".join(f"<li>{html.escape(kfill(n))}</li>" for n in t.get("notes", []))
    return (f'<!--teach-start {sid}--><div class="teach">'
            f'<div class="teach-main"><div class="lab-title">Key points</div><ol class="points">{pts}</ol>'
            f'<button class="btn small nextpt" type="button">Next point</button>{exm}</div>'
            f'<aside class="teach-side"><div class="ask"><b>Ask the class</b><p>{kfill(t["ask"])}</p>'
            f'<button class="btn small reveal" type="button">Show the answer</button><p class="ans" hidden>{kfill(t["answer"])}</p></div>'
            f'<div class="pitfall"><b>Common mistake</b><p>{kfill(t["pitfall"])}</p></div>'
            f'<div class="takeaway"><b>Takeaway</b><p>{kfill(t["takeaway"])}</p></div></aside>'
            + (f'<details class="tnote"><summary>Teacher notes</summary><ul>{notes}</ul></details>' if notes else "")
            + f'</div><!--teach-end {sid}-->')

PY_KW = r"\b(import|from|as|def|return|for|in|if|else|elif|and|or|not|True|False|None|lambda|with|print|zip|range)\b"
def hl_py(code):
    out = []
    for mm in re.finditer(r"(#[^\n]*)|(f?\"[^\"\n]*\"|f?'[^'\n]*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+)|(.)", code):
        com, s, num, word, ws, other = mm.groups()
        if com: out.append(f'<span class="com">{html.escape(com)}</span>')
        elif s: out.append(f'<span class="str">{html.escape(s)}</span>')
        elif num: out.append(f'<span class="num">{num}</span>')
        elif word: out.append(f'<span class="kw">{word}</span>' if re.fullmatch(PY_KW, word) else word)
        else: out.append(html.escape(ws or other))
    return "".join(out)

STEP_IMG = {9: ["pred_vs_actual"], 10: ["tree_depth3"], 11: ["depth_curve"], 12: ["split_variation"]}
def expl_html(text):
    text = re.sub(r"!\[\]\(outputs/\w+\.png\)", "", text)
    h = markdown.markdown(text, extensions=["tables", "fenced_code"]).replace("<strong>", "<b>").replace("</strong>", "</b>")
    return h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
def step_card(st, img=(), prefix="l1"):
    imgs = "".join(f'<img data-img="{k}" alt="{k.replace("_", " ")}">' for k in img)
    return (f'<div class="step-card" id="{prefix}-step-{st["n"]}"><div class="sh"><span class="n">Step {st["n"]}</span><h3>{html.escape(st["title"].split(": ", 1)[-1])}</h3></div>'
            f'<pre class="code">{hl_py(st["code"])}</pre><button class="btn small copy" type="button">Copy code</button>'
            f'<details class="expl"><summary>Expected output and explanation</summary><div class="expl-body"><pre class="out">{html.escape(st["out"])}</pre>'
            f'{imgs}{expl_html(st["explain"])}</div></details></div>')

def plan(rows):
    body = "".join(f'<tr data-from="{int(mi.split("–")[0])}"><td>{mi}</td><td>{s}</td><td>{fa}</td><td>{sd}</td></tr>' for mi, s, fa, sd in rows)
    return ('<details class="lessonplan" open><summary class="lab-title">60-minute lesson plan</summary><div class="tbl-wrap"><table class="dt">'
            '<thead><tr><th>Minutes</th><th>Station</th><th>Faculty does</th><th>Students do</th></tr></thead><tbody>' + body + '</tbody></table></div></details>')
PLAN_MON = plan([
    ("00–07", "1 The prediction task", "Hook: instant loan decisions; run Label the table, both targets", "Name the target and features; spot the feature that is not known in advance"),
    ("07–15", "2 ŷ or β̂", "Explain Mullainathan and Spiess in plain words; run the sorting quiz as a vote", "Vote ŷ or β̂ on 10 questions"),
    ("15–22", "3 Coefficients vs predictions", "Resample 20 times; then show the simulated trial", "Watch for sign flips; explain the tiny R²"),
    ("22–30", "4 R², RMSE, MAE", "Fit on training, predict test; work the 4-district example", "Compute MAE and RMSE by hand"),
    ("30–39", "5 Overfitting", "Play degree 0 → 12; pause at 2 and at 12", "Predict where the test error is lowest"),
    ("39–46", "6 Train/test split", "Run 30 splits; tell the best-of-ten-exams story", "Say why the test set is touched once"),
    ("46–54", "7 A first tree", "Grow two splits; compute the root Gini; predict the new applicant", "Choose each split before the click"),
    ("54–60", "8 Policy problems, exit ticket", "Umbrella vs rain dance; Indian examples; set the homework", "Exit ticket; write one ŷ and one β̂ question"),
])
PLAN_TUE = plan([
    ("00–06", "1 Set up and reshape", "Check Jupyter opens in the code folder", "Steps 1–2"),
    ("06–12", "2 Look, then split", "Ask: which features go with less stunting?", "Steps 3–4"),
    ("12–22", "3 OLS, the econometric reading", "Read one coefficient aloud with 'holding the others constant'", "Step 5; Checkpoints 5–6"),
    ("22–30", "4 The same model as a predictor", "Stress: fit on train, predict test, compare with the baseline", "Steps 6–7"),
    ("30–40", "5 Decision tree, depth 3", "Follow one district down the tree picture", "Steps 8–10"),
    ("40–46", "6 Overfitting curve", "Link to Monday's slider", "Step 11"),
    ("46–52", "7 Split again", "Point at the sign flips in Step 13", "Steps 12–13"),
    ("52–60", "8 Written comparison", "Everyone: Restart and Run All, then push", "Step 14; write the comparison"),
])
PLAN_WED = plan([
    ("00–05", "1 Brief", "Explain M2; show the Track A dashboard", "Read the M2 checklist"),
    ("05–20", "2 EDA notebook", "Visit teams; ask 'what is the n behind that percentage?'", "Complete the eight EDA sections"),
    ("20–35", "3 One-page dashboard", "Help with matplotlib layout", "Build the dashboard from the template"),
    ("35–47", "4 Three findings", "Run the causal-or-descriptive sorter; challenge causal verbs", "Write three findings for the decision maker"),
    ("47–55", "5 Peer check", "Pair teams; time the swap", "Score another team's M2 with the rubric; fix one thing"),
    ("55–60", "6 Submit", "Confirm what is due and when", "Restart and Run All; push to m2/"),
])
def docs(day, lab, text, note):
    base = f"labs/week05/{lab}"
    return (f'<section class="wrap labdocs" id="{day}-docs"><div class="lab"><div class="lab-title">Manual and report</div><p>{text}</p><div class="row">'
            f'<a class="btn primary" href="{base}/manual_SSE.pdf" target="_blank" rel="noopener">{"Lab manual" if day == "tue" else "Studio guide"} (PDF)</a>'
            f'<a class="btn" href="{base}/report_SSE.pdf" target="_blank" rel="noopener">{"Lab report" if day == "tue" else "Worked M2 example"} with real outputs (PDF)</a></div>'
            f'<p class="note">{note}</p></div></section>')
DOCS_TUE = docs("tue", "l1_prediction_vs_inference",
    "The <b>manual</b> has the aim, installation, background, the 14 steps with code, and 18 checkpoint questions. The <b>report</b> has the real output of every step, the charts, the answers and common errors.",
    "Files for the lab: <code>data/nfhs5_districts_long.csv</code> with its source note, <code>code/lab_l1_predict_stunting.py</code> and <code>code/lab_l1_predict_stunting.ipynb</code>.")
DOCS_WED = docs("wed", "p3_data_story",
    "The <b>studio guide</b> has the minute plan, the EDA notebook checklist, the matplotlib dashboard template, how to write findings, the M2 checklist and the rubric. The <b>worked example</b> is a complete M2 for Track A (German Credit) with real charts, a one-page dashboard and three findings, plus notes with real numbers for Tracks B, C and D.",
    "Code: <code>code/track_a_m2_eda_dashboard.py</code> and <code>code/tracks_bcd_m2_snapshot.py</code>.")

def tcode(steps, title):
    inner = "".join(f'<div class="tcode"><div class="lab-title">{html.escape(s["title"])}</div><pre class="code">{hl_py(s["code"])}</pre><button class="btn small copy" type="button">Copy code</button><pre class="out">{html.escape(s["out"])}</pre></div>' for s in steps)
    return f'<details class="expl"><summary>{title}</summary><div class="expl-body">{inner}</div></details>'
SA = {s["n"]: s for s in STEPS["steps"]["A"]}
EDA_CODE = tcode([SA[4]], "Track A · default rate by category with n and a 95% interval: code and real output")
DASH_CODE = tcode([SA[7]], "Track A · the one-page dashboard template: code and real output") + \
    tcode(STEPS["steps"]["BCD"], "Tracks B, C and D · the numbers to start your dashboard from: code and real output")

# ---- lists and the rubric, parsed from the studio guide so the page and the PDF agree
guide = open(os.path.join(P3, "manual.md"), encoding="utf-8").read()
sec = lambda n: re.search(rf"(?ms)^## {n}\..*?\n(.*?)(?=^## )", guide).group(1)
EDA = [re.sub(r"\*\*|`", "", f"{a}: {b}") for a, b in re.findall(r"(?m)^\| \d \| ([^|]+?) \| [^|]+? \| ([^|]+?) \|$", sec(5))]
M2C = [re.sub(r"\*\*|`", "", x) for x in re.findall(r"(?m)^\d+\. (.+)$", sec(8))]
rub_rows = re.findall(r"(?m)^\| (?!Criterion|---)([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$", sec(9))
RUB = [{"criterion": a, "3 · Strong": b, "2 · Adequate": c, "1 · Weak": d} for a, b, c, d in rub_rows]
DASH = ["Title states the message, not the topic", "At most four number tiles and four charts", "Every percentage has its n; rates have 95% intervals",
        "Axis labels in words, with units; same scale where charts are compared", "Source line: data, licence, coverage, units", "No causal words anywhere on the page"]
assert len(EDA) == 8 and len(M2C) == 10 and len(RUB) == 6, (len(EDA), len(M2C), len(RUB))

rep = open(os.path.join(P3, "report.md"), encoding="utf-8").read()
FIND = [{"title": t.strip(), "text": x.strip()} for t, x in re.findall(r"(?m)^\*\*Finding \d: (.+?)\*\* (.+)$", rep)]
assert len(FIND) == 3
FIND = [{"title": f["title"], "text": re.sub(r"\*([^*]+)\*", r"\1", f["text"])} for f in FIND]
l1rep = open(os.path.join(L1, "report.md"), encoding="utf-8").read()
WCA = re.search(r"(?m)^17\. Model answer: (.+)$", l1rep).group(1)
WCA = "<b>Model answer.</b> " + html.escape(WCA)

GCL = {"checking_status": "Checking balance", "duration_band": "Loan duration (months)", "credit_history": "Credit history", "savings": "Savings",
       "age_band": "Age", "purpose": "Purpose", "housing": "Housing"}
GC = {}
for k, lab in GCL.items():
    t = po(f"trackA_rate_by_{k}.csv")
    GC[k] = {"label": lab, "rows": [{"cat": str(r[k]), "applicants": int(r["applicants"]), "bad": int(r["bad"]), "bad_rate": float(r["bad_rate"]),
                                     "ci_low": float(r["ci_low"]), "ci_high": float(r["ci_high"])} for _, r in t.iterrows()]}

dm = lo("districts_model_data.csv")
FEAT = ["women_school10_pct", "sanitation_pct", "clean_fuel_pct", "electricity_pct", "child_marriage_pct", "inst_births_pct", "women_low_bmi_pct"]
LAB = {"women_school10_pct": "women with 10+ years of schooling", "sanitation_pct": "improved sanitation", "clean_fuel_pct": "clean cooking fuel",
       "electricity_pct": "electricity", "child_marriage_pct": "child marriage (women 20–24 married before 18)", "inst_births_pct": "institutional births",
       "women_low_bmi_pct": "women with low BMI"}
NFJ = {"cols": FEAT, "lab": LAB, "X": dm[FEAT].round(2).values.tolist(), "y": dm["stunted_pct"].round(2).tolist(), "names": dm[["State", "District"]].values.tolist()}
W5 = {"nf": NFJ, "key": KEY, "sims": SIM, "gc": GC, "eda": EDA, "dash": DASH, "m2check": M2C, "rubric": RUB, "findings": FIND, "wcAnswer": WCA, "img": IMG64}

def safe_js(obj):
    return json.dumps(obj, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, "item") else str(x)).replace("</", "<\\/")

# ---- assemble the page
C = os.path.join(HERE, "content")
css = open(os.path.join(C, "week05_base.css"), encoding="utf-8").read() + open(os.path.join(C, "week05_extra.css"), encoding="utf-8").read()
page = open(os.path.join(C, "week05_body.html"), encoding="utf-8").read()
page = page.replace("<!--plan:mon-->", PLAN_MON).replace("<!--plan:tue-->", PLAN_TUE).replace("<!--plan:wed-->", PLAN_WED)
page = page.replace("<!--docs:tue-->", DOCS_TUE).replace("<!--docs:wed-->", DOCS_WED)
steps = {s["n"]: s for s in STEPS["steps"]["L1"]}
page = re.sub(r'<div class="lab" data-l1steps="([\d,]+)"></div>',
              lambda mm: '<div class="lab">' + "".join(step_card(steps[int(i)], STEP_IMG.get(int(i), ())) for i in mm.group(1).split(",")) + "</div>", page)
page = page.replace('<div id="edaCode"></div>', f'<div id="edaCode">{EDA_CODE}</div>').replace('<div id="dashCode"></div>', f'<div id="dashCode" style="display:grid;gap:8px;margin-top:10px">{DASH_CODE}</div>')
for sid, t in TEACH.items():
    mm = re.search(rf'<section class="station wrap" id="{sid}"[^>]*>', page)
    assert mm, sid
    sec_end = page.index("</section>", mm.end())
    labpos = page.find('<div class="lab', mm.end())
    gpos = page.find('<div class="grid2', mm.end())
    cands = [p for p in (labpos, gpos) if 0 <= p < sec_end]
    pos = min(cands) if cands else sec_end
    page = page[:pos] + teach_html(sid, t) + "\n  " + page[pos:]
page = page.replace("<!--notes-day-->", f'<!--notes-start--><div class="day" data-day="notes" id="notes" hidden>\n{frag}\n</div><!--notes-end-->')
app = open(os.path.join(C, "week05_app.js"), encoding="utf-8").read()
app = app.replace("(function(){\n\"use strict\";", "(function(){\n\"use strict\";\nconst W5 = " + safe_js(W5) + ";\n"
                  "document.querySelectorAll(\"img[data-img]\").forEach(i=>{ if (W5.img[i.dataset.img]) i.src = W5.img[i.dataset.img]; });", 1)
HEAD = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<title>Predict or Explain</title>\n<meta name="claude:search" content="Week 5 teaching website for a B.Sc. Economics data mining course: prediction versus causal inference, train/test error, overfitting and a first decision tree. Tabs for Monday theory stations, a Tuesday lab, a Wednesday project studio and notes, with a teach mode for projecting, interactive simulations and a 9-minute explainer video.">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap">\n')
out = HEAD + "<style>\n" + css + "</style>\n</head>\n<body>\n" + page + "\n<script>\n" + app + "</script>\n</body></html>\n"
open(PAGE, "w", encoding="utf-8").write(out)
print("notes:", OUT_MD, "| sections:", len(secs), "| page:", PAGE, f"{len(out)/1024:.0f} KB")
