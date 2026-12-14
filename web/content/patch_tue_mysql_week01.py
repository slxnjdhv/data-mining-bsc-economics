"""Week 1 Tuesday tab in MySQL: the step boxes show MySQL 8 code (the code of the lab manual).

The page's engine is SQLite (sql.js), so each box's SQL goes through toLite() before it runs:
CREATE DATABASE / USE lines are dropped and START TRANSACTION becomes BEGIN. Everything else in the lab
(VARCHAR, INT, DECIMAL, the separate FOREIGN KEY line, CHECK) runs unchanged in SQLite.
The break-the-rules steps (7-9) show MySQL's real message and error code, from the DB Fiddle runs
(labs/week01/dbfiddle/results_tue_mysql.txt), next to the in-page engine's wording.
A "Start" box in Part 1 holds CREATE DATABASE week01; USE week01; (it is not numbered, so Steps 1-17 match the manual).
Safe to re-run. Run after patch_labs_week01.py:  python web/content/patch_tue_mysql_week01.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, "web", "week01_databases_sql.html")
DBF = os.path.join(ROOT, "labs", "week01", "dbfiddle")

js = open(os.path.join(DBF, "runs_tue_mysql_compact.js"), encoding="utf-8").read()
PARTS = json.loads(re.search(r"window\.PARTS_T=(\{.*?\});window\.RUNS_T=", js).group(1))
sys_path = __import__("sys").path; sys_path.insert(0, DBF)
from fiddle_md import _DB
R = _DB["mysql"]
MY = {k: R[k]["q"][0]["error"] for k in ("t_s7", "t_s8", "t_s9")}
assert "Duplicate entry 'L101'" in MY["t_s7"] and "loans_ibfk_1" in MY["t_s8"] and "loans_chk_1" in MY["t_s9"]

page = open(PAGE, encoding="utf-8").read()
J = lambda v: json.dumps(v, ensure_ascii=False)

MGR = ("SELECT b.state,\n       COUNT(*)                AS n_loans,\n       ROUND(AVG(l.amount), 1) AS avg_loan_k\nFROM loans l\n"
       "JOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY avg_loan_k DESC, b.state;")

LAB = f"""const MY = {J(PARTS)};
const toLite = s => s.replace(/^[ \\t]*CREATE DATABASE[^;]*;[ \\t]*\\n?/gmi, "").replace(/^[ \\t]*USE[ \\t]+\\w+;[ \\t]*\\n?/gmi, "").replace(/START TRANSACTION;/gi, "BEGIN;");
const LAB = {{
 db:[
  {{t:"Create the database week01", x:"CREATE DATABASE makes an empty database called week01; USE week01 means every table you name from now on is inside it. In Workbench, run both lines with the lightning bolt, refresh SCHEMAS and double-click week01. (This page's engine has one database already, so it just says Done.)",
   sql:MY.DB}}],
 create:[
  {{t:"Create borrowers", x:"Each column gets a name and a data type: VARCHAR(n) is text of up to n characters, INT a whole number, DECIMAL(4,1) an exact number with one decimal. PRIMARY KEY makes borrower_id unique and never empty. NOT NULL forbids blanks. CHECK (age >= 18) is a rule every row must pass. In Workbench, check with DESCRIBE borrowers;",
   sql:MY.CB, ok:d=>hasTable(d,"borrowers")}},
  {{t:"Create loans, linked to borrowers", x:"The last line, FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id), makes borrower_id a foreign key: every loan must point to a borrower who exists. Write it on its own line: MySQL 8 ignores REFERENCES written inside a column line. CHECK (amount > 0) and the list of allowed status values are rules too.",
   sql:MY.CL, ok:d=>hasTable(d,"loans")}},
  {{t:"Create states", x:"A small lookup table: which region each state belongs to. It lets you summarise by region later without typing the region on every borrower. SHOW TABLES; lists all three tables.",
   sql:MY.CS, ok:d=>hasTable(d,"states")}}],
 insert:[
  {{t:"Insert the 12 borrowers", x:"START TRANSACTION and COMMIT wrap the rows in one transaction: they are saved together at COMMIT; ROLLBACK would throw them all away.", sql:MY.IB, ok:d=>countOf(d,"borrowers")>=12}},
  {{t:"Insert the 16 loans", x:"Order matters: borrowers must exist first, or the foreign key rejects the loans. Amounts are in ₹ thousand and rates in % a year.", sql:MY.IL, ok:d=>countOf(d,"loans")>=16}},
  {{t:"Insert the 10 states", x:"The lookup rows. Your database now holds 38 rows in three tables.", sql:MY.IS, ok:d=>countOf(d,"states")>=10}}],
 break:[
  {{t:"Reuse loan ID L101", predict:true, my:{J("Error Code: 1062. " + MY["t_s7"])}, why:"loan_id is the primary key and L101 is taken.", sql:"INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');"}},
  {{t:"A loan for borrower B99", predict:true, my:{J("Error Code: 1452. " + MY["t_s8"])}, why:"There is no borrower B99, so the foreign key (loans_ibfk_1) refuses an orphan loan.", sql:"INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');"}},
  {{t:"A negative amount", predict:true, my:{J("Error Code: 3819. " + MY["t_s9"])}, why:"CHECK (amount > 0) fails; MySQL calls this rule loans_chk_1.", sql:"INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');"}},
  {{t:"Pooja's first loan", predict:true, why:"Every rule passes. Pooja (B12) now has a loan, so Rajasthan appears in today's state averages. Keep it (DB Fiddle: move this line to the bottom of Schema SQL).", sql:"INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');"}}],
 select:[
  {{t:"See every borrower", x:"SELECT * returns all columns. Useful for a first look, but name the columns you need in real work.", sql:"SELECT * FROM borrowers;"}},
  {{t:"Filter and sort", x:"WHERE keeps borrowers earning above ₹6 lakh a year; ORDER BY … DESC puts the highest first.", sql:"SELECT name, state, income_lakh\\nFROM borrowers\\nWHERE income_lakh > 6\\nORDER BY income_lakh DESC;"}},
  {{t:"Your turn: borrowers over 40", x:"Return name and age of borrowers older than 40, oldest first.", sql:"-- your query here\\nSELECT ", expect:"SELECT name, age FROM borrowers WHERE age > 40 ORDER BY age DESC;", ordered:true}}],
 group:[
  {{t:"Loans per purpose", x:"GROUP BY purpose makes one group per purpose; COUNT(*) counts the rows in each. MySQL may list groups in any order, so ORDER BY purpose sorts them.", sql:"SELECT purpose, COUNT(*) AS n_loans\\nFROM loans\\nGROUP BY purpose\\nORDER BY purpose;"}},
  {{t:"Your turn: average income by state", x:"Return each state and the average income_lakh of its borrowers, A to Z by state. (Workbench shows extra decimals, such as 5.45000: the same number.)", sql:"-- your query here\\nSELECT ", expect:"SELECT state, AVG(income_lakh) FROM borrowers GROUP BY state ORDER BY state;"}},
  {{t:"The manager's question: average loan size by state", x:"State is in borrowers and amount is in loans, so the query joins them on borrower_id. Wednesday's lab is all about joins; today, run it and read the answer.", sql:{J(MGR)}}}],
 change:[
  {{t:"Change one thing", x:"Edit the manager's query in one way: keep only Active loans (add WHERE l.status = 'Active' before GROUP BY), use MAX instead of AVG, or group by purpose instead of state. Run it and write one line on what changed and why.", sql:{J(MGR)}, note:true}}]
}};
"""

# 1. the step definitions (regenerated every run)
a = page.index("const MGR = \"SELECT b.state,")
b = page.index("function labFriendly(m){")
page = page[:a] + f"const MGR = {J(MGR)};\n" + LAB + page[b:]

def rep(old, new, count=1):
    global page
    if new in page or (old not in page and "function mysqlMsg(" in page): return  # already moved on by patch_mysql_all_week01.py
    assert old in page, old[:80]
    page = page.replace(old, new, count)

# 2. run the MySQL code through toLite(); show MySQL's own message on Steps 7-9
rep("const res = labDb.exec(ta.value); const last", "const res = labDb.exec(toLite(ta.value)); const last")
rep("try { const mine = labDb.exec(ta.value), want = labDb.exec(st.expect);", "try { const mine = labDb.exec(toLite(ta.value)), want = labDb.exec(st.expect);")
rep('say(right?"good":"bad", `SQLite accepted the row. ${right?"Your prediction was right.":"You predicted Rejected."} ${esc(st.why)}`); }',
    'say(right?"good":"bad", `Accepted (MySQL: 1 row affected). ${right?"Your prediction was right.":"You predicted Rejected."} ${esc(st.why)}`); }')
rep('say(right?"good":"bad", `SQLite says: ${esc(e.message)}. ${right?"Your prediction was right.":"You predicted Accepted."} ${esc(st.why)}`); }',
    'say(right?"good":"bad", `Rejected. ${st.my?`<b>MySQL says:</b> <code>${esc(st.my)}</code> `:""}(This page\'s engine, SQLite, words it: ${esc(e.message)}.) ${right?"Your prediction was right.":"You predicted Accepted."} ${esc(st.why)}`); }')
page = page.replace("say(okAnyway?\"good\":\"bad\", `SQLite says: ${esc(e.message)}.", "say(okAnyway?\"good\":\"bad\", `This page's engine (SQLite) says: ${esc(e.message)}.")
page = page.replace("catch(e){ say(\"bad\", `SQLite says: ${esc(e.message)}. ${esc(labFriendly(e.message))}`); } });",
                    "catch(e){ say(\"bad\", `This page's engine (SQLite) says: ${esc(e.message)}. ${esc(labFriendly(e.message))}`); } });")

# 3. the Part 1 box is not numbered, so Steps 1-17 match the manual
rep('box.appendChild(labCard(st, box.dataset.steps, i, ++n))', 'box.appendChild(labCard(st, box.dataset.steps, i, box.dataset.steps==="db" ? 0 : ++n))')
rep('`<div class="sh"><span class="n">Step ${n}</span>', '`<div class="sh"><span class="n">${n?`Step ${n}`:"Part 1"}</span>')
rep('<button class="btn primary" data-run>Run step ${n}</button>', '<button class="btn primary" data-run>${n?`Run step ${n}`:"Run"}</button>')
rep('<textarea id="labScript" readonly hidden aria-label="Full SQL script"></textarea>\n  </div>',
    '<textarea id="labScript" readonly hidden aria-label="Full SQL script"></textarea>\n  </div>\n  <div class="lab" data-steps="db" style="margin-top:12px"></div>')

# 4. the full script and the copy button: MySQL
FULL = ('const FULL = "-- week01_lab1.sql: Deccan Teaching Credit Society (fictional data). MySQL 8: Steps 1-6.\\n'
    '-- MySQL Workbench: paste into a query tab and press the lightning bolt. DB Fiddle (MySQL v8): paste into Schema SQL.\\n\\n'
    'CREATE DATABASE IF NOT EXISTS week01;\\nUSE week01;\\n\\n" + [...LAB.create, ...LAB.insert].map(x=>x.sql).join("\\n\\n") + "\\n";\n')
a = page.index("const FULL = "); b = page.index('$("#labCopy").addEventListener')
page = page[:a] + FULL + page[b:]
rep('<button class="btn" id="labCopy">Copy the full script for DB Browser</button>', '<button class="btn" id="labCopy">Copy Steps 1–6 as one MySQL script</button>')
rep("Script copied. Paste it into DB Browser's Execute SQL tab.", "Script copied. Paste it into a Workbench query tab, or into DB Fiddle's Schema SQL box.")

# 5. wording on the Tue tab
rep('<div class="econ"><b>On a lab PC:</b> open DB Browser for SQLite, choose New Database, save it as <code>loans.db</code>, and paste each step into the Execute SQL tab. In this page the steps run in your browser instead.</div>',
    '<div class="econ"><b>On a lab PC:</b> open <b>MySQL Workbench</b>, click the <b>Local instance</b> connection, and type each step into one query tab '
    '(run new lines with the lightning bolt, <b>Ctrl+Shift+Enter</b>). <b>At home:</b> DB Fiddle with <b>Database: MySQL v8</b>. '
    'In this page the same MySQL code runs in your browser, for checking.</div>')
rep('<label for="td1">Saved <code>loans.db</code> and the script <code>week01_lab1.sql</code></label>',
    '<label for="td1">Saved the script <code>week01_lab1.sql</code> (Workbench: File → Save Script As; DB Fiddle: Save, and copy the link)</label>')
rep('<label for="td2">Pushed both to your GitHub lab portfolio, in folder <code>week01/</code></label>',
    '<label for="td2">Pushed it to your GitHub lab portfolio, in folder <code>week01/</code> (and left <code>week01</code> on the lab PC for Wednesday)</label>')
page = page.replace('$("#labStatus").textContent = "SQLite could not load. Use DB Browser for SQLite with the script instead.";', '$("#labStatus").textContent = "The in-page engine could not load. Use MySQL Workbench or DB Fiddle with the manual.";', 1)

open(PAGE, "w", encoding="utf-8").write(page)
print("tuesday tab in MySQL | bytes:", len(page.encode()))
