"""Build Week 2 end to end. Safe to re-run.
1. Runs every lab script (data generator, pivots, ETL, OLAP SQL, credit profile, specification search,
   card check) with the course Python and stops if any exits with an error.
2. Fills the templates (lab manuals, lab reports, notes) with the real code blocks, printed outputs,
   CSV tables and numbers from those runs, and brands them as PDFs (tools/brand_pdf.py).
3. Assembles web/week02_warehouses_olap.html from the Week 1 CSS and the Week 2 content files, with the
   teaching blocks, expected outputs, the Notes tab and the data the simulations use.
4. Checks: the page's JavaScript parses (esprima), every $("#id") exists, PDFs open (page counts).
Run with the system Python (it has markdown, esprima and pymupdf):  python web/build_week02.py
"""
import os, re, sys, csv, json, html, sqlite3, subprocess, base64
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "content"))
import markdown
from week02_teaching import TEACH
from week02_explain import EXPLAIN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web"); CONTENT = os.path.join(WEB, "content")
LABS = os.path.join(ROOT, "labs", "week02")
TUE, WED = os.path.join(LABS, "tue_olap_etl"), os.path.join(LABS, "wed_crispdm_activity")
VENV = r"d:\LEctures\Book\.venv\Scripts\python.exe"
PAGE = os.path.join(WEB, "week02_warehouses_olap.html")
SKIP_PDF = "--no-pdf" in sys.argv

# ---------------------------------------------------------------- 1. run the lab scripts
SCRIPTS = [(TUE, "data/make_data.py"), (TUE, "code/step1_pivots.py"), (TUE, "code/step2_etl.py"), (TUE, "code/step3_olap_sql.py"),
           (WED, "code/step1_german_profile.py"), (WED, "code/step2_spec_search.py"), (WED, "code/step3_check_sort.py")]
SEC, CODE, SETUP, RUNLOG = {}, {}, {}, []
env = dict(os.environ, PYTHONIOENCODING="utf-8")
for lab, rel in SCRIPTS:
    p = subprocess.run([VENV, rel], cwd=lab, capture_output=True, text=True, encoding="utf-8", env=env)
    RUNLOG.append((os.path.basename(lab) + "/" + rel, p.returncode))
    if p.returncode != 0:
        print(p.stdout, p.stderr); raise SystemExit(f"FAILED: {rel}")
    out = p.stdout.replace("\r\n", "\n")
    parts = re.split(r"(?m)^=== \[(\w+)\] (.*?) ===\n", out)
    if len(parts) == 1:
        SEC["make"] = out.strip()
    for i in range(1, len(parts), 3):
        SEC[parts[i]] = parts[i + 2].rstrip()
        SEC[parts[i] + "_title"] = parts[i + 1]
    # code blocks: from a line "# [key] ..." to the next such line
    lines = open(os.path.join(lab, rel), encoding="utf-8").read().split("\n")
    marks = [i for i, l in enumerate(lines) if re.match(r"^# \[\w+\]", l)]
    doc_end = next(i for i, l in enumerate(lines) if i > 0 and l.strip().endswith('"""')) + 1
    SETUP[os.path.basename(rel)] = "\n".join(lines[doc_end:marks[0] if marks else len(lines)]).strip()
    for j, m in enumerate(marks):
        key = re.match(r"^# \[(\w+)\]", lines[m]).group(1)
        end = marks[j + 1] if j + 1 < len(marks) else len(lines)
        CODE[key] = "\n".join(lines[m:end]).rstrip()
print("scripts:", RUNLOG)

# ---------------------------------------------------------------- numbers used in the text
def rcsv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.reader(f))
con = sqlite3.connect(os.path.join(TUE, "outputs", "retail_star.db"))
one = lambda q: con.execute(q).fetchone()[0]
total = one("SELECT SUM(sales_lakh) FROM fact_sales")
reg = dict(con.execute("SELECT g.region, SUM(f.sales_lakh) FROM fact_sales f JOIN dim_geography g USING(geo_key) GROUP BY 1").fetchall())
oct_total = one("SELECT SUM(sales_lakh) FROM fact_sales WHERE date_key = 202510")
share = {r: dict(con.execute("""SELECT p.category, 100.0*SUM(f.sales_lakh)/(SELECT SUM(f2.sales_lakh) FROM fact_sales f2 JOIN dim_geography g2 USING(geo_key) WHERE g2.region=?)
              FROM fact_sales f JOIN dim_product p USING(product_key) JOIN dim_geography g USING(geo_key) WHERE g.region=? GROUP BY 1""", (r, r)).fetchall()) for r in reg}
log = rcsv(os.path.join(TUE, "outputs", "etl_quality_log.csv"))[1:]
spec = {int(r[0]): r[1] for r in rcsv(os.path.join(WED, "outputs", "s2_spec_search.csv"))[1:]}
g2 = {r[0][:3]: r[3] for r in rcsv(os.path.join(WED, "outputs", "g2_bad_rate_by_checking.csv"))[1:]}
g1 = {r[0]: r[1:] for r in rcsv(os.path.join(WED, "outputs", "g1_outcome.csv"))[1:]}
g3 = {r[0]: r[1:] for r in rcsv(os.path.join(WED, "outputs", "g3_amount_duration.csv"))[1:]}
g4 = rcsv(os.path.join(WED, "outputs", "g4_naive_cost.csv"))[1:]
n2 = lambda v: f"{v:,.2f}"
# a real East row for the ETL example: Kolkata, October, Grocery
east = rcsv(os.path.join(TUE, "data", "raw", "pos_east.csv"))
ex = next(r for r in east if r[0] == "Oct-25" and r[2].strip() == "Kolkata" and r[3] == "Grocery")
ex_clean = con.execute("""SELECT f.sales_lakh, g.state FROM fact_sales f JOIN dim_geography g USING(geo_key) JOIN dim_product p USING(product_key)
                          WHERE g.district='Kolkata' AND p.category='Grocery' AND f.date_key=202510""").fetchone()
VALS = {
    "fact_rows": f"{one('SELECT COUNT(*) FROM fact_sales'):,}", "total": n2(total), "total_crore": f"{total/100:,.0f}",
    **{f"reg_{k}": n2(v) for k, v in reg.items()}, "west_share": f"{100*reg['West']/total:.1f}",
    "oct_total": n2(oct_total), "avg_month": n2(total / 12), "oct_vs_avg": f"{100*(oct_total/(total/12)-1):.0f}",
    "state_fixes": str(sum(int(r[2]) for r in log if r[1] == "state spelling standardised")),
    "dups": str(sum(int(r[2]) for r in log if r[1] == "duplicate row removed")),
    "etl_raw": f"{ex[0]} | {ex[1]} | '{ex[2]}' | {ex[3]} | \"{ex[4]}\"",
    "etl_clean": f"202510 | {ex_clean[1]} | Kolkata | Grocery | {ex_clean[0]:.2f}",
    "east_grocery": f"{share['East']['Grocery']:.1f}", "south_elec": f"{share['South']['Electronics']:.1f}",
    "spec10": spec[10], "spec20": spec[20], "spec50": spec[50],
    "bad_A11": g2["A11"], "bad_A14": g2["A14"], "n_appl": "1,000", "n_good": g1["good"][0], "n_bad": g1["bad"][0],
    "good_pct": f"{float(g1['good'][1]):g}", "bad_pct": f"{float(g1['bad'][1]):g}",
    "dur_bad": f"{float(g3['bad'][1]):g}", "dur_good": f"{float(g3['good'][1]):g}",
    "cost_approve": f"{int(g4[0][3]):,}", "cost_reject": f"{int(g4[1][3]):,}",
    "make_data_out": SEC["make"],
}
# Markdown snippets for the activity sheet and its model answers
_cards = rcsv(os.path.join(WED, "data", "crispdm_cards.csv"))[1:]
_g2 = rcsv(os.path.join(WED, "outputs", "g2_bad_rate_by_checking.csv"))
MD_SNIPPETS = {
    "cards_blank": "\n".join(f"| {c[0]} | {c[1]} | |" for c in _cards),
    "cards_full": "\n".join(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} |" for c in _cards),
    "g2_blank": "| Checking account | Applicants | Bad loans | Bad-loan rate, % |\n| --- | --- | --- | --- |\n"
                + "\n".join(f"| {r[0]} | {r[1]} | {r[2]} | |" for r in _g2[1:]) + "\n| All applicants | 1000 | 300 | |",
    "spec_rows": "\n".join(f"| {r[0]} | {r[2]}% | {r[1]} |" for r in rcsv(os.path.join(WED, "outputs", "s2_spec_search.csv"))[1:]),
}
VALS.update(MD_SNIPPETS)
def vals(s):
    def rep(m):
        k = m.group(1)
        if k.startswith("EXPLAIN:"):
            return vals(EXPLAIN[k[8:]])
        assert k in VALS, k
        return VALS[k]
    return re.sub(r"@@([\w:]+)@@", rep, s)

# ---------------------------------------------------------------- template filling for the Markdown documents
def csv_md(path):
    rows = rcsv(path)
    h = [c if c else " " for c in rows[0]]
    return "| " + " | ".join(h) + " |\n| " + " | ".join("---" for _ in h) + " |\n" + "".join("| " + " | ".join(r) + " |\n" for r in rows[1:])
def sql_md(sql):
    sql = sql.strip()
    if "\n" not in sql:   # one-line SQL: break before the main clauses so it reads like the lab code
        for kw in [" FROM ", " JOIN ", " WHERE ", " GROUP BY ", " ORDER BY ", " UNION ALL "]:
            sql = sql.replace(kw, "\n" + kw.strip() + " ")
    cur = con.execute(sql); cols = [d[0] for d in cur.description]; rows = cur.fetchall()
    f = lambda v: f"{v:.2f}" if isinstance(v, float) else str(v)
    t = "| " + " | ".join(cols) + " |\n| " + " | ".join("---" for _ in cols) + " |\n" + "".join("| " + " | ".join(f(v) for v in r) + " |\n" for r in rows)
    return f"```sql\n{sql}\n```\n\nOutput ({len(rows)} row{'s' if len(rows) != 1 else ''}):\n\n{t}"
def fill(src):
    s = src
    s = re.sub(r"\{\{CODE:(\w+)\}\}", lambda m: "```python\n" + CODE[m.group(1)] + "\n```", s)
    s = re.sub(r"\{\{SETUP:([\w.]+)\}\}", lambda m: "```python\n" + SETUP[m.group(1)] + "\n```", s)
    s = re.sub(r"\{\{OUT:(\w+)\}\}", lambda m: "```text\n" + SEC[m.group(1)] + "\n```", s)
    s = re.sub(r"\{\{CSV:([\w/.]+)\}\}", lambda m: csv_md(os.path.join(LABS, m.group(1))), s)
    s = re.sub(r"\{\{EXPLAIN:(\w+)\}\}", lambda m: EXPLAIN[m.group(1)], s)
    s = re.sub(r"\{\{SQL:(.*?)\}\}", lambda m: sql_md(m.group(1)), s, flags=re.S)
    s = re.sub(r"\{\{TITLE:(\w+)\}\}", lambda m: SEC[m.group(1) + "_title"], s)
    s = vals(s)
    left = re.findall(r"\{\{[A-Z]+:.*?\}\}|@@\w+@@", s)
    assert not left, left
    return s
DOCS = [(os.path.join(TUE, "manual.src.md"), os.path.join(TUE, "manual.md"), "Lab manual"),
        (os.path.join(TUE, "solution.src.md"), os.path.join(TUE, "report.md"), "Lab report"),
        (os.path.join(WED, "manual.src.md"), os.path.join(WED, "manual.md"), "Activity sheet"),
        (os.path.join(WED, "solution.src.md"), os.path.join(WED, "report.md"), "Model answers"),
        (os.path.join(ROOT, "notes", "week02_notes.src.md"), os.path.join(ROOT, "notes", "week02_notes.md"), "Notes")]
for src, dst, kind in DOCS:
    open(dst, "w", encoding="utf-8").write(fill(open(src, encoding="utf-8").read()))
print("documents filled:", [os.path.relpath(d, ROOT) for _, d, _ in DOCS])

# ---------------------------------------------------------------- 2. brand the PDFs
if not SKIP_PDF:
    for _, dst, kind in DOCS:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "brand_pdf.py"), dst, kind, "2"], capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())
        assert r.returncode == 0

# ---------------------------------------------------------------- 3. the website
def md_lite(s):
    s = html.escape(vals(s), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)
def num(v):
    try:
        return float(v) if "." in v else int(v)
    except ValueError:
        return v
def csv_html(path):
    rows = rcsv(path)
    h = '<div class="tbl-wrap"><table class="dt"><thead><tr>' + "".join(f"<th>{html.escape(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
    for r in rows[1:]:
        h += "<tr>" + "".join(f'<td class="{"num" if isinstance(num(v), (int, float)) else ""}">{html.escape(v)}</td>' for v in r) + "</tr>"
    return h + "</tbody></table></div>"

w1 = open(os.path.join(WEB, "week01_databases_sql.html"), encoding="utf-8").read()
css = w1[w1.index("<style>") + 7: w1.index("</style>")]
head = ('<meta charset="utf-8">\n<title>Warehouses and Data Mining</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap">\n'
        "<style>" + css.replace("/* Layout: a single teaching column", "/* Week 2 page, built from the Week 1 stylesheet. Layout: a single teaching column")
        + open(os.path.join(CONTENT, "week02_extra.css"), encoding="utf-8").read() + "</style>\n\n")
body = open(os.path.join(CONTENT, "week02_body.html"), encoding="utf-8").read()
body = re.sub(r"@@CODE:(\w+)@@", lambda m: html.escape(CODE[m.group(1)], quote=False), body)
body = re.sub(r"<!--@CSV:([\w/.]+)@-->", lambda m: csv_html(os.path.join(LABS, m.group(1))), body)
body = re.sub(r"@@EXPLAIN:(\w+)@@", lambda m: md_lite(EXPLAIN[m.group(1)]), body)
body = body.replace("@@make_data_out@@", html.escape(SEC["make"], quote=False))
# Tuesday Part 4: one card per ETL block, with code, real output and the report's explanation
cards = ""
for i, k in enumerate([f"e{j}" for j in range(1, 12)], 1):
    cards += (f'<div class="step-card"><div class="sh"><span class="n">Block {k}</span><h3>{html.escape(SEC[k + "_title"])}</h3></div>'
              f'<pre class="code"><code>{html.escape(CODE[k], quote=False)}</code></pre>'
              f'<details class="expect"><summary>Expected output and explanation</summary><pre class="out">{html.escape(SEC[k], quote=False)}</pre><p>{md_lite(EXPLAIN[k])}</p></details></div>\n')
body = body.replace("<!--@ETLSTEPS@-->", cards)
body = vals(body)

def teach_html(sid, t):
    pts = "".join(f"<li>{vals(p)}</li>" for p in t["points"])
    exm = f'<div class="ex"><b>Worked example.</b> {vals(t["example"])}</div>' if t.get("example") else ""
    notes = "".join(f"<li>{html.escape(vals(n))}</li>" for n in t.get("notes", []))
    return (f'<!--teach-start {sid}--><div class="teach">'
            f'<div class="teach-main"><div class="lab-title">Key points</div><ol class="points">{pts}</ol>'
            f'<button class="btn small nextpt" type="button">Next point</button>{exm}</div>'
            f'<aside class="teach-side"><div class="ask"><b>Ask the class</b><p>{vals(t["ask"])}</p>'
            f'<button class="btn small reveal" type="button">Show the answer</button><p class="ans" hidden>{vals(t["answer"])}</p></div>'
            f'<div class="pitfall"><b>Common mistake</b><p>{vals(t["pitfall"])}</p></div>'
            f'<div class="takeaway"><b>Takeaway</b><p>{vals(t["takeaway"])}</p></div></aside>'
            + (f'<details class="tnote"><summary>Teacher notes</summary><ul>{notes}</ul></details>' if notes else "")
            + f'</div><!--teach-end {sid}-->')
for sid, t in TEACH.items():
    m = re.search(rf'<section class="station wrap" id="{sid}"[^>]*>', body)
    assert m, sid
    sec_end = body.index("</section>", m.end())
    lab = body.find('<div class="lab"', m.end())
    pos = lab if 0 <= lab < sec_end else sec_end
    body = body[:pos] + teach_html(sid, t) + "\n  " + body[pos:]

# Notes tab: one station per "## " section; images inlined so the page stands alone
notes_md = open(os.path.join(ROOT, "notes", "week02_notes.md"), encoding="utf-8").read()
def inline_img(m):
    p = os.path.normpath(os.path.join(ROOT, "notes", m.group(2)))
    return f'![{m.group(1)}](data:image/png;base64,{base64.b64encode(open(p, "rb").read()).decode()})'
notes_web = re.sub(r"!\[(.*?)\]\((\.\./[^)]+\.png)\)", inline_img, notes_md)
nbody = notes_web.split("\n", 1)[1]
parts = re.split(r"(?m)^## ", nbody)
mdx = lambda t: markdown.markdown(t, extensions=["tables", "fenced_code", "md_in_html"])
secs = []
for i, p in enumerate(parts[1:], 1):
    title, rest = p.split("\n", 1)
    inner = mdx(rest).replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
    secs.append(f'<section class="station wrap notes-sec" id="n{i}" data-min="0"><div class="st-head"><h2>{html.escape(title.strip())}</h2></div><div class="notes-body">{inner}</div></section>')
frag = (f'<div class="wrap dayhead"><div class="eyebrow">Week 2 Â· detailed notes</div><h2>Warehouses, OLAP and the data mining process: notes</h2>'
        f'<div class="notes-body">{mdx(parts[0])}<p><a href="week02_notes_SSE.pdf">Notes as a branded PDF</a></p></div></div>\n' + "\n".join(secs))
body = body.replace("<!--notes-start--><!--notes-end-->", f'<!--notes-start--><div class="day" data-day="notes" id="notes" hidden>\n{frag}\n</div><!--notes-end-->')

# data for the simulations
geo = rcsv(os.path.join(TUE, "outputs", "dim_geography.csv"))[1:]          # geo_key, district, state, region
cats = [r[1] for r in rcsv(os.path.join(TUE, "outputs", "dim_product.csv"))[1:]]
months = [f"{r[0][:4]}-{r[0][4:]}" for r in rcsv(os.path.join(TUE, "outputs", "dim_date.csv"))[1:]]
fact = [[g - 1, d % 100 - 1, p - 1, s] for d, p, g, s in con.execute("SELECT date_key, product_key, geo_key, sales_lakh FROM fact_sales ORDER BY geo_key, date_key, product_key")]
def raw(name):
    text = open(os.path.join(TUE, "data", "raw", name), encoding="utf-8").read().rstrip("\n").split("\n")
    return text[0], text[1:], [next(csv.reader([l])) for l in text[1:]]
nw_h, nw_l, nw_r = raw("pos_northwest.csv"); so_h, so_l, so_r = raw("pos_south.csv"); ea_h, ea_l, ea_r = raw("pos_east.csv")
first = lambda rows, cond: next(i for i, r in enumerate(rows) if cond(r))
pick_nw = [first(nw_r, lambda r: r[1] == "Maharastra"), first(nw_r, lambda r: r[1] == "U.P."), first(nw_r, lambda r: r[1] == "Punjab ")]
seen = {}
dup_i = None
for i, l in enumerate(so_l):
    if l in seen:
        dup_i = (seen[l], i); break
    seen[l] = i
pick_so = [first(so_r, lambda r: r[2] == "Bangalore Urban" and r[3].startswith("home")), dup_i[0]]
pick_ea = [first(ea_r, lambda r: r[0] == "Oct-25" and r[2].strip() == "Kolkata" and r[3] == "Grocery"), first(ea_r, lambda r: r[1] == "Orissa"), len(ea_r) - 1]
sample, sources = [], {}
for name, h, L, R, picks, extra in [("pos_northwest", nw_h, nw_l, nw_r, pick_nw, []), ("pos_south", so_h, so_l, so_r, pick_so, [dup_i[1]]), ("pos_east", ea_h, ea_l, ea_r, pick_ea, [])]:
    sources[name] = {"header": h, "lines": [L[i] for i in picks + extra]}
    for i in picks + extra:
        r = R[i]; sample.append(dict(source=name, date=r[0], state=r[1], district=r[2], category=r[3], sales=r[4]))
qsql = {k: re.search(r'run\("""\n?(.*?)""",', CODE[k], re.S).group(1).strip() for k in ["q1", "q2", "q3", "q4", "q5", "q6"]}
qfile = {"q1": "q1_region.csv", "q2": "q2_rollup.csv", "q3": "q3_drill_west.csv", "q4": "q4_slice_oct.csv", "q5": "q5_dice.csv", "q6": "q6_pivot_sql.csv"}
expect = {}
for k, fn in qfile.items():
    rows = rcsv(os.path.join(TUE, "outputs", fn))
    expect[k] = {"cols": rows[0], "rows": [[num(v) for v in r] for r in rows[1:]]}
cardrows = rcsv(os.path.join(WED, "data", "crispdm_cards.csv"))[1:]
DATA = {"geo": [[r[1], r[2], r[3]] for r in geo], "cats": cats, "months": months, "fact": fact,
        "etl": {"sources": sources, "sample": sample}, "etllog": [[r[0], r[1], int(r[2])] for r in log],
        "sql": qsql, "expect": expect, "explain": {k: md_lite(EXPLAIN[k]) for k in qsql},
        "cards": [[int(r[0]), r[1], r[2], r[3]] for r in cardrows], "vals": {k: v for k, v in VALS.items() if k != "make_data_out" and k not in MD_SNIPPETS}}
js = open(os.path.join(CONTENT, "week02_app.js"), encoding="utf-8").read()
js = js.replace("/*@DATA@*/null", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
page = head + body + "\n<script>\n" + js + "</script>\n"
assert "@@" not in page.replace("@@DATA", ""), re.findall(r"@@\w+@@", page)[:5]
open(PAGE, "w", encoding="utf-8").write(page)
print("page:", os.path.relpath(PAGE, ROOT), f"{len(page)/1024:.0f} KB")
# 'In plain words' pictures and the keyword strips (every data-mining keyword explained once)
r = subprocess.run([sys.executable, os.path.join(CONTENT, "patch_easy_week02.py")], capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip() or r.stderr.strip()); assert r.returncode == 0
# a small animated picture and a 'Simply put' line for every theory key point
r = subprocess.run([sys.executable, os.path.join(CONTENT, "patch_points_week02.py")], capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip() or r.stderr.strip()); assert r.returncode == 0

# ---------------------------------------------------------------- 4. checks
import esprima
esprima.parseScript(js)
print("check: page JavaScript parses with esprima")
ids = set(re.findall(r'id="([\w-]+)"', page))
used = set(re.findall(r'\$\("#([\w-]+)', js))
missing = sorted(u for u in used - ids if not (u.endswith("-") and any(i.startswith(u) for i in ids)))
print("check: $(\"#id\") used:", len(used), "| missing:", missing or "none")
assert not missing
assert "w1-" not in js, "storage keys must use w2-"
try:
    import pymupdf as fitz
except ImportError:
    import fitz
for _, dst, _ in DOCS:
    pdf = dst[:-3] + "_SSE.pdf"
    if os.path.exists(pdf):
        print("check: PDF", os.path.relpath(pdf, ROOT), "pages:", fitz.open(pdf).page_count)
con.close()

