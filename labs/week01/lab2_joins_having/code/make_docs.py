"""Fill code/solutions.src.md with the real outputs in outputs/ and write report.md, then brand both PDFs.

Placeholders in code/solutions.src.md:
  {{T:file.csv}}       the whole CSV as a Markdown table, with "Output (n rows):" above it
  {{V:file.csv:col}}   one value: column col of the first row
  {{F:run_id}}         a real DB Fiddle (PostgreSQL 16) answer from ../dbfiddle/results_dbfiddle.txt
  {{M:run_id}}         a real DB Fiddle (MySQL 8) answer from ../dbfiddle/results_mysql.txt  (add :Qn or :v)
Run the lab script first, then:  python code/make_docs.py   (from the lab folder or anywhere)
Set NO_PDF=1 to skip the PDFs."""
import math, os, re, subprocess, sys
from pathlib import Path
import pandas as pd

LAB = Path(__file__).resolve().parent.parent
OUT = LAB / "outputs"
ROOT = LAB.parents[2]                      # the course repository

def fmt(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return "NULL"
    if isinstance(v, float): return f"{v:g}" if abs(v - round(v, 3)) < 1e-9 else f"{v:.3f}"
    return str(v).replace("|", "\\|")

def table(name):
    df = pd.read_csv(OUT / name, keep_default_na=True)
    n = len(df)
    t = "| " + " | ".join(df.columns) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n"
    t += "".join("| " + " | ".join(fmt(v) for v in row) + " |\n" for row in df.itertuples(index=False))
    return f"Output ({n} row{'s' if n != 1 else ''}):\n\n{t}"

def value(name, col):
    return fmt(pd.read_csv(OUT / name).iloc[0][col])

src = (LAB / "code" / "solutions.src.md").read_text(encoding="utf-8")
md = re.sub(r"\{\{T:([^}]+)\}\}", lambda m: table(m.group(1)), src)
md = re.sub(r"\{\{V:([^}:]+):([^}]+)\}\}", lambda m: value(m.group(1), m.group(2)), md)
sys.path.insert(0, str(LAB.parent / "dbfiddle"))           # DB Fiddle (PostgreSQL 16) real outputs
from fiddle_md import render as fiddle
md = re.sub(r"\{\{F:([^}]+)\}\}", lambda m: fiddle(m.group(1)), md)
md = re.sub(r"\{\{M:([^}]+)\}\}", lambda m: fiddle(m.group(1), "mysql"), md)
left = re.findall(r"\{\{.*?\}\}", md)
assert not left, f"unfilled placeholders: {left}"
(LAB / "report.md").write_text(md, encoding="utf-8")
print("wrote", LAB / "report.md")

if not os.environ.get("NO_PDF"):
    brand = ROOT / "tools" / "brand_pdf.py"
    for doc, kind in [("manual.md", "Lab manual"), ("report.md", "Lab report")]:
        subprocess.run(["python", str(brand), str(LAB / doc), kind, "1",
                        "Free: MySQL 8 on DB Fiddle (in the browser) or MySQL Workbench (lab PCs)"], check=True)
