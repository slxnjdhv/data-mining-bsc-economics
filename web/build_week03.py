"""Build Week 3: notes (Markdown + Notes tab) and the website web/week03_data_cleaning.html. Safe to re-run.

Run the labs first (they produce every number used here) with the course venv, then this file with the
system Python (it needs pandas and markdown, which the venv does not have):
    d:\\LEctures\\Book\\.venv\\Scripts\\python.exe labs/week03/build_week03_labs.py
    python web/build_week03.py
Every number, table and chart in the notes comes from the lab outputs or from code in this file."""
import base64, html, json, os, re, sqlite3, sys
import numpy as np
import pandas as pd
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "content"))
from week03_teaching import TEACH

L1 = os.path.join(ROOT, "labs", "week03", "l1_cleaning_household_survey")
P1 = os.path.join(ROOT, "labs", "week03", "p1_business_understanding")
NFHS = r"d:\LEctures\Book\data\nfhs5_districts_long.csv"
PAGE = os.path.join(HERE, "week03_data_cleaning.html")
SRC = os.path.join(ROOT, "notes", "week03_notes.src.md")
OUT_MD = os.path.join(ROOT, "notes", "week03_notes.md")
OUT_FRAG = os.path.join(ROOT, "notes", "week03_notes.fragment.html")
IMG_DIR = os.path.join(ROOT, "notes", "week03_img")
os.makedirs(IMG_DIR, exist_ok=True)

STEPS = json.load(open(os.path.join(ROOT, "labs", "week03", "web_steps.json"), encoding="utf-8"))
KEY = STEPS["key"]
raw = pd.read_csv(os.path.join(L1, "data", "household_survey_messy.csv"))
clean = pd.read_csv(os.path.join(L1, "outputs", "household_survey_clean.csv"))
lo = lambda n: pd.read_csv(os.path.join(L1, "outputs", n))


def md_table(df, index=False, fmt=None):
    df = df.reset_index() if index else df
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
# ---- section 2: state labels in the raw file
vc = raw["state"].value_counts()
V["n_state_labels"] = str(len(vc))
T["state_labels"] = md_table(pd.DataFrame({"label in the raw file": [f'`"{s}"`' for s in vc.index], "rows": vc.values}))

# ---- section 3.1: a simulation of MCAR, MAR and MNAR (seeded)
rng = np.random.default_rng(3)
n = 2000
urban = rng.random(n) < 0.35
cons = np.round(np.where(urban, 26000, 15000) * np.exp(0.5 * rng.normal(size=n)), -1)
u = rng.random(n)
rank = (pd.Series(cons).rank().to_numpy() - 0.5) / n
p = 0.30
prob = {"MCAR": np.full(n, p), "MAR (urban refuse 2.5 times as often)": np.where(urban, 2.5, 1) * p / (0.35 * 2.5 + 0.65),
        "MNAR (refusal rises with spending)": np.minimum(1, 2 * p * rank)}
rows = []
for k, pr in prob.items():
    obs = u >= pr
    rows.append({"mechanism": k, "answered": int(obs.sum()), "true mean (Rs)": cons.mean(), "observed mean (Rs)": cons[obs].mean(),
                 "bias (%)": round(100 * (cons[obs].mean() / cons.mean() - 1), 1),
                 "rural: true / observed": f"{cons[~urban].mean():,.0f} / {cons[obs & ~urban].mean():,.0f}",
                 "urban: true / observed": f"{cons[urban].mean():,.0f} / {cons[obs & urban].mean():,.0f}"})
T["mech_sim"] = md_table(pd.DataFrame(rows))

# ---- section 3.2-3.4: missing values and imputation, from the lab
miss = lo("missing_table.csv").rename(columns={"Unnamed: 0": "column"})
T["missing_by_col"] = md_table(miss[miss["missing"] > 0])
bysec = (100 * clean.groupby("sector")["cons_imputed"].mean()).round(1).rename("consumption missing (%)").reset_index()
bysec.insert(1, "households", clean.groupby("sector").size().values)
T["missing_by_sector"] = md_table(bysec)
comp = lo("imputation_compare.csv").rename(columns={"Unnamed: 0": "method"})
T["impute_compare"] = md_table(comp)
obs = clean.loc[clean["cons_imputed"] == 0, "monthly_cons_rs"]
k_imp = int(clean["cons_imputed"].sum())
s_obs = obs.std()
s_pred = s_obs * np.sqrt((len(obs) - 1) / (len(obs) + k_imp - 1))
s_meas = pd.concat([obs, pd.Series([obs.mean()] * k_imp)]).std()
V.update(n_obs=str(len(obs)), k_imp=str(k_imp), sd_obs=f"Rs {s_obs:,.0f}", sd_pred=f"Rs {s_pred:,.0f}", sd_meanimp=f"Rs {s_meas:,.0f}")

# ---- section 4: codes in land
V["land_mean_raw"] = f"{raw['land_acres'].mean():.1f}"
V["land_mean_clean"] = f"{clean['land_acres'].mean():.2f}"

# ---- section 5: outliers on the 281 households with an observed MPCE (as in Step 10 of the lab)
typo = raw[raw["hh_id"] == "HH1004"].iloc[0]
o = clean.loc[clean["cons_imputed"] == 0, ["hh_id", "monthly_cons_rs", "hh_size", "sector", "land_acres", "head_education"]].copy()
o = pd.concat([o, pd.DataFrame([{"hh_id": "HH1004", "monthly_cons_rs": float(typo["monthly_cons_rs"]), "hh_size": int(typo["hh_size"]),
                                 "sector": "Rural", "land_acres": 0.0, "head_education": "Illiterate"}])], ignore_index=True)
o["mpce"] = o["monthly_cons_rs"] / o["hh_size"]
m = o["mpce"]; lm = np.log(m)
def iqr_flags(x, k):
    q1, q3 = x.quantile([.25, .75]); return int(((x > q3 + k * (q3 - q1)) | (x < q1 - k * (q3 - q1))).sum()), q3 + k * (q3 - q1)
z = (m - m.mean()) / m.std()
r15, f15 = iqr_flags(m, 1.5); r3, f3 = iqr_flags(m, 3); rl, fl = iqr_flags(lm, 1.5)
T["outlier_rules"] = md_table(pd.DataFrame([
    {"rule": "IQR, k = 1.5, on MPCE", "threshold": f"MPCE above Rs {f15:,.0f}", "households flagged": r15},
    {"rule": "IQR, k = 3, on MPCE", "threshold": f"MPCE above Rs {f3:,.0f}", "households flagged": r3},
    {"rule": "z-score above 3, on MPCE", "threshold": f"MPCE above Rs {m.mean() + 3 * m.std():,.0f}", "households flagged": int((z.abs() > 3).sum())},
    {"rule": "IQR, k = 1.5, on log MPCE", "threshold": f"log MPCE above {fl:.2f} (Rs {np.exp(fl):,.0f})", "households flagged": rl}]))
assert r15 == KEY["iqr_flags"] and rl == KEY["log_flags"]
fl_ = lo("outliers_flagged.csv")[["hh_id", "state", "district", "sector", "hh_size", "monthly_cons_rs", "head_education", "land_acres", "mpce", "z"]]
T["flagged"] = md_table(fl_)
cm = clean["mpce"]; p1_, p99 = cm.quantile([.01, .99]); w = cm.clip(p1_, p99)
T["winsor"] = md_table(pd.DataFrame({"MPCE (Rs)": ["mean", "SD", "minimum", "maximum"],
                                     "before": [cm.mean(), cm.std(), cm.min(), cm.max()], "after winsorising at 1% and 99%": [w.mean(), w.std(), w.min(), w.max()]}))
SKEW = {"total": clean["monthly_cons_rs"].skew(), "mpce": cm.skew(), "log": clean["log_mpce"].skew()}
T["skew"] = md_table(pd.DataFrame({"variable": ["household consumption (Rs)", "MPCE (Rs)", "log MPCE"],
                                   "skewness": [round(v, 2) for v in SKEW.values()]}))
quint = lo("quintile_table.csv")
T["quintiles"] = md_table(quint)
log = lo("cleaning_log.csv")
T["log"] = md_table(log)
ba = lo("before_after_summary.csv").rename(columns={"Unnamed: 0": "statistic"})
T["before_after"] = md_table(ba)
ext = pd.read_csv(os.path.join(P1, "outputs", "trackC_first_extract.csv"))
T["nfhs_first"] = (f"The extract has {ext.shape[0]} rows (districts) and {ext.shape[1]} columns. The first five rows, four of the columns:\n\n" +
                   md_table(ext[["state", "district", "stunted_pct", "women_10yr_school_pct", "improved_sanitation_pct", "clean_fuel_pct"]].head(5)))

ex = np.array([10, 12, 14, 16, 18.0]); ex2 = np.concatenate([ex, [ex.mean()] * 5])
ANSWERS = f"""### Answers

<details markdown="1"><summary>Show the answers</summary>

1. Accuracy: consumption typed with extra zeros. Completeness: a blank consumption cell. Consistency: "Maharastra" and "Maharashtra". Timeliness: an interview dated 2011 in a 2022–23 survey. Validity: a head aged 210. Uniqueness: the same household entered twice.
2. MCAR: questionnaires lost at random in transit. MAR: urban households refuse more often, and sector is recorded. MNAR: the richest households refuse because their spending is high.
3. The mean stays {ex2.mean():g}. The SD falls from {ex.std(ddof=1):.2f} to {ex2.std(ddof=1):.2f}, because the five new values add count but no spread: variance × (n − 1)/(n + k − 1) = 10 × 4/9 = {10 * 4 / 9:.2f}.
4. IQR = 6,186 − 2,720 = 3,466; fence = 6,186 + 1.5 × 3,466 = Rs {6186 + 1.5 * 3466:,.0f}.
5. Codes such as -99 are below any unit cut-off, so a unit rule would multiply them by 1,000 and create Rs -99,000.
6. 3.6 lakh a year = Rs 3,60,000 ÷ 12 = Rs 30,000 a month.
7. Check the other columns: urban, house type, education, land and assets, number of members, and whether the interviewer noted anything. If they fit, keep it as a genuine extreme, report medians and logs, and show results with and without it. If they do not fit, check the questionnaire; if it cannot be corrected, set it to missing and log it.
8. `df["mpce"] = df["monthly_cons_rs"] / df["hh_size"]`; `df["log_mpce"] = np.log(df["mpce"])`; `df["mpce_quintile"] = pd.qcut(df["mpce"], 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"])`.
9. Four. Five dummies plus the intercept would add up exactly (perfect multicollinearity, the dummy-variable trap); the left-out level is the base category.
10. Downwards: every imputed household sits at the mean, so the spread, and any inequality measure, is too small.
11. No. The file covers only the 341 Phase 1 districts in 21 states and UTs; Uttar Pradesh, Madhya Pradesh, Rajasthan and other Phase 2 states are missing. Each figure is also a survey estimate with sampling error.

</details>
"""

src = open(SRC, encoding="utf-8").read()
md_out = re.sub(r"\{\{T:(\w+)\}\}", lambda mm: T[mm.group(1)], src)
md_out = re.sub(r"\{\{V:(\w+)\}\}", lambda mm: V[mm.group(1)], md_out)
md_out = md_out.replace("{{ANSWERS}}", ANSWERS)
assert "{{" not in md_out, re.findall(r"\{\{.*?\}\}", md_out)
open(OUT_MD, "w", encoding="utf-8").write(md_out)
IMGS = {"imputation_compare": os.path.join(L1, "outputs", "imputation_compare.png"), "outliers_box": os.path.join(L1, "outputs", "outliers_box.png"),
        "before_after_hist": os.path.join(L1, "outputs", "before_after_hist.png"), "trackC_first_look": os.path.join(P1, "outputs", "trackC_first_look.png")}
for k in ("imputation_compare", "outliers_box", "before_after_hist"):
    open(os.path.join(IMG_DIR, k + ".png"), "wb").write(open(IMGS[k], "rb").read())
IMG64 = {k: "data:image/png;base64," + base64.b64encode(open(v, "rb").read()).decode() for k, v in IMGS.items()}

# ---- Notes tab fragment: one station per "## " section
def md2html(text):
    h = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html"])
    h = h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
    return re.sub(r'<img alt="([^"]*)" src="week03_img/(\w+)\.png"\s*/?>', r'<img alt="\1" data-img="\2" style="max-width:100%;height:auto">', h)
body = md_out.split("\n", 1)[1]
parts = re.split(r"(?m)^## ", body)
secs = []
for i, ptxt in enumerate(parts[1:], 1):
    title, rest = ptxt.split("\n", 1)
    secs.append(f'<section class="station wrap notes-sec" id="n{i}" data-min="0"><div class="st-head"><h2>{html.escape(title.strip())}</h2></div><div class="notes-body">{md2html(rest)}</div></section>')
frag = (f'<div class="wrap dayhead"><div class="eyebrow">Week 3 · detailed notes</div><h2>Data cleaning and feature engineering: notes</h2>'
        f'<div class="notes-body">{md2html(parts[0])}</div></div>\n' + "\n".join(secs))
open(OUT_FRAG, "w", encoding="utf-8").write(frag)

# ======================= website =======================
def teach_html(sid, t):
    pts = "".join(f"<li>{p}</li>" for p in t["points"])
    exm = f'<div class="ex"><b>Worked example.</b> {t["example"]}</div>' if t.get("example") else ""
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in t.get("notes", []))
    return (f'<!--teach-start {sid}--><div class="teach">'
            f'<div class="teach-main"><div class="lab-title">Key points</div><ol class="points">{pts}</ol>'
            f'<button class="btn small nextpt" type="button">Next point</button>{exm}</div>'
            f'<aside class="teach-side"><div class="ask"><b>Ask the class</b><p>{t["ask"]}</p>'
            f'<button class="btn small reveal" type="button">Show the answer</button><p class="ans" hidden>{t["answer"]}</p></div>'
            f'<div class="pitfall"><b>Common mistake</b><p>{t["pitfall"]}</p></div>'
            f'<div class="takeaway"><b>Takeaway</b><p>{t["takeaway"]}</p></div></aside>'
            + (f'<details class="tnote"><summary>Teacher notes</summary><ul>{notes}</ul></details>' if notes else "")
            + f'</div><!--teach-end {sid}-->')

PY_KW = r"\b(import|from|as|def|return|for|in|if|else|elif|and|or|not|True|False|None|lambda|with|print)\b"
def hl_py(code):
    out = []
    for mm in re.finditer(r"(#[^\n]*)|(\"[^\"\n]*\"|'[^'\n]*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+)|(.)", code):
        com, s, num, word, ws, other = mm.groups()
        if com: out.append(f'<span class="com">{html.escape(com)}</span>')
        elif s: out.append(f'<span class="str">{html.escape(s)}</span>')
        elif num: out.append(f'<span class="num">{num}</span>')
        elif word: out.append(f'<span class="kw">{word}</span>' if re.fullmatch(PY_KW, word) else word)
        else: out.append(html.escape(ws or other))
    return "".join(out)

def hl_sql(code):
    e = html.escape(code)
    e = re.sub(r"(&#x27;[^&]*?&#x27;)", r'<span class="str">\1</span>', e)
    return re.sub(r"\b(SELECT|FROM|WHERE|GROUP BY|ORDER BY|HAVING|LIMIT|AS|AND|OR|NOT|NULL|IS|LIKE|CASE|WHEN|THEN|END|MAX|AVG|COUNT|ROUND|SUM|DISTINCT|DESC|WITH)\b", r'<span class="kw">\1</span>', e)

STEP_IMG = {10: ["outliers_box"], 11: ["imputation_compare"], 14: ["before_after_hist"]}
def expl_html(text):
    h = markdown.markdown(text, extensions=["tables", "fenced_code"]).replace("<strong>", "<b>").replace("</strong>", "</b>")
    return h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
def step_card(st, img=()):
    imgs = "".join(f'<img data-img="{k}" alt="{k.replace("_", " ")}">' for k in img)
    return (f'<div class="step-card" id="l1-step-{st["n"]}"><div class="sh"><span class="n">Step {st["n"]}</span><h3>{html.escape(st["title"].split(": ", 1)[-1])}</h3></div>'
            f'<pre class="code">{hl_py(st["code"])}</pre><button class="btn small copy" type="button">Copy code</button>'
            f'<details class="expl"><summary>Expected output and explanation</summary><div class="expl-body"><pre class="out">{html.escape(st["out"])}</pre>'
            f'{imgs}{expl_html(st["explain"])}</div></details></div>')

def plan(rows):
    body = "".join(f'<tr data-from="{int(mi.split("–")[0])}"><td>{mi}</td><td>{s}</td><td>{fa}</td><td>{sd}</td></tr>' for mi, s, fa, sd in rows)
    return ('<details class="lessonplan" open><summary class="lab-title">60-minute lesson plan</summary><div class="tbl-wrap"><table class="dt">'
            '<thead><tr><th>Minutes</th><th>Station</th><th>Faculty does</th><th>Students do</th></tr></thead><tbody>' + body + '</tbody></table></div></details>')
PLAN_MON = plan([
    ("00–07", "1 Six dimensions of quality", "Hook: the withheld 2017–18 consumption survey; run Spot the problem", "Race in pairs to find the 10 problems; name each dimension"),
    ("07–15", "2 MCAR, MAR, MNAR", "Run the simulator: none, MCAR, MAR, MNAR", "Predict the bias of the observed mean before each click"),
    ("15–23", "3 Imputation playground", "Mean, median, group median at 30% missing; read the SD", "Explain why the mean bar becomes a spike"),
    ("23–32", "4 Codes and outliers", "Drag k; switch to log; decide HH1004 and HH1048", "Vote: error or genuine? Give evidence"),
    ("32–39", "5 Units, labels, duplicates, types", "Run the five fixes, then the wrong order", "Convert lakh a year to rupees a month"),
    ("39–48", "6 Feature engineering", "Total → MPCE → log MPCE; quintile colours; dummies", "Say why we drop one dummy"),
    ("48–53", "7 Cleaning log", "Replay the real log; swap the codes and units steps", "Name the rule each step follows"),
    ("53–60", "8 Exit ticket", "Show of hands; remind about Quiz 1 and Anaconda", "Five questions"),
])
PLAN_TUE = plan([
    ("00–10", "Quiz 1", "Start the 10-minute clock; invigilate", "Answer 8 questions; Submit"),
    ("10–16", "1 Set up and load", "Check Jupyter opens in the code folder", "Steps 1–2"),
    ("16–21", "2 Inspect", "Ask: which columns should be numbers but are text?", "Step 3; list the problems you see"),
    ("21–29", "3 Duplicates and labels", "Ask a pair to read the hh_id table aloud", "Steps 4–5"),
    ("29–38", "4 Text, codes, units", "Stress the order: codes before units", "Steps 6–8"),
    ("38–46", "5 Impossible values, outliers", "Discuss the two flagged households", "Steps 9–10"),
    ("46–53", "6 Missing values, dates", "Link to Monday's imputation playground", "Steps 11–12"),
    ("53–60", "7 Features, save, compare", "Everyone: Restart and Run All", "Steps 13–14; push to GitHub"),
])
PLAN_WED = plan([
    ("00–05", "1 Brief", "CRISP-DM and the four tracks; show the Track C example briefly", "Read the track cards"),
    ("05–12", "2 Team and track", "Approve teams of 3–4; balance the tracks", "Choose a track; assign lead, data, writer, checker"),
    ("12–27", "3 Business-understanding page", "Visit each team; challenge vague decisions", "Fill every box; write the decision statement"),
    ("27–42", "4 First extract", "Help with code errors; Track C runs SQL in the page", "Run the starter code; record rows, columns, 3 problems"),
    ("42–52", "5 Data dictionary", "Check one dictionary per team", "Describe at least 8 variables; download the CSV"),
    ("52–60", "6 M1 check and commit", "Read the checklist aloud; announce the M1 deadline", "Tick the checklist; push to the repository folder m1/"),
])
def docs(day, lab, text, note):
    base = f"labs/week03/{lab}"
    return (f'<section class="wrap labdocs" id="{day}-docs"><div class="lab"><div class="lab-title">Manual and report</div><p>{text}</p><div class="row">'
            f'<a class="btn primary" href="{base}/manual_SSE.pdf" target="_blank" rel="noopener">{"Lab manual" if day == "tue" else "Studio guide"} (PDF)</a>'
            f'<a class="btn" href="{base}/report_SSE.pdf" target="_blank" rel="noopener">{"Lab report" if day == "tue" else "Worked M1 example"} with real outputs (PDF)</a></div>'
            f'<p class="note">{note}</p></div></section>')
DOCS_TUE = docs("tue", "l1_cleaning_household_survey",
    "The <b>manual</b> has the aim, installation, background, the 14 steps with code, and 20 checkpoint questions. The <b>report</b> has the real output of every step, the charts, the answers and common errors.",
    "Files for the lab: <code>data/household_survey_messy.csv</code> (or regenerate it with <code>data/make_messy_survey.py</code>), <code>code/lab_l1_clean_survey.py</code> and <code>code/lab_l1_clean_survey.ipynb</code>.")
DOCS_WED = docs("wed", "p1_business_understanding",
    "The <b>studio guide</b> has the minute plan, roles, the four tracks, the CRISP-DM template, the data-dictionary template, starter code for each track, the M1 checklist and the rubric. The <b>worked example</b> is a complete M1 for Track C with the real NFHS-5 extract and data dictionary, plus notes for Tracks A, B and D.",
    "Starter code: <code>code/track_a_german_credit_first_look.py</code>, <code>track_b_online_retail_first_look.py</code>, <code>track_c_nfhs_first_extract.py</code>, <code>track_d_polish_bankruptcy_first_look.py</code>.")

TRACK_CODE = ""
for lab, title, cells in [("C", "Track C · NFHS-5 districts: SQL extract (Python and SQLite)", [1, 3]), ("A", "Track A · German Credit: load and first checks", [1, 2]),
                          ("B", "Track B · Online Retail II: load and first checks", [1, 2, 3]), ("D", "Track D · Polish bankruptcy: load and first checks", [1, 2])]:
    inner = "".join(f'<div class="tcode"><pre class="code">{hl_py(s["code"])}</pre><pre class="out">{html.escape(s["out"])}</pre></div>' for s in STEPS["steps"][lab] if s["n"] in cells)
    TRACK_CODE += f'<details class="expl"><summary>{title}: code and expected output</summary><div class="expl-body">{inner}</div></details>'

# ---- data for the page's scripts
nf = pd.read_csv(NFHS)
nf["num"] = nf["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
IND = [73, 74, 76, 81, 15, 14, 16, 7, 9, 10, 12, 42, 49, 39, 4]
dists = nf.drop_duplicates(["State", "District"])[["State", "State-Code", "District"]].values.tolist()
NF = {"d": dists, "ind": {}, "v5": {}, "v4": {}, "n5": {}}
for k in IND:
    s = nf[nf["num"] == k].set_index(["State", "District"]).loc[[(d[0], d[2]) for d in dists]]
    NF["ind"][str(k)] = s["Indicator"].iloc[0]
    NF["v5"][str(k)] = [None if pd.isna(v) else float(v) for v in s["NFHS-5"]]
    NF["v4"][str(k)] = [None if pd.isna(v) else float(v) for v in s["NFHS-4"]]
    NF["n5"][str(k)] = "".join("1" if str(x).startswith("Based") else "2" if str(x).startswith("Percentage") else "0" for x in s["NFHS-5-note"])
PIVOT = next(s for s in STEPS["steps"]["C"] if s["n"] == 3)["out"].split("\nExtract:")[0].strip()      # the SQL exactly as the script printed and ran it
NFQ = [
    {"t": "1 Pivot: one row per district", "sql": PIVOT},
    {"t": "2 Top 10 for stunting", "sql": "SELECT state, district,\n  MAX(CASE WHEN indicator LIKE '73. %' THEN nfhs5 END) AS stunted_pct,\n  MAX(CASE WHEN indicator LIKE '15. %' THEN nfhs5 END) AS women_10yr_school_pct,\n  MAX(CASE WHEN indicator LIKE '9. %' THEN nfhs5 END) AS improved_sanitation_pct\nFROM nfhs_long\nGROUP BY state, district\nORDER BY stunted_pct DESC\nLIMIT 10;"},
    {"t": "3 Stunting by state", "sql": "SELECT state, COUNT(*) AS districts,\n  ROUND(AVG(nfhs5), 1) AS mean_stunted,\n  MAX(nfhs5) AS max_stunted\nFROM nfhs_long\nWHERE indicator LIKE '73. %'\nGROUP BY state\nORDER BY mean_stunted DESC;"},
    {"t": "4 Caution and missing by indicator", "sql": "SELECT indicator,\n  SUM(note5 LIKE 'Based on 25-49%') AS caution_25_49,\n  SUM(nfhs5 IS NULL) AS missing\nFROM nfhs_long\nGROUP BY indicator\nORDER BY caution_25_49 DESC;"},
    {"t": "5 District names in two states", "sql": "SELECT district, COUNT(DISTINCT state) AS states\nFROM nfhs_long\nGROUP BY district\nHAVING COUNT(DISTINCT state) > 1;"},
    {"t": "6 Change since NFHS-4", "sql": "SELECT state, district, nfhs4, nfhs5,\n  ROUND(nfhs5 - nfhs4, 1) AS change_pp\nFROM nfhs_long\nWHERE indicator LIKE '73. %' AND nfhs4 IS NOT NULL\nORDER BY change_pp\nLIMIT 10;"},
]
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE nfhs_long(state TEXT, state_code TEXT, district TEXT, indicator TEXT, nfhs5 REAL, nfhs4 REAL, note5 TEXT)")
NOTE = [None, "Based on 25-49 unweighted cases", "Percentage not shown; based on fewer than 25 unweighted cases"]
con.executemany("INSERT INTO nfhs_long VALUES (?,?,?,?,?,?,?)", [(d[0], d[1], d[2], NF["ind"][k], NF["v5"][k][i], NF["v4"][k][i], NOTE[int(NF["n5"][k][i])])
                                                               for i, d in enumerate(dists) for k in NF["ind"]])
for q in NFQ:
    cur = con.execute(q["sql"]); r = cur.fetchall(); first = r[0]
    q["expect"] = f"Expect {len(r)} rows and {len(cur.description)} columns; the first row starts {first[0]}, {first[1]}."
check = pd.read_sql(PIVOT, con)
assert np.allclose(check["stunted_pct"].to_numpy(float), ext["stunted_pct"].to_numpy(float), equal_nan=True)

hh = {"cons": [round(float(v), 1) for v in clean["monthly_cons_rs"]], "size": clean["hh_size"].astype(int).tolist(),
      "q": clean["mpce_quintile"].map({"Q1 poorest": 0, "Q2": 1, "Q3": 2, "Q4": 3, "Q5 richest": 4}).astype(int).tolist(),
      "edu": clean["head_education"].tolist()}
mp = [{"id": r.hh_id, "v": round(r.monthly_cons_rs / r.hh_size, 2), "sector": r.sector, "land": None if pd.isna(r.land_acres) else r.land_acres,
       "edu": r.head_education, "size": int(r.hh_size), "cons": r.monthly_cons_rs} for r in o.itertuples()]
rows_after, cur_rows = [], KEY["rows_raw"]
for r in log.itertuples():
    if r.column == "all": cur_rows -= r.rows_affected
    rows_after.append(cur_rows)
LOGJ = log.assign(rows_after=rows_after).to_dict("records")
code_ids = raw.loc[raw["monthly_cons_rs"].astype(str).str.strip() == "-99", "hh_id"].unique()
wrong = clean["monthly_cons_rs"].where(~clean["hh_id"].isin(code_ids), -99000.0)
SWAP = {"n": int(len(code_ids)), "clean_mean": clean["monthly_cons_rs"].mean(), "wrong_mean": wrong.mean()}
TRACKS = [
    {"k": "A", "name": "Credit risk", "data": "UCI German Credit · 1,000 applicants", "unit": "loan applicant",
     "decision": "which applicants a bank should approve, when approving a bad borrower costs 5 times as much as rejecting a good one.", "note": "700 good, 300 bad; amounts in Deutsche Mark (1994)."},
    {"k": "B", "name": "Retail", "data": "UCI Online Retail II · about 1.07 million invoice lines", "unit": "customer or invoice",
     "decision": "which customers a retention campaign should target before the Christmas season.", "note": "One UK online gift retailer, Dec 2009 to Dec 2011; a quarter of lines have no customer ID."},
    {"k": "C", "name": "District development", "data": "NFHS-5 · 341 Phase 1 districts · 104 indicators", "unit": "district",
     "decision": "which 30 districts a nutrition programme should prioritise, and which conditions go with child stunting.", "note": "Phase 1 only: 21 states and UTs; Uttar Pradesh, Madhya Pradesh, Rajasthan and others are not covered."},
    {"k": "D", "name": "Firm distress", "data": "UCI Polish bankruptcy · 43,405 firm-years · 64 ratios", "unit": "firm-year",
     "decision": "which corporate borrowers a bank should put on an early-warning watch list.", "note": "Only 4–7% bankrupt: accuracy is a misleading measure."},
]
BU = [
    {"k": "decision", "label": "1. Decision statement", "hint": "who must decide what, choosing between which options, by when",
     "ex": "A national nutrition programme team must choose 30 of the 341 NFHS-5 Phase 1 districts for an intensive two-year child-nutrition drive before the next budget cycle, and wants evidence on which districts have the worst child nutrition and which conditions go with it."},
    {"k": "background", "label": "2.1 Background", "hint": "why the decision matters, with one number",
     "ex": "Stunting (low height for age) reflects long-term under-nutrition and is linked to lower schooling and earnings. Across the 341 Phase 1 districts it ranges from 15.5% to 59.0% of children under five (median 33.8%)."},
    {"k": "objectives", "label": "2.2 Business objectives", "hint": "2–3 things the decision maker wants",
     "ex": "Direct the drive to districts with the worst child under-nutrition; know which conditions to work on alongside food; explain the choice to state governments."},
    {"k": "bsuccess", "label": "2.3 Business success criteria", "hint": "how the decision maker judges success, measurably",
     "ex": "A list of 30 districts with a one-line reason each; every district is in the top quarter on stunting, wasting or underweight; the list can be reproduced from code."},
    {"k": "resources", "label": "3.1 Resources", "hint": "data, people, tools, time",
     "ex": "NFHS-5 Phase 1 file, 35,464 rows (341 districts × 104 indicators), with NFHS-4 values where they exist; 4 students for 12 weeks; Python, SQLite, scikit-learn."},
    {"k": "constraints", "label": "3.2 Requirements, assumptions, constraints", "hint": "licence, coverage, data limits",
     "ex": "CC BY 4.0: credit IIPS/MoHFW and Pratap Vardhan. Phase 1 only, so not a ranking of India. Values are survey estimates; some rest on 25–49 cases."},
    {"k": "risks", "label": "3.3 Risks and contingencies", "hint": "what could go wrong, and plan B",
     "ex": "Small-sample estimates (flag them); reading correlation as cause (call them associated conditions); ecological fallacy (stay at district level); stigmatising districts (present as priority for support)."},
    {"k": "terms", "label": "3.4 Terminology", "hint": "4–6 terms explained",
     "ex": "Stunting, wasting, underweight, anaemia, Phase 1 district, unweighted cases."},
    {"k": "costs", "label": "3.5 Costs and benefits", "hint": "cost of a wrong decision, gain from a good one",
     "ex": "Missing a high-need district leaves children at risk for two more years, and stunting after age two is largely permanent; a wrong pick wastes a slot."},
    {"k": "ethics", "label": "3.6 Ethics and privacy", "hint": "personal data? who could be harmed?",
     "ex": "District aggregates only: no personal data. Risks are misreading uncertain estimates and stigmatising districts."},
    {"k": "dmgoal", "label": "4.1 Data-mining goals", "hint": "task type and target",
     "ex": "Regression of stunted_pct on district conditions (M3), explanation with SHAP (M4), clustering of district profiles (M5), a dashboard (M2)."},
    {"k": "dmsuccess", "label": "4.2 Data-mining success criteria", "hint": "a number to beat",
     "ex": "Cross-validated mean absolute error at least 20% below a baseline that predicts each district's state average."},
    {"k": "plan", "label": "5. Project plan", "hint": "milestones, owners, the next three tasks",
     "ex": "M1 week 3, P2 cleaning week 4, M2 dashboard week 5, M3 models week 8, M4 evaluation week 11, M5 clusters week 12, M6 forecast week 13, M7 release week 15. Next: flag 'not shown' values; decide on the 8 districts missing full vaccination; check district names."},
    {"k": "extract", "label": "6. First extract", "hint": "the code, the size, three quality problems",
     "ex": "SQL pivot of nfhs_long: 341 rows × 18 columns. Problems: full vaccination missing in 8 districts and based on 25–49 cases in 140; 'Aurangabad' in two states; NFHS-4 stunting missing for 79 districts."},
]
M1CHECK = ["Team of 3–4 with roles written down; track chosen", "Decision statement: decision maker, choice, time",
           "All CRISP-DM headings filled, including risks and ethics", "Data-mining goal names the task type and the target",
           "At least one measurable data-mining success criterion (a baseline to beat)", "First extract: code runs from a clean start; rows and columns reported",
           "Three data-quality problems found, each with a planned fix", "Data dictionary: at least 8 variables with units and missing counts",
           "Data source and licence cited; coverage limits stated", "Everything pushed to the team repository, folder m1/"]
RUBRIC = {"cols": ["criterion", "3 · Strong", "2 · Adequate", "1 · Weak"], "rows": [
    {"criterion": "Decision statement", "3 · Strong": "Decision maker, choice and time; answerable with the data", "2 · Adequate": "A decision, vague on who or when", "1 · Weak": "A topic, not a decision"},
    {"criterion": "Objectives and success", "3 · Strong": "Tied to the decision; measurable", "2 · Adequate": "Present; not measurable", "1 · Weak": "Missing or generic"},
    {"criterion": "Situation assessment", "3 · Strong": "Resources, coverage, risks with plan B, ethics, all specific", "2 · Adequate": "Most headings, some generic", "1 · Weak": "Several headings missing"},
    {"criterion": "Data-mining goal", "3 · Strong": "Task and target fit the decision; baseline to beat", "2 · Adequate": "Task given; no measurable criterion", "1 · Weak": "Missing or does not fit"},
    {"criterion": "First extract", "3 · Strong": "Code runs; size reported; 3 real problems with fixes", "2 · Adequate": "Code runs; problems vague", "1 · Weak": "No working extract"},
    {"criterion": "Data dictionary", "3 · Strong": "8+ variables with units, ranges, missing counts, sources", "2 · Adequate": "Fewer than 8, or units missing", "1 · Weak": "Missing"}]}
W3 = {"mpce": mp, "hh": hh, "skew": SKEW, "quint": {"cols": list(quint.columns), "rows": quint.round(2).to_dict("records")},
      "log": LOGJ, "rows_raw": KEY["rows_raw"], "rows_clean": KEY["rows_clean"], "swap": SWAP, "tracks": TRACKS, "bu": BU,
      "nf": NF, "nfq": NFQ, "m1check": M1CHECK, "rubric": RUBRIC, "img": IMG64}

def safe_js(obj):
    return json.dumps(obj, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, "item") else str(x)).replace("</", "<\\/")

# ---- assemble the page
C = os.path.join(HERE, "content")
css = open(os.path.join(C, "week03_base.css"), encoding="utf-8").read() + open(os.path.join(C, "week03_extra.css"), encoding="utf-8").read()
page = open(os.path.join(C, "week03_body.html"), encoding="utf-8").read()
page = page.replace("<!--plan:mon-->", PLAN_MON).replace("<!--plan:tue-->", PLAN_TUE).replace("<!--plan:wed-->", PLAN_WED)
page = page.replace("<!--docs:tue-->", DOCS_TUE).replace("<!--docs:wed-->", DOCS_WED)
steps = {s["n"]: s for s in STEPS["steps"]["L1"]}
page = re.sub(r'<div class="lab" data-l1steps="([\d,]+)"></div>',
              lambda mm: '<div class="lab">' + "".join(step_card(steps[int(i)], STEP_IMG.get(int(i), ())) for i in mm.group(1).split(",")) + "</div>", page)
page = page.replace('<div id="trackCode"></div>', f'<div id="trackCode" style="display:grid;gap:8px">{TRACK_CODE}</div>')
for sid, t in TEACH.items():
    mm = re.search(rf'<section class="station wrap" id="{sid}"[^>]*>', page)
    assert mm, sid
    sec_end = page.index("</section>", mm.end())
    lab = page.find('<div class="lab', mm.end())
    pos = lab if 0 <= lab < sec_end else sec_end
    page = page[:pos] + teach_html(sid, t) + "\n  " + page[pos:]
page = page.replace("<!--notes-day-->", f'<!--notes-start--><div class="day" data-day="notes" id="notes" hidden>\n{frag}\n</div><!--notes-end-->')
app = open(os.path.join(C, "week03_app.js"), encoding="utf-8").read()
app = app.replace("(function(){\n\"use strict\";", "(function(){\n\"use strict\";\nconst W3 = " + safe_js(W3) + ";\n"
                  "document.querySelectorAll(\"img[data-img]\").forEach(i=>{ if (W3.img[i.dataset.img]) i.src = W3.img[i.dataset.img]; });", 1)
HEAD = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<title>Clean Before You Mine</title>\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap">\n')
out = HEAD + "<style>\n" + css + "</style>\n</head>\n<body>\n" + page + "\n<script>\n" + app + "</script>\n</body></html>\n"
open(PAGE, "w", encoding="utf-8").write(out)
print("notes:", OUT_MD, "| sections:", len(secs), "| page:", PAGE, f"{len(out)/1024:.0f} KB")
print("SD check: observed", round(s_obs), "predicted", round(s_pred), "measured", round(s_meas), "| swap", SWAP)
