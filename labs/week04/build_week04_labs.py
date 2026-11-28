"""Build the Week 4 lab documents from real runs. Safe to re-run.

1. Runs every lab script cell by cell ("# %% Step ...") and captures the printed output of each cell.
2. Fills manual.src.md / solution.src.md placeholders and writes manual.md / report.md:
     {{CODE:lab:n}}  code of cell n          {{OUT:lab:n}}  printed output of cell n
     {{CSV:lab:file:k}}  first k rows of outputs/file as a Markdown table (k = 0: all rows)
     {{K:name}}      a number from key_numbers.json (computed below from the scripts' own variables)
3. Writes web_steps.json (code, output and explanation per step) for the website builder,
   and a Jupyter notebook version of the L1 script and of the Track B script.
The optional Streamlit app is NOT run (Streamlit is not installed); it is only compiled to check its syntax.
Run with the course venv:  d:\\LEctures\\Book\\.venv\\Scripts\\python.exe labs/week04/build_week04_labs.py
"""
import contextlib, io, json, os, py_compile, re, sys
import pandas as pd

W = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.join(W, "l1_eda_nfhs_dashboard")
P2 = os.path.join(W, "p2_data_preparation")
SCRIPTS = {
    "L1": os.path.join(L1, "code", "lab_l1_eda_dashboard.py"),
    "B": os.path.join(P2, "code", "track_b_clean_online_retail.py"),
    "A": os.path.join(P2, "code", "track_a_german_credit_prep.py"),
    "C": os.path.join(P2, "code", "track_c_nfhs_prep.py"),
    "D": os.path.join(P2, "code", "track_d_polish_bankruptcy_prep.py"),
}
OUTDIR = {"L1": os.path.join(L1, "outputs"), "B": os.path.join(P2, "outputs"), "A": os.path.join(P2, "outputs"),
          "C": os.path.join(P2, "outputs"), "D": os.path.join(P2, "outputs")}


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


py_compile.compile(os.path.join(L1, "code", "optional_streamlit_dashboard.py"), doraise=True)   # syntax check only
RUNS = {}
for lab, path in SCRIPTS.items():
    print("running", os.path.basename(path)); RUNS[lab] = run_cells(path)

n = NS[SCRIPTS["L1"]]
b = NS[SCRIPTS["B"]]
df, states, logb = n["df"], n["states"], pd.DataFrame(b["log"])
step = lambda k: logb.set_index("step").loc[k]
KEY = {"n_dist": len(df), "n_states": int(df["State"].nunique()), "median": round(n["med"], 1), "q1": round(n["q1"], 1), "q3": round(n["q3"], 1),
       "iqr": round(n["q3"] - n["q1"], 1), "min": float(df["stunted_pct"].min()), "max": float(df["stunted_pct"].max()), "n40": n["n40"],
       "n40_first": int(n["by40"].iloc[0]), "n40_first_state": n["by40"].index[0], "n40_second": int(n["by40"].iloc[1]), "n40_second_state": n["by40"].index[1],
       "r": round(n["r"], 2), "slope": round(n["slope"], 3), "slope10": round(10 * n["slope"], 1), "intercept": round(n["intercept"], 2),
       "r_within": round(n["r_within"], 2), "r_between": round(n["r_between"], 2),
       "skew_stunt": round(df["stunted_pct"].skew(), 2), "skew_oop": round(n["oop"].skew(), 2), "skew_logoop": round(float(n["np"].log(n["oop"]).skew()), 2),
       "oop_median": round(n["oop"].median()), "oop_mean": round(n["oop"].mean()), "oop_max": round(n["oop"].max()), "n_caution_oop": int(n["caution"].get(39, 0)),
       "top_state": states.index[0], "top_state_median": float(states.iloc[0]["median"]), "low_state": states.index[-1], "low_state_median": float(states.iloc[-1]["median"]),
       "b_raw": int(b["profile"]["invoice lines"]), "b_dup": int(b["profile"]["exact duplicate lines"]), "b_c_raw": int(b["profile"]["cancellation lines (invoice starts with C)"]),
       "b_negq_raw": int(b["profile"]["lines with quantity < 0"]), "b_zero_raw": int(b["profile"]["lines with price = 0"]), "b_negp_raw": int(b["profile"]["lines with price < 0"]),
       "b_nocust_raw": int(b["profile"]["lines with no Customer ID"]), "b_nodesc_raw": int(b["profile"]["lines with no Description"]),
       "b_overlap_inv": len(b["both"]), "b_overlap_lines": int(b["a"].isin(b["both"]).sum()),
       "b_s4": int(step(4)["rows_removed"]), "b_s5": int(step(5)["rows_removed"]), "b_s6": int(step(6)["rows_removed"]), "b_s7": int(step(7)["rows_removed"]),
       "b_s8": int(step(8)["rows_removed"]), "b_s9": int(step(9)["rows_removed"]),
       "b_v4": int(step(4)["value_removed_gbp"]), "b_v5": int(step(5)["value_removed_gbp"]), "b_v7": int(step(7)["value_removed_gbp"]),
       "b_v8": int(step(8)["value_removed_gbp"]), "b_v9": int(step(9)["value_removed_gbp"]), "b_sales": len(b["sales"]), "b_cust_lines": len(b["cust_lines"]),
       "b_customers": len(b["customers"]), "b_rev_sales": round(b["sales"]["revenue_gbp"].sum() / 1e6, 2), "b_rev_raw": round(b["RAW"]["revenue"] / 1e6, 2),
       "b_invoices": int(b["sales"]["Invoice"].nunique()), "b_nocust_pct": round(100 * b["miss"].mean(), 1),
       "b_cache_mb": round(os.path.getsize(b["CACHE"]) / 1e6, 1), "b_sales_mb": round(os.path.getsize(os.path.join(OUTDIR["B"], "trackB_sales_clean.csv.gz")) / 1e6, 1)}
KEY = {k: (v.item() if hasattr(v, "item") else v) for k, v in KEY.items()}
json.dump(KEY, open(os.path.join(L1, "outputs", "key_numbers.json"), "w"), indent=1)
assert KEY["b_raw"] - KEY["b_s4"] - KEY["b_s5"] - KEY["b_s6"] - KEY["b_s7"] - KEY["b_s8"] == KEY["b_sales"]
assert KEY["b_sales"] - KEY["b_s9"] == KEY["b_cust_lines"]
for f in os.listdir(OUTDIR["B"]) + os.listdir(os.path.join(OUTDIR["B"], "cache")):
    p = os.path.join(OUTDIR["B"], f) if os.path.exists(os.path.join(OUTDIR["B"], f)) else os.path.join(OUTDIR["B"], "cache", f)
    assert os.path.getsize(p) < 20e6, (f, os.path.getsize(p))       # nothing over 20 MB may be committed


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


for folder in (L1, P2):
    for doc, srcname in (("manual", "manual.src.md"), ("report", "solution.src.md")):
        src = os.path.join(folder, srcname)
        if os.path.exists(src):
            md = fill(open(src, encoding="utf-8").read())
            open(os.path.join(folder, doc + ".md"), "w", encoding="utf-8").write(md)
            print("wrote", os.path.join(folder, doc + ".md"))

# explanations for the website: <!--EXPLAIN lab:n--> ... <!--/EXPLAIN--> inside the reports
web = {}
for folder in (L1, P2):
    rp = os.path.join(folder, "report.md")
    if os.path.exists(rp):
        for lab, k, body in re.findall(r"<!--EXPLAIN (\w+):(\d+)-->(.*?)<!--/EXPLAIN-->", open(rp, encoding="utf-8").read(), flags=re.S):
            web.setdefault(lab, {})[k] = body.strip()
steps = {lab: [{"n": i, "title": c["title"], "code": c["code"], "out": c["out"], "explain": web.get(lab, {}).get(str(i), "")}
               for i, c in enumerate(RUNS[lab]) if i > 0] for lab in RUNS}
json.dump({"steps": steps, "key": KEY}, open(os.path.join(W, "web_steps.json"), "w", encoding="utf-8"), indent=1)

# notebook versions (same cells, not executed here; the review executes them with nbclient)
import nbformat
for lab, folder, name, title in (("L1", L1, "lab_l1_eda_dashboard", "Week 4 · Lab L1: EDA and a one-page dashboard on NFHS-5 districts"),
                                 ("B", P2, "track_b_clean_online_retail", "Week 4 · Studio P2 · Track B: cleaning Online Retail II")):
    nb = nbformat.v4.new_notebook()
    nb.cells.append(nbformat.v4.new_markdown_cell(f"# {title}\n\nReal data. Run the cells in order. Charts and tables are saved in `../outputs`."))
    head = cells(SCRIPTS[lab])[0][1]
    if any(l.strip() and not l.lstrip().startswith("#") for l in head.splitlines()):      # the header holds set-up code
        nb.cells.append(nbformat.v4.new_markdown_cell("## Set up: folders, the cache file and the cleaning-log helper"))
        nb.cells.append(nbformat.v4.new_code_cell(head))
    for c in cells(SCRIPTS[lab])[1:]:
        nb.cells.append(nbformat.v4.new_markdown_cell("## " + c[0]))
        nb.cells.append(nbformat.v4.new_code_cell(c[1]))
    nbformat.write(nb, os.path.join(folder, "code", name + ".ipynb"))
print("done")
