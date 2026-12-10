"""Week 1 Tuesday (MySQL lab): eight animated 'In pictures' blocks on the Tue tab.

Uses the Monday player (patch_easy_week01.py) and the Wednesday picture CSS (patch_easy_wed_week01.py).
Every number is MySQL's real answer from the DB Fiddle runs (labs/week01/dbfiddle/results_tue_mysql.txt).
Placement:
  twb, tdf  after the Tue lab-documents box (how Workbench and DB Fiddle work)
  t1        Part 2, before the CREATE steps (how to read CREATE TABLE)
  t2, t3    Part 2, after the CREATE steps (the two key guards; the REFERENCES trap)
  t4        Part 3, after the INSERT steps (transaction: COMMIT and ROLLBACK)
  t5        Part 4, in a closed <details> after the steps (it shows the four answers)
  t6        Part 6, in a closed <details> after the steps (it shows Step 16's answer)
Safe to re-run. Run after patch_easy_wed_week01.py and patch_tue_mysql_week01.py:
    python web/content/patch_easy_tue_week01.py
The still pictures for the PDFs: labs/week01/lab1_build_database/code/make_pictures.py."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from easy_svg import st, T, R, C, G, PATH, ARROW, CYL, svg
from patch_easy_wed_week01 import tbl, BAR, block

ROOT = os.path.dirname(os.path.dirname(HERE))
P = os.path.join(ROOT, "web", "week01_databases_sql.html")
sys.path.insert(0, os.path.join(ROOT, "labs", "week01", "dbfiddle"))
from fiddle_md import _DB
RUN = _DB["mysql"]
ERR = {k: RUN[k]["q"][0]["error"] for k in ("t_s7", "t_s8", "t_s9")}
S16 = RUN["t_s16"]["q"][0]["rows"]                       # state, n_loans, avg_loan_k
assert S16[0] == ["Punjab", "1", "650.0"] and len(S16) == 10
assert RUN["t_rollback"]["q"][2]["rows"][0][0] == "17" and RUN["t_rollback"]["q"][4]["rows"][0][0] == "16"
assert RUN["t_trap"]["q"][1]["rows"][0][:2] == ["L117", "B99"]

# ---------------------------------------------------------------- MySQL Workbench window (a drawing)
def fig_wb():
    b = [R(0, 0, 600, 28, "ehla", rx=4), T(10, 19, "MySQL Workbench · Local instance MySQL80", "et eb")]
    b.append(G("a-pop", R(160, 34, 196, 22, "estep", rx=4) + T(168, 49, "⚡ run all, or the selected lines", "es eb"), d=1.8))
    b.append(G("a-pop", R(364, 34, 170, 22, "estep", rx=4) + T(372, 49, "⚡| run one statement", "es eb"), d=1.8))
    b.append(T(540, 49, "Ctrl+Enter", "es a-fi", d=1.8))
    # navigator
    b.append(R(6, 64, 144, 198, "ebox", rx=6)); b.append(T(14, 82, "Navigator", "et eb"))
    b.append(T(14, 104, "SCHEMAS  ⟳", "es eb")); b.append(T(20, 124, "▸ sys", "es"))
    b.append(G("a-fi", R(14, 131, 128, 20, "ehla", rx=4) + T(20, 146, "▾ week01", "et eb eacc"), d=2.6))
    for i, t in enumerate(["Tables", "  borrowers", "  loans", "  states"]):
        b.append(T(28, 168 + i * 18, t, "es a-fi", d=2.8 + i * 0.1))
    b.append(T(14, 252, "bold = default schema", "es a-fi", d=2.6))
    # query tab
    b.append(R(156, 64, 438, 124, "ebox", rx=6)); b.append(T(164, 82, "Query 1  (your script)", "et eb"))
    b.append(G("a-fi", R(162, 131, 300, 21, "ehl", rx=3), d=1.8))
    for i, line in enumerate(["CREATE DATABASE week01;", "USE week01;", "CREATE TABLE borrowers( … );", "SELECT COUNT(*) FROM loans;"]):
        b.append(T(166, 104 + i * 20 + (2 if i > 1 else 0), line, "em a-fi", d=1.0 + i * 0.15))
    b.append(T(470, 141, "← selected lines", "es a-fi", d=1.8))
    # result grid
    b.append(R(156, 194, 438, 68, "ebox", rx=6)); b.append(T(164, 212, "Result Grid", "et eb"))
    b.append(G("a-mv", tbl(164, 220, [110], [("COUNT(*)",), ("16",)], h=18), d=3.4, fy=10))
    b.append(T(300, 245, "a query's answer appears here", "es a-fi", d=3.4))
    # output
    b.append(R(6, 270, 588, 58, "ebox", rx=6)); b.append(T(14, 287, "Output", "et eb"))
    b.append(T(14, 305, "✓  CREATE DATABASE week01      1 row(s) affected", "em egood a-fi", d=4.2))
    b.append(T(14, 321, "✗  INSERT INTO loans …   Error Code: 1062. Duplicate entry …", "em ebad a-fi", d=4.6))
    return svg("tj0", "0 0 600 334", "".join(b))

# ---------------------------------------------------------------- DB Fiddle, the Tuesday way
def fig_fiddle_tue():
    b = [R(0, 0, 600, 30, "ehla", rx=4)]
    b.append(G("a-pop", R(6, 5, 150, 20, "estep", rx=4) + T(14, 20, "Database: MySQL v8 ▾", "et eb"), d=0.3))
    b.append(G("a-pop", R(172, 5, 60, 20, "estep", rx=4) + T(186, 20, "▶ Run", "et eb"), d=0.3))
    b.append(R(6, 40, 290, 222, "ebox", rx=6)); b.append(T(14, 58, "Schema SQL: builds the database", "et eb"))
    for i, (line, tag) in enumerate([("CREATE DATABASE …; USE week01;", "Part 1"), ("CREATE TABLE borrowers( … );", "Step 1"),
                                     ("CREATE TABLE loans( … );", "Step 2"), ("CREATE TABLE states( … );", "Step 3"),
                                     ("START TRANSACTION; … COMMIT;", "Steps 4–6")]):
        b.append(G("a-fi", T(14, 82 + i * 24, line, "em") + T(288, 82 + i * 24, tag, "es eacc", anchor="end"), d=1.0 + i * 0.25))
    b.append(T(14, 206, "↓ each new step goes below the last", "es a-fi", d=2.2))
    b.append(R(304, 40, 290, 128, "ebox", rx=6)); b.append(T(312, 58, "Query SQL: today's question", "et eb"))
    b.append(G("a-fo", G("a-fi", T(312, 84, "DESCRIBE borrowers;", "em eb"), d=1.4), d=2.6))
    b.append(G("a-fo", G("a-fi", T(312, 84, "SELECT COUNT(*) FROM loans;", "em eb"), d=2.8), d=3.6))
    b.append(G("a-go", G("a-fi", R(310, 70, 280, 22, "ehl", rx=3) + T(314, 85, "INSERT INTO loans VALUES('L119',…);", "em eb"), d=3.8),
               d=4.8, tx=-296, ty=158))
    b.append(T(312, 120, "replace it for every question", "es a-fi", d=1.6))
    b.append(T(312, 138, "every Run rebuilds from the left box", "es a-fi", d=1.6))
    b.append(G("a-fi", R(304, 176, 290, 86, "ehlb", rx=6) + T(312, 196, "After Step 10: move Pooja's loan", "et eb") +
               T(312, 214, "into Schema SQL, or the next Run", "et eb") + T(312, 232, "forgets it. Count: 12 / 17 / 10.", "et eb"), d=4.8))
    b.append(T(6, 286, "Save gives a link to your fiddle: that link is your hand-in.", "es a-fi", d=5.6))
    return svg("tj9", "0 0 600 294", "".join(b))

# ---------------------------------------------------------------- 1 CREATE TABLE blueprint
def fig_blueprint():
    b = [T(10, 20, "Reading CREATE TABLE: name, then one line per column", "ettl")]
    y0, lh = 44, 22
    b.append(G("a-fi", R(22, y0 + 6, 82, lh * 4, "ehla", rx=3), d=0.8))
    b.append(G("a-fi", R(106, y0 + 6, 84, lh * 4, "ehlf", rx=3), d=1.6))
    b.append(G("a-fi", R(192, y0 + 6, 126, lh * 4, "ehlp", rx=3), d=2.4))
    code = ["CREATE TABLE borrowers(", "  borrower_id VARCHAR(5)  PRIMARY KEY,", "  name        VARCHAR(40) NOT NULL,",
            "  age         INT         CHECK (age>=18),", "  income_lakh DECIMAL(4,1),", "  … );"]
    for i, line in enumerate(code):
        b.append(T(10, y0 + i * lh, line.replace(" ", " "), "em eb" if i == 0 else "em"))
    b.append(T(63, 190, "column name", "es eb eacc a-fi", d=0.8, anchor="middle"))
    b.append(T(147, 190, "data type", "es eb efk a-fi", d=1.6, anchor="middle"))
    b.append(T(255, 190, "rule (optional)", "es eb epk a-fi", d=2.4, anchor="middle"))
    x = 336
    for i, (k, v, d) in enumerate([("VARCHAR(40)", "text, up to 40 characters", 1.6), ("INT", "a whole number: 34", 1.6),
                                   ("DECIMAL(4,1)", "exact, 1 decimal: 12.0", 1.6), ("PRIMARY KEY", "unique, never empty", 2.4),
                                   ("NOT NULL", "a value must be given", 2.4), ("CHECK (…)", "every row must pass it", 2.4)]):
        y = 44 + i * 24
        b.append(G("a-fi", T(x, y, k, "em eb " + ("efk" if i < 3 else "epk")) + T(x + 96, y, v, "es"), d=d + i % 3 * 0.15))
    b.append(G("a-mv", tbl(10, 208, [92, 92, 92, 52, 96, 100], [("borrower_id", "name", "state", "age", "income_lakh", "occupation")]), d=3.4, fy=12))
    b.append(T(10, 256, "Run it: the table exists, with its six columns and 0 rows.", "et eb a-fi", d=3.8))
    b.append(T(10, 274, "Workbench: DESCRIBE borrowers; lists each column, its type and PRI for the key.", "es a-fi", d=4.2))
    return svg("tj1", "0 0 600 282", "".join(b))

# ---------------------------------------------------------------- 2 the key guards
def fig_guards():
    b = []
    for x, t1, t2 in [(230, "PRIMARY KEY", "is loan_id new?"), (390, "FOREIGN KEY", "does the borrower exist?")]:
        b.append(G("a-fi", f'<line x1="{x}" y1="42" x2="{x}" y2="236" class="egate"/>' + T(x, 18, t1, "et eb", anchor="middle") +
                   T(x, 34, t2, "es", anchor="middle"), d=0.3))
    b.append(R(470, 42, 124, 194, "ebox", rx=6)); b.append(T(532, 62, "loans", "et eb", anchor="middle"))
    for i in range(3): b.append(R(480, 72 + i * 26, 104, 20, "erowb", rx=3))
    def card(x, y, txt, cls="echip cM"): return R(x, y, 110, 26, cls, rx=5) + T(x + 8, y + 17, txt, "et eb")
    b.append(G("a-mv", card(478, 156, "L120 · B03 · 100"), d=1.0, fx=-460))
    b.append(T(532, 200, "✓ both pass: in", "es eb egood a-fi", d=1.8, anchor="middle"))
    b.append(G("a-shake", G("a-mv", card(108, 96, "L104 · B05 · 90", "echip cM"), d=2.2, fx=-96), d=2.9))
    b.append(T(108, 140, "✗ L104 is taken", "es eb ebad a-fi", d=2.9))
    b.append(G("a-shake", G("a-mv", card(262, 172, "L121 · B77 · 60", "echip cM"), d=3.4, fx=-250), d=4.1))
    b.append(T(262, 216, "✗ no borrower B77", "es eb ebad a-fi", d=4.1))
    b.append(G("a-fi", R(6, 246, 588, 40, "ehla", rx=6) +
               T(300, 263, "A refused row never gets in, so there is nothing to clean up later.", "et eb", anchor="middle") +
               T(300, 279, "A CHECK rule (amount > 0) is a third guard at the same door.", "es", anchor="middle"), d=4.8))
    return svg("tj2", "0 0 600 290", "".join(b))

# ---------------------------------------------------------------- 3 the REFERENCES trap
def fig_trap():
    b = [R(6, 6, 288, 196, "ebox", rx=8), R(306, 6, 288, 196, "ebox", rx=8)]
    b.append(T(14, 26, "Inside the column line", "et eb")); b.append(T(314, 26, "On its own line (the lab's way)", "et eb"))
    b.append(T(14, 52, "borrower_id VARCHAR(5) NOT NULL", "em a-fi", d=0.3))
    b.append(G("a-dim", T(14, 70, "  REFERENCES borrowers(borrower_id),", "em eb efk"), d=1.2))
    b.append(T(14, 94, "↑ MySQL 8 reads this line and ignores it:", "es eb ebad a-fi", d=1.2))
    b.append(T(14, 110, "no rule is made, and no warning.", "es ebad a-fi", d=1.2))
    b.append(T(14, 140, "INSERT … ('L117','B99', …);", "em a-fi", d=2.0))
    b.append(G("a-pop", R(14, 152, 270, 40, "ehlb", rx=6) + T(22, 170, "✓ accepted: a loan for nobody", "et eb ebad") +
               T(22, 186, "B99 does not exist", "es"), d=2.4))
    b.append(T(314, 52, "borrower_id VARCHAR(5) NOT NULL,", "em a-fi", d=3.0))
    b.append(T(314, 70, "…", "em a-fi", d=3.0))
    b.append(G("a-fi", R(310, 76, 280, 40, "ehla", rx=4) + T(314, 92, "FOREIGN KEY (borrower_id)", "em eb efk") +
               T(314, 110, "  REFERENCES borrowers(borrower_id)", "em eb efk"), d=3.0))
    b.append(T(314, 140, "INSERT … ('L117','B99', …);", "em a-fi", d=3.8))
    b.append(G("a-pop", R(314, 152, 270, 40, "eans", rx=6) + T(322, 170, "✗ refused: Error Code 1452", "et eb egood") +
               T(322, 186, "the rule loans_ibfk_1 works", "es"), d=4.2))
    b.append(G("a-fi", R(6, 212, 588, 38, "ehla", rx=6) +
               T(300, 236, "Always write the separate FOREIGN KEY line: it works in every version of MySQL.", "et eb", anchor="middle"), d=5.0))
    return svg("tj3", "0 0 600 256", "".join(b))

# ---------------------------------------------------------------- 4 transaction: COMMIT and ROLLBACK
def fig_tx():
    b = [T(10, 22, "COMMIT: save all the rows together", "ettl")]
    for i, line in enumerate(["START TRANSACTION;", "INSERT … 'B01' …;", "INSERT … 'B02' …;", "… 10 more rows", "COMMIT;"]):
        b.append(T(10, 48 + i * 20 + (6 if i == 4 else 0), line, "em" + (" eb eacc" if i in (0, 4) else ""), d=None))
    b.append(R(190, 36, 210, 108, "egroup", rx=8)); b.append(T(198, 54, "waiting: not saved yet", "es eb"))
    inner = (R(200, 64, 92, 22, "echip cA", rx=4) + T(208, 79, "B01 Asha", "et") + R(298, 64, 92, 22, "echip cA", rx=4) + T(306, 79, "B02 Ravi", "et") +
             R(200, 92, 190, 22, "echip cA", rx=4) + T(208, 107, "+ 10 more rows", "et"))
    b.append(G("a-dim", G("a-mv", inner, d=0.6, fx=-150), d=2.6))
    b.append(ARROW(402, 92, 462, 92, "tj4", d=2.2))
    b.append(T(432, 84, "COMMIT", "es eb", anchor="middle"))
    b.append(G("a-pop", CYL(470, 58, 116, 66) + T(528, 94, "borrowers", "et eb", anchor="middle") +
               T(528, 112, "12 rows ✓", "et eb egood", anchor="middle"), d=2.6))
    b.append('<line x1="6" y1="160" x2="594" y2="160" class="egl"/>')
    b.append(T(10, 184, "ROLLBACK: throw them all away", "ettl a-fi", d=3.0))
    for i, line in enumerate(["START TRANSACTION;", "INSERT … 'L120' …;", "SELECT COUNT(*) …", "ROLLBACK;", "SELECT COUNT(*) …"]):
        b.append(T(10, 206 + i * 18, line, "em a-fi" + (" eb ebad" if i == 3 else ""), d=3.0 + i * 0.3))
    b.append(R(220, 196, 150, 74, "egroup", rx=8))
    b.append(G("a-fo", G("a-fi", R(232, 220, 126, 24, "echip cM", rx=4) + T(240, 236, "L120 (test loan)", "et"), d=3.3), d=4.0))
    b.append(T(295, 262, "✗ gone", "et eb ebad a-fi", d=4.0, anchor="middle"))
    b.append(G("a-pop", R(400, 204, 190, 30, "ecount", rx=6) + T(495, 224, "inside: 17 loans", "et eb", anchor="middle"), d=3.6))
    b.append(G("a-pop", R(400, 240, 190, 30, "eans", rx=6) + T(495, 260, "after ROLLBACK: 16", "et eb", anchor="middle"), d=4.4))
    return svg("tj4", "0 0 600 292", "".join(b))

# ---------------------------------------------------------------- 5 the four tests (answers)
def fig_tests():
    short = {"t_s7": "1062 · Duplicate entry 'L101' for key 'loans.PRIMARY'",
             "t_s8": "1452 · foreign key loans_ibfk_1 fails: no B99",
             "t_s9": "3819 · Check constraint 'loans_chk_1' is violated"}
    assert "loans.PRIMARY" in ERR["t_s7"] and "loans_ibfk_1" in ERR["t_s8"] and "'loans_chk_1'" in ERR["t_s9"]
    rows = [("Step 7", "L101 · B03 · 100", "t_s7"), ("Step 8", "L117 · B99 · 100", "t_s8"),
            ("Step 9", "L118 · B03 · −20", "t_s9"), ("Step 10", "L119 · B12 · 75", None)]
    b = [T(10, 20, "Part 4: three rows refused, each by a different rule", "ettl"),
         '<line x1="232" y1="32" x2="232" y2="222" class="egate"/>']
    for i, (s, card, k) in enumerate(rows):
        y = 38 + i * 46; d = 0.4 + i * 1.0
        b.append(G("a-mv", R(10, y, 210, 32, "echip cM", rx=6) + T(18, y + 21, s, "et eb") + T(82, y + 21, card, "em"), d=d, fx=-40))
        if k:
            b.append(G("a-pop", R(244, y, 350, 32, "ehlb", rx=6) + T(252, y + 21, "✗ " + short[k], "es eb ebad"), d=d + 0.5))
        else:
            b.append(G("a-pop", R(244, y, 350, 32, "eans", rx=6) + T(252, y + 21, "✓ accepted: 1 row affected (Pooja's first loan)", "es eb egood"), d=d + 0.5))
    b.append(G("a-pop", R(120, 230, 360, 30, "ecount", rx=8) + T(300, 250, "loans: 16 → 17. Keep L119 for Steps 11–17.", "et eb", anchor="middle"), d=4.6))
    return svg("tj5", "0 0 600 266", "".join(b))

# ---------------------------------------------------------------- 6 average loan by state, with n
def fig_avg():
    b = [T(10, 20, "JOIN gives every loan its state; GROUP BY makes one group per state", "ettl")]
    b.append(G("a-fi", R(10, 32, 112, 24, "echip cM", rx=4) + T(18, 49, "L108 · 650", "et eb"), d=0.3))
    b.append(ARROW(124, 44, 172, 44, "tj6", d=0.6)); b.append(T(148, 34, "B06", "es", anchor="middle"))
    b.append(G("a-fi", R(176, 32, 124, 24, "echip cA", rx=4) + T(184, 49, "Gurpreet · Punjab", "et eb"), d=0.9))
    b.append(ARROW(302, 44, 350, 44, "tj6", d=1.0))
    b.append(G("a-pop", R(354, 32, 236, 24, "ecount", rx=4) + T(362, 49, "Punjab group: 1 loan, average 650", "et eb"), d=1.2))
    top = max(float(r[2]) for r in S16)
    for i, (state, n, avg) in enumerate(S16):
        y = 80 + i * 22; L = round(float(avg) / top * 330); d = 1.6 + i * 0.12
        b.append(T(104, y + 4, state, "et a-fi", d=d, anchor="end"))
        b.append(BAR(110, y, L, "ebar ebart", d))
        b.append(T(116 + L, y + 4, avg, "es eb a-fi", d=d + 0.4))
        b.append(T(520, y + 4, f"n = {n}", ("es eb ebad" if n == "1" else "es eb") + " a-fi", d=3.4))
    b.append(T(520, 70, "loans", "es a-fi", d=3.4))
    b.append(G("a-fi", R(104 - 96, 70, 500, 22, "ewarn", rx=4), d=4.2))
    b.append(G("a-fi", R(6, 304, 588, 26, "ehlb", rx=6) +
               T(300, 321, "The tallest bar rests on one loan (n = 1): it describes a person, not a state.", "et eb", anchor="middle"), d=4.2))
    return svg("tj6", "0 0 600 334", "".join(b))

# ---------------------------------------------------------------- text of each block
W = [
 ("twb", "df", "How MySQL Workbench works", fig_wb, [0.3, 1.0, 1.8, 2.6, 3.4, 4.2],
  "Workbench is the window you type into on the lab PCs; the MySQL server behind it keeps the data. You keep one query tab as your lab script, run the new lines, and read two places: the <b>Result Grid</b> for answers and the <b>Output</b> panel for a green tick or a red error code. (A drawing, not a screenshot: your PC may look a little different.)",
  ["Click the Local instance connection tile and type the lab password: a query tab opens.", "Type each step below the last one in the same tab: the tab becomes your script.",
   "Select the new lines and press the lightning bolt (Ctrl+Shift+Enter); Ctrl+Enter runs only the statement under the cursor.",
   "Refresh SCHEMAS and double-click week01: bold means every query in this tab uses it.", "A query's answer appears in the Result Grid.",
   "The Output panel lists every statement: a green tick, or a red circle with Error Code and MySQL's message."],
  [("query tab", "where you type SQL"), ("lightning bolt", "run"), ("default schema", "the database your queries use"), ("autocommit", "every change is saved at once")]),
 ("tdf", "df", "DB Fiddle, the Tuesday way", fig_fiddle_tue, [0.3, 1.0, 1.4, 2.8, 3.8, 4.8],
  "DB Fiddle forgets everything between Runs, so the left box must hold the whole build: Part 1 and Steps 1–6, one under the other. The right box holds only today's question. The one extra move is after Step 10: Pooja's loan must move to the left box, or the next Run forgets it.",
  ["Choose Database: MySQL v8 in the top bar.", "Add each building step below the previous one in Schema SQL: Part 1, then Steps 1–6.",
   "Put one question at a time in Query SQL, such as DESCRIBE borrowers;", "Replace it for every new question; every Run rebuilds the database first.",
   "Step 10's INSERT is accepted, but it sits in the Query SQL box.", "Move it to the bottom of Schema SQL: the count must say 12 / 17 / 10."],
  [("Schema SQL", "the box that builds the database"), ("Query SQL", "the box for your question"), ("Save", "gives a link: your hand-in")]),
 ("t1", "t1", "Reading CREATE TABLE", fig_blueprint, [0.3, 0.8, 1.6, 2.4, 3.4, 4.2],
  "A CREATE TABLE statement is a blueprint, like the column headings of a ledger before anything is written in it. Each line names one column, says what kind of value it holds (its <b>data type</b>) and, if needed, a <b>rule</b> every row must obey.",
  ["CREATE TABLE gives the table its name; the brackets hold one line per column.", "Each line starts with the column's name.",
   "Then its data type: VARCHAR for text, INT for whole numbers, DECIMAL for exact decimals.", "Then any rule: PRIMARY KEY, NOT NULL or CHECK.",
   "Run it: the table exists with six columns and no rows.", "DESCRIBE borrowers; shows the same blueprint back."],
  [("data type", "the kind of value a column holds"), ("VARCHAR(40)", "text, up to 40 characters"), ("DECIMAL(4,1)", "exact number, 1 decimal"), ("constraint", "a rule every row must obey")]),
 ("t2", "t2", "Two guards at the door of loans", fig_guards, [0.3, 1.0, 2.2, 3.4, 4.8],
  "Every new loan has to pass the guards at the door. The <b>primary key</b> guard checks that the loan's ID is new; the <b>foreign key</b> guard checks that the borrower exists in the borrowers table. A row that fails either one is turned away, with a message saying which guard stopped it.",
  ["Two rules stand at the door of loans: the primary key and the foreign key.", "L120 for borrower B03: a new ID and a real borrower, so it goes in.",
   "L104 is already used: the primary key guard refuses it.", "L121 points to B77, who does not exist: the foreign key guard refuses it.",
   "Refused rows never get in, so the table stays clean."],
  [("primary key", "unique ID of a row"), ("foreign key", "must match a row in another table"), ("orphan", "a loan whose borrower does not exist")]),
 ("t3", "t2", "The REFERENCES trap", fig_trap, [0.3, 1.2, 2.4, 3.0, 4.2, 5.0],
  "Many books write the foreign key inside the column line. MySQL 8 accepts that line but quietly <b>ignores</b> the rule, so a loan for a borrower who does not exist goes in. Written as its own <b>FOREIGN KEY</b> line, the same rule works. We tested both on MySQL 8.4.",
  ["Version 1 writes REFERENCES at the end of the column line.", "MySQL 8 reads it and makes no rule, with no warning.",
   "A loan for B99, who does not exist, is accepted.", "Version 2 (the lab's) writes FOREIGN KEY … REFERENCES … as its own line.",
   "The same loan is refused with Error Code 1452.", "So always write the separate line."],
  [("REFERENCES", "names the table and column a foreign key points to"), ("Error Code 1452", "a foreign key refused the row")]),
 ("t4", "t3", "A transaction: all or nothing", fig_tx, [0.6, 2.2, 3.0, 3.6, 4.4],
  "A transaction is like filling a shopping basket before you pay: the items are yours only at the till (<b>COMMIT</b>). If you put the basket down and walk away (<b>ROLLBACK</b>), none of the items leave the shop.",
  ["START TRANSACTION opens the basket; each INSERT waits inside, not saved yet.", "COMMIT saves all twelve borrowers together.",
   "The optional ROLLBACK test opens a new transaction and adds a test loan.", "Inside the transaction the count is 17.",
   "ROLLBACK throws the test loan away: the count is back to 16."],
  [("transaction", "changes saved together, or not at all"), ("COMMIT", "save them"), ("ROLLBACK", "cancel them")]),
 ("t5", "t4", "Part 4: what MySQL did", fig_tests, [0.4, 1.4, 2.4, 3.4, 4.6],
  "Three of the four rows are turned away, each by a different rule, and MySQL's message names the rule. Only Pooja's loan passes every guard.",
  ["Step 7: L101 is taken. Error 1062, the primary key (loans.PRIMARY).", "Step 8: no borrower B99. Error 1452, the foreign key (loans_ibfk_1).",
   "Step 9: −20 fails CHECK (amount > 0). Error 3819, rule loans_chk_1.", "Step 10: every rule passes. Pooja's loan is in.",
   "The table now has 17 loans: keep L119 for the rest of the lab."],
  [("1062", "duplicate key"), ("1452", "foreign key failed"), ("3819", "CHECK rule failed")]),
 ("t6", "t6", "Average loan by state, with n", fig_avg, [0.3, 1.2, 1.6, 3.4, 4.2],
  "The manager's question needs two tables: the state is in borrowers, the amount in loans. The JOIN gives every loan its borrower's state, GROUP BY puts the loans of each state together, and AVG and COUNT give one row per state. Read the <b>n</b> before you read the average.",
  ["Take one loan: L108, ₹650 thousand, for borrower B06.", "The JOIN finds B06: Gurpreet Singh, in Punjab.",
   "GROUP BY b.state and AVG give one average per state, largest first.", "COUNT(*) gives n: six states rest on one loan.",
   "Punjab's top average is one person's farm loan, not a fact about Punjab."],
  [("JOIN … ON", "match rows of two tables"), ("GROUP BY", "one group per value"), ("n", "how many loans are behind an average")]),
]

CSS = """/*easyt-css-start*/
.tuepics-h{margin:18px 0 4px;font-family:var(--f-display);font-size:1.05rem;color:var(--accent)}
/*easyt-css-end*/"""

def build_all():
    """{block id: (title, svg)} for the still pictures."""
    return {bid: (title, fig()) for bid, _, title, fig, *_ in W}

if __name__ == "__main__":
    s = open(P, encoding="utf-8").read()
    assert "/*easy-js-start*/" in s and "/*easyw-css-start*/" in s, "run patch_easy_week01.py and patch_easy_wed_week01.py first"
    s = re.sub(r"<!--tuepics-(\w+)-->.*?<!--/tuepics-\1-->", "", s, flags=re.S)
    s = re.sub(r"/\*easyt-css-start\*/.*?/\*easyt-css-end\*/", "", s, flags=re.S)
    by = {}
    for bid, station, title, fig, marks, story, steps, words in W:
        by.setdefault(station, []).append(block(bid, title, fig, marks, story, steps, words))
    def after(s, anchor, html):
        assert s.count(anchor) == 1, anchor
        j = s.index(anchor) + len(anchor); return s[:j] + html + s[j:]
    def wrap(key, html): return f"<!--tuepics-{key}-->{html}<!--/tuepics-{key}-->"
    s = after(s, "<!--labdocs-tue-end-->", wrap("df", '<section class="wrap">' + "".join(by["df"]) + "</section>"))
    s = after(s, '<h2>Create the tables</h2><span class="level lv-basic">L1 guided</span></div>', wrap("t1", "".join(by["t1"])))
    s = after(s, '<div class="lab" data-steps="create"></div>', wrap("t2", '<div class="tuepics-h">After Step 3: the rules you just wrote, in pictures.</div>' + "".join(by["t2"])))
    s = after(s, '<div class="lab" data-steps="insert"></div>', wrap("t3", "".join(by["t3"])))
    s = after(s, '<div class="lab" data-steps="break"></div>',
              wrap("t4", '<details class="wedpics"><summary>Done all four? What MySQL did, in a picture (it shows the answers)</summary>' + "".join(by["t4"]) + "</details>"))
    s = after(s, '<div class="lab" data-steps="group"></div>',
              wrap("t6", '<details class="wedpics"><summary>After Step 16: how the answer is built, in a picture (it shows the answer)</summary>' + "".join(by["t6"]) + "</details>"))
    k = s.index("</style>"); s = s[:k] + CSS + s[k:]
    open(P, "w", encoding="utf-8").write(s)
    print("tuesday pictures:", len(W), "| easy blocks now:", s.count('class="easy'), "| bytes:", len(s.encode()))
