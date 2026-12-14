"""Week 2 Tuesday lab in MySQL: turns the steps (steps.json), their explanations (lab_steps.py) and the real
DB Fiddle answers (results.txt) into Markdown for the manual and report, and HTML for the Tuesday tab and the
'Lab step by step' tab. Used by build_week02.py; md_lite and vals come from there (passed in)."""
import html as H, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MYDIR = os.path.join(ROOT, "labs", "week02", "tue_olap_etl", "mysql")
sys.path.insert(0, MYDIR)
from results import RUNS, STEPS, VERSION, md as res_md, html as res_html, shown, cells, sql_id   # noqa: E402
from lab_steps import STEPS as TXT, ERRORS, ROUTES                                              # noqa: E402

LAB = os.path.dirname(MYDIR)
SETUP_SQL = open(os.path.join(LAB, "data", "week02_raw_mysql.sql"), encoding="utf-8").read()
ETL_SQL = "\n\n".join(s["run"] for s in STEPS.values() if s["part"] == 2 and s["run"])
LABEL = lambda sid: sid.upper()
PART = {"s1": 1, **{f"e{i}": 2 if i <= 5 else 3 for i in range(1, 12)}, **{f"q{i}": 4 for i in range(1, 8)}}
WHERE1 = "Workbench: the SQL editor · DB Fiddle: the bottom of the Schema SQL box"
WHERE2 = "Workbench: the same editor tab · DB Fiddle: the Query SQL box"
WHERE2_ONLY = "Workbench: an editor tab · DB Fiddle: the Query SQL box"
for sid in PART: assert sid in TXT and sid in STEPS and sid in RUNS, sid
for e in ERRORS: assert e[0] in RUNS, e[0]

# ---------------------------------------------------------------- Markdown (manual and report)
def sql_blocks_md(sid):
    s = STEPS[sid]; out = []
    if s["run"]:
        out.append(f"**Box 1 · Change the database** ({WHERE1})\n\n```sql\n{s['run']}\n```")
    if s["look"]:
        out.append(f"**{'Box 2 · ' if s['run'] else ''}Look at the result** ({WHERE2 if s['run'] else WHERE2_ONLY})\n\n```sql\n{s['look']}\n```")
    return "\n\n".join(out)

def code_md(t): return f"`` {t} ``" if "`" in t else f"`{t}`"
def step_md(sid):
    t = TXT[sid]
    lines = "| SQL | What it does |\n| --- | --- |\n" + "".join(f"| {code_md(a)} | {b} |\n" for a, b in t["lines"])
    words = "\n".join(f"- **{k}**: {v}" for k, v in t["words"].items())
    out = [f"**Why.** {t['why']}", sql_blocks_md(sid), "**Line by line**", lines, f"**What to look for:** {t['see']}", f"**New words**\n\n{words}"]
    if t["err"]:
        rid, fix = t["err"]
        msg = shown(rid)[0]
        real = f" MySQL's message: {code_md(msg['error'])}" if "error" in msg else ""
        out.append(f"> **If it goes wrong.** {fix}{real}")
    return "\n\n".join(out)

def err_table_md():
    h = "| What you did | MySQL says | Why | What to do |\n| --- | --- | --- | --- |\n"
    for rid, title, codeno, why, fix in ERRORS:
        m = shown(rid)[0]
        said = f"{codeno}: {code_md(m['error'])}" if "error" in m else codeno
        h += f"| {title} | {said} | {why} | {fix} |\n"
    return h

def errors_md():
    out = []
    for rid, title, codeno, why, fix in ERRORS:
        out.append(f"**{title}** ({codeno}).\n\n```sql\n{STEPS[rid]['look']}\n```\n\n{res_md(rid)}\n{why} **Fix:** {fix}")
    return "\n\n".join(out)

def fill_md(s):
    s = re.sub(r"\{\{STEP:(\w+)\}\}", lambda m: step_md(m.group(1)), s)
    s = re.sub(r"\{\{MYSQL:(\w+)\}\}", lambda m: sql_blocks_md(m.group(1)), s)
    s = re.sub(r"\{\{MY:(\w+)\}\}", lambda m: res_md(m.group(1)), s)
    s = re.sub(r"\{\{MEANS:(\w+)\}\}", lambda m: TXT[m.group(1)]["means"], s)
    s = s.replace("{{ERRTABLE}}", err_table_md()).replace("{{ERRORS}}", errors_md())
    def sql(m):
        q = m.group(1).strip(); rid = sql_id(q)
        if rid not in RUNS:
            raise SystemExit(f"{{{{SQL:}}}} not run on DB Fiddle yet: {q[:60]}…\n  run: cd {MYDIR} && python make_mysql.py && python run_on_dbfiddle.py {rid}")
        return f"```sql\n{q}\n```\n\n{res_md(rid)}"
    return re.sub(r"\{\{SQL:(.*?)\}\}", sql, s, flags=re.S)

# ---------------------------------------------------------------- HTML
E = lambda t: H.escape(t, quote=False)
def italics(md_lite):
    """md_lite with *italic* as well (outside `code`), as in the Markdown documents."""
    def f(t):
        parts = re.split(r"(`[^`]+`)", t)
        parts = [p if i % 2 else re.sub(r"(?<![*\w])\*(?![*\s])([^*]+?)(?<!\s)\*(?![*\w])", "\x01\\1\x02", p) for i, p in enumerate(parts)]
        return md_lite("".join(parts)).replace("\x01", "<i>").replace("\x02", "</i>")
    return f
def sqlbox(label, where, sql):
    return (f'<div class="sqlbox"><div class="sqlhd"><b>{label}</b><span class="where">{where}</span>'
            f'<button class="btn small copy" type="button">Copy</button></div><pre class="code"><code>{E(sql)}</code></pre></div>')
def boxes_html(sid):
    s = STEPS[sid]; h = ""
    if s["run"]: h += sqlbox("Box 1 · Change the database", WHERE1, s["run"])
    if s["look"]: h += sqlbox(("Box 2 · " if s["run"] else "") + "Look at the result", WHERE2 if s["run"] else WHERE2_ONLY, s["look"])
    return h

def cards_html(ids, md_lite):
    md_lite = italics(md_lite); out = ""
    for sid in ids:
        t = TXT[sid]
        out += (f'<div class="step-card my"><div class="sh"><span class="n">{LABEL(sid)}</span><h3>{E(STEPS[sid]["title"])}</h3></div>'
                f'<p class="why">{md_lite(t["why"])}</p>{boxes_html(sid)}'
                f'<p class="see"><b>Look for:</b> {md_lite(t["see"])}</p>'
                f'<details class="expect"><summary>Real output on MySQL {VERSION} (DB Fiddle) and what it means</summary>{res_html(sid)}<p>{md_lite(t["means"])}</p></details>'
                f'<p class="note"><a href="#x-{sid}">Line by line, new words and the common error: Lab step by step →</a></p></div>\n')
    return out

def xstep_html(sid, md_lite):
    md_lite = italics(md_lite)
    t = TXT[sid]; s = STEPS[sid]
    how = ("<b>Workbench:</b> paste both boxes into the editor, click the lightning bolt. <b>DB Fiddle:</b> box 1 at the bottom of Schema SQL, box 2 in Query SQL, Run."
           if s["run"] else "<b>Workbench:</b> paste into the editor, click the lightning bolt. <b>DB Fiddle:</b> put it in Query SQL (leave Schema SQL as it is), Run.")
    rows = "".join(f"<tr><td><code>{E(a)}</code></td><td>{md_lite(b)}</td></tr>" for a, b in t["lines"])
    words = "".join(f"<div><dt>{E(k)}</dt><dd>{md_lite(v)}</dd></div>" for k, v in t["words"].items())
    err = ""
    if t["err"]:
        rid, fix = t["err"]
        err = (f'<div class="pitfall"><b>If it goes wrong</b><p>{md_lite(fix)}</p>'
               f'<p class="note">Produced on purpose on MySQL {VERSION}:</p><pre class="code"><code>{E(STEPS[rid]["look"])}</code></pre>{res_html(rid)}</div>')
    return (f'<article class="xstep" id="x-{sid}"><h3><span class="n">{LABEL(sid)}</span> {E(s["title"])}</h3>'
            f'<div class="xwhy"><b>Why this step.</b> {md_lite(t["why"])}</div>'
            f'<p class="xhow">{how}</p>{boxes_html(sid)}'
            f'<div class="lab-title">Line by line</div><div class="tbl-wrap"><table class="dt lines"><thead><tr><th>SQL</th><th>What it does</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<div class="xsee"><b>What you should see.</b> {md_lite(t["see"])}</div>'
            f'<div class="xout"><div class="lab-title">Real output (DB Fiddle, MySQL {VERSION})</div>{res_html(sid)}</div>'
            f'<p class="xmeans"><b>What it means.</b> {md_lite(t["means"])}</p>{err}'
            f'<dl class="xwords"><div class="lab-title">New words</div>{words}</dl>'
            f'<p class="note"><a href="#tue">← Back to the Tuesday tab</a></p></article>')

def steps_tab_html(md_lite):
    md_lite = italics(md_lite)
    secs = [("x1", "Part 1 · Set up", ["s1"]), ("x2", "Part 2 · ETL: extract and the first transforms", ["e1", "e2", "e3", "e4", "e5"]),
            ("x3", "Part 3 · ETL: spellings, duplicates, checks, the load", ["e6", "e7", "e8", "e9", "e10", "e11"]),
            ("x4", "Part 4 · OLAP questions in SQL", ["q1", "q2", "q3", "q4", "q5", "q6", "q7"])]
    routes = "".join(f'<div class="route"><b>Route {k} · {E(v[0])}</b><p>{md_lite(v[1])}</p></div>' for k, v in ROUTES.items())
    intro = (f'<section class="station wrap" id="x0" data-min="0"><div class="st-head"><h2>Before you start: two routes, two boxes</h2></div>'
             f'<div class="explain"><p>This tab takes every step of Tuesday\'s lab slowly: <b>why</b> it is done, <b>how to run it</b> on each route, '
             f'<b>what every line does</b>, the <b>real output</b> (run on DB Fiddle, MySQL {VERSION}), <b>what it means</b>, the <b>error</b> students meet most, and the <b>new words</b>.</p>'
             f'<div class="routes">{routes}</div>'
             '<p>Each step has up to two boxes. <b>Box 1 · Change the database</b> creates tables or changes rows. <b>Box 2 · Look at the result</b> is a SELECT that shows what the step did. '
             'Run the steps <b>in order</b>: each one needs the one before. If you fall behind, load the catch-up SQL (Tuesday tab, Part 1) and continue with Part 4.</p>'
             '<p class="note">Workbench shows DECIMAL numbers with both decimals (2853.50); DB Fiddle drops a final zero (2853.5). Same number.</p></div></section>')
    body = intro
    for xid, title, ids in secs:
        body += (f'<section class="station wrap" id="{xid}" data-min="0"><div class="st-head"><h2>{E(title)}</h2></div>'
                 + "".join(xstep_html(i, md_lite) for i in ids) + "</section>")
    erows = ""
    for rid, title, codeno, why, fix in ERRORS:
        erows += (f'<article class="xstep xerr" id="x-{rid}"><h3>{E(title)} <span class="chip">{E(codeno)}</span></h3>'
                  f'<pre class="code"><code>{E(STEPS[rid]["look"])}</code></pre>{res_html(rid)}'
                  f'<p><b>Why.</b> {md_lite(why)}</p><p><b>What to do.</b> {md_lite(fix)}</p></article>')
    body += (f'<section class="station wrap" id="x9" data-min="0"><div class="st-head"><h2>Common errors, with MySQL\'s real messages</h2></div>'
             f'<div class="explain"><p>Each was produced on purpose on DB Fiddle (MySQL {VERSION}). Workbench shows the same message after <code>Error Code: nnnn.</code> in the Output panel.</p></div>{erows}</section>')
    return (f'<div class="day" data-day="steps" id="steps" hidden>\n<div class="wrap dayhead"><div class="eyebrow">Tuesday · Lab L1 · step by step</div>'
            f'<h2>The MySQL lab, one step at a time</h2><p>Use this tab to prepare, to catch up, or to check your work after class. The Tuesday tab has the same SQL in a shorter, timed form.</p></div>\n'
            + body + "\n</div>")

def values():
    """Numbers used in the text, all from the DB Fiddle answers."""
    reg = {r[0]: float(r[1]) for r in cells("q1")}
    total = sum(reg.values())
    oct_total, avg = (float(v) for v in cells("c5")[0])
    share = {r[0]: dict(zip(["Apparel", "Electronics", "Grocery", "Home & Kitchen"], map(float, r[1:]))) for r in cells("q7")}
    log = [[r[0], r[1], int(r[2])] for r in cells("e11")]
    fact_rows = int(dict(cells("e9"))["fact_sales"])
    assert abs(total - float(cells("e10")[0][3])) < 1e-6 and fact_rows == 1152
    return dict(reg=reg, total=total, oct_total=oct_total, avg_month=avg, share=share, log=log, fact_rows=fact_rows,
                geo=[r[1:] for r in cells("x_geo")])
