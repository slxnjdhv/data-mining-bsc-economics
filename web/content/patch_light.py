"""White classroom theme, keyword highlighting, entrance animations and a 60-minute lesson plan."""
import os, re
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()
if "lessonplan" in s:
    print("already patched"); raise SystemExit
def rep(a, b, n=1):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, n)

# 1. single white theme: drop the dark blocks, set white surfaces
s = re.sub(r"@media \(prefers-color-scheme: dark\)\{:root:not\(\[data-theme=\"light\"\]\)\{.*?\}\}\n", "", s, count=1, flags=re.S)
s = re.sub(r":root\[data-theme=\"dark\"\]\{.*?\}\n", "", s, count=1, flags=re.S)
s = re.sub(r":root\[data-theme=\"dark\"\] \.term\{[^}]*\}\n", "", s)
s = re.sub(r"@media \(prefers-color-scheme: dark\)\{:root:not\(\[data-theme=\"light\"\]\) \.term\{[^}]*\}\}\n", "", s)
rep("--paper:#f3f6f5; --surface:#ffffff; --sunk:#e9eeec;", "--paper:#ffffff; --surface:#ffffff; --sunk:#f3f5f7;")
rep("  --r:10px;\n}", "  --r:10px; --mark:#ffe680; color-scheme:light;\n}")
# light hero query box
rep(".term{background:var(--ink);color:#e8f0f4;", ".term{background:#fbfcfe;color:var(--ink);border:1px solid var(--line);")
rep("box-shadow:0 12px 30px -18px rgba(0,0,0,.5)}", "box-shadow:0 18px 40px -28px rgba(39,71,168,.45)}")
rep(".term .q .kw{color:#9fb4ff}.term .q .str{color:#ffd28a}.term .q .num{color:#7fe0cf}",
    ".term .q .kw{color:var(--accent);font-weight:600}.term .q .str{color:var(--pk)}.term .q .num{color:var(--fk)}")
rep(".term .caret{display:inline-block;width:.55em;height:1em;background:#e8f0f4;", ".term .caret{display:inline-block;width:.55em;height:1em;background:var(--accent);")
rep(".term th,.term td{text-align:left;padding:3px 8px;border-bottom:1px solid #2a3946}", ".term th,.term td{text-align:left;padding:3px 8px;border-bottom:1px solid var(--line)}")
rep(".term th{color:#9db0bd;font-weight:400}", ".term th{color:var(--ink-2);font-weight:600;background:var(--sunk)}")
rep(".bar{position:sticky;", ".bar{box-shadow:0 1px 0 var(--line),0 6px 18px -16px rgba(19,32,42,.5);position:sticky;")

# 2. keyword highlighting + 3. animations
CSS = """
/* keywords: a highlighter stroke that sweeps in */
.points b,.explain b,.econ b,.ex b,.notes-body strong,.teach-side b+p b{background-image:linear-gradient(var(--mark),var(--mark));background-repeat:no-repeat;background-position:0 88%;background-size:100% 42%;padding:0 2px;border-radius:2px;color:var(--ink)}
.econ b{background-image:none}
.sweep .points b,.sweep .explain b,li.fresh-pt b{animation:sweep .9s cubic-bezier(.3,.8,.3,1) both}
@keyframes sweep{from{background-size:0% 42%}to{background-size:100% 42%}}
li.fresh-pt{animation:ptin .5s cubic-bezier(.2,.8,.2,1) both}
@keyframes ptin{from{opacity:.0;transform:translateX(-14px)}to{opacity:1;transform:none}}
.station.enter .st-head,.station.enter .teach,.station.enter .explain,.station.enter > .lab{animation:rise .6s cubic-bezier(.2,.8,.2,1) both}
.station.enter .teach{animation-delay:.08s}.station.enter .explain{animation-delay:.12s}.station.enter > .lab{animation-delay:.18s}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.st-num{background:var(--accent-soft);color:var(--accent);border-radius:999px;padding:1px 9px;font-weight:600}
.teach-main{box-shadow:0 10px 30px -26px rgba(39,71,168,.6)}
.lessonplan{margin-top:16px;max-width:980px}
.lessonplan td:first-child{font-family:var(--f-mono);white-space:nowrap;color:var(--accent);font-weight:600}
.lessonplan tr.now td{background:var(--hl)}
"""
rep("@media (prefers-reduced-motion:reduce)", CSS + "@media (prefers-reduced-motion:reduce)")

# 4. 60-minute lesson plan on Monday
PLAN = [
 ("00–05", "1 Why a spreadsheet breaks", "Reinhart–Rogoff hook; run the three anomalies", "Predict each anomaly before the click"),
 ("05–11", "2 What a database system does", "Send the query through the DBMS; three levels", "Answer: why can't 500 branches share one Excel file?"),
 ("11–16", "3 The relational model", "Click the seven words; map them to econometrics", "Call out the econometrics word for each"),
 ("16–24", "4 Keys and constraints", "Constraint simulator; Aadhaar-as-key debate; panel key", "Suggest bad inserts; find the (state, year) key"),
 ("24–31", "5 SELECT, WHERE, ORDER BY", "Build three queries live", "Predict row counts before each run"),
 ("31–38", "6 GROUP BY", "Group by purpose; the skewed Agriculture average", "Explain why the mean misleads"),
 ("38–43", "7 WHERE vs HAVING", "Step through the run order; move the slider", "Pair quiz: four WHERE-or-HAVING cards"),
 ("43–50", "8 JOIN", "Play INNER, then LEFT; the double-counting trap", "Spot what changed (Pooja)"),
 ("50–60", "9 Exit ticket and diagnostic", "Collect a show of hands on scores", "5-question exit ticket; 6-question diagnostic"),
]
rows = "".join(f'<tr data-from="{int(m.split("–")[0])}"><td>{m}</td><td>{st}</td><td>{t}</td><td>{u}</td></tr>' for m, st, t, u in PLAN)
LP = ('<details class="lessonplan" open><summary class="lab-title">60-minute lesson plan</summary><div class="tbl-wrap"><table class="dt">'
      '<thead><tr><th>Minutes</th><th>Station</th><th>Faculty does</th><th>Students do</th></tr></thead><tbody>' + rows + '</tbody></table></div></details>')
rep('<p class="keys">', LP + '<p class="keys">')

# JS: entrance animation, sweep on reveal, lesson-plan row follows the timer
JS = """
/* ---------------- entrance animation, keyword sweep, lesson plan follows timer ---------------- */
if (!reduce && "IntersectionObserver" in window){
  const io = new IntersectionObserver(es=>es.forEach(en=>{ if (en.isIntersecting){ en.target.classList.add("enter","sweep"); io.unobserve(en.target); } }), {threshold:.12});
  $$("section.station").forEach(sec=>io.observe(sec));
}
const _setPoints = setPoints;
setPoints = function(block, n){ const before = +block.dataset.shown || 0; _setPoints(block, n);
  if (n > before && n < 99){ const li = block.querySelectorAll(".points li")[n-1]; if (li){ li.classList.remove("fresh-pt"); void li.offsetWidth; li.classList.add("fresh-pt"); } } };
setInterval(()=>{ if (curDay !== "mon") return; const t = $("#clock").textContent.split(":"); const m = +t[0] + (+t[1])/60;
  const rows = $$(".lessonplan tbody tr"); let cur = null; rows.forEach(r=>{ if (m >= +r.dataset.from) cur = r; }); rows.forEach(r=>r.classList.toggle("now", r===cur && m>0)); }, 1000);
"""
rep("\nroute();\n})();", JS + "\nroute();\n})();")
rep("function setPoints(block, n){", "let setPoints = function(block, n){")
rep('`Next point (${n} of ${lis.length})`; }', '`Next point (${n} of ${lis.length})`; };')
open(P, "w", encoding="utf-8").write(s)
print("patched")
