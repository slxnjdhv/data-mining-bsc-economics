"""Read the real DB Fiddle answers (results.txt, MySQL 8.4) and the steps (steps.json) for the Week 2 documents and page.
  RUNS[id] = {"engine": "8.4.8", "q": [statement, ...]}; a statement is {"cols": [...], "rows": [[...]]},
  {"error": "..."} or {} (a statement that returns no rows, such as CREATE or UPDATE).
  shown(id)       the statements worth showing: those with a result table or an error
  md(id), html(id)  those statements as Markdown / HTML tables
  sql_id(sql)     id of a {{SQL:...}} query of the notes or the report (see make_mysql.py)"""
import hashlib, html as H, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = {s["id"]: s for s in json.load(open(os.path.join(HERE, "steps.json"), encoding="utf-8"))}

def _load():
    runs = {}
    for block in open(os.path.join(HERE, "results.txt"), encoding="utf-8").read().split("\n#####\n"):
        lines = block.rstrip("\n").split("\n")
        if not lines[0].strip(): continue
        run = {"engine": lines[1].replace("ENGINE: MySQL ", "").strip(), "q": []}
        for l in lines[2:]:
            if l.startswith("SCHEMA_ERR"):
                raise SystemExit(f"{lines[0]}: the Schema SQL box failed on DB Fiddle: {l}")
            head, _, rest = l.partition(" ")
            if head[:1] == "Q" and head[1:].isdigit():
                if rest.startswith("ERR: "): run["q"].append({"error": rest[5:]})
                elif rest.strip(): run["q"].append({"cols": rest.split(" ¦ "), "rows": []})
                else: run["q"].append({})
            else:
                run["q"][-1]["rows"].append(l.split(" ¦ "))
        runs[lines[0].strip()] = run
    return runs

RUNS = _load()
VERSION = RUNS["s1"]["engine"]

def sql_id(sql): return "sql_" + hashlib.sha1(sql.strip().encode("utf-8")).hexdigest()[:10]
def shown(rid): return [s for s in RUNS[rid]["q"] if s]
def cells(rid, i=0): return shown(rid)[i]["rows"]

def code(t): return f"`` {t} ``" if "`" in t else f"`{t}`"
def _md1(s):
    if "error" in s: return f"MySQL refuses it with the error {code(s['error'])}\n"
    n = len(s["rows"]); esc = lambda v: v.replace("|", "\\|")
    t = "| " + " | ".join(s["cols"]) + " |\n| " + " | ".join("---" for _ in s["cols"]) + " |\n"
    t += "".join("| " + " | ".join(esc(v) for v in r) + " |\n" for r in s["rows"])
    return f"Output ({n} row{'s' if n != 1 else ''}):\n\n" + t
def md(rid): return "\n".join(_md1(s) for s in shown(rid))

def _num(v):
    try: float(v); return True
    except ValueError: return False
def _html1(s):
    if "error" in s: return f'<div class="msg bad"><b>MySQL error:</b> <code>{H.escape(s["error"])}</code></div>'
    h = '<div class="tbl-wrap"><table class="dt"><thead><tr>' + "".join(f"<th>{H.escape(c)}</th>" for c in s["cols"]) + "</tr></thead><tbody>"
    for r in s["rows"]:
        h += "<tr>" + "".join(f'<td class="{"num" if _num(v) else ""}">{H.escape(v)}</td>' for v in r) + "</tr>"
    n = len(s["rows"])
    return h + f'</tbody></table></div><p class="note">{n} row{"s" if n != 1 else ""}</p>'
def html(rid): return "".join(_html1(s) for s in shown(rid))

if __name__ == "__main__":
    print("MySQL", VERSION, "|", len(RUNS), "runs")
    for k in RUNS: print("==", k); print(md(k))
