"""Review fixes: Wednesday console column stretch; nav pill follows scroll position."""
import os
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()
if "navFollow" in s:
    print("already patched"); raise SystemExit
old = '<div style="display:grid;gap:10px">\n        <div class="msg info" id="chTask"></div>'
assert old in s
s = s.replace(old, '<div style="display:grid;gap:10px;align-content:start">\n        <div class="msg info" id="chTask"></div>', 1)
JS = """
/* navFollow: when the class timer is not running, the bar highlights the station on screen */
function navFollow(){ if (tStart) return; const ss = $$(`.day[data-day="${curDay}"] section.station`); let cur = null;
  ss.forEach(x=>{ if (x.getBoundingClientRect().top < window.innerHeight*0.4) cur = x; });
  $$("#nav a").forEach(a=>{ const on = !!cur && a.dataset.s === cur.id; a.classList.toggle("now", on); if (on && a.scrollIntoView) { const n = $("#nav"); n.scrollLeft = (a.getBoundingClientRect().left - n.getBoundingClientRect().left) + n.scrollLeft - n.clientWidth/2 + a.clientWidth/2; } }); }
let navT = null; window.addEventListener("scroll", ()=>{ clearTimeout(navT); navT = setTimeout(navFollow, 80); }, {passive:true});
window.addEventListener("hashchange", ()=>setTimeout(navFollow, 120));
"""
s = s.replace("\nroute();\n})();", JS + "\nroute();\nsetTimeout(navFollow, 150);\n})();", 1)
open(P, "w", encoding="utf-8").write(s)
print("patched")
