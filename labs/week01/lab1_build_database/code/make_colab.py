"""Build lab1_colab.ipynb: Week 1 Lab 1 as a Google Colab notebook (no installation, runs in the browser).
The SQL comes from data/week01_society.sql, so the notebook matches the website and the manual step for step.
Run:  python code/make_colab.py   (writes ../lab1_colab.ipynb)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
SQL = open(os.path.join(LAB, "data", "week01_society.sql"), encoding="utf-8").read()
OUT = os.path.join(LAB, "lab1_colab.ipynb")
REPO = "slxnjdhv/data-mining-bsc-economics"
NB_PATH = "labs/week01/lab1_build_database/lab1_colab.ipynb"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/{NB_PATH}"

creates = re.findall(r"CREATE TABLE \w+\(.*?\);", SQL, flags=re.S)
def inserts(t):
    rows = [l for l in SQL.splitlines() if l.startswith(f"INSERT INTO {t} ")]
    return "BEGIN;\n" + "\n".join(rows) + "\nCOMMIT;"
assert len(creates) == 3

MGR = """SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC;"""

cells = []
def md(text): cells.append({"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")})
def code(text, form=False):
    meta = {"cellView": "form"} if form else {}
    cells.append({"cell_type": "code", "metadata": meta, "execution_count": None, "outputs": [], "source": text.strip("\n")})
def sql(text, check=None):
    code(("%%sql" + (f" check={check}" if check else "")) + "\n" + text)
def answer(summary, body):
    md(f"<details><summary><b>{summary}</b> (click)</summary>\n\n{body}\n\n</details>")

SETUP = r'''#@title ▶ Step 0 · Run this cell first (it prepares SQL for you) { display-mode: "form" }
# You do not need to read or change this code. It creates an empty SQLite database
# called loans.db and adds a %%sql command, so every later cell can hold plain SQL.
import os, sqlite3
import pandas as pd
from IPython.display import display, Markdown
from IPython.core.magic import register_cell_magic

DB = "loans.db"
con = None

def new_database():
    """Start again with an empty database (like Runtime > Restart)."""
    global con
    if con is not None:
        con.close()
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB, isolation_level=None)   # we write BEGIN / COMMIT ourselves
    con.execute("PRAGMA foreign_keys = ON")           # switch the foreign-key rule on

def table_sizes():
    names = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    parts = []
    for t in ["borrowers", "loans", "states"]:
        n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] if t in names else None
        parts.append(f"**{t}**: " + ("not created" if n is None else f"{n} rows"))
    return " · ".join(parts)

def hint(msg):
    m = re.search(r"no such table: (\w+)", msg)
    if m: return f"The table {m.group(1)} does not exist yet. Run the step that creates it first."
    if "no such column" in msg: return "Check the spelling of the column name (look at Step 1-3 for the names)."
    if "already exists" in msg: return "This table already exists, so there is nothing to do. Go on to the next step."
    if "UNIQUE constraint failed" in msg: return "That primary-key value is already used (the primary key blocks duplicates)."
    if "FOREIGN KEY constraint failed" in msg: return "The loan points to a borrower who is not in the borrowers table."
    if "CHECK constraint failed" in msg: return "A CHECK rule failed: a value is outside what the column allows."
    if "incomplete" in msg: return "Every SQL statement must end with a semicolon ;"
    if "syntax error" in msg: return "Check commas between columns, single quotes around text, and the order of the clauses."
    return "Check table and column names, quotes around text and commas between columns."

import re
ANSWERS = {
    "over40": ("SELECT name, age FROM borrowers WHERE age > 40 ORDER BY age DESC;", True),
    "income_by_state": ("SELECT state, AVG(income_lakh) FROM borrowers GROUP BY state;", False),
}
last_result = None

def run_sql(script):
    """Run one or more SQL statements; return the rows of the last SELECT as a table."""
    buf, result = "", None
    for line in script.splitlines(keepends=True):
        buf += line
        if sqlite3.complete_statement(buf):
            stmt, buf = buf.strip(), ""
            cur = con.execute(stmt)
            if cur.description:
                result = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    rest = "\n".join(l for l in buf.splitlines() if not l.strip().startswith("--")).strip()
    if rest:
        raise sqlite3.OperationalError("incomplete statement: " + rest[:40])
    return result

def same(a, b, ordered):
    ra = [tuple(round(x, 3) if isinstance(x, float) else x for x in r) for r in a.itertuples(index=False)]
    rb = [tuple(round(x, 3) if isinstance(x, float) else x for x in r) for r in b.itertuples(index=False)]
    return (ra == rb) if ordered else (sorted(map(str, ra)) == sorted(map(str, rb)))

@register_cell_magic
def sql(line, cell):
    """Cells that start with %%sql hold plain SQL, exactly as in DB Browser."""
    global last_result
    try:
        result = run_sql(cell)
    except sqlite3.Error as e:
        if con.in_transaction:
            con.execute("ROLLBACK")
        display(Markdown(f"❌ **SQLite says:** `{e}`  \n💡 {hint(str(e))}"))
        display(Markdown(table_sizes()))
        return
    last_result = result
    if result is None:
        display(Markdown("✅ Done. The statement ran (it returns no rows)."))
    else:
        display(Markdown(f"✅ **{len(result)} rows**"))
        display(result)
    display(Markdown(table_sizes()))
    if line.strip().startswith("check="):
        want_sql, ordered = ANSWERS[line.strip()[6:]]
        want = run_sql(want_sql)
        if result is None or result.shape[1] != want.shape[1]:
            display(Markdown(f"🔁 **Not yet.** The answer has {len(want)} rows and {want.shape[1]} columns."))
        elif same(result, want, ordered):
            display(Markdown("🎉 **Correct!**"))
        elif same(result, want, False):
            display(Markdown("🔁 **Right rows, wrong order.** Check ORDER BY."))
        else:
            display(Markdown(f"🔁 **Not yet.** You returned {len(result)} rows; the answer has {len(want)}."))

new_database()
print("Ready. An empty database loans.db is open, with foreign keys switched on.")
print("Now run each cell in order: click ▶ on its left, or press Shift + Enter.")'''

md(f"""
# Week 1 · Lab 1 · Build the loan database yourself

**Data Mining · B.Sc. Economics · Symbiosis School of Economics**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB})

**Data:** Deccan Teaching Credit Society (**fictional**, for teaching only): 12 borrowers, 16 loans, 10 states.

**Today's goal:** three tables (borrowers, loans, states) with keys and rules, 38 rows of data, and one answer for the society's manager: **what is the average loan size in each state?**

### How to use this notebook (no installation needed)
1. **File → Save a copy in Drive** first, so your work is saved to your own Google Drive.
2. Run the cells **in order, from top to bottom**. To run a cell, click ▶ on its left or press **Shift + Enter**.
3. Cells that start with `%%sql` hold plain SQL, the same SQL you would type in DB Browser for SQLite.
4. Something went wrong? Run the cell under *Start again* at the bottom, then run Steps 0 to 6 again (or use **Runtime → Run before**).
5. Answer the **checkpoint** questions in the text cells (double-click a text cell to type in it).
""")
code(SETUP, form=True)

md("""
---
## Part 2 · Create the tables (12 min)
A table is defined once with `CREATE TABLE`. Each column gets a name and a **type**: `TEXT`, `INTEGER` (whole numbers) or `REAL` (decimals).

### Step 1 · Create borrowers
`PRIMARY KEY` makes `borrower_id` unique. `NOT NULL` forbids blanks. `CHECK (age >= 18)` is a rule every row must pass.""")
sql(creates[0])
md("""### Step 2 · Create loans, linked to borrowers
`REFERENCES borrowers(borrower_id)` makes `borrower_id` a **foreign key**: every loan must point to a borrower who exists. `CHECK (amount > 0)` and the list of allowed `status` values are rules too.""")
sql(creates[1])
md("""### Step 3 · Create states
A small lookup table: which region each state belongs to.""")
sql(creates[2])
md("""**Checkpoint 2.** Why is `borrower_id` a better primary key than `name`?
*Your answer:*

**Checkpoint 3.** Which column links `loans` to `borrowers`, and what does `REFERENCES` promise?
*Your answer:*

**Checkpoint 4.** Give one economic variable you would store as `TEXT`, one as `INTEGER` and one as `REAL`.
*Your answer:*

---
## Part 3 · Insert the data (8 min)
### Step 4 · Insert the 12 borrowers
`BEGIN` and `COMMIT` wrap the rows in one **transaction**: either all 12 go in, or none do.""")
sql(inserts("borrowers"))
md("""### Step 5 · Insert the 16 loans
Order matters: borrowers must exist first, or the foreign key rejects the loans. Amounts are in ₹ thousand and rates in % a year.""")
sql(inserts("loans"))
md("""### Step 6 · Insert the 10 states
Your database now holds 38 rows in three tables (look at the line under the output).""")
sql(inserts("states"))
md("""**Checkpoint 5.** Why must the borrowers go in before the loans?
*Your answer:*

**Checkpoint 6.** What does `BEGIN … COMMIT` protect you from if one row has a typo?
*Your answer:*

**Checkpoint 7.** How many rows does your database hold now, in all three tables together?
*Your answer:*

---
## Part 4 · Try to break the rules (8 min)
**Predict first, then run.** Before each cell, type your prediction (Accepted or Rejected) in the comment line at the top of the cell.""")
BREAK = [("Step 7 · Reuse loan ID L101", "INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');",
          "**Rejected.** `loan_id` is the primary key and L101 is already used (`UNIQUE constraint failed`)."),
         ("Step 8 · A loan for borrower B99", "INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');",
          "**Rejected.** There is no borrower B99, so the foreign key refuses an orphan loan (`FOREIGN KEY constraint failed`)."),
         ("Step 9 · A negative amount", "INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');",
          "**Rejected.** `CHECK (amount > 0)` fails."),
         ("Step 10 · Pooja's first loan", "INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');",
          "**Accepted.** Every rule passes. Pooja (B12) now has a loan, so from here on the loans table has **17 loans**, and Rajasthan appears in the state averages.")]
for t, q, why in BREAK:
    md(f"### {t}")
    sql("-- My prediction (Accepted / Rejected): \n" + q)
    answer("Was your prediction right?", why)
md("""**Checkpoint 8.** In economic terms, why does a lender want the database to refuse a loan for a borrower who does not exist?
*Your answer:*

---
## Part 5 · First queries (10 min)
### Step 11 · See every borrower
`SELECT *` returns all columns. Useful for a first look; in real work, name the columns you need.""")
sql("SELECT * FROM borrowers;")
md("""### Step 12 · Filter and sort
`WHERE` keeps borrowers earning above ₹6 lakh a year; `ORDER BY … DESC` puts the highest first.""")
sql("SELECT name, state, income_lakh\nFROM borrowers\nWHERE income_lakh > 6\nORDER BY income_lakh DESC;")
md("""### Step 13 · Your turn: borrowers over 40
Return the **name and age** of borrowers **older than 40**, **oldest first**. Write your query below the comment and run the cell: it tells you if you are right.""")
sql("-- your query here\nSELECT ", check="over40")
answer("Stuck? Show a solution", "```sql\nSELECT name, age\nFROM borrowers\nWHERE age > 40\nORDER BY age DESC;\n```")
md("""**Checkpoint 9.** How many borrowers earn more than ₹6 lakh a year, and who earns the most?
*Your answer:*

**Checkpoint 10.** In Step 13, what would change if you left out `ORDER BY`?
*Your answer:*

---
## Part 6 · Average loan size by state (12 min)
### Step 14 · Loans per purpose
`GROUP BY purpose` makes one group per purpose; `COUNT(*)` counts the rows in each.""")
sql("SELECT purpose, COUNT(*) AS n_loans\nFROM loans\nGROUP BY purpose;")
md("""### Step 15 · Your turn: average income by state
Return each **state** and the **average income_lakh** of its borrowers.""")
sql("-- your query here\nSELECT ", check="income_by_state")
answer("Stuck? Show a solution", "```sql\nSELECT state, AVG(income_lakh)\nFROM borrowers\nGROUP BY state;\n```")
md("""### Step 16 · The manager's question: average loan size by state
`state` is in borrowers and `amount` is in loans, so the query **joins** them on `borrower_id`. Wednesday's lab is all about joins; today, run it and read the answer.""")
sql(MGR)
md("""### Step 16b · See it as a chart
This Python cell draws the table you just made. Notice the `n_loans` column: a state with one loan can top the chart by chance.""")
code("""import matplotlib.pyplot as plt
df = last_result.sort_values("avg_loan_k")
ax = df.plot.barh(x="state", y="avg_loan_k", legend=False, color="#2747a8", figsize=(7, 4))
for i, (v, n) in enumerate(zip(df["avg_loan_k"], df["n_loans"])):
    ax.text(v + 5, i, f"n = {n}", va="center", fontsize=9)
ax.set_xlabel("Average loan (₹ thousand)"); ax.set_ylabel("")
ax.set_title("Average loan size by state (fictional data)")
plt.tight_layout(); plt.show()""")
md("""**Checkpoint 11.** In Step 14, how many Education loans are there? Why is the number not what you saw in Step 5's list?
*Your answer:*

**Checkpoint 12.** Which state has the highest average loan? Does that mean borrowers in that state borrow the most? Use the `n_loans` column in your answer.
*Your answer:*

**Checkpoint 13.** Rajasthan appears in Step 16. Would it have appeared if you had run Step 16 before Step 10? Why?
*Your answer:*

---
## Part 7 · Change one thing, then save your work (5 min)
### Step 17 · Change one thing
Edit the manager's query **in one way**, run it, and write one line on what changed and why:
- (a) keep only Active loans: add `WHERE l.status = 'Active'` just before `GROUP BY`, or
- (b) use `MAX` instead of `AVG`, or
- (c) group by `purpose` instead of state.""")
sql(MGR)
md("""**Checkpoint 14.** With change (a), which states disappear from the table, and why?
*Your answer:*

**What changed, in one line:**

---
### Your own cells
Click **+ Code** in the toolbar to add more cells. Start each SQL cell with `%%sql`. Try anything: you cannot break the course data, only your own copy.""")
sql("-- try your own query here\nSELECT * FROM states;")
md("""### Save your work
1. **File → Save a copy in Drive** (if you have not already), then **File → Download → Download .ipynb** to hand in.
2. Run the cell below to download your database file `loans.db`. It opens in DB Browser for SQLite on the lab PCs.""")
code("""try:
    from google.colab import files
    con.close(); files.download("loans.db")
    con = sqlite3.connect(DB, isolation_level=None); con.execute("PRAGMA foreign_keys = ON")
except ImportError:
    print("Not running in Colab: loans.db is in the same folder as this notebook.")""")
md("""### Start again (only if something went wrong)
This empties the database. Then run Steps 1 to 6 again (click Step 1's cell, then **Runtime → Run after**).""")
code("new_database()\nprint(table_sizes())")

nb = {"cells": cells, "metadata": {"colab": {"provenance": [], "toc_visible": True},
      "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 0}
for c in nb["cells"]:
    src = c["source"]; lines = src.split("\n")
    c["source"] = [l + "\n" for l in lines[:-1]] + [lines[-1]]
json.dump(nb, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(cells), "cells")
print("Colab link:", COLAB)
