"""Build the GitHub Pages site in docs/: a course home page plus one folder per week.
The artifact pages have no <!doctype>/<head>; this wraps them as standalone pages."""
import os, re, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")
WEEKS = [("01", "Databases, keys and SQL", "web/week01_databases_sql.html", "notes/week01_notes_SSE.pdf")]

def standalone(src):
    body = open(os.path.join(ROOT, src), encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", body).group(1)
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}body{margin:0}[hidden]{display:none!important}img{max-width:100%}</style>\n'
            + body.replace(f"<title>{title}</title>", f"<title>{title}</title>", 1) + "\n</html>\n")

os.makedirs(DOCS, exist_ok=True)
rows = []
for wk, topic, page, pdf in WEEKS:
    d = os.path.join(DOCS, f"week{wk}"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(standalone(page))
    if os.path.exists(os.path.join(ROOT, pdf)):
        shutil.copy(os.path.join(ROOT, pdf), os.path.join(d, os.path.basename(pdf)))
    rows.append(f'<tr><td>Week {int(wk)}</td><td>{topic}</td><td><a href="week{wk}/">Open the week</a></td>'
                f'<td><a href="week{wk}/{os.path.basename(pdf)}">Notes (PDF)</a></td></tr>')

open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Data Mining for Economics</title>
<style>
body{{margin:0;font:16px/1.6 "Segoe UI",system-ui,sans-serif;color:#13202a;background:#fff}}
main{{max-width:900px;margin:0 auto;padding:40px 16px}}
h1{{font-size:2.2rem;margin:.2em 0}} .eyebrow{{text-transform:uppercase;letter-spacing:.08em;font-size:.8rem;color:#4b5b66;font-weight:600}}
table{{border-collapse:collapse;width:100%;margin-top:24px}} th,td{{text-align:left;padding:10px;border-bottom:1px solid #d3dcdf}}
th{{background:#f3f5f7}} a{{color:#2747a8}}
</style></head><body><main>
<div class="eyebrow">Symbiosis School of Economics · B.Sc. Economics</div>
<h1>Data Mining for Economics</h1>
<p>Course code T3761 · 3 credits · 15 weeks of one theory session and two lab or project sessions. Each week has one interactive page with Monday, Tuesday and Wednesday tabs and detailed notes.</p>
<table><thead><tr><th>Week</th><th>Topic</th><th>Interactive page</th><th>Notes</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<p style="margin-top:28px;color:#4b5b66;font-size:.9rem">Faculty: Dr. Sulaxan Jadhav. Datasets used in class are fictional unless a source is named.</p>
</main></body></html>
""")
open(os.path.join(DOCS, ".nojekyll"), "w").close()
print("docs built:", [w[0] for w in WEEKS])
