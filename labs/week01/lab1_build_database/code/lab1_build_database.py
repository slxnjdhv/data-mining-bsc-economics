"""Week 1 · Tuesday Lab L1 · Build the loan database (Deccan Teaching Credit Society, FICTIONAL data).

Runs every step of the lab in order, exactly as on the website (Steps 1-17), and saves:
  outputs/loans.db              the finished database (open it in DB Browser for SQLite)
  outputs/stepNN_*.csv          the result of every step
  outputs/avg_loan_by_state.png the manager's answer as a chart
  outputs/week01_lab1.sql       every step's SQL in one script, for DB Browser
  outputs/run_log.txt           what happened at each step, including SQLite's exact error messages

Run it from any folder:  python labs/week01/lab1_build_database/code/lab1_build_database.py
"""
import csv, sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB = Path(__file__).resolve().parent.parent
DATA, OUT = LAB / "data", LAB / "outputs"
OUT.mkdir(exist_ok=True)
DB = OUT / "loans.db"
if DB.exists():
    DB.unlink()                      # start every run from an empty database, like Step 1

log, script = [], ["-- week01_lab1.sql: Tuesday lab, all steps in order (FICTIONAL data)", "PRAGMA foreign_keys = ON;"]
def say(*parts):
    line = " ".join(str(p) for p in parts); print(line); log.append(line)

# isolation_level=None: Python does not open transactions by itself; our BEGIN/COMMIT do it.
con = sqlite3.connect(DB, isolation_level=None)
con.execute("PRAGMA foreign_keys = ON")   # SQLite checks foreign keys only when this is ON
say("SQLite version", sqlite3.sqlite_version, "| foreign_keys =", con.execute("PRAGMA foreign_keys").fetchone()[0])

def counts(c=con):
    out = {}
    for t in ["borrowers", "loans", "states"]:
        exists = c.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?", (t,)).fetchone()[0]
        out[t] = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] if exists else None
    return out

def do(n, title, sql):
    """A step that changes the database (CREATE or INSERT). Saves the row counts afterwards."""
    script.append(f"\n-- Step {n}: {title}\n{sql}")
    con.executescript(sql)
    c = counts()
    say(f"Step {n:2d} {title}: done. Rows now:", c)
    pd.DataFrame([{"table": t, "rows": ("not created" if v is None else v)} for t, v in c.items()]).to_csv(OUT / f"step{n:02d}_row_counts.csv", index=False)

def query(n, title, sql, name):
    """A step that asks a question (SELECT). Saves the answer as a CSV."""
    script.append(f"\n-- Step {n}: {title}\n{sql}")
    df = pd.read_sql_query(sql, con)
    df.to_csv(OUT / f"step{n:02d}_{name}.csv", index=False)
    say(f"Step {n:2d} {title}: {len(df)} rows -> step{n:02d}_{name}.csv")
    return df

def try_insert(n, title, sql, name, c=con):
    """A step that tests a rule. Records whether SQLite accepted the row and its exact error message."""
    script.append(f"\n-- Step {n}: {title}\n{sql}")
    before = counts(c)["loans"]
    try:
        c.execute(sql); result, err, kind = "Accepted", "(no error)", "(none)"
    except sqlite3.Error as e:
        result, err, kind = "Rejected", str(e), type(e).__name__
        if c.in_transaction: c.execute("ROLLBACK")
    after = counts(c)["loans"]
    pd.DataFrame([{"statement": sql, "result": result, "sqlite_error": err, "python_exception": kind,
                   "loans_before": before, "loans_after": after}]).to_csv(OUT / f"step{n:02d}_{name}.csv", index=False)
    say(f"Step {n:2d} {title}: {result}" + (f" | {kind}: {err}" if result == "Rejected" else "") + f" | loans {before} -> {after}")

def read_csv(name):
    with open(DATA / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]
def lit(v):
    try: float(v); return v                       # numbers go in without quotes
    except ValueError: return "'" + v.replace("'", "''") + "'"
def insert_sql(table, rows):
    return "BEGIN;\n" + "\n".join(f"INSERT INTO {table} VALUES({', '.join(lit(v) for v in r)});" for r in rows) + "\nCOMMIT;"

# ---------------- Part 2: create the tables (Steps 1-3) ----------------
CREATE_B = """CREATE TABLE borrowers(
  borrower_id TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  state       TEXT NOT NULL,
  age         INTEGER CHECK (age >= 18),
  income_lakh REAL,
  occupation  TEXT);"""
CREATE_L = """CREATE TABLE loans(
  loan_id     TEXT PRIMARY KEY,
  borrower_id TEXT NOT NULL REFERENCES borrowers(borrower_id),
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     TEXT,
  rate        REAL,                                  -- % a year
  status      TEXT CHECK (status IN ('Active','Repaid','Default')));"""
CREATE_S = """CREATE TABLE states(
  state  TEXT PRIMARY KEY,
  region TEXT NOT NULL);"""
do(1, "Create borrowers", CREATE_B)
do(2, "Create loans, linked to borrowers", CREATE_L)
do(3, "Create states", CREATE_S)
for t in ["borrowers", "loans", "states"]:     # the structure SQLite stored (DB Browser: Database Structure tab)
    pd.read_sql_query(f"SELECT name AS column_name, type, \"notnull\" AS not_null, pk AS primary_key FROM pragma_table_info('{t}')", con) \
      .to_csv(OUT / f"step0{['borrowers','loans','states'].index(t)+1}_structure_{t}.csv", index=False)

# ---------------- Part 3: insert the data (Steps 4-6) ----------------
do(4, "Insert the 12 borrowers", insert_sql("borrowers", read_csv("borrowers")))
do(5, "Insert the 16 loans", insert_sql("loans", read_csv("loans")))
do(6, "Insert the 10 states", insert_sql("states", read_csv("states")))
say("Total rows:", sum(counts().values()))

# ---------------- Part 4: try to break the rules (Steps 7-10) ----------------
try_insert(7, "Reuse loan ID L101", "INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');", "duplicate_pk")
try_insert(8, "A loan for borrower B99", "INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');", "orphan_fk")
try_insert(9, "A negative amount", "INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');", "negative_amount")
try_insert(10, "Pooja's first loan", "INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');", "pooja_loan")
pd.concat([pd.read_csv(OUT / f) for f in ["step07_duplicate_pk.csv", "step08_orphan_fk.csv", "step09_negative_amount.csv", "step10_pooja_loan.csv"]]) \
  .to_csv(OUT / "step07_10_rule_tests.csv", index=False)
say("From here on the loans table has", counts()["loans"], "rows (16 + Pooja's L119).")

# ---------------- Part 5: first queries (Steps 11-13) ----------------
query(11, "See every borrower", "SELECT * FROM borrowers;", "all_borrowers")
query(12, "Filter and sort", "SELECT name, state, income_lakh\nFROM borrowers\nWHERE income_lakh > 6\nORDER BY income_lakh DESC;", "income_above_6")
query(13, "Your turn: borrowers over 40", "SELECT name, age\nFROM borrowers\nWHERE age > 40\nORDER BY age DESC;", "over_40")

# ---------------- Part 6: GROUP BY and the manager's question (Steps 14-16) ----------------
query(14, "Loans per purpose", "SELECT purpose, COUNT(*) AS n_loans\nFROM loans\nGROUP BY purpose;", "loans_per_purpose")
query(15, "Your turn: average income by state", "SELECT state, AVG(income_lakh) AS avg_income_lakh\nFROM borrowers\nGROUP BY state;", "avg_income_by_state")
MGR = """SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC;"""
mgr = query(16, "The manager's question: average loan size by state", MGR, "avg_loan_by_state")

# chart: one bar per state, n_loans written at the end of each bar
d = mgr.sort_values("avg_loan_k")
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
ax.barh(d["state"], d["avg_loan_k"], color="#2f6fb5", height=0.62)
for y, (v, n) in enumerate(zip(d["avg_loan_k"], d["n_loans"])):
    ax.text(v + 8, y, f"{v:g}  (n = {n})", va="center", fontsize=8.5, color="#1d2328")
ax.set_xlabel("Average loan size (Rs thousand)")
ax.set_title("Average loan size by state, with the number of loans (n)\nDeccan Teaching Credit Society, fictional data, 17 loans", fontsize=10, loc="left")
ax.set_xlim(0, d["avg_loan_k"].max() * 1.28)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
ax.grid(axis="x", color="#e3e6e9", linewidth=0.8); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "avg_loan_by_state.png"); plt.close(fig)
say("Chart -> avg_loan_by_state.png")

# ---------------- Part 7: change one thing (Step 17, three possible changes) ----------------
for tag, title, sql in [
    ("a", "Change one thing: Active loans only", MGR.replace("GROUP BY", "WHERE l.status = 'Active'\nGROUP BY")),
    ("b", "Change one thing: MAX instead of AVG", MGR.replace("ROUND(AVG(l.amount), 1) AS avg_loan_k", "MAX(l.amount)           AS max_loan_k").replace("ORDER BY avg_loan_k", "ORDER BY max_loan_k")),
    ("c", "Change one thing: group by purpose", MGR.replace("b.state,", "l.purpose,").replace("GROUP BY b.state", "GROUP BY l.purpose"))]:
    script.append(f"\n-- Step 17{tag}: {title}\n{sql}")
    df = pd.read_sql_query(sql, con); df.to_csv(OUT / f"step17{tag}_{title.split(': ')[1].lower().replace(' ', '_')}.csv", index=False)
    say(f"Step 17{tag} {title}: {len(df)} rows")

# ---------------- Common errors, shown on separate throw-away databases ----------------
errs = []
def demo(label, setup, sql, fk=True):
    c = sqlite3.connect(":memory:", isolation_level=None)
    if fk: c.execute("PRAGMA foreign_keys = ON")
    c.executescript(setup)
    try:
        c.executescript(sql); res, msg = "ran without error", "(no error)"
    except sqlite3.Error as e:
        res, msg = "error", str(e)
        if c.in_transaction: c.execute("ROLLBACK")
    n = counts(c)["loans"]
    errs.append({"mistake": label, "result": res, "sqlite_error": msg, "rows_in_loans_after": "no loans table" if n is None else n})
    say("Common error |", label, "|", res, "|", msg, "| loans rows:", counts(c)["loans"])
    c.close()
BOR, LOA = insert_sql("borrowers", read_csv("borrowers")), insert_sql("loans", read_csv("loans"))
demo("Insert the loans before the borrowers", CREATE_B + CREATE_L, LOA)
demo("Borrower B10 missing when the 16 loans go in (L101-L111 succeed, then L112 fails)",
     CREATE_B + CREATE_L + insert_sql("borrowers", [r for r in read_csv("borrowers") if r[0] != "B10"]), LOA)
demo("Forget PRAGMA foreign_keys = ON, then insert a loan for B99", CREATE_B + CREATE_L + BOR,
     "INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');", fk=False)
demo("Run Step 1 twice", CREATE_B, CREATE_B)
demo("Run Step 4 twice", CREATE_B + BOR, BOR)
demo("Misspell a table name (loan instead of loans)", CREATE_B + CREATE_L, "SELECT * FROM loan;")
pd.DataFrame(errs).to_csv(OUT / "common_errors.csv", index=False)
# a silent mistake: an aggregate without GROUP BY returns one row and an arbitrary state
pd.read_sql_query("SELECT state, AVG(income_lakh) AS avg_income_lakh FROM borrowers;", con).to_csv(OUT / "common_error_no_group_by.csv", index=False)

con.close()
(OUT / "week01_lab1.sql").write_text("\n".join(script) + "\n", encoding="utf-8")
(OUT / "run_log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
print("All steps ran. Outputs in", OUT)
