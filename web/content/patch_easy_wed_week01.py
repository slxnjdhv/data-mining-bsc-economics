"""Week 1 Wednesday (MySQL lab): eight animated 'In plain words' pictures, one per idea of the lab.

Uses the Monday player (CSS + JS added by patch_easy_week01.py: Play/Pause, Step, slider, 0.5x, numbered steps).
Every number in the pictures is the real MySQL answer on the 16-loan database (see labs/week01/dbfiddle/results_mysql.txt).
Blocks: w1a-w1c after Part 1's prediction boxes (so they do not give the numbers away), w2a-w2d in a closed
<details> before Part 2's key points (they show answers), wdf after the Wed lab-documents box.
Safe to re-run: old Wednesday blocks and this script's CSS are replaced.
Run after patch_easy_week01.py and patch_labs_week01.py:  python web/content/patch_easy_wed_week01.py
The still pictures for the PDFs are made from these SVGs by labs/week01/lab2_joins_having/code/make_pictures.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from easy_svg import st, T, R, C, G, PATH, ARROW, svg

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")

def tbl(x, y, widths, rows, h=26):
    W, H = sum(widths), h * len(rows)
    out = [R(x, y, W, H, "etbl", rx=5), f'<rect x="{x}" y="{y}" width="{W}" height="{h}" class="ehdr"/>']
    for r in range(1, len(rows)):
        out.append(f'<line x1="{x}" y1="{y+r*h}" x2="{x+W}" y2="{y+r*h}" class="egl"/>')
    cx = x
    for w in widths[:-1]:
        cx += w; out.append(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y+H}" class="egl"/>')
    for r, row in enumerate(rows):
        cx = x
        for c, val in enumerate(row):
            out.append(T(cx + 6, y + r * h + 17, val, "et eb" if r == 0 else "et"))
            cx += widths[c]
    return "".join(out)

def BAR(x, y, length, cls, d):
    return f'<path d="M{x},{y} h{length}" class="{cls} a-draw"{st(d)}/>'

# ---------------------------------------------------------------- 1 INNER vs LEFT JOIN
def fig_join():
    b = [T(10, 22, "borrowers", "es"), T(200, 22, "loans", "es")]
    left = [("B01 Asha", 36), ("B02 Ravi", 70), ("B03 Meena", 104), ("B12 Pooja", 138)]
    right = [("L101 · B01 · 150", 36), ("L102 · B01 · 220", 70), ("L103 · B02 · 80", 104), ("L104 · B03 · 400", 138)]
    for lab, y in left: b.append(R(10, y, 118, 26, "echip cA") + T(20, y + 17, lab, "et eb"))
    for lab, y in right: b.append(R(200, y, 146, 26, "echip cM") + T(210, y + 17, lab, "et"))
    for i, (yl, yr) in enumerate([(49, 49), (49, 83), (83, 117), (117, 151)]):
        b.append(PATH(f"M128,{yl} C162,{yl} 166,{yr} 198,{yr}", "elnf a-draw", d=0.4 + i * 0.3))
    b.append(G("a-fi", R(6, 134, 126, 34, "ewarn", rx=6), d=1.6))
    b.append(T(10, 186, "Pooja has no loan: nothing to match", "es ebad a-fi", d=1.6))
    b.append(T(380, 22, "INNER JOIN: matching pairs only", "et eb a-fi", d=2.0))
    b.append(tbl(380, 30, [80, 70, 60], [("name", "loan", "amt")]).replace('class="etbl"', 'class="etbl a-fi" style="--d:2.0s"'))
    for i, (n, l, a) in enumerate([("Asha", "L101", "150"), ("Asha", "L102", "220"), ("Ravi", "L103", "80"), ("Meena", "L104", "400")]):
        y = 56 + i * 26
        b.append(G("a-mv", R(380, y, 210, 26, "erowb", rx=0) + T(386, y + 17, n, "et") + T(466, y + 17, l, "et") + T(536, y + 17, a, "et"), d=2.3 + i * 0.25, fx=-40))
    b.append(G("a-mv", R(380, 160, 210, 26, "erowd", rx=0) + T(386, 177, "Pooja", "et eb") + T(466, 177, "NULL", "et ebad em") + T(536, 177, "NULL", "et ebad em"), d=4.0, fx=-40))
    b.append(T(380, 206, "LEFT JOIN: every borrower stays;", "et eb eacc a-fi", d=4.2))
    b.append(T(380, 222, "no loan → NULL (no value)", "et eb eacc a-fi", d=4.2))
    b.append(G("a-pop", R(60, 246, 480, 50, "ecount", rx=8) +
               T(300, 267, "Full data: INNER JOIN 16 rows · LEFT JOIN 17 rows", "et eb", anchor="middle") +
               T(300, 285, "Asha appears twice: she has two loans", "es", anchor="middle"), d=5.0))
    return svg("wj1", "0 0 600 300", "".join(b))

# ---------------------------------------------------------------- 2 CROSS JOIN and the missing ON
def fig_cross():
    b = [T(10, 20, "CROSS JOIN: every pair", "ettl")]
    gx, gy, c = 66, 44, 9
    b.append(T(gx + 72, 40, "16 loans →", "es", anchor="middle"))
    b.append(T(gx - 8, gy + 60, "12", "es", anchor="end")); b.append(T(gx - 8, gy + 74, "people", "es", anchor="end"))
    for r in range(12):
        row = "".join(f'<rect x="{gx + k * c}" y="{gy + r * c}" width="{c - 2}" height="{c - 2}" rx="1.5" class="echip cA"/>' for k in range(16))
        b.append(G("a-fi", row, d=0.4 + r * 0.12))
    b.append(G("a-pop", R(30, 168, 190, 34, "ecount", rx=8) + T(125, 190, "12 × 16 = 192 rows", "et eb", anchor="middle"), d=2.2))
    b.append(T(125, 222, "most pairs are wrong:", "es", anchor="middle"))
    b.append(T(125, 236, "a loan next to someone else", "es", anchor="middle"))
    # right: Challenge 12 with the ON forgotten
    x0 = 250
    b.append(T(x0, 20, "MySQL: a JOIN with no ON does the same", "ettl"))
    code = [("FROM loans l", ""), ("JOIN borrowers b ON l.borrower_id = b.borrower_id", ""), ("JOIN states s", "  ← ON forgotten")]
    for i, (line, note) in enumerate(code):
        b.append(T(x0, 48 + i * 18, line, "em a-fi", d=2.8))
    b.append(T(x0 + 98, 84, "← ON forgotten", "es ebad eb a-fi", d=3.0))
    b.append(G("a-pop", R(x0, 104, 340, 30, "ehlb", rx=6) + T(x0 + 170, 124, "each loan × all 10 states = 160 rows", "et eb", anchor="middle"), d=3.4))
    b.append(T(x0, 160, "true total", "es a-fi", d=4.0))
    b.append(BAR(x0 + 80, 156, 26, "ebar", 4.0)); b.append(T(x0 + 112, 160, "3,725", "et eb a-fi", d=4.4))
    b.append(T(x0, 190, "with no ON", "es a-fi", d=4.6))
    b.append(BAR(x0 + 80, 186, 260, "ebar ebarb", 4.6)); b.append(T(x0 + 270, 176, "37,250", "et eb ebad a-fi", d=5.4, anchor="end"))
    b.append(T(x0, 220, "No error message. The total is 10 times too big.", "et eb ebad a-fi", d=5.6))
    b.append(T(x0, 238, "Check the row count after every join: here it should be 16.", "es a-fi", d=5.8))
    return svg("wj2", "0 0 600 250", "".join(b))

# ---------------------------------------------------------------- 3 anti-join
def fig_anti():
    b = [T(10, 20, "1. LEFT JOIN result (17 rows)", "ettl")]
    rows = [("Asha", "L101"), ("Asha", "L102"), ("Ravi", "L103"), ("Meena", "L104"), ("… 12 more matched rows", ""), ("Pooja", "NULL")]
    for i, (n, l) in enumerate(rows):
        y = 34 + i * 30
        inner = R(10, y, 230, 26, "erowb" if n != "Pooja" else "erowd", rx=3) + T(18, y + 17, n, "et" if n != "Pooja" else "et eb")
        if l: inner += T(150, y + 17, l, "et" if l != "NULL" else "et ebad em")
        if n == "Pooja":
            b.append(G("a-go", G("a-fi", inner, d=0.3 + i * 0.15), d=2.8, tx=330, ty=-144))
        else:
            b.append(G("a-dim", G("a-fi", inner, d=0.3 + i * 0.15), d=1.9))
    b.append('<line x1="300" y1="34" x2="300" y2="214" class="egate"/>')
    b.append(T(300, 232, "WHERE l.loan_id IS NULL", "em eb", anchor="middle"))
    b.append(T(300, 248, "keeps only rows with no loan", "es", anchor="middle"))
    for i in range(5): b.append(T(252, 34 + i * 30 + 18, "✗", "et ebad a-fi", d=1.9))
    b.append(T(340, 20, "2. Result: 1 row", "ettl a-fi", d=3.4))
    b.append(T(340, 90, "Pooja Sharma: a member who", "es a-fi", d=3.6))
    b.append(T(340, 104, "has never borrowed", "es a-fi", d=3.6))
    b.append(G("a-pop", R(330, 150, 262, 56, "ehlb", rx=8) + T(340, 172, "✗ WHERE l.loan_id = NULL", "em eb ebad") +
               T(340, 192, "never true → 0 rows, and no error", "es"), d=4.4))
    return svg("wj3", "0 0 600 256", "".join(b))

# ---------------------------------------------------------------- 4 run order (Challenge 11)
def fig_order():
    stages = [("1  FROM loans", "16 rows", 16, None), ("2  WHERE status='Default'", "4 rows: a ROW filter", 4, None),
              ("3  GROUP BY purpose", "3 groups", None, [2, 1, 1]), ("4  HAVING COUNT(*) >= 2", "1 group: a GROUP filter", None, [2]),
              ("5  SELECT the columns", "purpose and COUNT(*)", None, None), ("6  ORDER BY", "sort (one row here)", None, None)]
    b = []
    for i, (h, sub, ndots, groups) in enumerate(stages):
        x = 4 + (i % 3) * 200; y = 8 + (i // 3) * 118; d = 0.3 + i * 0.8
        inner = R(x, y, 186, 100, "estep", rx=8) + T(x + 10, y + 22, h, "em eb") + T(x + 10, y + 90, sub, "es eb")
        if ndots:
            for k in range(ndots):
                inner += C(x + 16 + (k % 8) * 20, y + 44 + (k // 8) * 18, 6, "echip cM")
        if groups:
            gx = x + 14
            for gsize in groups:
                inner += R(gx - 6, y + 34, gsize * 18 + 10, 26, "egroup", rx=8)
                for k in range(gsize): inner += C(gx + 6 + k * 18, y + 47, 6, "echip cM")
                gx += gsize * 18 + 22
        if i in (4, 5):
            inner += R(x + 10, y + 36, 120, 26, "ecount", rx=4) + T(x + 18, y + 54, "MSME   2", "et eb")
        b.append(G("a-pop", inner, d=d))
        if i % 3 != 2:
            b.append(ARROW(x + 188, y + 50, x + 200, y + 50, "wj4", d=d + 0.3))
    b.append(PATH("M502,110 C502,118 94,112 94,124", "eln a-draw", d=2.4, marker="ah-wj4"))
    b.append(G("a-fi", R(4, 242, 592, 44, "ehlb", rx=8) +
               T(300, 260, "WHERE runs before the groups exist, so it cannot use SUM or COUNT.", "et eb", anchor="middle") +
               T(300, 278, "MySQL: SUM in WHERE → \"Invalid use of group function\". Put it in HAVING.", "es", anchor="middle"), d=5.2))
    return svg("wj4", "0 0 600 292", "".join(b))

# ---------------------------------------------------------------- 5 GROUP BY + HAVING (Challenge 5)
LOANS = [("Agriculture", 150), ("Agriculture", 220), ("MSME", 80), ("Housing", 400), ("MSME", 260), ("MSME", 120), ("Agriculture", 180),
         ("Agriculture", 650), ("MSME", 60), ("Vehicle", 300), ("MSME", 90), ("Housing", 520), ("Vehicle", 140), ("Education", 350),
         ("Education", 110), ("Agriculture", 95)]
def fig_group():
    cols = {"Agriculture": (60, "cA", 1295), "MSME": (180, "cM", 610), "Housing": (300, "cH", 920),
            "Vehicle": (420, "cV", 440), "Education": (540, "cE", 460)}
    b = [T(10, 18, "16 loans, one chip each (amount in ₹ thousand)", "es a-fo", d=2.2)]
    parts = {p: [] for p in cols}
    seen = {p: 0 for p in cols}
    for i, (p, amt) in enumerate(LOANS):
        sx, sy = 10 + (i % 8) * 73, 26 + (i // 8) * 28
        cx, cl, _ = cols[p]; k = seen[p]; seen[p] += 1
        tx_, ty_ = cx - 52 + (k % 2) * 54, 196 - (k // 2) * 26
        chip = R(sx, sy, 50, 22, f"echip {cl}") + T(sx + 25, sy + 15, str(amt), "et eb", anchor="middle")
        parts[p].append(G("a-go", chip, d=0.6 + i * 0.1, tx=tx_ - sx, ty=ty_ - sy))
    for p, (cx, cl, total) in cols.items():
        g = "".join(parts[p]) + T(cx, 238, p, "et eb", anchor="middle")
        g += G("a-pop", R(cx - 52, 246, 104, 26, "ecount", rx=5) + T(cx, 264, f"SUM {total}", "et eb", anchor="middle"), d=2.9)
        ok = total > 500
        g += T(cx, 292, "✓ kept" if ok else "✗ dropped", f"et eb {'egood' if ok else 'ebad'} a-fi", d=4.4, anchor="middle")
        b.append(g if ok else G("a-dim", g, d=4.6))
    b.append(T(300, 60, "GROUP BY purpose: split into 5 groups", "ettl a-fi", d=2.6, anchor="middle"))
    b.append(T(300, 318, "HAVING SUM(amount) > 500: 16 rows → 5 groups → 3 kept", "et eb eacc a-fi", d=4.4, anchor="middle"))
    return svg("wj5", "0 0 600 326", "".join(b))

# ---------------------------------------------------------------- 6 CASE -> 1/0 -> AVG (Challenge 8)
def fig_case():
    b = [T(10, 20, "Uttar Pradesh: 3 loans", "ettl")]
    b.append(tbl(10, 32, [70, 84], [("loan", "status"), ("L110", "Active"), ("L111", "Active"), ("L115", "Default")]))
    b.append(T(190, 20, "CASE WHEN status = 'Default' THEN 1.0 ELSE 0 END", "em eb a-fi", d=0.6))
    for i, v in enumerate(["0", "0", "1"]):
        y = 58 + i * 26
        b.append(ARROW(168, y + 13, 220, y + 13, "wj6", d=1.0 + i * 0.3))
        b.append(G("a-pop", R(226, y + 2, 36, 22, "ecount" if v == "0" else "ehlb", rx=5) + T(244, y + 18, v, "et eb", anchor="middle"), d=1.4 + i * 0.3))
    b.append(PATH("M268,71 C300,71 300,97 326,97", "eln a-draw", d=2.6, marker="ah-wj6"))
    b.append(PATH("M268,123 C300,123 300,97 326,97", "eln a-draw", d=2.6, marker="ah-wj6"))
    b.append(G("a-pop", R(330, 60, 262, 74, "ecount", rx=8) + T(461, 84, "AVG(0, 0, 1) = 1 ÷ 3", "et eb", anchor="middle") +
               T(461, 106, "= 0.33", "ettl", anchor="middle") + T(461, 124, "the default rate (33%)", "es", anchor="middle"), d=2.8))
    b.append(T(10, 164, "The average of 1s and 0s is the share of 1s: the same trick as the mean of a dummy variable.", "es a-fi", d=3.4))
    b.append(G("a-fi", R(6, 176, 588, 50, "ehlb", rx=8) +
               T(16, 196, "⚠ Bihar: 1 loan, in default → rate 1.0. West Bengal too.", "et eb ebad") +
               T(16, 214, "One loan is one event, not a pattern. Always show the number of loans beside a rate.", "es"), d=4.2))
    return svg("wj6", "0 0 600 232", "".join(b))

# ---------------------------------------------------------------- 7 three tables (Challenge 12)
def fig_three():
    b = [T(6, 18, "loans", "es"), T(214, 18, "borrowers", "es"), T(420, 18, "states", "es")]
    b.append(tbl(6, 26, [52, 76, 46], [("loan", "borrower", "amt"), ("L101", "B01", "150"), ("L108", "B06", "650"), ("L112", "B10", "520")]))
    b.append(tbl(214, 26, [70, 100], [("borrower", "state"), ("B01", "Maharashtra"), ("B06", "Punjab"), ("B10", "Gujarat")]))
    b.append(tbl(420, 26, [100, 70], [("state", "region"), ("Maharashtra", "West"), ("Punjab", "North"), ("Gujarat", "West")]))
    b.append(R(6, 78, 174, 26, "ehl a-fi", d=0.4, rx=0))
    b.append(ARROW(182, 91, 212, 91, "wj7", d=1.0)); b.append(R(214, 78, 170, 26, "ehl a-fi", d=1.3, rx=0))
    b.append(ARROW(386, 91, 418, 91, "wj7", d=2.2)); b.append(R(420, 78, 170, 26, "ehl a-fi", d=2.5, rx=0))
    # re-draw the highlighted rows' text on top of the highlight
    for x, vals in [(6, [("L108", 0), ("B06", 52), ("650", 128)]), (214, [("B06", 0), ("Punjab", 70)]), (420, [("Punjab", 0), ("North", 100)])]:
        for v, off in vals: b.append(T(x + off + 6, 95, v, "et eb"))
    b.append(T(197, 148, "ON l.borrower_id = b.borrower_id", "em a-fi", d=1.0, anchor="middle"))
    b.append(T(402, 166, "ON s.state = b.state", "em a-fi", d=2.2, anchor="middle"))
    b.append(G("a-pop", R(150, 178, 300, 30, "ecount", rx=6) + T(300, 198, "L108 · ₹650 thousand → region North", "et eb", anchor="middle"), d=3.4))
    regions = [("West", 1410), ("South", 1025), ("North", 650), ("Central", 500), ("East", 140)]
    b.append(T(6, 232, "GROUP BY s.region, SUM(l.amount), largest first:", "es a-fi", d=4.4))
    for i, (r, v) in enumerate(regions):
        y = 242 + i * 20
        b.append(T(6, y + 13, r, "et a-fi", d=4.6 + i * 0.15))
        b.append(BAR(70, y + 8, round(v / 1410 * 420), "ebar ebart", 4.6 + i * 0.15))
        b.append(T(80 + round(v / 1410 * 420), y + 13, str(v), "et eb a-fi", d=5.0 + i * 0.15))
    return svg("wj7", "0 0 600 346", "".join(b))

# ---------------------------------------------------------------- 8 DB Fiddle
def fig_fiddle():
    b = [R(0, 0, 600, 30, "ehla", rx=4)]
    b.append(G("a-pop", R(6, 5, 150, 20, "estep", rx=4) + T(14, 20, "Database: MySQL v8 ▾", "et eb"), d=0.3))
    b.append(G("a-pop", R(172, 5, 60, 20, "estep", rx=4) + T(186, 20, "▶ Run", "et eb"), d=0.3))
    b.append(R(6, 40, 290, 124, "ebox", rx=6)); b.append(T(14, 58, "Schema SQL: builds the database", "et eb"))
    for i, line in enumerate(["CREATE DATABASE … week01;", "CREATE TABLE borrowers( … );", "CREATE TABLE loans( … );", "INSERT INTO loans VALUES(…); × 16"]):
        b.append(T(14, 82 + i * 20, line, "em a-fi", d=1.0 + i * 0.2))
    b.append(R(304, 40, 290, 124, "ebox", rx=6)); b.append(T(312, 58, "Query SQL: your question", "et eb"))
    b.append(T(312, 84, "SELECT COUNT(*) FROM loans;", "em eb a-fi", d=2.2))
    b.append(G("a-pop", R(168, 2, 68, 26, "eframe", rx=6), d=3.0))
    b.append(T(312, 120, "Every Run rebuilds the database", "es a-fi", d=3.0))
    b.append(T(312, 136, "from the left box: you cannot break it.", "es a-fi", d=3.0))
    b.append(R(6, 174, 588, 96, "ebox", rx=6)); b.append(T(14, 192, "Results", "et eb"))
    b.append(G("a-mv", tbl(14, 202, [120], [("COUNT(*)",), ("16",)]) + T(150, 245, "✓ 16 loans: the database is ready", "et eb egood"), d=3.6, fy=10))
    b.append(G("a-fi", R(6, 280, 588, 34, "ehlb", rx=6) + T(14, 302, "A mistake? A red box: Query Error: Invalid use of group function", "et eb ebad"), d=4.8))
    return svg("wj8", "0 0 600 320", "".join(b))

# ---------------------------------------------------------------- text of each block
W = [
 ("w1a", "w1", "INNER JOIN and LEFT JOIN", fig_join, [0.4, 2.0, 4.0, 5.0],
  "A join is like matching your class list with the fee register on roll number. Students who paid appear with their receipt. A student who has not paid either vanishes from the list (<b>INNER JOIN</b>) or stays with an empty receipt column (<b>LEFT JOIN</b>).",
  ["Each loan is linked to its borrower through borrower_id (the join key).", "INNER JOIN keeps only the pairs that match: Pooja, with no loan, disappears.",
   "LEFT JOIN keeps every borrower from the left table; Pooja's loan columns are NULL.", "On the full data: INNER JOIN 16 rows, LEFT JOIN 17 rows."],
  [("INNER JOIN", "matching pairs only"), ("LEFT JOIN", "all rows of the first table"), ("NULL", "no value: not 0, not blank text"), ("join key", "the column both tables share")]),
 ("w1b", "w1", "CROSS JOIN and the forgotten ON", fig_cross, [0.4, 2.2, 3.0, 4.6],
  "Imagine seating every guest at every table at a wedding: 12 guests and 16 tables make 192 seat cards, almost all of them wrong. That is a <b>CROSS JOIN</b>. In MySQL you get one by accident when you forget <b>ON</b>, and MySQL does not warn you.",
  ["Every borrower is paired with every loan, right or wrong.", "12 × 16 = 192 rows: Part 1's third query.",
   "In Challenge 12, a JOIN states s with no ON pairs each loan with all 10 states: 160 rows.", "The total becomes 37,250 instead of 3,725, and MySQL shows no error."],
  [("CROSS JOIN", "every row × every row"), ("ON", "the matching rule of a join"), ("Cartesian product", "another name for the cross join result")]),
 ("w1c", "w1", "Anti-join: who has no loan?", fig_anti, [0.3, 1.9, 2.8, 4.4],
  "To find members who never borrowed, first list everybody with their loans (a LEFT JOIN), then keep only the people whose loan column is empty. It is like ticking off a register and reading out the names with no tick.",
  ["The LEFT JOIN keeps all borrowers; only Pooja has NULL in loan_id.", "WHERE l.loan_id IS NULL removes every row that found a loan.",
   "Pooja passes the test: the result is one row, Pooja Sharma.", "Writing = NULL instead of IS NULL returns 0 rows and no error."],
  [("anti-join", "rows with no match: LEFT JOIN + IS NULL"), ("IS NULL", "the only correct test for no value")]),
 ("w2a", "w2", "The order MySQL runs a query", fig_order, [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.2],
  "You write SELECT first, but MySQL starts at FROM. Think of a kitchen: fetch the ingredients (FROM), throw away the bad ones (WHERE), sort them into bowls (GROUP BY), drop the bowls that are too small (HAVING), then plate (SELECT) and line the plates up (ORDER BY). Challenge 11 shows every stage.",
  ["FROM loans: all 16 loans.", "WHERE status = 'Default' checks each row: 4 loans remain.", "GROUP BY purpose makes 3 groups: MSME 2, Education 1, Agriculture 1.",
   "HAVING COUNT(*) >= 2 checks each group: only MSME stays.", "SELECT computes the output columns: MSME, 2.", "ORDER BY sorts the result.",
   "So WHERE can never use SUM or COUNT: the groups do not exist yet."],
  [("WHERE", "row filter, before grouping"), ("HAVING", "group filter, after grouping"), ("logical run order", "FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY")]),
 ("w2b", "w2", "GROUP BY and HAVING: Challenge 5", fig_group, [0.6, 2.9, 4.4],
  "Sort the day's receipts into trays by purpose, add up each tray, and keep only the trays worth more than ₹5 lakh. Sorting into trays is <b>GROUP BY</b>, adding up is <b>SUM</b>, and keeping the big trays is <b>HAVING</b>.",
  ["GROUP BY purpose drops each of the 16 loans into the tray for its purpose.", "SUM(amount) adds up each tray: one total per purpose.",
   "HAVING SUM(amount) > 500 keeps whole groups: Agriculture, MSME and Housing; Vehicle (440) and Education (460) are dropped."],
  [("GROUP BY", "split rows into groups"), ("SUM", "add up a column"), ("HAVING", "keep or drop whole groups")]),
 ("w2c", "w2", "CASE turns a status into a rate: Challenge 8", fig_case, [0.6, 1.4, 2.8, 4.2],
  "To find the share of loans in default, give every loan a mark: 1 if it defaulted, 0 if not. The average of those marks is the share of 1s. This is exactly the mean of a dummy variable from your econometrics class.",
  ["CASE WHEN … THEN 1.0 ELSE 0 END is SQL's \"if\".", "Each loan becomes 1 (default) or 0 (not).",
   "AVG of 0, 0 and 1 is 0.33: Uttar Pradesh's default rate.", "Bihar's rate of 1.0 comes from a single loan: show the count beside every rate."],
  [("CASE", "SQL's if: one value when true, another when not"), ("default rate", "defaults ÷ loans"), ("sample size", "how many loans are behind a figure")]),
 ("w2d", "w2", "Three tables in one query: Challenge 12", fig_three, [0.4, 1.0, 2.2, 3.4, 4.6],
  "The region of a loan is two steps away: the loan knows its borrower, the borrower knows her state, and the states table knows the region. A three-table join follows those links one after the other, like asking a clerk, who asks another clerk.",
  ["Start with one loan: L108, ₹650 thousand.", "First JOIN … ON: its borrower_id B06 finds the borrower, in Punjab.",
   "Second JOIN … ON: Punjab finds its region, North.", "So L108 adds 650 to North.", "GROUP BY region and SUM give the totals: West 1410 is the largest."],
  [("ON", "one matching rule per JOIN"), ("qualified name", "l.amount: the amount column of the table called l")]),
 ("wdf", None, "How DB Fiddle runs your MySQL", fig_fiddle, [0.3, 1.0, 2.2, 3.0, 3.6, 4.8],
  "DB Fiddle is a free website with a real MySQL 8 server behind it. The left box builds the database, the right box asks the question, and every press of Run builds the database again from scratch before answering, so you cannot break anything.",
  ["Choose Database: MySQL v8 in the top bar.", "Paste the setup script into the left box, Schema SQL.", "Type your query in the right box, Query SQL.",
   "Press Run (or Ctrl+Enter): the database is rebuilt, then your query runs.", "The answer appears under Results: 16 loans means you are ready.",
   "A mistake gives a red Query Error box with MySQL's message."],
  [("Schema SQL", "the box that builds the tables"), ("Query SQL", "the box for your questions"), ("MySQL v8", "MySQL version 8")]),
]
WJS = {"w1a": "wj1", "w1b": "wj2", "w1c": "wj3", "w2a": "wj4", "w2b": "wj5", "w2c": "wj6", "w2d": "wj7", "wdf": "wj8"}

def block(bid, title, fig, marks, story, steps, words):
    words_h = "".join(f'<span class="eword"><b>{w}</b> = {m}</span>' for w, m in words)
    steps_h = "".join(f'<li class="a-fi" data-t="{m}" style="--d:{m}s" tabindex="0" title="Jump to this step">{t}</li>' for t, m in zip(steps, marks))
    assert len(steps) == len(marks), bid
    return (f'<!--easy-start {bid}--><div class="easy ewed" id="pic-{bid}"><div class="easy-head"><span class="easy-tag">In pictures</span>'
            f'<b class="ewed-t">{title}</b><button class="btn small replay" type="button">Replay animation</button></div>'
            f'<div class="easy-grid"><div class="easy-text"><p class="story">{story}</p>'
            f'<div class="ewords"><span class="lab-title">Words to know</span>{words_h}</div></div>'
            f'<figure class="fig" data-marks="{",".join(str(m) for m in marks)}"><div class="anim">{fig()}'
            f'<div class="eplay" hidden><button type="button" class="ep-play" aria-label="Pause">❚❚</button>'
            f'<button type="button" class="ep-step" title="Play the next step, then stop">Step ›</button>'
            f'<input type="range" class="ep-bar" min="0" max="1000" value="0" aria-label="Animation position">'
            f'<button type="button" class="ep-speed" title="Slow motion for class">0.5×</button></div>'
            f'<ol class="esteps">{steps_h}</ol></div></figure></div></div><!--easy-end {bid}-->')

CSS = """/*easyw-css-start*/
.easy.ewed .ewed-t{font-family:var(--f-display);font-size:1rem}
.easy svg .ebar{fill:none;stroke:var(--accent);stroke-width:14;stroke-linecap:butt}
.easy svg .ebarb{stroke:var(--bad)}
.easy svg .ebart{stroke-width:12}
.easy svg .cV{fill:var(--good-soft);stroke:var(--good)} .easy svg .cE{fill:var(--sunk);stroke:var(--ink-2)}
.wedpics-h{margin:18px 0 4px;font-family:var(--f-display);font-size:1.05rem;color:var(--accent)}
details.wedpics{margin:12px 0;border:1px solid var(--line);border-radius:var(--r);padding:8px 12px;background:var(--surface)}
details.wedpics>summary{cursor:pointer;font-weight:600;color:var(--accent)}
/*easyw-css-end*/"""

def build_all():
    """{block id: (title, svg)} for the still pictures."""
    return {bid: (title, fig()) for bid, _, title, fig, *_ in W}

if __name__ == "__main__":
    s = open(P, encoding="utf-8").read()
    assert "/*easy-js-start*/" in s, "run patch_easy_week01.py first (it adds the player)"
    s = re.sub(r"<!--wedpics-(\w+)-->.*?<!--/wedpics-\1-->", "", s, flags=re.S)          # this script's wrappers
    s = re.sub(r"<!--easy-start (w\w+)-->.*?<!--easy-end \1-->", "", s, flags=re.S)       # older layout
    s = re.sub(r"<!--wedpics-h-->.*?<!--/wedpics-h-->", "", s, flags=re.S)
    s = re.sub(r"/\*easyw-css-start\*/.*?/\*easyw-css-end\*/", "", s, flags=re.S)
    by_station = {}
    for bid, station, title, fig, marks, story, steps, words in W:
        by_station.setdefault(station, []).append(block(bid, title, fig, marks, story, steps, words))
    def put_after(s, anchor, html):
        assert s.count(anchor) == 1, anchor
        j = s.index(anchor) + len(anchor); return s[:j] + html + s[j:]
    # Part 1: AFTER the prediction boxes, so the pictures do not give the four numbers away
    s = put_after(s, '<div class="lab" id="predictBox"></div>',
        '<!--wedpics-w1--><div class="wedpics-h">Done predicting? These pictures show why each join returns its number. '
        'Press Step › to go one step at a time.</div>' + "".join(by_station["w1"]) + '<!--/wedpics-w1-->')
    # Part 2: closed by default, because the pictures show some answers
    j = s.index("<!--teach-start w2-->")
    s = s[:j] + ('<!--wedpics-w2--><details class="wedpics"><summary>Stuck? The ideas behind the challenges, in pictures '
                 '(they show the answers to Challenges 5, 8, 11 and 12)</summary>' + "".join(by_station["w2"]) +
                 '</details><!--/wedpics-w2-->') + s[j:]
    # DB Fiddle: after the Wednesday lab-documents box
    s = put_after(s, "<!--labdocs-wed-end-->", '<!--wedpics-df--><section class="wrap">' + "".join(by_station[None]) + "</section><!--/wedpics-df-->")
    k = s.index("</style>"); s = s[:k] + CSS + s[k:]
    open(P, "w", encoding="utf-8").write(s)
    print("wednesday pictures:", len(W), "| easy blocks now:", s.count('class="easy'), "| bytes:", len(s.encode()))
