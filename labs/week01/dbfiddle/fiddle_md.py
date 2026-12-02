"""Read results_dbfiddle.txt (real DB Fiddle / PostgreSQL 16 answers, run 2026-12-01) and render one run as Markdown.
Used by the make_docs.py of both Week 1 labs through the placeholder {{F:run_id}} (or {{F:run_id:Qn}} for one statement)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_RUNS = {}
for block in open(os.path.join(HERE, "results_dbfiddle.txt"), encoding="utf-8").read().split("\n#####\n"):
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
    _RUNS[rid] = run

def esc(v): return v.replace("|", "\\|")

def stmt_md(s):
    if "error" in s:
        return f"DB Fiddle shows a red box: **Query Error:** `{s['error']}`\n"
    if not s["cols"]:
        return "The statement ran without an error; it returns no rows.\n"
    n = len(s["rows"])
    t = "| " + " | ".join(s["cols"]) + " |\n| " + " | ".join("---" for _ in s["cols"]) + " |\n"
    t += "".join("| " + " | ".join(esc(v) for v in r) + " |\n" for r in s["rows"])
    if n == 0:
        return "Output: **0 rows** (only the column headings):\n\n" + t
    return f"Output ({n} row{'s' if n != 1 else ''}):\n\n" + t

def render(spec):
    rid, _, which = spec.partition(":")
    run = _RUNS[rid]
    if which == "v":                                  # one value: first cell of the first result
        return run["q"][0]["rows"][0][0]
    out = []
    if run["schema_errors"]:
        errs = run["schema_errors"]
        out.append(f"The Schema SQL box fails with the error `{errs[0].rsplit(' (x', 1)[0]}`\n")
        if run["first_failed"]:
            out.append(f"The first statement that failed: `{run['first_failed'].strip()}`\n")
        if len(errs) > 1:
            out.append(f"Every later statement in the same transaction then fails with `{errs[1].rsplit(' (x', 1)[0]}`.\n")
    qs = run["q"]
    if which: qs = [qs[int(which[1:]) - 1]]
    out += [stmt_md(s) for s in qs]
    return "\n".join(out)

def all_ids(): return list(_RUNS)

if __name__ == "__main__":
    for k in _RUNS: print("==", k); print(render(k))
