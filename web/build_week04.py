"""Build Week 4: notes (Markdown + Notes tab) and the website web/week04_eda_dashboards.html. Safe to re-run.

Run the labs and the notes figures first (they produce every number used here) with the course venv, then this file
with the system Python (it needs pandas and markdown):
    d:\\LEctures\\Book\\.venv\\Scripts\\python.exe labs/week04/build_week04_labs.py
    d:\\LEctures\\Book\\.venv\\Scripts\\python.exe notes/week04_figures.py
    python web/build_week04.py
Every number, table and chart in the notes and on the page comes from those outputs or from code in this file."""
import base64, html, json, os, re, sys
import numpy as np
import pandas as pd
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "content"))
from week04_teaching import TEACH

L1 = os.path.join(ROOT, "labs", "week04", "l1_eda_nfhs_dashboard")
P2 = os.path.join(ROOT, "labs", "week04", "p2_data_preparation")
PAGE = os.path.join(HERE, "week04_eda_dashboards.html")
SRC = os.path.join(ROOT, "notes", "week04_notes.src.md")
OUT_MD = os.path.join(ROOT, "notes", "week04_notes.md")
OUT_FRAG = os.path.join(ROOT, "notes", "week04_notes.fragment.html")
IMG_DIR = os.path.join(ROOT, "notes", "week04_img")

STEPS = json.load(open(os.path.join(ROOT, "labs", "week04", "web_steps.json"), encoding="utf-8"))
KEY = STEPS["key"]
FIG = json.load(open(os.path.join(IMG_DIR, "figures.json"), encoding="utf-8"))
lo1 = lambda n: pd.read_csv(os.path.join(L1, "outputs", n))
lo2 = lambda n: pd.read_csv(os.path.join(P2, "outputs", n))


def md_table(df, index=False):
    df = df.reset_index() if index else df
    def f(v):
        if isinstance(v, (float, np.floating)):
            if pd.isna(v): return ""
            return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:g}"
        if isinstance(v, (int, np.integer)):
            return f"{v:,}"
        return str(v).replace("|", "/")
    return ("| " + " | ".join(map(str, df.columns)) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n" +
            "".join("| " + " | ".join(f(v) for v in r) + " |\n" for r in df.itertuples(index=False)))


# ======================= notes =======================
V = {k: (f"{v:,}" if isinstance(v, int) else str(v)) for k, v in KEY.items()}
tr = FIG["trunc"]
V.update(trunc_base=str(tr["base"]), trunc_bihar=str(tr["states"]["Bihar"]), trunc_kerala=str(tr["states"]["Kerala"]),
         trunc_drawn=str(tr["drawn_ratio"]), trunc_true=str(tr["true_ratio"]))
T = {}
summ = lo1("summary_statistics.csv").rename(columns={"Unnamed: 0": "indicator"})
T["summary"] = md_table(summ)
T["anscombe"] = md_table(pd.DataFrame(FIG["anscombe"]))
sp = pd.DataFrame(FIG["simpson"]["rows"])
sp_tot = sp.assign(pay=sp.workers * sp.wage).groupby("state").agg(workers=("workers", "sum"), pay=("pay", "sum"))
sp_tot["wage"] = (sp_tot["pay"] / sp_tot["workers"]).round(0).astype(int)
T["simpson"] = md_table(pd.concat([sp.rename(columns={"wage": "average daily wage (Rs)"}),
                                   sp_tot.reset_index()[["state", "workers", "wage"]].assign(group="all workers").rename(columns={"wage": "average daily wage (Rs)"})])
                        [["state", "group", "workers", "average daily wage (Rs)"]])
within = lo1("within_state_correlations.csv")
within = pd.concat([within.rename(columns={"r_school_stunting": "r (schooling, stunting)"}),
                    pd.DataFrame([{"state": "All 341 districts", "districts": KEY["n_dist"], "r (schooling, stunting)": KEY["r"]},
                                  {"state": "Between the 21 state averages", "districts": 21, "r (schooling, stunting)": KEY["r_between"]},
                                  {"state": "Within states (state means removed)", "districts": KEY["n_dist"], "r (schooling, stunting)": KEY["r_within"]}])])
T["within"] = md_table(within)
blog = lo2("trackB_cleaning_log.csv")
T["retail_log"] = md_table(blog[["step", "problem", "rows_before", "rows_removed", "rows_after", "value_removed_gbp"]])

ANSWERS = f"""### Answers

<details markdown="1"><summary>Show the answers</summary>

1. Understand (stunting runs from {KEY['min']}% to {KEY['max']}%), check (13 out-of-pocket values rest on 25–49 cases; one is not shown), find (more schooled women goes with less stunting, r = {KEY['r']}), question (why do all five most expensive districts for deliveries lie in Manipur?).
2. Yes: the mean is above the median, so it is right-skewed (a long tail of high values). Try a log scale.
3. The smoothing spreads each value into a bell shape, so the curve can show districts below the smallest real value, even below 0%, where none exist.
4. Correct: "Districts where more women have 10+ years of schooling tend to have less child stunting." Incorrect: "Schooling women reduces stunting by 3 points per 10 points."
5. Household income (or state, sanitation, health services): richer districts have both more schooled women and better-fed children, so the two move together even if schooling itself had no effect.
6. The same means of x and y, variances, correlation (0.816) and regression line (y = 3 + 0.5x). Summary statistics can hide very different patterns: always plot.
7. State A: (800 × 400 + 200 × 1,000) / 1,000 = Rs 520. State B: (300 × 380 + 700 × 950) / 1,000 = Rs 779. B has 70% graduates against A's 20%, and graduates earn more everywhere, so B's average is higher although A pays more in each group.
8. (a) Line chart. (b) Sorted bar chart (or a stacked bar); not a 3-D pie. (c) Scatter plot. (d) Box plots by state, or a sorted bar of state means with the number of districts.
9. Drawn lengths: {tr['states']['Bihar']} − 20 = {tr['states']['Bihar'] - 20:.1f} and {tr['states']['Kerala']} − 20 = {tr['states']['Kerala'] - 20:.1f}, so Bihar's bar is {tr['drawn_ratio']} times as long. The real ratio is {tr['true_ratio']}.
10. One decision; KPI tiles first; layout in reading order; colour for meaning; few elements (4–6); source and coverage on the page. Ten charts break "few elements" and usually "one decision".
11. For example: "Bihar has {KEY['n40_first']} of the {KEY['n40']} Phase 1 districts where 40% or more of children are stunted."
12. Cancellations are returns, not sales, but they show which customers return goods, which matters for retention. Clean revenue (GBP {KEY['b_rev_sales']} million) is higher than the raw net value (GBP {KEY['b_rev_raw']} million) because the removed cancellations (GBP {KEY['b_v5']:,}) and bad-debt adjustments (GBP {KEY['b_v7']:,}) were negative.

</details>
"""
src = open(SRC, encoding="utf-8").read()
md_out = re.sub(r"\{\{T:(\w+)\}\}", lambda mm: T[mm.group(1)], src)
md_out = re.sub(r"\{\{V:(\w+)\}\}", lambda mm: V[mm.group(1)], md_out)
md_out = md_out.replace("{{ANSWERS}}", ANSWERS)
assert "{{" not in md_out, re.findall(r"\{\{.*?\}\}", md_out)
open(OUT_MD, "w", encoding="utf-8").write(md_out)

IMGS = {k: os.path.join(IMG_DIR, k + ".png") for k in ("anscombe", "simpson", "truncated_axis")}
IMGS.update({k: os.path.join(L1, "outputs", k + ".png") for k in ("chart1_stunting_distribution", "chart2_oop_log_scale", "chart3_scatter_school_stunting",
                                                                   "chart4_correlation_heatmap", "chart5_stunting_by_state", "dashboard_nfhs5_stunting")})
IMGS.update({k: os.path.join(P2, "outputs", k + ".png") for k in ("trackB_rows_by_step", "trackB_monthly_revenue_clean")})
IMG64 = {k: "data:image/png;base64," + base64.b64encode(open(v, "rb").read()).decode() for k, v in IMGS.items()}

def md2html(text):
    h = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html"])
    h = h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
    return re.sub(r'<img alt="([^"]*)" src="week04_img/(\w+)\.png"\s*/?>', r'<img alt="\1" data-img="\2" style="max-width:100%;height:auto">', h)
body = md_out.split("\n", 1)[1]
parts = re.split(r"(?m)^## ", body)
secs = []
for i, ptxt in enumerate(parts[1:], 1):
    title, rest = ptxt.split("\n", 1)
    secs.append(f'<section class="station wrap notes-sec" id="n{i}" data-min="0"><div class="st-head"><h2>{html.escape(title.strip())}</h2></div><div class="notes-body">{md2html(rest)}</div></section>')
frag = (f'<div class="wrap dayhead"><div class="eyebrow">Week 4 · detailed notes</div><h2>Exploratory data analysis and data storytelling: notes</h2>'
        f'<div class="notes-body">{md2html(parts[0])}</div></div>\n' + "\n".join(secs))
open(OUT_FRAG, "w", encoding="utf-8").write(frag)

# ======================= website =======================
def bul(v, tag="p", cls=""):
    """A list of sentences becomes a bullet list (Monday: every sentence a bullet); a string stays a paragraph."""
    c = f' class="{cls}"' if cls else ""
    if isinstance(v, (list, tuple)):
        return f'<ul class="bul{(" " + cls) if cls else ""}"' + (" hidden" if "ans" in cls.split() else "") + ">" + "".join(f"<li>{x}</li>" for x in v) + "</ul>"
    return f"<{tag}{c}" + (" hidden" if "ans" in cls.split() else "") + f">{v}</{tag}>"

def teach_html(sid, t):
    if re.fullmatch(r"s\d", sid):   # Monday theory: every sentence is a bullet
        t = {k: ([v] if isinstance(v, str) and k in ("example", "ask", "answer", "pitfall", "takeaway") else v) for k, v in t.items()}
    pts ="".join(f"<li>{p}</li>" for p in t["points"])
    ex = t.get("example")
    exm = (f'<div class="ex"><b>Worked example.</b>{bul(ex)}</div>' if isinstance(ex, list)
           else f'<div class="ex"><b>Worked example.</b> {ex}</div>' if ex else "")
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in t.get("notes", []))
    return (f'<!--teach-start {sid}--><div class="teach">'
            f'<div class="teach-main"><div class="lab-title">Key points</div><ol class="points">{pts}</ol>'
            f'<button class="btn small nextpt" type="button">Next point</button>{exm}</div>'
            f'<aside class="teach-side"><div class="ask"><b>Ask the class</b>{bul(t["ask"])}'
            f'<button class="btn small reveal" type="button">Show the answer</button>{bul(t["answer"], cls="ans")}</div>'
            f'<div class="pitfall"><b>Common mistake</b>{bul(t["pitfall"])}</div>'
            f'<div class="takeaway"><b>Takeaway</b>{bul(t["takeaway"])}</div></aside>'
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

def expl_html(text):
    h = markdown.markdown(text, extensions=["tables", "fenced_code"]).replace("<strong>", "<b>").replace("</strong>", "</b>")
    return h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
def step_card(lab, st, img=()):
    imgs = "".join(f'<img data-img="{k}" alt="{k.replace("_", " ")}">' for k in img)
    return (f'<div class="step-card" id="{lab.lower()}-step-{st["n"]}"><div class="sh"><span class="n">Step {st["n"]}</span><h3>{html.escape(st["title"].split(": ", 1)[-1])}</h3></div>'
            f'<pre class="code">{hl_py(st["code"])}</pre><button class="btn small copy" type="button">Copy code</button>'
            f'<details class="expl"><summary>Expected output and explanation</summary><div class="expl-body"><pre class="out">{html.escape(st["out"])}</pre>'
            f'{imgs}{expl_html(st["explain"])}</div></details></div>')

def plan(rows):
    body = "".join(f'<tr data-from="{int(mi.split("–")[0])}"><td>{mi}</td><td>{s}</td><td>{fa}</td><td>{sd}</td></tr>' for mi, s, fa, sd in rows)
    return ('<details class="lessonplan" open><summary class="lab-title">60-minute lesson plan</summary><div class="tbl-wrap"><table class="dt">'
            '<thead><tr><th>Minutes</th><th>Station</th><th>Faculty does</th><th>Students do</th></tr></thead><tbody>' + body + '</tbody></table></div></details>')
PLAN_MON = plan([
    ("00–05", "1 What EDA is for", "Hook with the hero chart; play the workflow on NFHS-5", "Say what one row is; name the four aims"),
    ("05–13", "2 Distributions", "Stunting with 5 and 40 bins; box plot; out-of-pocket spending on a log scale", "Read Q1, median, Q3; predict mean vs median"),
    ("13–21", "3 Relationships", "Play Anscombe; pause on IV; correlation vs causation", "Say which data set suits a straight line"),
    ("21–30", "4 Groups and Simpson", "Toggle all workers → by education → worker mix; show the real check", "Explain the reversal in one sentence"),
    ("30–36", "5 Chart choice", "Run the chooser as a show of hands", "Pick a chart for each question"),
    ("36–43", "6 Misleading charts", "Truncated axis, dual axes, 3-D pie; fix each", "Estimate the drawn ratio before the fix"),
    ("43–51", "7 Dashboards", "A volunteer builds a layout; the class calls out failed rules", "Write a decision title; check six rules"),
    ("51–56", "8 Storytelling", "Switch audiences; pick the so-what title", "Rewrite a descriptive title as a so-what"),
    ("56–60", "9 Exit ticket", "Show of hands; remind about seaborn", "Five questions"),
])
PLAN_TUE = plan([
    ("00–10", "1 Set up, load, reshape", "Check Jupyter opens in the code folder; stress Phase 1 coverage", "Steps 1–3"),
    ("10–20", "2 One variable", "Ask: which variable has mean far above median?", "Steps 4–6; open charts 1 and 2"),
    ("20–28", "3 Two variables", "Stop at the heatmap: predictors correlate with each other", "Steps 7–8; try the browser scatter"),
    ("28–36", "4 Groups", "Point at the small states; then the within-state check", "Steps 9–10"),
    ("36–40", "5 Findings", "Read one finding aloud; check for causal words", "Step 11"),
    ("40–55", "6 Dashboard", "Walk the room; fix cut-off labels", "Step 12; open the PNG"),
    ("55–60", "7 Export, Calc, push", "Show the Calc steps; Streamlit optional", "Step 13; Restart and Run All; push"),
])
PLAN_WED = plan([
    ("00–05", "1 Brief", "Data preparation in CRISP-DM; the three rules", "Open M1 and the track card"),
    ("05–13", "2 What to clean", "Visit each team: 'what is your rule and why?'", "List problems and rules for your track"),
    ("13–23", "3 Worked example", "Play the Track B cleaning; pause at Steps 4 and 9", "Note the pattern: profile, fix, log, check"),
    ("23–43", "4 Clean your data", "Help with code; Track C and D first", "Run starter code; add steps; log each"),
    ("43–51", "5 Cleaning log", "Check that each log reconciles", "Fill the log; download the CSV"),
    ("51–60", "6 Checks and commit", "Read the checks aloud; announce M2", "Run checks; tick the list; push to p2/"),
])
def docs(day, lab, text, note):
    base = f"labs/week04/{lab}"
    return (f'<section class="wrap labdocs" id="{day}-docs"><div class="lab"><div class="lab-title">Manual and report</div><p>{text}</p><div class="row">'
            f'<a class="btn primary" href="{base}/manual_SSE.pdf" target="_blank" rel="noopener">{"Lab manual" if day == "tue" else "Studio guide"} (PDF)</a>'
            f'<a class="btn" href="{base}/report_SSE.pdf" target="_blank" rel="noopener">{"Lab report" if day == "tue" else "Worked example: Online Retail II"} with real outputs (PDF)</a></div>'
            f'<p class="note">{note}</p></div></section>')
DOCS_TUE = docs("tue", "l1_eda_nfhs_dashboard",
    "The <b>manual</b> has the aim, installation, background, the data description, 13 steps with code, 15 checkpoint questions and the LibreOffice Calc steps. The <b>report</b> has the real output of every step, all charts and the dashboard, the answers and common errors.",
    "Files: <code>data/nfhs5_districts_long.csv</code> and its <code>nfhs5_SOURCE.md</code>; <code>code/lab_l1_eda_dashboard.py</code> and <code>.ipynb</code>; <code>code/optional_streamlit_dashboard.py</code> (not run here).")
DOCS_WED = docs("wed", "p2_data_preparation",
    "The <b>studio guide</b> has the minute plan, what to clean for each track, the cleaning-log template, the nine checks, starter code, the checklist and the rubric. The <b>worked example</b> is the full real cleaning of Online Retail II with before-and-after counts, plus notes with real counts for Tracks A, C and D.",
    "Code: <code>track_b_clean_online_retail.py</code> (and <code>.ipynb</code>), <code>track_a_german_credit_prep.py</code>, <code>track_c_nfhs_prep.py</code>, <code>track_d_polish_bankruptcy_prep.py</code>. The Track B code caches the 45 MB workbook as a 16 MB compressed CSV.")

L1S = {s["n"]: s for s in STEPS["steps"]["L1"]}
STEP_IMG = {5: ["chart1_stunting_distribution"], 6: ["chart2_oop_log_scale"], 7: ["chart3_scatter_school_stunting"], 8: ["chart4_correlation_heatmap"],
            9: ["chart5_stunting_by_state"], 12: ["dashboard_nfhs5_stunting"]}
BS = STEPS["steps"]["B"]
B_HTML = ('<details class="expl"><summary>Track B code, step by step, with the real output (Steps 1–11)</summary><div class="expl-body">'
          + "".join(step_card("B", s, ["trackB_rows_by_step", "trackB_monthly_revenue_clean"] if s["n"] == 11 else ()) for s in BS) + "</div></details>")
TRACK_CODE = ""
for lab, title in [("B", "Track B · Online Retail II: the first two steps (full script in Station 3)"), ("A", "Track A · German Credit: data-preparation checks"),
                   ("C", "Track C · NFHS-5 districts: notes, missing values, pivot with flags"), ("D", "Track D · Polish bankruptcy: missing values, duplicates, extreme ratios")]:
    sts = [s for s in STEPS["steps"][lab] if (s["n"] in (1, 2) if lab == "B" else True)]
    inner = "".join(f'<div class="tcode"><pre class="code">{hl_py(s["code"])}</pre><pre class="out">{html.escape(s["out"])}</pre>{expl_html(s["explain"]) if s["explain"] else ""}</div>' for s in sts)
    TRACK_CODE += f'<details class="expl"><summary>{title}: code and expected output</summary><div class="expl-body">{inner}</div></details>'

# ---- data for the page's scripts
wide = lo1("districts_wide_for_calc.csv")
SHORT = {"Andaman and Nicobar Island": "Andaman & Nicobar", "Dadra & Nagar Haveli and Daman & Diu": "DNH & Daman Diu", "Jammu and Kashmir": "Jammu & Kashmir"}
COLS = ["stunted_pct", "women_school10_pct", "clean_fuel_pct", "sanitation_pct", "child_anaemia_pct", "oop_delivery_rs"]
LABEL = {"stunted_pct": "Children under 5 who are stunted (%)", "women_school10_pct": "Women with 10+ years of schooling (%)",
         "clean_fuel_pct": "Households using clean fuel for cooking (%)", "sanitation_pct": "Population with improved sanitation (%)",
         "child_anaemia_pct": "Children 6–59 months who are anaemic (%)", "oop_delivery_rs": "Out-of-pocket spending per delivery, public facility (Rs)"}
UNIT = {c: "% of children under 5" for c in COLS}
UNIT.update(women_school10_pct="% of women", clean_fuel_pct="% of households", sanitation_pct="% of population",
            child_anaemia_pct="% of children 6–59 months", oop_delivery_rs="Rs per delivery")
NF = {"cols": COLS, "label": LABEL, "unit": UNIT, "state": wide["State"].replace(SHORT).tolist(), "district": wide["District"].tolist(),
      "v": {c: [None if pd.isna(v) else float(v) for v in wide[c]] for c in COLS}}
assert len(NF["state"]) == KEY["n_dist"] and abs(wide["stunted_pct"].median() - KEY["median"]) < 0.051
s_ = summ.set_index("indicator")
DIST_NOTE = {
    "stunted_pct": f"Nearly symmetric: mean {s_.loc['stunted_pct','mean']}% and median {s_.loc['stunted_pct','median']}% are close. Try 5 bins and 40 bins: the shape you see depends on the bins.",
    "women_school10_pct": "Right-skewed: a few districts (Kerala, Himachal, Goa) have far more schooled women than most.",
    "clean_fuel_pct": "Very wide spread, from under 10% to almost 100% of households: the box plot shows the middle half spans about 40 points.",
    "sanitation_pct": "Left-skewed: most districts are above 60%, with a tail of districts far behind.",
    "child_anaemia_pct": "Left-skewed: the mean is below the median because a few districts have much lower anaemia; in most, two in three young children are anaemic.",
    "oop_delivery_rs": f"Strongly right-skewed: mean Rs {KEY['oop_mean']:,} against median Rs {KEY['oop_median']:,}. The five most expensive districts are all in Manipur. One value is not shown and 13 rest on 25–49 births.",
}
FLOW = [
    {"t": "Question", "q": "What decision is this for?", "html": "A nutrition programme must choose where to start. One row we need: a <b>district</b>."},
    {"t": "Shape", "q": "What is one row, and how many are there?", "html": "The file is <b>long</b>: 35,464 rows = 341 districts × 104 indicators. After choosing six indicators and pivoting: <code>(341, 8)</code>, one row per district."},
    {"t": "Check", "q": "What is missing or uncertain?", "html": f"One out-of-pocket value is 'not shown' (fewer than 25 cases) and {KEY['n_caution_oop']} rest on 25–49 cases; the five other indicators are complete. Coverage: Phase 1 only, 21 states and UTs."},
    {"t": "One variable", "q": "What does stunting look like?", "html": f"Median {KEY['median']}%, middle half {KEY['q1']}% to {KEY['q3']}%, range {KEY['min']}% to {KEY['max']}%, skewness {KEY['skew_stunt']}: nearly symmetric."},
    {"t": "Two variables", "q": "What moves with stunting?", "html": f"Women's schooling r = {KEY['r']}, sanitation −0.49, clean fuel −0.43, child anaemia +0.35. Associations, not causes."},
    {"t": "Groups", "q": "Do states differ, and does the pattern hold inside them?", "html": f"State medians run from {KEY['low_state_median']}% ({KEY['low_state']}) to {KEY['top_state_median']}% ({KEY['top_state']}). Within states r = {KEY['r_within']}: weaker, not reversed."},
    {"t": "Findings", "q": "What would you tell the decision maker?", "html": f"{KEY['n40']} districts have 40% or more of children stunted; {KEY['n40_first']} are in {KEY['n40_first_state']} and {KEY['n40_second']} in {KEY['n40_second_state']}. Start there, and say these are survey estimates."},
]
by40 = wide.assign(s=wide["State"].replace(SHORT))[wide["stunted_pct"] >= 40]["s"].value_counts()
assert int(by40.sum()) == KEY["n40"] and by40.index[0] == KEY["n40_first_state"]
mo = lo2("trackB_monthly_revenue_clean.csv")
mo = mo[mo["month"] != "2011-12"]          # the data end on 9 Dec 2011: a partial month would look like a collapse
cty = lo2("trackB_revenue_by_country.csv").set_index("Country")["revenue_gbp"].drop("United Kingdom")
top5 = cty.head(5)
COUNTRIES = [{"k": k, "v": float(v)} for k, v in top5.items()] + [{"k": "all other countries", "v": float(cty.iloc[5:].sum())}]
ba = lo2("trackB_before_after.csv")
TRACKS = [
    {"k": "A", "name": "Credit risk", "data": "German Credit · 1,000 applicants", "note": "No empty cells, no duplicates: the missing information hides in codes.",
     "problems": [["'No checking account' code A14", "394 applicants", "keep as its own category"], ["'Savings unknown / none' code A65", "183", "keep as a category; its bad rate is 0.17"],
                  ["'No known property' code A124", "154", "keep as a category"], ["Sex and marital status in one column; A95 never occurs", "4 codes used", "derive sex with care; note the fairness question"],
                  ["Credit amount skewed (Deutsche Mark, 1994)", "skew 1.95; log 0.13", "use the log"], ["Target coded 1 = good, 2 = bad", "700 / 300", "recode to bad = 0/1"]]},
    {"k": "B", "name": "Retail", "data": "Online Retail II · 1.07 million lines, 2 sheets", "note": "The worked example in Station 3 cleans this track completely.",
     "problems": [["Two sheets overlap 1–9 Dec 2010", f"{KEY['b_overlap_inv']:,} invoices, {KEY['b_overlap_lines']:,} lines", "stack, then drop exact duplicates"],
                  ["Exact duplicate lines (incl. the overlap)", f"{KEY['b_dup']:,}", "drop"], ["Cancellations (invoice starts with C)", f"{KEY['b_s5']:,} after de-duplication", "set aside in their own file"],
                  ["Quantity ≤ 0 outside cancellations", f"{KEY['b_s6']:,}", "drop: stock write-offs at price 0"], ["Price ≤ 0 (incl. bad-debt adjustments)", f"{KEY['b_s7']:,}", "drop"],
                  ["Non-product codes (postage, fees, manual, tests)", f"{KEY['b_s8']:,}", "drop from product sales"], ["No Customer ID", f"{KEY['b_s9']:,} ({KEY['b_nocust_pct']}%)", "keep for revenue; drop for customers"]]},
    {"k": "C", "name": "District development", "data": "NFHS-5 · 341 Phase 1 districts", "note": "Long format, survey notes and coverage are the main issues.",
     "problems": [["'Percentage not shown' (fewer than 25 cases)", "2,016 values", "missing"], ["'Based on 25–49 unweighted cases'", "2,720 values", "keep with a 0/1 flag"],
                  ["NFHS-4 blank", "16,427 of 35,464 rows", "change analysis on fewer districts"], ["'Aurangabad' in two states", "340 names for 341 districts", "key = State + District"],
                  ["Full vaccination", "8 missing, 140 with caution", "flag column"], ["Phase 2 states absent", "UP, MP, Rajasthan, ...", "never say 'India'"]]},
    {"k": "D", "name": "Firm distress", "data": "Polish bankruptcy · 43,405 firm-years", "note": "Missing ratios, duplicates and explosive ratios; only 4.8% bankrupt.",
     "problems": [["'?' = missing", "41,322 cells in 23,438 rows", "decide per ratio, not per row"], ["Attr37 mostly missing", "43.7%", "drop or flag"],
                  ["Exact duplicate rows", "401", "drop"], ["Extreme ratios (max > 1,000 × 99th percentile)", "33 of 64 ratios", "winsorise at 1% and 99%"],
                  ["Rare target", "4.8% bankrupt", "never judge by accuracy"]]},
]
CALC = [
    "<b>Open the data.</b> File → Open → <code>outputs/districts_wide_for_calc.csv</code>. Text Import: Character set <b>Unicode (UTF-8)</b>, Separator <b>Comma</b>, OK. Right-click the sheet tab → Rename Sheet → <code>Data</code>.",
    "<b>Add the state table.</b> Sheet → Insert Sheet from File → <code>outputs/states_for_calc.csv</code>; rename it <code>States</code>.",
    "<b>Dashboard sheet.</b> Sheet → Insert Sheet → <code>Dashboard</code>. Format → Page Style → Page → Orientation <b>Landscape</b>.",
    f"<b>KPI tiles.</b> <code>=COUNT($Data.C2:C342)</code> → 341; <code>=MEDIAN($Data.C2:C342)</code> → {KEY['median']}; <code>=COUNTIF($Data.C2:C342;\"&gt;=40\")</code> → {KEY['n40']}; <code>=CORREL($Data.D2:D342;$Data.C2:C342)</code> → {KEY['r']}. Format → Cells → Font size 28, bold, light background.",
    "<b>State bar chart.</b> On <code>States</code> select State and mean_stunted → Insert → Chart → <b>Bar</b> → Finish. Make the bars grey; give the high-stunting states the one highlight colour.",
    "<b>Scatter with a line.</b> On <code>Data</code> select column D, then Ctrl + column C → Insert → Chart → <b>XY (Scatter)</b>, Points Only → Finish. Right-click a point → <b>Insert Trend Line</b> → Linear; tick Show Equation and R².",
    "<b>Distribution.</b> Type bin edges 15, 20, …, 60 in a column; select as many cells next to them, type <code>=FREQUENCY($Data.C2:C342;J2:J11)</code> and press <b>Ctrl+Shift+Enter</b>; then Insert → Chart → <b>Column</b>.",
    "<b>Ranked table.</b> Data → Sort → stunted_pct, Descending; copy the top 10 rows to <code>Dashboard</code>.",
    "<b>Arrange and export.</b> Move the charts onto <code>Dashboard</code>: KPIs on top, bars left, scatter and distribution in the middle, table right; a question title and a so-what line. File → <b>Export as PDF</b>.",
]
P2CHECKS = ["1 Shape: rows and columns before and after; the log explains every removed row", "2 Key: the unit identifier is unique (or explained)",
            "3 Types: numbers are numbers, dates are dates, IDs are text", "4 Missing: every remaining missing value is expected and explained",
            "5 Ranges: no negative quantities or prices, no % above 100, no impossible values", "6 Categories: one spelling per category (value_counts)",
            "7 Duplicates: duplicated().sum() is 0, or repeats are explained", "8 Totals: a total that should survive cleaning still adds up",
            "9 Rerun: Restart and Run All from the raw file gives the same clean file"]
RUBRIC = {"cols": ["criterion", "3 · Strong", "2 · Adequate", "1 · Weak"], "rows": [
    {"criterion": "Problems found", "3 · Strong": "All main problems for the track, with counts", "2 · Adequate": "Most problems, some counts missing", "1 · Weak": "A few obvious ones only"},
    {"criterion": "Rules and reasons", "3 · Strong": "Each rule justified; set-aside rows kept", "2 · Adequate": "Rules given, reasons thin", "1 · Weak": "Rows deleted without reasons"},
    {"criterion": "Cleaning log", "3 · Strong": "Every step logged; rows reconcile raw to clean", "2 · Adequate": "Some steps or counts missing", "1 · Weak": "No log, or it does not reconcile"},
    {"criterion": "Checks", "3 · Strong": "All nine run and recorded", "2 · Adequate": "Some checks run", "1 · Weak": "No checks"},
    {"criterion": "Reproducibility", "3 · Strong": "Restart and Run All rebuilds the clean file", "2 · Adequate": "Runs with small manual fixes", "1 · Weak": "Cannot be rerun"}]}
STREAMLIT = open(os.path.join(L1, "code", "optional_streamlit_dashboard.py"), encoding="utf-8").read()
W4 = {"nf": NF, "distNote": DIST_NOTE, "flow": FLOW, "key": KEY,
      "ans": [{"x": x, "y": y} for x, y in [([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]),
                                           ([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
                                           ([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]),
                                           ([8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8], [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89])]],
      "simp": FIG["simpson"]["rows"], "trunc": FIG["trunc"],
      "monthly": {"month": mo["month"].tolist(), "rev": mo["revenue_gbp_thousand"].tolist(), "cust": mo["customers"].astype(int).tolist()},
      "countries": COUNTRIES, "by40": [[k, int(v)] for k, v in by40.items()],
      "log": blog.to_dict("records"), "ba": {"cols": list(ba.columns), "rows": ba.to_dict("records")},
      "tracks": TRACKS, "calc": CALC, "streamlit": STREAMLIT, "p2checks": P2CHECKS, "rubric": RUBRIC, "img": IMG64}

def safe_js(obj):
    return json.dumps(obj, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, "item") else str(x)).replace("</", "<\\/")

# ---- assemble the page
C = os.path.join(HERE, "content")
css = open(os.path.join(C, "week04_base.css"), encoding="utf-8").read() + open(os.path.join(C, "week04_extra.css"), encoding="utf-8").read()
page = open(os.path.join(C, "week04_body.html"), encoding="utf-8").read()
page = page.replace("<!--plan:mon-->", PLAN_MON).replace("<!--plan:tue-->", PLAN_TUE).replace("<!--plan:wed-->", PLAN_WED)
page = page.replace("<!--docs:tue-->", DOCS_TUE).replace("<!--docs:wed-->", DOCS_WED)
page = re.sub(r'<div class="lab" data-l1steps="([\d,]+)"></div>',
              lambda mm: '<div class="lab">' + "".join(step_card("L1", L1S[int(i)], STEP_IMG.get(int(i), ())) for i in mm.group(1).split(",")) + "</div>", page)
page = page.replace('<div id="trackCode" style="display:grid;gap:8px"></div>', f'<div id="trackCode" style="display:grid;gap:8px">{TRACK_CODE}</div>')
page = page.replace('<div id="bSteps" style="display:grid;gap:8px"></div>', f'<div id="bSteps" style="display:grid;gap:8px">{B_HTML}</div>')
for sid, t in TEACH.items():
    mm = re.search(rf'<section class="station wrap" id="{sid}"[^>]*>', page)
    assert mm, sid
    sec_end = page.index("</section>", mm.end())
    lab = page.find('<div class="lab', mm.end())
    pos = lab if 0 <= lab < sec_end else sec_end
    page = page[:pos] + teach_html(sid, t) + "\n  " + page[pos:]
page = page.replace("<!--notes-day-->", f'<!--notes-start--><div class="day" data-day="notes" id="notes" hidden>\n{frag}\n</div><!--notes-end-->')
app = open(os.path.join(C, "week04_app.js"), encoding="utf-8").read()
app = app.replace("(function(){\n\"use strict\";", "(function(){\n\"use strict\";\nconst W4 = " + safe_js(W4) + ";\n"
                  "document.querySelectorAll(\"img[data-img]\").forEach(i=>{ if (W4.img[i.dataset.img]) i.src = W4.img[i.dataset.img]; });", 1)
assert "const W4 = " in app
HEAD = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<title>Look, Then Tell</title>\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap">\n')
out = HEAD + "<style>\n" + css + "</style>\n</head>\n<body>\n" + page + "\n<script>\n" + app + "</script>\n</body></html>\n"
open(PAGE, "w", encoding="utf-8").write(out)
print("notes:", OUT_MD, "| sections:", len(secs), "| page:", PAGE, f"{len(out)/1024:.0f} KB")

# ---- explanation layers, in order: Monday pictures, key-point pictures, Tuesday code, Wednesday code, Drive links
import subprocess
for patch in ["patch_easy_week04.py", "patch_points_week04.py", "patch_tue_week04.py", "patch_wed_week04.py", "patch_drive_week04.py"]:
    r = subprocess.run([sys.executable, os.path.join(C, patch), PAGE], capture_output=True, text=True, encoding="utf-8")
    print(patch, "->", (r.stdout.strip().splitlines() or [""])[-1])
    assert r.returncode == 0, r.stderr
