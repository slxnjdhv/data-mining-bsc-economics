"""Week 1 Monday: add an 'In plain words' block to every theory station.
Each block = everyday analogy + key words + an animated SVG picture with numbered steps and a Replay button.
Safe to re-run: old easy blocks, CSS and JS are replaced."""
import os, re
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()

# ---------------------------------------------------------------- svg helpers
def st(d=None, **v):
    parts = []
    if d is not None: parts.append(f"--d:{d}s")
    for k, val in v.items(): parts.append(f"--{k}:{val}px")
    return f' style="{";".join(parts)}"' if parts else ""

def T(x, y, txt, cls="et", d=None, anchor=None, **v):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{a}{st(d, **v)}>{txt}</text>'

def R(x, y, w, h, cls, d=None, rx=4, **v):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"{st(d, **v)}/>'

def G(cls, inner, d=None, **v):
    return f'<g class="{cls}"{st(d, **v)}>{inner}</g>'

def PATH(dd, cls, d=None, marker=None):
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<path d="{dd}" class="{cls}"{m}{st(d)}/>'

def tbl(x, y, widths, rows, h=26, tcls=None):
    """A small table. Row 0 is the header. tcls: {(r,c): extra text class}."""
    tcls = tcls or {}
    W, H = sum(widths), h * len(rows)
    out = [R(x, y, W, H, "etbl", rx=5), f'<rect x="{x}" y="{y}" width="{W}" height="{h}" class="ehdr"/>']
    for r in range(1, len(rows)):
        out.append(f'<line x1="{x}" y1="{y+r*h}" x2="{x+W}" y2="{y+r*h}" class="egl"/>')
    cx = x
    for c, w in enumerate(widths[:-1]):
        cx += w; out.append(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y+H}" class="egl"/>')
    for r, row in enumerate(rows):
        cx = x
        for c, val in enumerate(row):
            cls = "et eb" if r == 0 else "et"
            if (r, c) in tcls: cls += " " + tcls[(r, c)]
            out.append(T(cx + 6, y + r * h + 17, val, cls))
            cx += widths[c]
    return "".join(out)

def svg(sid, vb, body):
    defs = (f'<defs><marker id="ah-{sid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="eah"/></marker></defs>')
    return f'<svg viewBox="{vb}" role="img" aria-hidden="true">{defs}{body}</svg>'

# ---------------------------------------------------------------- S1 spreadsheet anomaly
def fig_s1():
    b = [T(10, 20, "Flat spreadsheet", "ettl")]
    b.append(R(120, 60, 108, 26, "ehl a-fi", d=0.6, rx=0)); b.append(R(120, 86, 108, 26, "ehl a-fi", d=0.6, rx=0))
    b.append(R(120, 60, 108, 26, "ehlb a-fi", d=2.0, rx=0))
    b.append(tbl(10, 34, [52, 58, 108, 46], [["loan", "name", "state", "₹k"], ["L101", "Asha", "", "150"],
                                           ["L102", "Asha", "Maharashtra", "220"], ["L103", "Ravi", "Bihar", "80"]]))
    b.append(T(126, 77, "Maharashtra", "et a-fo", d=1.9))
    b.append(T(126, 77, "Gujarat", "et eb ebad a-fi", d=2.1))
    b.append(T(10, 160, "① Asha's state is typed twice", "et a-fi", d=0.8))
    b.append(T(10, 184, "② She moves. Only one copy is changed:", "et a-fi", d=2.3))
    b.append(T(26, 204, "the sheet now disagrees with itself", "et eb ebad a-fi", d=2.6))
    right = [T(330, 20, "③ Database: each fact stored once", "ettl"),
             T(330, 44, "borrowers", "es"),
             tbl(330, 50, [44, 58, 108], [["id", "name", "state"], ["B01", "Asha", "Gujarat"], ["B02", "Ravi", "Bihar"]],
                 tcls={(1, 0): "eb"}),
             T(330, 148, "loans", "es"),
             tbl(330, 154, [52, 44, 46], [["loan", "id", "₹k"], ["L101", "B01", "150"], ["L102", "B01", "220"], ["L103", "B02", "80"]])]
    b.append(G("a-mv", "".join(right), d=3.4, fx=-30))
    b.append(PATH("M474,193 C560,193 572,63 544,63", "eln a-draw", d=4.3, marker="ah-s1"))
    b.append(PATH("M474,219 C578,219 590,63 544,63", "eln a-draw", d=4.6, marker="ah-s1"))
    b.append(T(330, 272, "Change her state once → both loans see it", "et eb egood a-fi", d=5.2))
    return svg("s1", "0 0 600 282", "".join(b))

# ---------------------------------------------------------------- S2 DBMS as librarian
def fig_s2():
    b = []
    b.append(R(10, 70, 110, 70, "ebox")); b.append(T(65, 98, "You", "et eb", anchor="middle"))
    b.append(T(65, 118, "app / notebook", "es", anchor="middle"))
    b.append(R(160, 40, 270, 140, "ebox ebig", rx=10)); b.append(T(295, 62, "DBMS (the librarian)", "ettl", anchor="middle"))
    for i, (h, sub) in enumerate([("Check", "grammar, names"), ("Plan", "fastest route"), ("Fetch", "the rows")]):
        x = 172 + i * 86
        b.append(R(x, 80, 76, 60, "ehla a-fi", d=1.4 + i * 0.6))
        b.append(R(x, 80, 76, 60, "eboxl"))
        b.append(T(x + 38, 105, h, "et eb", anchor="middle")); b.append(T(x + 38, 124, sub, "es", anchor="middle"))
    # disk cylinder
    b.append('<path d="M480,70 v80 a45,12 0 0 0 90,0 v-80" class="ebox"/><ellipse cx="525" cy="70" rx="45" ry="12" class="ebox"/>')
    b.append(T(525, 112, "Data files", "et eb", anchor="middle")); b.append(T(525, 130, "on disk", "es", anchor="middle"))
    b.append(PATH("M430,110 L476,110", "eln a-draw", d=3.2, marker="ah-s2"))
    # query slip travels in
    b.append(G("a-mv", R(176, 148, 130, 26, "eslip") + T(184, 165, "SELECT name …", "et em"), d=0.4, fx=-166, fy=0))
    # answer travels back
    b.append(G("a-fi", G("a-go", R(470, 186, 110, 26, "eans") + T(480, 203, "Asha, Imran", "et eb"), d=3.9, tx=-460), d=3.6))
    b.append(T(65, 232, "answer comes back", "es a-fi", d=4.6, anchor="middle"))
    # forbidden direct path
    b.append(G("a-fi", PATH("M65,66 C65,30 525,30 525,56", "elnb") + T(295, 22, "✗ you never open the data files yourself", "et eb ebad", anchor="middle"), d=5.0))
    return svg("s2", "0 0 600 245", "".join(b))

# ---------------------------------------------------------------- S3 relational vocabulary
def fig_s3():
    x0, y0 = 150, 70
    b = []
    b.append(R(x0, y0 + 52, 256, 26, "ehlf a-fi", d=1.4, rx=0))
    b.append(R(x0 + 212, y0, 44, 104, "ehlp a-fi", d=2.4, rx=0))
    b.append(tbl(x0, y0, [44, 60, 108, 44], [["id", "name", "state", "age"], ["B01", "Asha", "Maharashtra", "34"],
                                             ["B02", "Ravi", "Bihar", "29"], ["B03", "Meena", "Tamil Nadu", "41"]]))
    b.append(G("a-fi", R(x0 - 4, y0 - 4, 264, 112, "eframe", rx=8) + T(10, 112, "RELATION", "et eb eacc") +
               T(10, 130, "= the table", "es") + PATH(f"M92,118 L{x0-8},118", "eln", marker="ah-s3"), d=0.4))
    b.append(G("a-fi", T(420, 135, "TUPLE = one row", "et eb efk") + T(420, 153, "= one borrower", "es") +
               T(420, 169, "(an observation)", "es"), d=1.6))
    b.append(G("a-fi", T(420, 70, "ATTRIBUTE = a column", "et eb epk") + T(420, 88, "= one variable (age)", "es") +
               PATH(f"M416,74 L{x0+258},74", "eln", marker="ah-s3"), d=2.6))
    b.append(G("a-fi", T(x0 + 234, 196, "DOMAIN of age = whole numbers, 18 and above", "et", anchor="middle"), d=3.4))
    b.append(G("a-pop", R(150, 212, 120, 30, "ecount") + T(210, 232, "degree = 4 (k)", "et eb", anchor="middle"), d=4.2))
    b.append(G("a-pop", R(286, 212, 150, 30, "ecount") + T(361, 232, "cardinality = 3 (n)", "et eb", anchor="middle"), d=4.6))
    b.append(T(300, 22, "Each cell holds ONE value", "ettl a-fi", d=5.2, anchor="middle"))
    return svg("s3", "0 0 600 252", "".join(b))

# ---------------------------------------------------------------- S4 keys and the door guard
def fig_s4():
    b = []
    b.append(T(10, 30, "borrowers", "es"))
    b.append(tbl(10, 40, [70, 70], [["id (PK)", "name"], ["B01", "Asha"], ["B02", "Ravi"]], tcls={(0, 0): "epk", (1, 0): "eb", (2, 0): "eb"}))
    b.append(T(300, 30, "loans", "es"))
    b.append(tbl(300, 40, [112, 84, 44], [["borrower_id (FK)", "loan_id (PK)", "₹k"], ["B01", "L101", "150"],
                                         ["B01", "L102", "220"], ["B02", "L103", "80"]], tcls={(0, 0): "efk", (0, 1): "epk", (1, 0): "eb", (2, 0): "eb", (3, 0): "eb"}))
    for i, (yf, yp) in enumerate([(79, 79), (105, 79), (131, 105)]):
        b.append(PATH(f"M298,{yf} C240,{yf} 210,{yp} 154,{yp}", "elnf a-draw", d=0.4 + 0.3 * i, marker="ah-s4"))
    b.append(T(10, 160, "PK = roll number: unique, never blank", "et a-fi", d=1.0))
    b.append(T(10, 180, "FK = roll number written on a library card:", "et a-fi", d=1.2))
    b.append(T(26, 198, "it must match a real student", "et a-fi", d=1.2))
    b.append('<line x1="300" y1="168" x2="560" y2="168" class="egate"/>')
    b.append(T(565, 172, "rules", "es"))
    b.append(T(565, 186, "check", "es"))
    def card(label, d, ty, shake, msg, cls, fade):
        inner = R(320, 214, 220, 28, "eslip") + T(330, 233, label, "et em")
        if shake: inner = G("a-shake", inner, d=d + 0.7)
        moved = G("a-go", inner, d=d + 0.2, tx=0, ty=ty)
        whole = moved + T(300, 268, msg, f"et eb {cls}")
        whole = G("a-fi", whole, d=d)
        return G("a-fo", whole, d=fade) if fade else whole
    b.append(card("INSERT L117 · B99 · 200", 1.6, -36, True, "✗ Refused: borrower B99 does not exist (FK)", "ebad", 3.8))
    b.append(card("INSERT L101 · B02 · 90", 4.1, -36, True, "✗ Refused: loan L101 already exists (PK)", "ebad", 6.3))
    b.append(card("INSERT L118 · B02 · 120", 6.6, -58, False, "✓ Accepted: every rule passes", "egood", None))
    return svg("s4", "0 0 600 280", "".join(b))

# ---------------------------------------------------------------- S5 SELECT, WHERE, ORDER BY
def fig_s5():
    rows = [("L101", "Agriculture", "Repaid", "150"), ("L102", "Agriculture", "Active", "220"), ("L103", "MSME", "Default", "80"),
            ("L104", "Housing", "Active", "400"), ("L105", "MSME", "Active", "260"), ("L110", "Vehicle", "Active", "300")]
    target = {"L104": 0, "L110": 1, "L105": 2, "L102": 3}
    widths, x0, y0, h = [56, 96, 70, 60], 10, 34, 26
    b = [T(10, 22, "6 of the 16 loans", "es")]
    hdr = ["loan_id", "purpose", "status", "amount"]
    b.append(R(x0, y0, 282, h, "ehdr", rx=0))
    cx = x0
    for c, v in enumerate(hdr):
        cls = "et eb" + (" a-dim" if c in (1, 2) else "")
        b.append(T(cx + 6, y0 + 17, v, cls, d=2.6)); cx += widths[c]
    b.append(R(x0, y0, 282, h * 7, "eframe0", rx=4))
    for i, r in enumerate(rows):
        y = y0 + h * (i + 1)
        cells = R(x0 + 1, y + 1, 280, h - 2, "erow", rx=3)
        cx = x0
        for c, v in enumerate(r):
            cls = "et" + (" a-dim" if c in (1, 2) else "")
            if c == 2 and v != "Active": cls = "et ebad"
            cells += T(cx + 6, y + 17, v, cls, d=2.6); cx += widths[c]
        if r[0] in target:
            b.append(G("a-go", cells, d=3.8, tx=0, ty=(target[r[0]] - i) * h))
        else:
            b.append(G("a-fo", cells, d=1.5))
    steps = [("1  FROM loans", "start with every row", 0.3), ("2  WHERE status = 'Active'", "rows that fail drop out", 1.3),
             ("3  SELECT loan_id, amount", "keep only these columns", 2.4), ("4  ORDER BY amount DESC", "biggest loan first", 3.6)]
    for k, (a, sub, d) in enumerate(steps):
        y = 50 + k * 48
        b.append(G("a-mv", R(318, y - 18, 272, 42, "estep") + T(328, y, a, "et eb em") + T(328, y + 17, sub, "es"), d=d, fx=30))
    b.append(T(300, 238, "Result: 4 rows, 2 columns, sorted", "et eb egood a-fi", d=4.6, anchor="middle"))
    return svg("s5", "0 0 600 246", "".join(b))

# ---------------------------------------------------------------- S6 GROUP BY jars
def fig_s6():
    chips = [("Agriculture", 150), ("MSME", 80), ("Housing", 400), ("Agriculture", 220), ("MSME", 260), ("Agriculture", 180),
             ("MSME", 120), ("Housing", 520), ("Agriculture", 650), ("MSME", 60), ("Agriculture", 95), ("MSME", 90)]
    jars = {"Agriculture": 100, "MSME": 300, "Housing": 500}
    col = {"Agriculture": "cA", "MSME": "cM", "Housing": "cH"}
    b = [T(10, 20, "Split: drop each loan into the jar for its purpose", "ettl")]
    for name, cx in jars.items():
        b.append(f'<path d="M{cx-85},140 v84 a14,14 0 0 0 14,14 h142 a14,14 0 0 0 14,-14 v-84" class="ejar"/>')
        b.append(T(cx, 158, name, "et eb", anchor="middle"))
    seen = {k: 0 for k in jars}
    for i, (p, amt) in enumerate(chips):
        sx, sy = 10 + i * 49, 36
        k = seen[p]; seen[p] += 1
        tx_, ty_ = jars[p] - 75 + (k % 3) * 50, 204 - (k // 3) * 32
        chip = R(sx, sy, 44, 26, f"echip {col[p]}") + T(sx + 22, sy + 17, str(amt), "et eb", anchor="middle")
        b.append(G("a-go", chip, d=0.6 + i * 0.18, tx=tx_ - sx, ty=ty_ - sy))
    res = [("Agriculture", "COUNT 5 · AVG 259"), ("MSME", "COUNT 5 · AVG 122"), ("Housing", "COUNT 2 · AVG 460")]
    for j, (p, txt) in enumerate(res):
        b.append(G("a-pop", R(jars[p] - 85, 250, 170, 28, "ecount") + T(jars[p], 269, txt, "et eb", anchor="middle"), d=3.4 + j * 0.3))
    b.append(T(300, 300, "Combine: 12 loan rows become 3 summary rows", "et eb egood a-fi", d=4.6, anchor="middle"))
    b.append(T(100, 98, "one ₹650k loan pulls", "es a-fi", d=5.2, anchor="middle"))
    b.append(T(100, 113, "the average up", "es a-fi", d=5.2, anchor="middle"))
    b.append(R(21, 168, 52, 34, "ewarn a-fi", d=5.2, rx=6))
    b.append(PATH("M92,120 C92,140 70,150 58,164", "elnb a-draw", d=5.3))
    return svg("s6", "0 0 600 310", "".join(b))

# ---------------------------------------------------------------- S7 WHERE vs HAVING gates
def fig_s7():
    chips = [("Agri 150", "cA", 166, 62), ("Agri 650", "cA", 240, 62), ("MSME 80 · Default", "cM", None, None),
             ("MSME 260", "cM", 166, 158), ("MSME 120", "cM", 240, 158)]
    b = [T(66, 20, "WHERE: checks each ROW", "ettl", anchor="middle"), T(348, 20, "HAVING: checks each GROUP", "ettl", anchor="middle")]
    b.append('<line x1="140" y1="44" x2="140" y2="236" class="egate"/>')
    b.append('<line x1="346" y1="44" x2="346" y2="236" class="egate"/>')
    b.append(T(140, 38, "status &lt;&gt; 'Default'", "es em", anchor="middle"))
    b.append(T(346, 38, "AVG(amount) &gt; 200", "es em", anchor="middle"))
    def chip(i, lab, c):
        sx, sy = 6, 52 + i * 36
        w = 128 if "Default" in lab else 66
        return sx, sy, R(sx, sy, w, 28, f"echip {c}") + T(sx + 8, sy + 18, lab, "et eb")
    groups = {"A": [], "M": []}
    for i, (lab, c, tx_, ty_) in enumerate(chips):
        sx, sy, g = chip(i, lab, c)
        g = G("a-fi", g, d=0.2 + i * 0.1)
        if tx_ is None:
            moved = G("a-shake", g, d=1.6)
            b.append(G("a-dim", moved, d=2.2) + T(6, 250, "✗ the Default loan is", "es ebad a-fi", d=2.2) + T(6, 264, "stopped at the door", "es ebad a-fi", d=2.2))
        else:
            groups["A" if c == "cA" else "M"].append(G("a-go", g, d=1.0 + i * 0.15, tx=tx_ - sx, ty=ty_ - sy))
    boxA = G("a-fi", R(158, 52, 160, 76, "egroup"), d=0.9) + "".join(groups["A"]) + T(238, 116, "AVG = 400", "et eb a-fi", d=2.8, anchor="middle")
    boxM = G("a-fi", R(158, 148, 160, 76, "egroup"), d=0.9) + "".join(groups["M"]) + T(238, 212, "AVG = 190", "et eb a-fi", d=2.8, anchor="middle")
    b.append(G("a-go", boxA, d=4.4, tx=232, ty=0))
    b.append(G("a-dim", G("a-shake", boxM, d=3.6), d=4.2))
    b.append(T(238, 250, "✗ 190 is not above 200:", "es ebad a-fi", d=4.2, anchor="middle"))
    b.append(T(238, 264, "the whole MSME group is dropped", "es ebad a-fi", d=4.2, anchor="middle"))
    b.append(T(470, 152, "✓ Agriculture passes", "et eb egood a-fi", d=5.0, anchor="middle"))
    return svg("s7", "0 0 600 272", "".join(b))

# ---------------------------------------------------------------- S8 JOIN
def fig_s8():
    b = [T(10, 22, "borrowers", "es"), T(190, 22, "loans", "es")]
    left = [("B01 Asha", 30), ("B02 Ravi", 66), ("B12 Pooja", 102)]
    right = [("L101 · B01 · 150", 30), ("L102 · B01 · 220", 66), ("L103 · B02 · 80", 102)]
    for lab, y in left: b.append(R(10, y, 120, 28, "echip cA") + T(20, y + 18, lab, "et eb"))
    for lab, y in right: b.append(R(190, y, 140, 28, "echip cM") + T(200, y + 18, lab, "et"))
    for i, (yl, yr) in enumerate([(44, 44), (44, 80), (80, 116)]):
        b.append(PATH(f"M130,{yl} C160,{yl} 160,{yr} 188,{yr}", "elnf a-draw", d=0.6 + i * 0.35))
    b.append(T(70, 150, "Pooja: no loan, no match", "es ebad a-fi", d=1.8, anchor="middle"))
    b.append(T(370, 22, "result", "es a-fi", d=2.2))
    b.append(R(370, 30, 200, 26, "ehdr a-fi", d=2.2, rx=0))
    b.append(T(378, 47, "name", "et eb a-fi", d=2.2)); b.append(T(478, 47, "amount", "et eb a-fi", d=2.2))
    for i, (n, a) in enumerate([("Asha", "150"), ("Asha", "220"), ("Ravi", "80")]):
        y = 56 + i * 26
        b.append(G("a-mv", R(370, y, 200, 26, "erowb", rx=0) + T(378, y + 17, n, "et") + T(478, y + 17, a, "et"), d=2.5 + i * 0.3, fx=-40))
    b.append(T(370, 154, "INNER JOIN: 3 rows (matches only)", "et eb a-fi", d=3.5))
    b.append(G("a-mv", R(370, 160, 200, 26, "erowd", rx=0) + T(378, 177, "Pooja", "et") + T(478, 177, "NULL", "et ebad em"), d=4.3, fx=-40))
    b.append(T(370, 206, "LEFT JOIN: 4 rows (keeps everyone", "et eb a-fi", d=4.6))
    b.append(T(370, 222, "on the left, blank if no match)", "et eb a-fi", d=4.6))
    b.append(G("a-fi", R(366, 54, 208, 56, "ewarn", rx=6), d=5.4))
    b.append(T(10, 200, "⚠ Asha appears twice. Add up her", "et eb ebad a-fi", d=5.4))
    b.append(T(10, 218, "income now and you count it twice.", "et eb ebad a-fi", d=5.4))
    return svg("s8", "0 0 600 232", "".join(b))

# ---------------------------------------------------------------- S10 the day in one picture
def fig_s10():
    items = [("Messy sheet", "same fact typed many times"), ("Linked tables", "one fact, one place"),
             ("Keys + rules", "bad data stopped"), ("SELECT · WHERE", "pick columns and rows"),
             ("GROUP BY · HAVING", "summaries per group"), ("JOIN", "tables back together")]
    b = []
    for i, (h, sub) in enumerate(items):
        x = 6 + (i % 3) * 200; y = 14 + (i // 3) * 96
        b.append(G("a-pop", R(x, y, 180, 66, "estep") + T(x + 90, y + 28, h, "et eb", anchor="middle") +
                   T(x + 90, y + 48, sub, "es", anchor="middle"), d=0.3 + i * 0.5))
        if i % 3 != 2:
            b.append(PATH(f"M{x+182},{y+33} L{x+198},{y+33}", "eln a-draw", d=0.55 + i * 0.5, marker="ah-s10"))
    b.append(PATH("M546,82 C546,96 96,92 96,108", "eln a-draw", d=1.5, marker="ah-s10"))
    return svg("s10", "0 0 600 180", "".join(b))

# ---------------------------------------------------------------- text of each block
EASY = {
 "s1": dict(marks=[0.6, 1.9, 3.4], fig=fig_s1, story="Think of a class register where, next to every test mark, the clerk also writes the student's full home address. When a student moves house, the clerk must find and change <b>every copy</b>. Miss one and the register gives two addresses for the same student. A loan spreadsheet has exactly this problem: each loan row repeats the borrower's name and state.",
            steps=["Asha's state is typed on both of her loan rows.", "She moves to Gujarat. Only one row gets changed, so the sheet now disagrees with itself (an <b>update anomaly</b>).", "A database stores Asha <b>once</b>, in borrowers. Each loan only carries her ID, B01, which points to her row."],
            words=[("redundancy", "the same fact typed many times"), ("anomaly", "an error caused by that repetition"), ("normalisation", "splitting a table so each fact is stored once")]),
 "s2": dict(marks=[0.4, 1.4, 3.6], fig=fig_s2, story="A database works like a big library. You do not walk into the stacks and search the shelves yourself. You write a request slip and hand it to the librarian, who checks that the slip makes sense, works out the quickest way to the book, fetches it and hands it back. The <b>DBMS</b> is the librarian, and <b>SQL</b> is the language you write the slip in.",
            steps=["Your app or Python notebook sends a SQL question (a <b>query</b>).", "The DBMS checks it, plans the fastest route, and fetches the rows.", "Only the answer comes back. You never open the data files yourself, which is why many people can safely use the same data at once."],
            words=[("database", "the data itself"), ("DBMS", "the software that looks after it: MySQL (this course), PostgreSQL, Oracle"), ("query", "a question written in SQL")]),
 "s3": dict(marks=[0.4, 1.4, 2.4, 4.2], fig=fig_s3, story="A relational table is simply a well-kept register. Each row is one thing (one borrower), each column is one fact about it (age), and each cell holds exactly one value. The official words sound difficult, but you already know every idea from your statistics and econometrics classes.",
            steps=["The whole table is a <b>relation</b>.", "One row is a <b>tuple</b>: one observation.", "One column is an <b>attribute</b>: one variable. Its <b>domain</b> is the set of values it may take.", "<b>Degree</b> = number of columns (your k); <b>cardinality</b> = number of rows (your n)."],
            words=[("relation", "table"), ("tuple", "row = observation"), ("attribute", "column = variable"), ("domain", "allowed values")]),
 "s4": dict(marks=[0.4, 1.6, 4.1, 6.6], fig=fig_s4, story="Your college gives every student a <b>roll number</b>. No two students share one and nobody is without one: that is a <b>primary key</b>. When the library lends you a book it writes your roll number on the card, not your name and address, and it will not accept a card with a roll number that does not exist. The roll number on the card is a <b>foreign key</b>.",
            steps=["Each loan carries its borrower's ID (the foreign key), which points to exactly one borrower (the primary key).", "A loan for B99 is refused: there is no such borrower.", "A second loan called L101 is refused: that ID is already taken.", "A loan that passes every rule is let in. The DBMS checks these rules on <b>every</b> change, like a guard at the door."],
            words=[("primary key (PK)", "identifies each row; unique, never blank"), ("foreign key (FK)", "must match a PK in another table"), ("constraint", "a rule the DBMS checks on every change")]),
 "s5": dict(marks=[0.3, 1.3, 2.4, 3.6], fig=fig_s5, story="Shopping online, you tick filters (only phones under ₹15,000), choose which details to show, and sort by price. A SQL query does the same three jobs: <b>WHERE</b> is the filter, <b>SELECT</b> chooses the columns, and <b>ORDER BY</b> sorts.",
            steps=["FROM loans: start with the whole table.", "WHERE status = 'Active': rows that fail the test drop out.", "SELECT loan_id, amount: only the columns you name stay.", "ORDER BY amount DESC: the biggest loan comes first."],
            words=[("condition", "a test each row passes or fails"), ("DESC", "descending, largest first; ASC is the opposite")]),
 "s6": dict(marks=[0.6, 3.4, 4.6], fig=fig_s6, story="Empty a bag of coins on the table, sort them into jars by value, then count each jar. <b>GROUP BY</b> is the sorting into jars; <b>COUNT</b>, <b>SUM</b> and <b>AVG</b> are the counting. You end with one line per jar instead of one line per coin. This is exactly what a pivot table does.",
            steps=["Split: each loan drops into the jar for its purpose.", "Apply: work out COUNT and AVG inside each jar.", "Combine: one result row per jar. Look at Agriculture: one large loan of ₹650k pulls its average up to 259."],
            words=[("aggregate function", "turns many values into one: COUNT, SUM, AVG, MIN, MAX"), ("group", "all rows that share a value")]),
 "s7": dict(marks=[0.2, 2.3, 3.6], fig=fig_s7, story="Think of an exam. At the hall door an invigilator checks each student's admit card, one person at a time: that is <b>WHERE</b>. Later the results office looks at each class's average mark and decides which classes get a prize: that is <b>HAVING</b>. The door check cannot use class averages, because the classes have not been put together yet.",
            steps=["WHERE checks each row: the defaulted loan is stopped at the door.", "GROUP BY forms the groups, and AVG is worked out for each one.", "HAVING checks each group: MSME's average of 190 is not above 200, so the whole group is dropped."],
            words=[("WHERE", "row filter, runs before grouping"), ("HAVING", "group filter, runs after grouping")], order=True),
 "s8": dict(marks=[0.6, 2.5, 4.3], fig=fig_s8, story="Your marks sheet has roll numbers and marks; the class list has roll numbers and names. To print names next to marks you match the two lists on roll number. That matching is a <b>JOIN</b>. If a student has no marks yet, you choose: leave them out (<b>INNER JOIN</b>) or keep them with a blank (<b>LEFT JOIN</b>).",
            steps=["Each loan is matched to its borrower through borrower_id.", "Asha has two loans, so she appears in two result rows.", "Pooja has no loan. INNER JOIN drops her; LEFT JOIN keeps her with NULL (an empty value)."],
            words=[("join key", "the column both tables share"), ("NULL", "no value; not zero, not blank text")]),
 "s10": dict(marks=[], fig=fig_s10, story="Today's whole story in one picture. A messy sheet becomes linked tables, keys keep them clean, and four SQL ideas let you ask questions of the data. Tuesday, you build all of it yourself.",
            steps=[], words=[]),
}

RUN_ORDER = ('<div class="eorder a-fi" style="--d:.2s"><span class="es-l">Written:</span>'
             + "".join(f'<span class="eo">{w}</span>' for w in ["SELECT", "FROM", "WHERE", "GROUP BY", "HAVING", "ORDER BY"])
             + '</div><div class="eorder"><span class="es-l">Runs:</span>'
             + "".join(f'<span class="eo a-glow" style="--d:{0.6+i*0.5:.1f}s">{w}</span>' for i, w in enumerate(["FROM", "WHERE", "GROUP BY", "HAVING", "SELECT", "ORDER BY"]))
             + '</div>')

def block(sid, e):
    words = "".join(f'<span class="eword"><b>{w}</b> = {m}</span>' for w, m in e["words"])
    words = f'<div class="ewords"><span class="lab-title">Words to know</span>{words}</div>' if words else ""
    steps = "".join(f'<li class="a-fi" data-t="{m}" style="--d:{m}s" tabindex="0" title="Jump to this step">{t}</li>'
                    for t, m in zip(e["steps"], e["marks"]))
    steps = f'<ol class="esteps">{steps}</ol>' if steps else ""
    order = RUN_ORDER if e.get("order") else ""
    return (f'<!--easy-start {sid}--><div class="easy"><div class="easy-head"><span class="easy-tag">In plain words</span>'
            f'<span class="note">Show this picture first, then the key points.</span>'
            f'<button class="btn small replay" type="button">Replay animation</button></div>'
            f'<div class="easy-grid"><div class="easy-text"><p class="story">{e["story"]}</p>{words}</div>'
            f'<figure class="fig" data-marks="{",".join(str(m) for m in e["marks"])}"><div class="anim">{e["fig"]()}{order}'
            f'<div class="eplay" hidden><button type="button" class="ep-play" aria-label="Pause">❚❚</button>'
            f'<button type="button" class="ep-step" title="Play the next step, then stop">Step ›</button>'
            f'<input type="range" class="ep-bar" min="0" max="1000" value="0" aria-label="Animation position">'
            f'<button type="button" class="ep-speed" title="Slow motion for class">0.5×</button></div>'
            f'{steps}</div></figure></div></div><!--easy-end {sid}-->')

CSS = r"""/*easy-css-start*/
.easy{margin:14px 0 6px;border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:var(--r);padding:14px 16px;background:var(--surface)}
.easy-head{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
.easy-head .replay{margin-left:auto}
.easy-tag{font-family:var(--f-display);font-weight:700;color:var(--accent);background:var(--accent-soft);padding:3px 10px;border-radius:999px;font-size:.85rem}
.easy-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.55fr);gap:18px;align-items:start}
@media (max-width:820px){.easy-grid{grid-template-columns:1fr}}
.easy .story{font-size:1.02rem;line-height:1.65}
.ewords{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px;align-items:center}
.ewords .lab-title{width:100%;margin:0}
.eword{background:var(--sunk);border-radius:6px;padding:3px 8px;font-size:.88rem}
.easy .fig{margin:0}
.easy svg{width:100%;height:auto;display:block;font-family:var(--f-body);overflow:visible}
.esteps{margin:10px 0 0;padding-left:1.4em;display:grid;gap:4px}
.esteps li{padding:2px 6px;margin-left:-6px;border-radius:6px;cursor:pointer;transition:background .25s}
.esteps li:hover{background:var(--sunk)}
.esteps li.now{background:var(--hl);box-shadow:inset 3px 0 0 var(--accent)}
.eplay{display:flex;align-items:center;gap:6px;margin-top:8px}
.eplay[hidden]{display:none}
.eplay button{font:inherit;font-size:.8rem;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:6px;padding:2px 9px;cursor:pointer;min-width:2.4em}
.eplay button:hover{border-color:var(--accent);color:var(--accent)}
.eplay button[hidden]{display:none}
.eplay .ep-speed.on{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.eplay .ep-bar{flex:1;accent-color:var(--accent);min-width:60px}
@media print{.eplay{display:none!important}}
.eorder{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin-top:8px}
.es-l{font-size:.8rem;color:var(--ink-2);width:4.6em}
.eo{font-family:var(--f-mono);font-size:.78rem;border:1px solid var(--line);border-radius:6px;padding:2px 7px;background:var(--surface)}
.easy svg .et{font-size:13px;fill:var(--ink)}
.easy svg .es{font-size:11.5px;fill:var(--ink-2)}
.easy svg .eb{font-weight:600}
.easy svg .em{font-family:var(--f-mono);font-size:11.5px}
.easy svg .ettl{font-family:var(--f-display);font-weight:700;font-size:14px;fill:var(--accent)}
.easy svg .ebad{fill:var(--bad)} .easy svg .egood{fill:var(--good)}
.easy svg .eacc{fill:var(--accent)} .easy svg .epk{fill:var(--pk)} .easy svg .efk{fill:var(--fk)}
.easy svg .ebox{fill:var(--surface);stroke:var(--line);stroke-width:1.3}
.easy svg .eboxl{fill:none;stroke:var(--line);stroke-width:1.2}
.easy svg .etbl{fill:none;stroke:var(--line);stroke-width:1.3}
.easy svg .ebig{stroke:var(--accent);stroke-width:2}
.easy svg .ehdr{fill:var(--sunk)}
.easy svg .egl{stroke:var(--line);stroke-width:1}
.easy svg .ehl{fill:var(--mark)} .easy svg .ehlb{fill:var(--bad-soft)} .easy svg .ehlp{fill:var(--pk-soft)}
.easy svg .ehlf{fill:var(--fk-soft)} .easy svg .ehla{fill:var(--accent-soft)}
.easy svg .eframe{fill:none;stroke:var(--accent);stroke-width:2.5}
.easy svg .eframe0{fill:none;stroke:var(--line);stroke-width:1.3}
.easy svg .erow{fill:var(--surface)}
.easy svg .erowb{fill:var(--surface);stroke:var(--line)}
.easy svg .erowd{fill:var(--surface);stroke:var(--accent);stroke-dasharray:4 3}
.easy svg .ewarn{fill:none;stroke:var(--bad);stroke-width:2;stroke-dasharray:5 4}
.easy svg .eln{fill:none;stroke:var(--accent);stroke-width:2}
.easy svg .elnf{fill:none;stroke:var(--fk);stroke-width:2.2}
.easy svg .elnb{fill:none;stroke:var(--bad);stroke-width:2;stroke-dasharray:6 5}
.easy svg .eah{fill:var(--accent)}
.easy svg .egate{stroke:var(--ink);stroke-width:3;stroke-dasharray:7 5}
.easy svg .eslip{fill:var(--hl);stroke:var(--pk);stroke-width:1.2}
.easy svg .eans{fill:var(--good-soft);stroke:var(--good);stroke-width:1.2}
.easy svg .ecount{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.2}
.easy svg .estep{fill:var(--surface);stroke:var(--accent);stroke-width:1.4}
.easy svg .echip{stroke-width:1.2}
.easy svg .cA{fill:var(--fk-soft);stroke:var(--fk)} .easy svg .cM{fill:var(--pk-soft);stroke:var(--pk)} .easy svg .cH{fill:var(--accent-soft);stroke:var(--accent)}
.easy svg .ejar{fill:var(--sunk);stroke:var(--ink-2);stroke-width:1.5}
.easy svg .egroup{fill:var(--sunk);stroke:var(--ink-2);stroke-width:1.2;stroke-dasharray:5 3}
/* animation library: every element waits (paused) until its picture scrolls into view */
@keyframes e-fi{from{opacity:0}to{opacity:1}}
@keyframes e-fo{from{opacity:1}to{opacity:0}}
@keyframes e-dim{from{opacity:1}to{opacity:.2}}
@keyframes e-pop{0%{opacity:0;transform:scale(.3)}70%{opacity:1;transform:scale(1.1)}100%{opacity:1;transform:scale(1)}}
@keyframes e-draw{from{stroke-dashoffset:700}to{stroke-dashoffset:0}}
@keyframes e-go{from{transform:translate(0,0)}to{transform:translate(var(--tx,0px),var(--ty,0px))}}
@keyframes e-mv{from{opacity:0;transform:translate(var(--fx,0px),var(--fy,0px))}to{opacity:1;transform:translate(0,0)}}
@keyframes e-shake{0%,100%{transform:translateX(0)}20%{transform:translateX(-7px)}40%{transform:translateX(7px)}60%{transform:translateX(-5px)}80%{transform:translateX(5px)}}
@keyframes e-glow{0%{background:var(--surface)}100%{background:var(--hl);border-color:var(--pk);font-weight:600}}
.easy .a-fi{animation:e-fi .6s ease var(--d,0s) both}
.easy .a-fo{animation:e-fo .5s ease var(--d,0s) both}
.easy .a-dim{animation:e-dim .6s ease var(--d,0s) both}
.easy .a-pop{animation:e-pop .55s ease var(--d,0s) both;transform-box:fill-box;transform-origin:center}
.easy .a-draw{stroke-dasharray:700;animation:e-draw 1.1s ease var(--d,0s) both}
.easy .a-go{animation:e-go .9s cubic-bezier(.5,0,.25,1) var(--d,0s) both}
.easy .a-mv{animation:e-mv .7s ease var(--d,0s) both}
.easy .a-shake{animation:e-shake .5s ease var(--d,0s) both}
.easy .a-glow{animation:e-glow .4s ease var(--d,0s) both}
.easy .fig:not(.play) .anim *{animation-play-state:paused}
@media (prefers-reduced-motion:reduce){.easy .anim *{animation-duration:1ms!important;animation-delay:0s!important}}
body.teaching .easy .story{font-size:1.2rem}
body.teaching .easy .esteps{font-size:1.1rem}
@media print{.easy .anim *{animation:none!important}.easy .replay{display:none}}
/*easy-css-end*/"""

JS = r"""<script>/*easy-js-start*/
(function(){
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".easy").forEach(function(box){
    var fig = box.querySelector(".fig"), root = fig.querySelector(".anim");
    var bar = fig.querySelector(".eplay"), bPlay = bar.querySelector(".ep-play"), bStep = bar.querySelector(".ep-step"),
        bSpeed = bar.querySelector(".ep-speed"), range = bar.querySelector(".ep-bar");
    var steps = Array.prototype.slice.call(fig.querySelectorAll(".esteps li"));
    var marks = (fig.dataset.marks || "").split(",").filter(Boolean).map(Number);
    var rate = 1, stopAt = null, raf = 0, total = 0, clock = 0, t0 = null, io = null;
    bar.addEventListener("pointerdown", function(){ if (io){ io.disconnect(); io = null; } }, true);
    steps.forEach(function(li){ li.addEventListener("pointerdown", function(){ if (io){ io.disconnect(); io = null; } }); });
    if (!marks.length) bStep.hidden = true;
    function anims(){ return root.getAnimations ? root.getAnimations({subtree:true}) : []; }
    function endOf(a){ return a.effect.getComputedTiming().endTime; }
    function end(){ var m = 0; anims().forEach(function(a){ var e = endOf(a); if (e > m) m = e; }); return m / 1000; }
    // one clock for the whole picture (each CSS animation's own clock stops when that piece finishes)
    function now(){ return t0 == null ? clock : clock + (performance.now() - t0) / 1000 * rate; }
    function playing(){ return t0 != null; }
    function setAll(sec, go){
      anims().forEach(function(a){
        a.playbackRate = rate; a.currentTime = sec * 1000;
        if (go && sec * 1000 < endOf(a)) a.play(); else a.pause();
      });
    }
    function seek(sec){ clock = sec; if (t0 != null) t0 = performance.now(); setAll(sec, t0 != null); paint(sec); }
    function pause(){ clock = now(); t0 = null; cancelAnimationFrame(raf); setAll(clock, false); paint(clock); }
    function run(){ clock = now(); t0 = performance.now(); setAll(clock, true); cancelAnimationFrame(raf); raf = requestAnimationFrame(tick); paint(clock); }
    function paint(sec){
      if (!total) total = end();
      range.value = total ? Math.round(1000 * Math.min(sec, total) / total) : 0;
      var k = -1; marks.forEach(function(m, i){ if (sec + 0.05 >= m) k = i; });
      steps.forEach(function(li, i){ li.classList.toggle("now", i === k); });
      var on = playing(), done = total && sec >= total - 0.05;
      bPlay.textContent = on ? "❚❚" : (done ? "⟲" : "▶");
      bPlay.setAttribute("aria-label", on ? "Pause" : (done ? "Replay" : "Play"));
    }
    function tick(){
      var sec = now();
      if (stopAt != null && sec >= stopAt){ var s = stopAt; stopAt = null; t0 = null; clock = s; cancelAnimationFrame(raf); setAll(s, false); paint(s); return; }
      if (sec >= total){ t0 = null; clock = total; cancelAnimationFrame(raf); setAll(total, false); paint(total); return; }
      paint(sec); raf = requestAnimationFrame(tick);
    }
    function replay(){ stopAt = null; seek(0); run(); }
    bPlay.addEventListener("click", function(){
      fig.classList.add("play");
      if (playing()){ stopAt = null; pause(); }
      else if (now() >= total - 0.05) replay();
      else { stopAt = null; run(); }
    });
    bStep.addEventListener("click", function(){
      fig.classList.add("play");
      var sec = now(), bounds = marks.slice(1).concat([total]);
      if (sec >= total - 0.05){ seek(0); sec = 0; }
      var nb = bounds.filter(function(b){ return b > sec + 0.2; })[0];
      stopAt = nb == null ? total : (nb === total ? total : nb - 0.12);
      run();
    });
    bSpeed.addEventListener("click", function(){
      clock = now(); if (t0 != null) t0 = performance.now();
      rate = rate === 1 ? 0.5 : 1; bSpeed.classList.toggle("on", rate !== 1);
      bSpeed.setAttribute("aria-pressed", rate !== 1 ? "true" : "false");
      anims().forEach(function(a){ a.playbackRate = rate; });
    });
    range.addEventListener("input", function(){ fig.classList.add("play"); stopAt = null; pause(); seek(total * range.value / 1000); });
    steps.forEach(function(li, i){
      // show the step once its main motion has happened (or just before the next step starts)
      function jump(){
        fig.classList.add("play"); stopAt = null; pause();
        var next = i + 1 < marks.length ? marks[i + 1] : total;
        seek(Math.min(marks[i] + 0.9, next - 0.05));
      }
      li.addEventListener("click", jump);
      li.addEventListener("keydown", function(e){ if (e.key === "Enter" || e.key === " "){ e.preventDefault(); jump(); } });
    });
    var rb = box.querySelector(".replay");
    if (rb) rb.addEventListener("click", function(){ fig.classList.add("play"); replay(); });
    if (reduce || !root.getAnimations){ fig.classList.add("play"); return; }
    bar.hidden = false;
    function start(){ fig.classList.add("play"); total = end(); seek(0); run(); }
    if ("IntersectionObserver" in window){
      io = new IntersectionObserver(function(es){ es.forEach(function(en){ if (en.isIntersecting && io){ io.disconnect(); io = null; start(); } }); }, {threshold:.35});
      io.observe(fig);
    } else start();
  });
})();
/*easy-js-end*/</script>"""

# ---------------------------------------------------------------- apply
s = re.sub(r"<!--easy-start (s\d+)-->.*?<!--easy-end \1-->", "", s, flags=re.S)
s = re.sub(r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", "", s, flags=re.S)
s = re.sub(r"\n?<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", "", s, flags=re.S)

for sid, e in EASY.items():
    html_block = block(sid, e)
    if sid == "s10":
        i = s.index('id="s10"'); j = s.index('<div class="grid2">', i)
    else:
        j = s.index(f"<!--teach-start {sid}-->")
    s = s[:j] + html_block + s[j:]

k = s.index("</style>"); s = s[:k] + CSS + s[k:]
k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
open(P, "w", encoding="utf-8").write(s)
print("easy blocks:", s.count("<!--easy-start"), "bytes:", len(s.encode()))
