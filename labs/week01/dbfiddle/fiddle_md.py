"""Read the real DB Fiddle answers and render one run as Markdown.
  results_dbfiddle.txt  PostgreSQL 16 runs (2026-12-01)  -> placeholder {{F:run_id}}  (render(spec))
  results_mysql.txt     MySQL 8.4 runs                   -> placeholder {{M:run_id}}  (render(spec, "mysql"))
Add ":Qn" for one statement or ":v" for the first cell."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

def _load(fname):
    runs = {}
    for block in open(os.path.join(HERE, fname), encoding="utf-8").read().split("\n#####\n"):
        lines = block.rstrip("\n").split("\n")
        rid, rest = lines[0].strip(), lines[1:]
        run = {"schema_errors": [], "first_failed": None, "q": []}
        for l in rest:
            if l.startswith("SCHEMA_ERR: "): run["schema_errors"] = l[12:].split(" || ")
            elif l.startswith("FIRST_FAILED: "): run["first_failed"] = l[14:]
            elif l.startswith("Q") and (" ERR: " in l.split("¦")[0] or l[1:].split(" ")[0].isdigit()):
                head = l.split(" ", 1)[1] if " " in l else ""
                if head.startswith("ERR: "): run["q"].append({"error": head[5:]})
                else: run["q"].append({"cols": [c.strip() for c in head.split("¦")] if head.strip() else [], "rows": []})
            elif run["q"] and "rows" in run["q"][-1]:
                run["q"][-1]["rows"].append([c.strip() for c in l.split("¦")])
        runs[rid] = run
    return runs

_DB = {"pg": _load("results_dbfiddle.txt"), "mysql": {**_load("results_mysql.txt"), **_load("results_tue_mysql.txt")}}
_RUNS = _DB["pg"]

def esc(v): return v.replace("|", "\\|")

def code(t):
    """Inline code that survives backticks inside (MySQL quotes names with them)."""
    return f"`` {t} ``" if "`" in t else f"`{t}`"

def stmt_md(s, db="pg"):
    if "error" in s:
        if db == "mysql":
            return f"MySQL refuses it with the error {code(s['error'])}\n"
        return f"DB Fiddle shows a red box: **Query Error:** {code(s['error'])}\n"
    if not s["cols"]:
        return "The statement ran without an error; it returns no rows.\n"
    n = len(s["rows"])
    t = "| " + " | ".join(s["cols"]) + " |\n| " + " | ".join("---" for _ in s["cols"]) + " |\n"
    t += "".join("| " + " | ".join(esc(v) for v in r) + " |\n" for r in s["rows"])
    if n == 0:
        return "Output: **0 rows** (only the column headings):\n\n" + t
    return f"Output ({n} row{'s' if n != 1 else ''}):\n\n" + t

def render(spec, db="pg"):
    rid, _, which = spec.partition(":")
    run = _DB[db][rid]
    if which == "v":                                  # one value: first cell of the first result
        return run["q"][0]["rows"][0][0]
    if which.startswith("Q") and which.endswith("v"):  # one value: first cell of statement n  (":Q3v")
        return run["q"][int(which[1:-1]) - 1]["rows"][0][0]
    out = []
    if run["schema_errors"]:
        errs = run["schema_errors"]
        out.append(f"The Schema SQL box fails with the error {code(errs[0].rsplit(' (x', 1)[0])}\n")
        if run["first_failed"]:
            out.append(f"The first statement that failed: {code(run['first_failed'].strip())}\n")
        if len(errs) > 1:
            out.append(f"Every later statement in the same transaction then fails with {code(errs[1].rsplit(' (x', 1)[0])}.\n")
    qs = run["q"]
    if which: qs = [qs[int(which[1:]) - 1]]
    out += [stmt_md(s, db) for s in qs]
    return "\n".join(out)

def all_ids(db="pg"): return list(_DB[db])

if __name__ == "__main__":
    import sys
    db = sys.argv[1] if len(sys.argv) > 1 else "pg"
    for k in _DB[db]: print("==", k); print(render(k, db))
