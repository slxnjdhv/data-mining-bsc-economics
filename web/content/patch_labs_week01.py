"""Week 1 labs on the website: links to the lab PDFs, Tue/Wed lesson plans, and an
"Expected output and explanation" box per Tuesday step and per Wednesday challenge.

The explanation boxes are taken from the lab reports (labs/week01/*/report.md, the parts between
<!--web:KEY--> and <!--/web-->), so the website and the PDFs always say the same thing.
Safe to re-run: every insertion sits between markers and is replaced on the next run.
Run after the lab scripts and make_docs.py:  python web/content/patch_labs_week01.py"""
import html, json, os, re
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, "web", "week01_databases_sql.html")
LABS = {"lab1_build_database": "Tuesday", "lab2_joins_having": "Wednesday"}

def chunks(lab):
    md = open(os.path.join(ROOT, "labs", "week01", lab, "report.md"), encoding="utf-8").read()
    out = {}
    for key, body in re.findall(r"<!--web:([\w-]+)-->(.*?)<!--/web-->", md, flags=re.S):
        h = markdown.markdown(body.strip(), extensions=["tables", "fenced_code"])
        h = h.replace("<strong>", "<b>").replace("</strong>", "</b>")
        h = h.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
        h = re.sub(r"<td>(-?\d+(?:\.\d+)?)</td>", r'<td class="num">\1</td>', h)
        h = re.sub(r'<img alt="([^"]*)" src="outputs/([^"]+)"\s*/?>',
                   lambda m: f'<img alt="{m.group(1)}" src="labs/week01/{lab}/outputs/{m.group(2)}" loading="lazy" onerror="this.remove()">', h)
        out[key] = h
    return out

tue, wed = chunks("lab1_build_database"), chunks("lab2_joins_having")
need_tue = [f"{k}-{i}" for k, n in [("create", 3), ("insert", 3), ("break", 4), ("select", 3), ("group", 3), ("change", 1)] for i in range(n)]
assert all(k in tue for k in need_tue), set(need_tue) - set(tue)
assert all(f"ch-{i}" in wed for i in range(1, 13))
ch_list = [wed[f"ch-{i}"] for i in range(1, 13)]

page = open(PAGE, encoding="utf-8").read()

def put(page, start, end, content, anchor, before=False):
    """Replace the text between markers, or insert it next to anchor the first time."""
    block = start + content + end
    if start in page:
        return re.sub(re.escape(start) + ".*?" + re.escape(end), lambda _: block, page, flags=re.S)
    assert page.count(anchor) == 1, anchor
    return page.replace(anchor, block + anchor if before else anchor + block, 1)

def safe_js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")

# ---- CSS ----
CSS = """
.labdocs{margin-top:14px}
.labdocs .lab{max-width:980px}
.labdocs a.btn{text-decoration:none;display:inline-block;color:var(--ink)}
.labdocs a.btn.primary{color:var(--surface)}
details.expl{border:1px solid var(--line);border-radius:8px;padding:8px 12px;background:var(--surface)}
details.expl>summary{cursor:pointer;font-weight:600;color:var(--fk)}
details.expl[open]>summary{margin-bottom:8px}
details.expl .expl-body{display:grid;gap:8px;font-size:.93rem}
details.expl .expl-body p{max-width:80ch}
details.expl .expl-body img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px}
details.expl .expl-body pre{white-space:pre-wrap;background:var(--sunk);padding:6px 10px;border-radius:6px;margin:0}
"""
page = put(page, "/*labs-css-start*/", "/*labs-css-end*/", CSS, "</style>", before=True)

# ---- lesson plans and the lab documents section ----
def plan(rows):
    body = "".join(f'<tr data-from="{f}"><td>{m}</td><td>{s}</td><td>{fa}</td><td>{sd}</td></tr>' for f, m, s, fa, sd in rows)
    return ('<details class="lessonplan" open><summary class="lab-title">60-minute lesson plan</summary><div class="tbl-wrap"><table class="dt">'
            '<thead><tr><th>Minutes</th><th>Station</th><th>Faculty does</th><th>Students do</th></tr></thead><tbody>' + body + '</tbody></table></div></details>')
TUE_PLAN = plan([
    (0, "00–05", "1 Empty database", "Check DB Browser is open on every PC; show New Database, Cancel, Execute SQL", "Make <code>loans.db</code>; open the Execute SQL tab (or Jupyter)"),
    (5, "05–17", "2 Create the tables", "Type Step 1 live; explain types, primary key, foreign key, CHECK", "Run Steps 1–3; look at the Database Structure tab"),
    (17, "17–25", "3 Insert the data", "Explain BEGIN … COMMIT; remind everyone to click Write Changes", "Run Steps 4–6; confirm 38 rows"),
    (25, "25–33", "4 Break the rules", "Class vote on the four predictions, then run them", "Predict on paper, run Steps 7–10, copy each message"),
    (33, "33–43", "5 First queries", "Walk the room: quotes, commas, ORDER BY", "Steps 11–13; press Check on Step 13"),
    (43, "43–55", "6 Average loan by state", "Discuss Punjab's one loan (n = 1) and Rajasthan's arrival", "Steps 14–16; checkpoints 11–13"),
    (55, "55–60", "7 Change one thing, save", "Show Write Changes and Save SQL file", "Step 17; save, push, write one line"),
])
WED_PLAN = plan([
    (0, "00–08", "1 Predict the row counts", "Whole-class vote on each of the four joins, then run", "Predict on paper, then run Part 1"),
    (8, "08–48", "2 Join and HAVING challenges", "Walk the room; Hint before Solution; at minute 30 solve Challenge 7 on the projector", "Basic 1–3 and Intermediate 4–7; Advanced 8–12 if fast"),
    (48, "48–60", "3 Reflect and hand in", "Ask two or three pairs to read their business question aloud", "Write a question and its query, run it, save and push"),
])
def fiddle_box(day, lab, engine, picker, sqlfile, intro, after=""):
    """The 'Do this lab online on DB Fiddle' box with a copy-the-setup-script button."""
    sql = open(os.path.join(ROOT, "labs", "week01", lab, "data", sqlfile), encoding="utf-8").read()
    tid = f"{'mysql' if engine == 'MySQL' else 'pgsql'}-{day}"
    return ('<div class="dbfiddle-box" style="margin-top:10px;border-top:1px solid var(--line);padding-top:10px">'
            '<div class="lab-title">Do this lab online on DB Fiddle (no installation)</div>'
            f'<p>Open DB Fiddle, click <b>Database</b> and choose {picker}. {intro} Every Run starts again from the left box, <b>Schema SQL</b>; '
            f'your questions go in the right box, <b>Query SQL</b>.{after}</p><div class="row">'
            '<a class="btn primary" href="https://www.db-fiddle.com/" target="_blank" rel="noopener">Open DB Fiddle</a>'
            f"<button class=\"btn\" type=\"button\" onclick=\"const t=document.getElementById('{tid}');navigator.clipboard.writeText(t.value)"
            ".then(()=>{this.textContent='Copied: paste it into Schema SQL'},()=>{t.hidden=false;t.select()})\">"
            f'Copy the {engine} setup script</button></div>'
            f'<textarea id="{tid}" readonly hidden aria-label="{engine} setup script">{html.escape(sql)}</textarea></div>')

def docs(day, lab, title, extra, box="", more=""):
    base = f"labs/week01/{lab}"
    return (f'<section class="wrap labdocs" id="{day}-docs"><div class="lab"><div class="lab-title">Lab manual and report</div>'
            f'<p>{title}</p><div class="row">'
            f'<a class="btn primary" href="{base}/manual_SSE.pdf" target="_blank" rel="noopener">Lab manual (PDF)</a>'
            f'<a class="btn" href="{base}/report_SSE.pdf" target="_blank" rel="noopener">Lab report with real outputs (PDF)</a>{more}'
            f'<p class="note">{extra}</p>{box}</div></section>')
TUE_DOCS = docs("tue", "lab1_build_database",
    "The <b>manual</b> gives every step with exact DB Browser clicks and the same code for Jupyter, plus checkpoint questions. "
    "The <b>report</b> shows the real output of every step, each rejected insert's exact SQLite message, and the answers.",
    "Run the steps in order. Step 10 adds Pooja's loan L119, so from Step 11 on the loans table has 17 loans, and every expected output below includes it.",
    more=('<a class="btn primary" href="https://colab.research.google.com/github/slxnjdhv/data-mining-bsc-economics/blob/main/labs/week01/lab1_build_database/lab1_colab.ipynb" '
          'target="_blank" rel="noopener">Do this lab in Google Colab</a></div><p class="note">No installation: the Colab notebook runs the same 17 steps in your browser. '
          'Sign in with your Google account, then choose File &rarr; Save a copy in Drive.</p>'),
    box=fiddle_box("tue", "lab1_build_database", "PostgreSQL", "<b>PostgreSQL</b> &rarr; <b>16</b>", "week01_society_postgres.sql",
        "Build the tables step by step as the manual says (the copy button gives Steps 1–6 in one go, if you fall behind).",
        after=" The manual has a <b>DB Fiddle:</b> line for every step that differs."))
WED_DOCS = docs("wed", "lab2_joins_having",
    "Today's lab is in <b>MySQL 8</b>. The <b>manual</b> shows how to set up on DB Fiddle (MySQL v8) or in MySQL Workbench, lists the warm-up, "
    "the twelve challenges with hints and the checkpoint questions, explains every technical word where it first appears, and ends with a full glossary. "
    "The <b>report</b> has a model query, MySQL's real output, a line-by-line reading and an explanation for every challenge, plus MySQL's real error messages.",
    "Today's database is Tuesday's Steps 1–6: 12 borrowers and <b>16 loans</b>, without Pooja's test loan L119. "
    "The practice boxes on this page run SQLite inside your browser and load it for you; every query in this lab gives the same rows there as in MySQL. "
    "In MySQL Workbench, open <code>week01_society_mysql.sql</code> and run it all with the lightning bolt.",
    more="</div>",
    box=fiddle_box("wed", "lab2_joins_having", "MySQL", "<b>MySQL v8</b>", "week01_society_mysql.sql",
        "Paste the setup script below into <b>Schema SQL</b> once, then check that <code>SELECT COUNT(*) FROM loans;</code> says 16. "
        "If a query has a mistake, DB Fiddle shows MySQL's message in a red <b>Query Error</b> box; the manual's <i>If something goes wrong</i> table explains each one."))

TUE_HEAD = '<div class="wrap dayhead"><div class="eyebrow">Tuesday · Lab L1 (guided) · 60 minutes</div><h2>Build the loan database yourself</h2><p>You start with an empty database. Run each step in order, watch the tables appear, then query them. The same SQL works in DB Browser for SQLite on the lab PCs.</p>'
WED_HEAD = '<div class="wrap dayhead"><div class="eyebrow">Wednesday · Lab L1 (guided) · 60 minutes</div><h2>Joins and HAVING practice</h2><p>The full database from Tuesday is loaded. Predict, then practise, then reflect.</p>'
page = put(page, "<!--labplan-tue-start-->", "<!--labplan-tue-end-->", TUE_PLAN, TUE_HEAD)
page = put(page, "<!--labplan-wed-start-->", "<!--labplan-wed-end-->", WED_PLAN, WED_HEAD)
page = put(page, "<!--labdocs-tue-start-->", "<!--labdocs-tue-end-->", TUE_DOCS, '\n\n<section class="station wrap" id="t1"', before=True)
page = put(page, "<!--labdocs-wed-start-->", "<!--labdocs-wed-end-->", WED_DOCS, '\n<section class="station wrap" id="w1"', before=True)

# Wednesday's database has 16 loans (no L119): say so in the day header
page = page.replace("<p>The full database from Tuesday is loaded. Predict, then practise, then reflect.</p>",
            "<p>Tuesday's database, as built by Steps 1–6 (12 borrowers, 16 loans, 10 states), is loaded. Predict, then practise, then reflect.</p>", 1)

# Wednesday: the explanation box under the challenge console
page = put(page, "<!--chexpl-start-->", "<!--chexpl-end-->",
           '<details class="expl" id="chExpl" hidden><summary>Expected output and explanation</summary><div class="expl-body" id="chExplBody"></div></details>',
           '<div id="chMsg"></div>')

# ---- JS: the explanation data, taken from the reports ----
DATA = f"\nconst LAB_EXP = {safe_js(tue)};\nconst CH_EXP = {safe_js(ch_list)};\n"
page = put(page, "/*labexp-start*/", "/*labexp-end*/", DATA, "const CH = [", before=True)

def once(page, old, new):
    if new in page: return page
    assert page.count(old) == 1, old[:80]
    return page.replace(old, new, 1)

# Tuesday step cards: one collapsible box per step (predict steps show it only after Run)
page = once(page,
    '`<div data-msg></div><div class="tbl-wrap" data-out hidden></div>`;',
    '`<div data-msg></div><div class="tbl-wrap" data-out hidden></div>` +\n'
    '    (LAB_EXP[`${key}-${i}`] ? `<details class="expl" data-expl${st.predict||st.expect?" hidden":""}><summary>Expected output and explanation</summary><div class="expl-body">${LAB_EXP[`${key}-${i}`]}</div></details>` : "");')
page = once(page,
    '    const before = LAB_T.map(t=>countOf(labDb,t));\n',
    '    const before = LAB_T.map(t=>countOf(labDb,t));\n    const ex = card.querySelector("[data-expl]"); if (ex && st.predict) ex.hidden = false;\n')

# "Your turn" steps: the box appears after a correct Check or after Show a solution, as on Wednesday
page = once(page,
    '      card.classList.toggle("ok", okc);\n      if (okc) say("good","Correct.");',
    '      card.classList.toggle("ok", okc);\n      if (okc){ say("good","Correct."); const ex = card.querySelector("[data-expl]"); if (ex) ex.hidden = false; }')
page = once(page,
    'if (sol) sol.addEventListener("click",()=>{ ta.value = st.expect; });',
    'if (sol) sol.addEventListener("click",()=>{ ta.value = st.expect; const ex = card.querySelector("[data-expl]"); if (ex) ex.hidden = false; });')

# Wednesday challenges: the box appears after a correct Check or after Show a solution
page = once(page,
    'function chLoad(){ const c=CH[chI]; $("#chTask").innerHTML=`<b>${chI+1}. ${esc(c.t)}.</b> ${esc(c.task)}`; $("#chMsg").innerHTML="";',
    'function chExpl(show){ const d=$("#chExpl"); if (!d) return; $("#chExplBody").innerHTML = CH_EXP[chI] || ""; d.hidden = !show || !CH_EXP[chI]; if (!show) d.open = false; }\n'
    'function chLoad(){ const c=CH[chI]; $("#chTask").innerHTML=`<b>${chI+1}. ${esc(c.t)}.</b> ${esc(c.task)}`; $("#chMsg").innerHTML=""; chExpl(done.has(chI));')
page = once(page,
    'chRender(); $("#chMsg").innerHTML=`<div class="msg good">Correct. ${done.size} of ${CH.length} done.</div>`; }',
    'chRender(); chExpl(true); $("#chMsg").innerHTML=`<div class="msg good">Correct. ${done.size} of ${CH.length} done. The expected output and explanation are below.</div>`; }')
page = once(page,
    '$("#chMsg").innerHTML=\'<div class="msg info">One possible solution. Run it, then try to write it again from memory.</div>\'; });',
    '$("#chMsg").innerHTML=\'<div class="msg info">One possible solution. Run it, then try to write it again from memory.</div>\'; chExpl(true); });')

# Wednesday is a MySQL lab: neutral wording for the in-page engine, and a note on MySQL
page = page.replace("Pick an answer, then press Run to let SQLite settle it.</p>",
    "Pick an answer, then press Run to let the database settle it. MySQL on DB Fiddle or Workbench gives the same four numbers.</p>", 1)
page = page.replace('<button class="btn small" data-r>Run in SQLite</button>', '<button class="btn small" data-r>Run</button>', 1)
page = page.replace('textContent = `SQLite returns ${n}. ', 'textContent = `The database returns ${n}. ', 1)
if "This box runs SQLite inside your browser" not in page:
  page = page.replace("Aim for all the Basic and Intermediate ones in class; the Advanced ones are for the fastest pairs and for homework. Your progress stays in this browser.</p>",
    "Aim for all the Basic and Intermediate ones in class; the Advanced ones are for the fastest pairs and for homework. Your progress stays in this browser.</p>"
    "<p class=\"note\">This box runs SQLite inside your browser, so its error messages are SQLite's. Run the same query on DB Fiddle (MySQL v8) or in MySQL Workbench to see MySQL's message; "
    "the lab report lists every MySQL message with its fix. One difference to expect: MySQL ignores capitals in text, so <code>'maharashtra'</code> finds the Maharashtra borrowers there but not here.</p>", 1)
page = page.replace("<p>Tuesday's database, as built by Steps 1–6 (12 borrowers, 16 loans, 10 states), is loaded. Predict, then practise, then reflect.</p>",
    "<p>Today's lab is in <b>MySQL 8</b> (DB Fiddle or MySQL Workbench). Tuesday's database, as built by Steps 1–6 (12 borrowers, 16 loans, 10 states), is loaded in this page too. Predict, then practise, then reflect.</p>", 1)

# lesson plan highlight: follow the timer on whichever day is open (was Monday only)
page = once(page,
    'setInterval(()=>{ if (curDay !== "mon") return; const t = $("#clock").textContent.split(":"); const m = +t[0] + (+t[1])/60;\n'
    '  const rows = $$(".lessonplan tbody tr");',
    'setInterval(()=>{ const t = $("#clock").textContent.split(":"); const m = +t[0] + (+t[1])/60;\n'
    '  const rows = $$(`.day[data-day="${curDay}"] .lessonplan tbody tr`);')

open(PAGE, "w", encoding="utf-8").write(page)
print("patched", PAGE, "| Tue boxes:", len(tue), "| Wed boxes:", len(ch_list))
