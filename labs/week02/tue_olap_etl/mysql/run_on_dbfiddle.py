"""Run every entry of runs.json on DB Fiddle (www.db-fiddle.com, Database: MySQL v8) and save the answers.
It sends exactly the request that DB Fiddle's own Run button sends (the GraphQL call to execute.db-fiddle.com),
with the Schema SQL box and the Query SQL box filled as a student fills them on Route B.
Writes results.txt in the Week 1 format (one block per run, '#####' between runs, cells split by ' ¦ ')
and results_raw.json (the full answers, with the engine version).
Run:  python run_on_dbfiddle.py            (all runs)      python run_on_dbfiddle.py e6 q2   (some runs)"""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GQL = """query($version: MysqlVersionEnum!, $schema: String!, $query: String!) {
  queryMysql(version: $version, schema: $schema, query: $query) {
    id
    engine { version meta { id name mimeType } }
    query { sql statements { sql time error results { fields values } } }
    schema { sql statements { sql time error results { fields values } } }
  }
}"""

def run(schema, query):
    body = json.dumps({"query": GQL, "variables": {"version": "MYSQL_8", "schema": schema, "query": query}}).encode()
    req = urllib.request.Request("https://execute.db-fiddle.com", data=body, method="POST",
                                 headers={"content-type": "application/json", "origin": "https://www.db-fiddle.com",
                                          "referer": "https://www.db-fiddle.com/", "user-agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            if attempt == 2: raise
            time.sleep(5)

def block(rid, ans):
    d = ans["data"]["queryMysql"]
    lines = [rid, f"ENGINE: MySQL {d['engine']['version']}"]
    errs = [s for s in d["schema"]["statements"] if s["error"]]
    if errs:
        lines.append("SCHEMA_ERR: " + " || ".join(e["error"] for e in errs))
        lines.append("FIRST_FAILED: " + errs[0]["sql"].replace("\n", " ")[:200])
    for i, s in enumerate(d["query"]["statements"], 1):
        if s["error"]:
            lines.append(f"Q{i} ERR: {s['error']}")
        elif not s["results"]:
            lines.append(f"Q{i} ")
        else:
            res = s["results"][-1]
            lines.append(f"Q{i} " + " ¦ ".join(res["fields"]))
            lines += [" ¦ ".join("NULL" if v is None else str(v) for v in row) for row in res["values"]]
    return "\n".join(lines)

if __name__ == "__main__":
    runs = json.load(open(os.path.join(HERE, "runs.json"), encoding="utf-8"))
    want = set(sys.argv[1:])
    rawp = os.path.join(HERE, "results_raw.json")
    raw = json.load(open(rawp, encoding="utf-8")) if os.path.exists(rawp) else {}
    for r in runs:
        if want and r["id"] not in want: continue
        ans = run(r["schema"], r["query"])
        if "errors" in ans: raise SystemExit(f"{r['id']}: {ans['errors']}")
        raw[r["id"]] = ans
        b = block(r["id"], ans)
        print(b.split("\n", 2)[1], "|", r["id"], "|", b.count("\n"), "lines", "| SCHEMA ERROR" if "SCHEMA_ERR" in b else "")
        time.sleep(1)
    json.dump(raw, open(rawp, "w", encoding="utf-8"), ensure_ascii=False)
    order = [r["id"] for r in runs]
    open(os.path.join(HERE, "results.txt"), "w", encoding="utf-8").write(
        "\n#####\n".join(block(k, raw[k]) for k in order if k in raw) + "\n")
    print("saved", len(raw), "runs to results.txt")
