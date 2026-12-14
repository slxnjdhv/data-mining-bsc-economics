"""Build the GitHub Pages site in docs/: a course home page plus one folder per week.
Each week folder gets index.html (standalone copy of the artifact page), the notes PDF, and
labs/<lab>/manual_SSE.pdf + report_SSE.pdf, matching the relative links inside the page."""
import os, re, shutil, glob
ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")
WEEKS = [  # (week, topic, page) — a week appears only once its page exists
    ("01", "Databases, keys and SQL", "web/week01_databases_sql.html"),
    ("02", "Data warehouses, ETL, OLAP and the data mining process", "web/week02_warehouses_olap.html"),
    ("03", "Data cleaning, feature engineering and project kick-off", "web/week03_data_cleaning.html"),
    ("04", "Exploratory data analysis, dashboards and data preparation", "web/week04_eda_dashboards.html"),
    ("05", "Prediction vs causal inference; regression and a first tree", "web/week05_prediction_vs_causation.html"),
]

def standalone(src):
    body = open(os.path.join(ROOT, src), encoding="utf-8").read()
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}body{margin:0}[hidden]{display:none!important}img{max-width:100%}</style>\n'
            + body + "\n</html>\n")

os.makedirs(DOCS, exist_ok=True)
rows = []
for wk, topic, page in WEEKS:
    if not os.path.exists(os.path.join(ROOT, page)):
        continue
    d = os.path.join(DOCS, f"week{wk}"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(standalone(page))
    notes = os.path.join(ROOT, "notes", f"week{wk}_notes_SSE.pdf")
    links = [f'<a href="week{wk}/">Open the week</a>']
    if os.path.exists(notes):
        shutil.copy(notes, d); links.append(f'<a href="week{wk}/week{wk}_notes_SSE.pdf">Notes</a>')
    for pdf in sorted(glob.glob(os.path.join(ROOT, "labs", f"week{wk}", "*", "*_SSE.pdf"))):
        lab = os.path.basename(os.path.dirname(pdf))
        # pages link either labs/<lab>/… or labs/weekNN/<lab>/… : serve both, with the charts
        for dst in (os.path.join(d, "labs", lab), os.path.join(d, "labs", f"week{wk}", lab)):
            os.makedirs(os.path.join(dst, "outputs"), exist_ok=True)
            shutil.copy(pdf, dst)
            for png in glob.glob(os.path.join(os.path.dirname(pdf), "outputs", "*.png")):
                shutil.copy(png, os.path.join(dst, "outputs"))
            # the lab's MySQL files (setup, catch-up, all steps), so the page's Download buttons work
            for sql in glob.glob(os.path.join(os.path.dirname(pdf), "data", "*_mysql.sql")) + glob.glob(os.path.join(os.path.dirname(pdf), "code", "*.sql")):
                shutil.copy(sql, dst)
        kind = "manual" if "manual" in os.path.basename(pdf) else "report"
        links.append(f'<a href="week{wk}/labs/{lab}/{os.path.basename(pdf)}">{lab.replace("_"," ")} · {kind}</a>')
    rows.append(f'<tr><td>Week {int(wk)}</td><td>{topic}</td><td>{"<br>".join(links)}</td></tr>')

open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Data Mining for Economics</title>
<style>
body{{margin:0;font:16px/1.6 "Segoe UI",system-ui,sans-serif;color:#13202a;background:#fff}}
main{{max-width:960px;margin:0 auto;padding:40px 16px}}
h1{{font-size:2.2rem;margin:.2em 0}} .eyebrow{{text-transform:uppercase;letter-spacing:.08em;font-size:.8rem;color:#4b5b66;font-weight:600}}
table{{border-collapse:collapse;width:100%;margin-top:24px}} th,td{{text-align:left;padding:10px;border-bottom:1px solid #d3dcdf;vertical-align:top}}
th{{background:#f3f5f7}} a{{color:#2747a8}}
</style></head><body><main>
<div class="eyebrow">Symbiosis School of Economics · B.Sc. Economics</div>
<h1>Data Mining for Economics</h1>
<p>Course code T3761 · 3 credits · 15 weeks of three 1-hour sessions. Each week has one interactive page (Monday, Tuesday, Wednesday and Notes tabs), detailed notes, and for every lab a student manual and a lab report with real outputs. All tools are open source.</p>
<table><thead><tr><th>Week</th><th>Topic</th><th>Materials</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<p style="margin-top:28px;color:#4b5b66;font-size:.9rem">Faculty: Dr. Sulaxan Jadhav. Fictional teaching datasets are labelled as such; real datasets name their source.</p>
</main></body></html>
""")
open(os.path.join(DOCS, ".nojekyll"), "w").close()
print("docs built:", [r[:20] for r in rows])
