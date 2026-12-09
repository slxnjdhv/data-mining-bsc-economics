"""Turn any Markdown document into an SSE-branded HTML + PDF (A4, logo header on every page).
Usage: python tools/brand_pdf.py <file.md> "<Document type, e.g. Lab manual>" <week number>
Writes <file>_SSE.html and <file>_SSE.pdf next to the Markdown. Images in the Markdown use paths
relative to the Markdown file. The first line must be '# Title'; the third line is the subtitle."""
import sys, os, re, base64, io, subprocess, datetime
import markdown
from PIL import Image

md_path = os.path.abspath(sys.argv[1]); doctype = sys.argv[2]; week = int(sys.argv[3])
TOOLS = sys.argv[4] if len(sys.argv) > 4 else "Open source only: Python, pandas, scikit-learn, SQLite, LibreOffice, Jupyter"   # optional 4th argument
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "branding", "sse_logo.png")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
base = os.path.splitext(md_path)[0]
OUT_HTML, OUT_PDF = base + "_SSE.html", base + "_SSE.pdf"

im = Image.open(LOGO); im.thumbnail((900, 900)); buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
logo = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

src = open(md_path, encoding="utf-8").read()
lines = src.split("\n")
title = lines[0].lstrip("# ").strip()
meta = lines[2].strip() if len(lines) > 2 else ""
body = markdown.markdown("\n".join(lines[3:]), extensions=["tables", "fenced_code", "md_in_html", "toc"])
body = body.replace("<details>", "<details open>").replace('<details markdown="1">', "<details open>")
toc = "".join(f'<li><a href="#{a}">{re.sub("<.*?>", "", t)}</a></li>' for a, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))

html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{{--sse:#c1272d;--ink:#1d2328;--ink2:#56606a;--line:#d9dde1;--sunk:#f4f5f6;--mark:#ffe680}}
@page{{size:A4;margin:12mm 16mm 10mm}}
*{{box-sizing:border-box}}
body{{font:10.5pt/1.55 "Segoe UI",Calibri,Arial,sans-serif;color:var(--ink);margin:0;background:#fff}}
table.page{{width:100%;border-collapse:collapse;margin:0}} table.page>thead>tr>td,table.page>tfoot>tr>td,table.page>tbody>tr>td{{padding:0;border:0;background:none}}
.runhead{{display:flex;justify-content:space-between;align-items:center;border-bottom:1.2pt solid var(--sse);padding-bottom:2mm;margin-bottom:5mm;font-size:8pt;color:var(--ink2)}}
.runhead img{{height:8mm}}
.runfoot{{margin-top:5mm;font-size:7.5pt;color:var(--ink2);display:flex;justify-content:space-between;border-top:.5pt solid var(--line);padding-top:1.5mm}}
.cover{{page-break-after:always;padding-top:8mm}} .cover img{{width:95mm}}
.cover .band{{margin-top:20mm;border-left:4pt solid var(--sse);padding-left:6mm}}
.cover .kind{{font-size:10pt;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--sse)}}
.cover h1{{font-size:24pt;line-height:1.15;margin:2mm 0 4mm}}
.cover .meta{{font-size:11pt;color:var(--ink2)}}
.cover table{{margin-top:12mm;border-collapse:collapse;font-size:10pt;width:100%}}
.cover td{{padding:2mm 3mm;border-bottom:.5pt solid var(--line)}} .cover td:first-child{{color:var(--ink2);width:42mm}}
.toc{{margin-top:10mm}} .toc h3{{font-size:11pt;color:var(--sse);margin:0 0 2mm}}
.toc ul{{margin:0;padding-left:0;list-style:none;columns:2;font-size:9.5pt;line-height:1.8}} .toc a{{color:var(--ink);text-decoration:none}}
h2{{font-size:15pt;color:var(--sse);margin:8mm 0 3mm;padding-bottom:1.5mm;border-bottom:.6pt solid var(--line);page-break-after:avoid}}
h3{{font-size:11.5pt;margin:5mm 0 2mm;page-break-after:avoid}}
p,li{{orphans:3;widows:3}}
strong{{background:linear-gradient(transparent 58%,var(--mark) 58%);padding:0 .4mm}}
table{{border-collapse:collapse;width:100%;margin:3mm 0;font-size:9pt}}
th{{background:var(--sunk);text-align:left;font-weight:600;border-bottom:1pt solid var(--ink2)}}
th,td{{padding:1.4mm 2.2mm;border-bottom:.4pt solid var(--line);vertical-align:top}} tr{{page-break-inside:avoid}}
code{{font-family:Consolas,"Cascadia Mono",monospace;font-size:8.8pt;background:var(--sunk);padding:0 1mm;border-radius:1mm}}
pre{{background:var(--sunk);border-left:2pt solid var(--sse);padding:2.5mm 3.5mm;overflow-x:auto;page-break-inside:avoid;margin:3mm 0;white-space:pre-wrap}}
pre code{{background:none;padding:0}}
img{{max-width:100%;page-break-inside:avoid}} p:has(> img){{text-align:center}}
blockquote{{margin:3mm 0;padding:2mm 4mm;border-left:3pt solid #2747a8;background:#eef2fc}}
details{{border:.6pt solid var(--line);padding:2mm 4mm;border-radius:1.5mm}} summary{{font-weight:600;color:var(--sse)}}
a{{color:var(--sse)}}
@media screen{{body{{max-width:190mm;margin:0 auto;padding:10mm}}}}
</style></head><body>
<table class="page"><thead><tr><td><div class="runhead"><img src="{logo}" alt="Symbiosis School of Economics"><span>Data Mining (T3761) · B.Sc. Economics · Week {week} · {doctype}</span></div></td></tr></thead>
<tfoot><tr><td><div class="runfoot"><span>Symbiosis School of Economics · for students of this course</span><span>Prepared by Dr. Sulaxan Jadhav</span></div></td></tr></tfoot>
<tbody><tr><td>
<section class="cover"><img src="{logo}" alt="Symbiosis School of Economics">
<div class="band"><div class="kind">{doctype}</div><h1>{title}</h1><div class="meta">{meta}</div></div>
<table><tr><td>Programme</td><td>B.Sc. Economics</td></tr><tr><td>Course</td><td>Data Mining (T3761), 3 credits</td></tr>
<tr><td>Week</td><td>{week} of 15</td></tr><tr><td>Faculty</td><td>Dr. Sulaxan Jadhav</td></tr><tr><td>Tools</td><td>{TOOLS}</td></tr>
<tr><td>Version</td><td>{datetime.date.today():%d %B %Y}</td></tr></table>
<div class="toc"><h3>Contents</h3><ul>{toc}</ul></div></section>
<main>{body}</main>
</td></tr></tbody></table></body></html>"""
open(OUT_HTML, "w", encoding="utf-8").write(html)
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                f"--print-to-pdf={OUT_PDF}", "file:///" + OUT_HTML.replace("\\", "/")], check=True, capture_output=True, timeout=180)
print("wrote", OUT_PDF, os.path.getsize(OUT_PDF), "bytes")
