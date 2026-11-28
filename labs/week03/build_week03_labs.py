"""Build the Week 3 lab documents from real runs. Safe to re-run.

1. Regenerates the fictional survey (seeded) and runs every lab script cell by cell ("# %% Step ..."),
   capturing the printed output of each cell.
2. Fills manual.src.md / solution.src.md placeholders and writes manual.md / report.md:
     {{CODE:lab:n}}  code of cell n          {{OUT:lab:n}}  printed output of cell n
     {{CSV:lab:file:k}}  first k rows of outputs/file as a Markdown table
     {{K:name}}      a number from l1 outputs/key_numbers.json
3. Writes web_steps.json (code, output and explanation per step) for the website builder,
   and a Jupyter notebook version of the L1 script.
Run with the course venv:  d:\\LEctures\\Book\\.venv\\Scripts\\python.exe labs/week03/build_week03_labs.py
"""
import contextlib, io, json, os, re, runpy, subprocess, sys
import pandas as pd

W = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.join(W, "l1_cleaning_household_survey")
P1 = os.path.join(W, "p1_business_understanding")
SCRIPTS = {
    "L1": os.path.join(L1, "code", "lab_l1_clean_survey.py"),
    "C": os.path.join(P1, "code", "track_c_nfhs_first_extract.py"),
    "A": os.path.join(P1, "code", "track_a_german_credit_first_look.py"),
    "B": os.path.join(P1, "code", "track_b_online_retail_first_look.py"),
    "D": os.path.join(P1, "code", "track_d_polish_bankruptcy_first_look.py"),
}
OUTDIR = {"L1": os.path.join(L1, "outputs"), "C": os.path.join(P1, "outputs"), "A": os.path.join(P1, "outputs"),
          "B": os.path.join(P1, "outputs"), "D": os.path.join(P1, "outputs")}


def cells(path):
    """Split a script into (title, code) cells on '# %% ' markers; text before the first marker is a header."""
    src = open(path, encoding="utf-8").read()
    parts = re.split(r"(?m)^# %% ", src)
    out = [("Header", parts[0].strip())]
    for p in parts[1:]:
        title, code = p.split("\n", 1)
        out.append((title.strip(), code.strip("\n")))
    return out


NS = {}


def run_cells(path):
    ns = NS.setdefault(path, {"__file__": path, "__name__": "__main__"})
    res = []
    for title, code in cells(path):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(compile(code, path, "exec"), ns)
        res.append({"title": title, "code": code, "out": buf.getvalue().rstrip()})
    return res


subprocess.run([sys.executable, os.path.join(L1, "data", "make_messy_survey.py")], check=True)
RUNS = {}
for lab, path in SCRIPTS.items():
    print("running", os.path.basename(path)); RUNS[lab] = run_cells(path)
# numbers quoted in the L1 report, read from the lab's own variables after the run
n = NS[SCRIPTS["L1"]]
comp, naive, df, mpce, z, log_m = n["comp"], n["naive"], n["df"], n["mpce"], n["z"], n["log_m"]
KEY = {"rows_raw": len(n["raw"]), "rows_clean": len(df), "n_dup": int(n["n_dup"]), "n_near": int(n["n_near"]),
       "q1": round(n["q1"]), "q3": round(n["q3"]), "iqr": round(n["iqr"]), "upper": round(n["upper"]),
       "iqr_flags": int((mpce > n["upper"]).sum()), "z_flags": int((z.abs() > 3).sum()), "log_flags": int((log_m > n["log_upper"]).sum()),
       "n_imputed": int(df["cons_imputed"].sum()), "raw_mean": round(naive.mean()), "clean_mean": round(df["monthly_cons_rs"].mean()),
       "raw_max": round(naive.max()), "raw_min": round(naive.min()), "clean_median": round(df["monthly_cons_rs"].median()),
       "n_log": len(n["log_df"]), "sd_drop": round(comp.loc["Drop missing rows", "sd"]), "sd_mean": round(comp.loc["Mean imputation", "sd"]),
       "sd_group": round(comp.loc["Group-median imputation", "sd"]), "n_cols_clean": int(df.shape[1])}
KEY = {k: (v.item() if hasattr(v, "item") else v) for k, v in KEY.items()}
json.dump(KEY, open(os.path.join(L1, "outputs", "key_numbers.json"), "w"), indent=1)


def csv_table(lab, name, k):
    df = pd.read_csv(os.path.join(OUTDIR[lab], name))
    df = df.head(int(k)) if int(k) > 0 else df
    df = df.astype(object).fillna("")
    def f(v):
        if isinstance(v, float):
            return f"{v:,.0f}" if abs(v) >= 1000 else (f"{v:g}")
        return str(v).replace("|", "/")
    return "| " + " | ".join(map(str, df.columns)) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n" + \
        "".join("| " + " | ".join(f(v) for v in r) + " |\n" for r in df.itertuples(index=False))


def fill(text):
    text = re.sub(r"\{\{CODE:(\w+):(\d+)\}\}", lambda m: "```python\n" + RUNS[m.group(1)][int(m.group(2))]["code"] + "\n```", text)
    text = re.sub(r"\{\{OUT:(\w+):(\d+)\}\}", lambda m: "```text\n" + RUNS[m.group(1)][int(m.group(2))]["out"] + "\n```", text)
    text = re.sub(r"\{\{CSV:(\w+):([\w.]+):(\d+)\}\}", lambda m: csv_table(m.group(1), m.group(2), m.group(3)), text)
    text = re.sub(r"\{\{K:(\w+)\}\}", lambda m: f"{KEY[m.group(1)]:,}" if isinstance(KEY[m.group(1)], (int, float)) else str(KEY[m.group(1)]), text)
    assert "{{" not in text, re.findall(r"\{\{.*?\}\}", text)[:3]
    return text


for folder in (L1, P1):
    for doc, srcname in (("manual", "manual.src.md"), ("report", "solution.src.md")):
        src = os.path.join(folder, srcname)
        if os.path.exists(src):
            md = fill(open(src, encoding="utf-8").read())
            open(os.path.join(folder, doc + ".md"), "w", encoding="utf-8").write(md)
            print("wrote", os.path.join(folder, doc + ".md"))

# explanations for the website: <!--EXPLAIN lab:n--> ... <!--/EXPLAIN--> inside the reports
web = {}
for folder in (L1, P1):
    rp = os.path.join(folder, "report.md")
    if os.path.exists(rp):
        for lab, n, body in re.findall(r"<!--EXPLAIN (\w+):(\d+)-->(.*?)<!--/EXPLAIN-->", open(rp, encoding="utf-8").read(), flags=re.S):
            web.setdefault(lab, {})[n] = body.strip()
steps = {lab: [{"n": i, "title": c["title"], "code": c["code"], "out": c["out"], "explain": web.get(lab, {}).get(str(i), "")}
               for i, c in enumerate(RUNS[lab]) if i > 0] for lab in RUNS}
json.dump({"steps": steps, "key": KEY}, open(os.path.join(W, "web_steps.json"), "w", encoding="utf-8"), indent=1)

# notebook version of the L1 script (same cells, not executed)
import nbformat
nb = nbformat.v4.new_notebook()
nb.cells.append(nbformat.v4.new_markdown_cell("# Week 3 · Lab L1: clean a messy household-survey extract\n\nFICTIONAL data. Run the cells in order. Charts and tables are saved in `../outputs`."))
for c in cells(SCRIPTS["L1"])[1:]:
    nb.cells.append(nbformat.v4.new_markdown_cell("## " + c[0]))
    nb.cells.append(nbformat.v4.new_code_cell(c[1]))
nbformat.write(nb, os.path.join(L1, "code", "lab_l1_clean_survey.ipynb"))
print("done")
