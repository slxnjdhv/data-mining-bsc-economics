"""Week 1 · Wednesday Lab L1 · Joins and HAVING practice (Deccan Teaching Credit Society, FICTIONAL data).

Builds the course database from data/week01_society.sql (12 borrowers, 16 loans, 10 states: Tuesday's
Steps 1-6, WITHOUT Pooja's test loan L119), then runs:
  Part 1  the four predict-the-row-count joins
  Part 2  the twelve challenges (Basic 1-3, Intermediate 4-7, Advanced 8-12), one model solution each
  Part 3  an example reflection query
and saves outputs/part1_row_counts.csv, outputs/chNN_*.csv, two charts and outputs/run_log.txt.

Run it from any folder:  python labs/week01/lab2_joins_having/code/lab2_joins_having.py
"""
import re, sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB = Path(__file__).resolve().parent.parent
DATA, OUT = LAB / "data", LAB / "outputs"
OUT.mkdir(exist_ok=True)
log = []
def say(*parts):
    line = " ".join(str(p) for p in parts); print(line); log.append(line)

con = sqlite3.connect(":memory:", isolation_level=None)
con.executescript((DATA / "week01_society.sql").read_text(encoding="utf-8"))   # also turns foreign keys ON
n = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ["borrowers", "loans", "states"]}
say("SQLite", sqlite3.sqlite_version, "| database built:", n)
assert n == {"borrowers": 12, "loans": 16, "states": 10}, "Start from the 16-loan database (no L119)."

# ---------------- Part 1: predict the row counts ----------------
PRED = [
    ("INNER JOIN borrowers and loans", "SELECT COUNT(*) AS n_rows FROM borrowers b JOIN loans l ON l.borrower_id = b.borrower_id;"),
    ("LEFT JOIN from borrowers to loans", "SELECT COUNT(*) AS n_rows FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id;"),
    ("CROSS JOIN (the ON is forgotten)", "SELECT COUNT(*) AS n_rows FROM borrowers CROSS JOIN loans;"),
    ("Anti-join: LEFT JOIN, then WHERE l.loan_id IS NULL", "SELECT COUNT(*) AS n_rows FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;"),
]
rows = []
for i, (q, sql) in enumerate(PRED, 1):
    k = con.execute(sql).fetchone()[0]; rows.append({"question": i, "join": q, "sql": sql, "rows_returned": k})
    say(f"Part 1 Q{i} {q}: {k} rows")
pd.DataFrame(rows).to_csv(OUT / "part1_row_counts.csv", index=False)
# the 17 rows of the LEFT JOIN, so students can see where the extra row comes from
pd.read_sql_query("SELECT b.borrower_id, b.name, l.loan_id, l.amount FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id ORDER BY b.borrower_id, l.loan_id;", con).astype({"amount": "Int64"}) \
  .to_csv(OUT / "part1_left_join_rows.csv", index=False)

# ---------------- Part 2: the twelve challenges (same order and solutions as the website) ----------------
CH = [
    ("Basic", "Borrowers in Maharashtra", "SELECT name, state FROM borrowers WHERE state = 'Maharashtra';"),
    ("Basic", "Loans above Rs 2 lakh", "SELECT loan_id, amount FROM loans WHERE amount > 200;"),
    ("Basic", "Count the defaults", "SELECT COUNT(*) FROM loans WHERE status = 'Default';"),
    ("Intermediate", "Average loan by purpose", "SELECT purpose, AVG(amount) AS avg_amount FROM loans GROUP BY purpose ORDER BY avg_amount DESC;"),
    ("Intermediate", "Big lending purposes", "SELECT purpose, SUM(amount) AS total FROM loans GROUP BY purpose HAVING SUM(amount) > 500;"),
    ("Intermediate", "Repeat borrowers", "SELECT borrower_id, COUNT(*) AS n FROM loans GROUP BY borrower_id HAVING COUNT(*) > 1;"),
    ("Intermediate", "Loans with names", "SELECT l.loan_id, b.name, l.amount FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;"),
    ("Advanced", "Default rate by state", "SELECT b.state, AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END) AS default_rate FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id GROUP BY b.state;"),
    ("Advanced", "Members with no loan", "SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;"),
    ("Advanced", "States lending over Rs 4 lakh", "SELECT b.state, SUM(l.amount) AS total FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id GROUP BY b.state HAVING SUM(l.amount) > 400;"),
    ("Advanced", "Risky purposes", "SELECT purpose, COUNT(*) AS defaults FROM loans WHERE status = 'Default' GROUP BY purpose HAVING COUNT(*) >= 2;"),
    ("Advanced", "Lending by region", "SELECT s.region, SUM(l.amount) AS total FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id JOIN states s ON s.state = b.state GROUP BY s.region ORDER BY total DESC;"),
]
res = {}
for i, (lv, title, sql) in enumerate(CH, 1):
    df = pd.read_sql_query(sql, con)
    name = f"ch{i:02d}_" + re.sub(r"\brs ", "", title.lower()).replace(" ", "_")
    df.to_csv(OUT / f"{name}.csv", index=False); res[i] = df
    say(f"Challenge {i:2d} [{lv}] {title}: {len(df)} rows -> {name}.csv")

# extra tables used in the report to explain challenges 8 and 10
pd.read_sql_query("SELECT b.state, COUNT(*) AS n_loans, SUM(l.status = 'Default') AS n_default, "
                  "ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 3) AS default_rate "
                  "FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id GROUP BY b.state ORDER BY default_rate DESC, n_loans DESC;", con) \
  .to_csv(OUT / "ch08_extra_default_rate_with_n.csv", index=False)
pd.read_sql_query("SELECT b.state, SUM(l.amount) AS total FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id GROUP BY b.state ORDER BY total DESC;", con) \
  .to_csv(OUT / "ch10_extra_all_state_totals.csv", index=False)

# a common mistake for challenge 12: joining on the wrong column gives a CROSS-JOIN-like blow-up
wrong = pd.read_sql_query("SELECT COUNT(*) AS n_rows, SUM(l.amount) AS total FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id JOIN states s;", con)
wrong.to_csv(OUT / "ch12_mistake_missing_on.csv", index=False)
say("Challenge 12 mistake (states joined without ON):", wrong.to_dict("records"))

# ---------------- charts ----------------
def bars(df, x, y, title, xlabel, fname, label_fmt):
    d = df.sort_values(x)
    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(d) + 1.6), dpi=150)
    ax.barh(d[y], d[x], color="#2f6fb5", height=0.62)
    for k, row in enumerate(d.itertuples(index=False)):
        ax.text(getattr(row, x) + d[x].max() * 0.015, k, label_fmt(row), va="center", fontsize=8.5, color="#1d2328")
    ax.set_xlim(0, d[x].max() * 1.3); ax.set_xlabel(xlabel)
    ax.set_xticks([t for t in ax.get_xticks() if 0 <= t <= d[x].max() * 1.0001])   # no ticks past the largest value
    ax.set_xlim(0, d[x].max() * 1.3)
    ax.set_title(title, fontsize=10, loc="left")
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#e3e6e9", linewidth=0.8); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(OUT / fname); plt.close(fig); say("Chart ->", fname)

reg = pd.read_sql_query("SELECT s.region, COUNT(*) AS n_loans, SUM(l.amount) AS total FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id "
                        "JOIN states s ON s.state = b.state GROUP BY s.region ORDER BY total DESC;", con)
reg.to_csv(OUT / "ch12_extra_region_with_n.csv", index=False)
bars(reg, "total", "region", "Total lending by region (challenge 12), with the number of loans (n)\nFictional data, 16 loans",
     "Total lending (Rs thousand)", "lending_by_region.png", lambda r: f"{r.total}  (n = {r.n_loans})")
dr = pd.read_csv(OUT / "ch08_extra_default_rate_with_n.csv")
bars(dr, "default_rate", "state", "Share of loans in default by state (challenge 8), with defaults / loans\nFictional data, 16 loans",
     "Default rate (share of the state's loans)", "default_rate_by_state.png", lambda r: f"{r.default_rate:.2f}  ({r.n_default} of {r.n_loans})")

# ---------------- Part 3: an example reflection (one business question a JOIN answers) ----------------
REFL = ("SELECT b.occupation, l.loan_id, l.amount, l.purpose FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id "
        "WHERE l.status = 'Default' ORDER BY l.amount DESC;")
pd.read_sql_query(REFL, con).to_csv(OUT / "part3_example_reflection.csv", index=False)
say("Part 3 example reflection query saved.")

# ---------------- common errors, with SQLite's real messages ----------------
errs = []
for label, sql in [
    ("Column name in both tables, no alias", "SELECT borrower_id, name FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;"),
    ("Aggregate inside WHERE", "SELECT b.state, SUM(l.amount) FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id WHERE SUM(l.amount) > 400 GROUP BY b.state;"),
    ("Alias used but not defined", "SELECT l.amount FROM loans;"),
    ("= NULL instead of IS NULL", "SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id = NULL;"),
]:
    try:
        r = con.execute(sql).fetchall(); res, msg = f"ran: {len(r)} rows", "(no error)"
    except sqlite3.Error as e:
        res, msg = "error", str(e)
    errs.append({"mistake": label, "sql": sql, "result": res, "sqlite_error": msg})
    say("Common error |", label, "|", res, "|", msg)
pd.DataFrame(errs).to_csv(OUT / "common_errors.csv", index=False)

# what Part 1 gives if Tuesday's test loan L119 is still in the table (done on a copy)
c2 = sqlite3.connect(":memory:", isolation_level=None)
c2.executescript((DATA / "week01_society.sql").read_text(encoding="utf-8"))
c2.execute("INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');")
pd.DataFrame([{"join": q, "rows_with_L119": c2.execute(sql).fetchone()[0]} for q, sql in PRED]).to_csv(OUT / "part1_if_L119_kept.csv", index=False)
say("Part 1 with L119 kept:", [c2.execute(sql).fetchone()[0] for _, sql in PRED])
c2.close()

(OUT / "run_log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
print("All parts ran. Outputs in", OUT)
