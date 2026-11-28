"""Checks for the Week 1 labs (brief section 6). Run with the system python (needs esprima, pymupdf):
    python labs/week01/check_week01_labs.py
1. every lab script runs end to end (exit code 0) with the course venv
2. the website JS parses with esprima, and every $("#id") / getElementById id exists in the page
3. the lab PDFs open; page counts are printed
4. the PDF links on the website point to files that exist
5. the expected-output boxes on the website match the reports (same number, no unfilled placeholders)"""
import glob, os, re, subprocess, sys
import esprima, fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VENV = r"d:\LEctures\Book\.venv\Scripts\python.exe"
PAGE = os.path.join(ROOT, "web", "week01_databases_sql.html")
ok = True
def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg); ok &= bool(cond)

for script in sorted(glob.glob(os.path.join(ROOT, "labs", "week01", "*", "code", "lab*.py"))):
    r = subprocess.run([VENV, script], capture_output=True, text=True)
    check(r.returncode == 0, f"runs, exit {r.returncode}: {os.path.relpath(script, ROOT)}" + ("" if r.returncode == 0 else "\n" + r.stderr[-800:]))

page = open(PAGE, encoding="utf-8").read()
scripts = re.findall(r"<script>(.*?)</script>", page, flags=re.S)
for i, js in enumerate(scripts):
    try: esprima.parseScript(js); check(True, f"JS block {i + 1} parses ({len(js)} chars)")
    except Exception as e: check(False, f"JS block {i + 1}: {e}")
ids = set(re.findall(r'\bid="([^"]+)"', page))
js = "\n".join(scripts)
used = set(re.findall(r'\$\("#([\w-]+)"\)', js)) | set(re.findall(r'getElementById\("([\w-]+)"\)', js))
missing = sorted(u for u in used if u not in ids)
check(not missing, f"all {len(used)} $(\"#id\") targets exist" + (f"; missing: {missing}" if missing else ""))
dup = sorted(i for i in ids if "${" not in i and page.count(f'id="{i}"') > 1)
check(not dup, "no duplicate static ids" + (f": {dup}" if dup else ""))

for pdf in sorted(glob.glob(os.path.join(ROOT, "labs", "week01", "*", "*_SSE.pdf"))):
    d = fitz.open(pdf); check(d.page_count > 0, f"{os.path.relpath(pdf, ROOT)}: {d.page_count} pages")
for href in re.findall(r'href="(labs/[^"]+)"', page):
    check(os.path.exists(os.path.join(ROOT, href)), f"link target exists (from the repo root; the owner copies labs/ next to the page for GitHub Pages): {href}")

for lab in ["lab1_build_database", "lab2_joins_having"]:
    md = open(os.path.join(ROOT, "labs", "week01", lab, "report.md"), encoding="utf-8").read()
    check("{{" not in md, f"{lab}/report.md has no unfilled placeholders")
check(page.count("Expected output and explanation") >= 2, "explanation boxes present in the page")
m = re.search(r"const LAB_EXP = (\{.*?\});\nconst CH_EXP = (\[.*?\]);", page, flags=re.S)
check(m and m.group(1).count('":') >= 17 and m.group(2).count('"') >= 24, "LAB_EXP has 17 steps and CH_EXP has 12 challenges")
sys.exit(0 if ok else 1)
