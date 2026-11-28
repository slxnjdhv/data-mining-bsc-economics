import os, re
D = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(D), "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()
if "teachBtn" in s:
    print("already patched"); raise SystemExit
def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)
css = open(os.path.join(D, "teach_mode.css"), encoding="utf-8").read()
js = open(os.path.join(D, "teach_mode.js"), encoding="utf-8").read()
rep("@media (prefers-reduced-motion:reduce)", css + "@media (prefers-reduced-motion:reduce)")
rep('<a href="#wed" data-day="wed" role="tab">Wed · Lab</a>',
    '<a href="#wed" data-day="wed" role="tab">Wed · Lab</a>\n      <a href="#notes" data-day="notes" role="tab">Notes</a>')
rep('<button class="btn small" id="tReset" title="Reset timer">Reset</button>',
    '<button class="btn small" id="tReset" title="Reset timer">Reset</button>\n      <button class="btn small teachbtn" id="teachBtn" aria-pressed="false" title="Projector view: large text, points one by one, teacher notes. Keys: right arrow next, left arrow back, A answer">Teach mode</button>')
rep('<span>Joins and HAVING practice: 12 challenges, basic to advanced</span></a>',
    '<span>Joins and HAVING practice: 12 challenges, basic to advanced</span></a>\n      <a class="daycard" href="#notes" data-day="notes"><b>Notes</b><span>Detailed notes for the week, worked examples, practice questions</span></a>')
rep(".daycards{display:grid;grid-template-columns:repeat(3,1fr)", ".daycards{display:grid;grid-template-columns:repeat(4,1fr)")
rep('const DAYS = ["mon","tue","wed"];', 'const DAYS = ["mon","tue","wed","notes"];')
rep('a.textContent = (i+1)+" "+(SHORT[s.id] || s.querySelector("h2").textContent); nav.appendChild(a);',
    'a.textContent = SHORT[s.id] ? (i+1)+" "+SHORT[s.id] : s.querySelector("h2").textContent.replace(/^(\\d+)\\.\\s*/, "$1 ").slice(0, 30); nav.appendChild(a);')
rep('the station you should be on lights up.</p></div>',
    'the station you should be on lights up. Press Teach mode to project: key points appear one at a time and teacher notes show.</p><p class="keys">Keys: right arrow shows the next point or station, left arrow goes back, A shows the answer to "Ask the class".</p></div>')
rep("\nroute();\n})();", js + "\nroute();\n})();")
open(P, "w", encoding="utf-8").write(s)
print("patched")
