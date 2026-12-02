"""Do Lab 1 step by step: fill every 'your turn' cell, prediction and checkpoint in lab1_colab.ipynb,
run the whole notebook with a real Python kernel, and save the completed copy with all outputs as
lab1_colab_solved.ipynb (plus an HTML copy to read in any browser).
Run with the course venv:  d:\\LEctures\\Book\\.venv\\Scripts\\python.exe code/make_colab_solved.py"""
import copy, json, os, re
import nbformat
from nbclient import NotebookClient

HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(HERE)
SRC = os.path.join(LAB, "lab1_colab.ipynb"); OUT = os.path.join(LAB, "lab1_colab_solved.ipynb")
SOL = open(os.path.join(HERE, "solutions.src.md"), encoding="utf-8").read()
CP = {int(n): t.strip() for n, t in re.findall(r"\*\*Checkpoint (\d+)\.\*\* (.+)", SOL)}

nb = nbformat.read(SRC, as_version=4)
preds = {"L101": "Rejected", "L117": "Rejected", "L118": "Rejected", "L119": "Accepted"}
for c in nb.cells:
    s = c.source
    if c.cell_type == "markdown":
        # write each checkpoint answer under its question
        def fill(m):
            n = int(m.group(1)); return m.group(0).replace("*Your answer:*", f"*Your answer:* {CP[n]}")
        s = re.sub(r"\*\*Checkpoint (\d+)\.\*\*[^\n]*\n\*Your answer:\*", fill, s)
        s = s.replace("**What changed, in one line:**", "**What changed, in one line:** with change (a), WHERE removes the repaid "
                      "and defaulted loans before grouping, so only Active loans are averaged and Punjab, Bihar and West Bengal drop out.")
        if s.startswith("# Week 1 · Lab 1"):
            s = s.replace("# Week 1 · Lab 1 · Build the loan database yourself",
                          "# Week 1 · Lab 1 · Build the loan database yourself: COMPLETED RUN\n\n"
                          "> This copy was run from top to bottom. Every output below is real output from SQLite. "
                          "Your-turn cells, predictions and checkpoints are filled in.")
    else:
        for lid, p in preds.items():
            if f"VALUES('{lid}'" in s: s = s.replace("-- My prediction (Accepted / Rejected): ", f"-- My prediction (Accepted / Rejected): {p}")
        if "check=over40" in s: s = "%%sql check=over40\nSELECT name, age\nFROM borrowers\nWHERE age > 40\nORDER BY age DESC;"
        if "check=income_by_state" in s: s = "%%sql check=income_by_state\nSELECT state, AVG(income_lakh)\nFROM borrowers\nGROUP BY state;"
        if s.startswith("new_database()"): s = "# Start again: not needed, every step worked.\n# new_database()\ndisplay(Markdown(table_sizes()))"
    c.source = s

# Step 17 (second copy of the manager's query): apply change (a)
mgr_cells = [c for c in nb.cells if c.cell_type == "code" and "JOIN borrowers b" in c.source]
mgr_cells[-1].source = mgr_cells[-1].source.replace("GROUP BY b.state", "WHERE l.status = 'Active'\nGROUP BY b.state")

NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": LAB}}).execute()
errs = [o for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error"]
nbformat.write(nb, OUT)
print("wrote", OUT, "| python errors:", len(errs))
for e in errs: print(e["ename"], e["evalue"])

try:
    from nbconvert import HTMLExporter
    body, _ = HTMLExporter().from_notebook_node(nb)
    open(OUT.replace(".ipynb", ".html"), "w", encoding="utf-8").write(body); print("wrote html")
except Exception as e:
    print("html skipped:", e)
