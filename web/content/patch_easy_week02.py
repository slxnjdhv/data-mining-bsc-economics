"""Week 2: add an 'In plain words' block to every theory station (Monday s1-s6, Wednesday w1-w6).
Each block = everyday analogy + 'Words to know' (every keyword explained ONCE on the whole page) + an animated
SVG picture with numbered steps and the Week 1 player (Play/Pause, Step, slider, 0.5x).
Also adds a 'Keywords today' strip under each day heading that links each keyword to the station that explains it.
The player CSS and JS are taken from the built Week 1 page, so both weeks behave the same.
Safe to re-run: old blocks, strips, CSS and JS are replaced. build_week02.py runs this at the end."""
import os, re, html as H

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(WEB, "week02_warehouses_olap.html")
W1 = os.path.join(WEB, "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()
w1 = open(W1, encoding="utf-8").read()

# ---------------------------------------------------------------- svg helpers (same as Week 1)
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

def C(cx, cy, r, cls, d=None, **v):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" class="{cls}"{st(d, **v)}/>'

def G(cls, inner, d=None, **v):
    return f'<g class="{cls}"{st(d, **v)}>{inner}</g>'

def PATH(dd, cls, d=None, marker=None):
    m = f' marker-end="url(#{marker})"' if marker else ""
    p = f'<path d="{dd}" class="{cls}"{m}{st(d)}/>'
    if marker and "a-draw" in cls:   # the arrowhead would show before the line is drawn: fade it in with the line
        p = f'<g class="a-fi"{st((d or 0) + 0.35)}>{p}</g>'
    return p

def ARROW(x1, y1, x2, y2, sid, d=None, cls="eln a-draw"):
    return PATH(f"M{x1},{y1} L{x2},{y2}", cls, d=d, marker=f"ah-{sid}")

def CYL(x, y, w, h, cls="ebox"):
    rx = w / 2
    return (f'<path d="M{x},{y} v{h} a{rx},10 0 0 0 {w},0 v-{h}" class="{cls}"/>'
            f'<ellipse cx="{x+rx}" cy="{y}" rx="{rx}" ry="10" class="{cls}"/>')

def svg(sid, vb, body):
    defs = (f'<defs><marker id="ah-{sid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="eah"/></marker></defs>')
    return f'<svg viewBox="{vb}" role="img" aria-hidden="true">{defs}{body}</svg>'

# ======================================================================== MONDAY
# ---------------------------------------------------------------- s1 OLTP writes, OLAP reads
def fig_s1():
    b = [T(10, 20, "OLTP: the till writes", "ettl"), T(330, 20, "OLAP: head office reads", "ettl")]
    b.append(R(10, 44, 84, 66, "ebox")); b.append(T(52, 72, "Till", "et eb", anchor="middle")); b.append(T(52, 92, "Pune store", "es", anchor="middle"))
    b.append(ARROW(96, 77, 138, 77, "s1", d=0.2))
    b.append(R(144, 40, 160, 26, "ehdr", rx=0))
    for x, h in [(150, "bill"), (204, "item"), (270, "₹")]: b.append(T(x, 57, h, "et eb"))
    for i, (bill, item, amt) in enumerate([("B-901", "Rice 5 kg", "410"), ("B-902", "Soap", "45"), ("B-903", "Oil 1 L", "180")]):
        y = 66 + i * 26
        b.append(G("a-mv", R(144, y, 160, 26, "erowb", rx=0) + T(150, y + 17, bill, "et em") + T(204, y + 17, item, "et") + T(270, y + 17, amt, "et"),
                   d=0.4 + i * 0.6, fx=-40))
    b.append(T(10, 168, "Each sale = INSERT one row, in milliseconds", "et a-fi", d=2.0))
    b.append(T(10, 186, "Thousands of tills, a few rows each", "es a-fi", d=2.0))
    # OLAP: a tall stack of fact rows, a scan band, one total
    for i in range(10):
        b.append(R(330, 40 + i * 14, 140, 10, "erow2", rx=2))
    b.append(T(400, 196, "1,152 fact rows", "es", anchor="middle"))
    b.append(G("a-fi", G("a-go", R(326, 36, 148, 18, "ehl", rx=3), d=2.9, ty=124), d=2.6))
    b.append(ARROW(474, 110, 500, 110, "s1", d=3.9))
    b.append(G("a-pop", R(504, 84, 90, 52, "ecount") + T(549, 104, "SUM", "et eb", anchor="middle") + T(549, 124, "₹13,083 lakh", "es eb", anchor="middle"), d=4.1))
    b.append(T(330, 214, "One question reads every row", "et a-fi", d=4.1))
    b.append(T(300, 246, "A UPI payment = OLTP  ·  NPCI's monthly UPI totals = OLAP", "et eb eacc a-fi", d=4.9, anchor="middle"))
    return svg("s1", "0 0 600 256", "".join(b))

# ---------------------------------------------------------------- s2 the warehouse as a godown
def fig_s2():
    b = [T(10, 20, "Many systems feed one store of history", "ettl")]
    for i, (n, sub) in enumerate([("Tills", "sales"), ("Billing", "payments"), ("HR", "staff")]):
        y = 40 + i * 58
        b.append(R(10, y, 96, 44, "ebox")); b.append(T(58, y + 20, n, "et eb", anchor="middle")); b.append(T(58, y + 36, sub, "es", anchor="middle"))
        b.append(ARROW(108, y + 22, 176, 112, "s2", d=0.3 + i * 0.2))
    b.append(R(180, 36, 220, 172, "ebox ebig", rx=10)); b.append(T(290, 58, "Data warehouse", "ettl", anchor="middle"))
    for i, yr in enumerate(["2023", "2024", "2025"]):
        y = 150 - i * 38
        b.append(G("a-pop", R(196, y, 188, 30, "eshelf") + T(206, y + 20, yr, "et eb") + T(250, y + 20, "12 monthly rows", "es"), d=1.4 + i * 0.4))
    b.append(G("a-fi", T(290, 200, "🔒 loaded, then only read", "es eb", anchor="middle"), d=2.8))
    for i, (n, sub) in enumerate([("Sales mart", "for the sales team"), ("Finance mart", "for the CFO")]):
        y = 52 + i * 78
        b.append(ARROW(402, 112, 470, y + 22, "s2", d=3.4 + i * 0.2))
        b.append(G("a-pop", R(474, y, 120, 44, "eans") + T(534, y + 20, n, "et eb", anchor="middle") + T(534, y + 36, sub, "es", anchor="middle"), d=3.6 + i * 0.2))
    b.append(G("a-mv", R(140, 222, 350, 28, "eslip") + T(150, 241, "metadata: sales_lakh = Rs lakh, loaded monthly", "es em"), d=4.4, fy=14))
    return svg("s2", "0 0 600 258", "".join(b))

# ---------------------------------------------------------------- s3 ETL as a kitchen
def fig_s3():
    b = [T(10, 20, "Extract", "ettl"), T(190, 20, "Transform (in the staging area)", "ettl"), T(470, 20, "Load", "ettl")]
    for i, f in enumerate(["pos_northwest.csv", "pos_south.csv", "pos_east.csv"]):
        y = 40 + i * 50
        b.append(G("a-mv", R(10, y, 140, 36, "eslip") + T(18, y + 23, f, "es em"), d=0.2 + i * 0.2, fx=-20))
        b.append(ARROW(152, y + 18, 186, 110, "s3", d=0.8 + i * 0.1))
    b.append(R(190, 34, 260, 172, "ebox ebig", rx=10))
    rows = [("Maharastra", "Maharashtra", 1.6), ("3676 (Rs '000)", "36.76 lakh", 2.2), ("Oct-25", "202510", 2.8), ("Grand Total row", "removed", 3.4)]
    for i, (bad, good, d) in enumerate(rows):
        y = 64 + i * 36
        b.append(T(202, y, bad, "et em ebad a-dim", d=d))
        b.append(ARROW(330, y - 4, 350, y - 4, "s3", d=d, cls="eln a-fi"))
        b.append(T(356, y, good, "et eb egood a-fi", d=d + 0.1))
    b.append(ARROW(452, 120, 472, 120, "s3", d=3.9))
    b.append(G("a-pop", CYL(478, 78, 112, 76) + T(534, 118, "fact_sales", "et eb", anchor="middle") + T(534, 136, "1,152 rows", "es", anchor="middle"), d=4.1))
    b.append(G("a-fi", R(150, 218, 300, 30, "eans") + T(300, 238, "✓ Reconciled: totals match, difference 0", "et eb egood", anchor="middle"), d=4.8))
    return svg("s3", "0 0 600 256", "".join(b))

# ---------------------------------------------------------------- s4 one fact row, its keys and its grain
def fig_s4():
    b = [T(300, 20, "One row of fact_sales: three keys and one measure", "ettl", anchor="middle")]
    x0, y0 = 150, 34
    hdr = [("date_key", 80), ("product_key", 96), ("geo_key", 70), ("sales_lakh", 84)]
    vals = ["202510", "3", "24", "31.06"]
    cx = x0
    cls_k = ["ehla", "ehlf", "ehlp", "ehl"]
    for i, ((h, w), v) in enumerate(zip(hdr, vals)):
        b.append(G("a-fi", R(cx, y0 + 26, w, 26, cls_k[i], rx=0), d=1.0 + i * 0.4 if i < 3 else 2.6))
        b.append(R(cx, y0, w, 26, "ehdr", rx=0)); b.append(R(cx, y0, w, 52, "etbl", rx=0))
        b.append(T(cx + 6, y0 + 17, h, "es eb")); b.append(T(cx + 6, y0 + 43, v, "et em"))
        cx += w
    dims = [("dim_date", ["202510 → Oct 2025", "quarter Q4, year 2025"], 10, "ehla"),
            ("dim_product", ["3 → Grocery"], 215, "ehlf"),
            ("dim_geography", ["24 → Kolkata,", "West Bengal, East"], 420, "ehlp")]
    key_x = [190, 278, 361]
    for i, (n, lines, x, c) in enumerate(dims):
        d = 1.2 + i * 0.4
        b.append(PATH(f"M{key_x[i]},{y0+54} C{key_x[i]},118 {x+85},100 {x+85},126", "eln a-draw", d=d, marker="ah-s4"))
        inner = R(x, 128, 170, 70, "ebox") + R(x, 128, 170, 22, c, rx=0) + T(x + 8, 144, n, "et eb")
        for j, l in enumerate(lines): inner += T(x + 8, 168 + j * 18, l, "es")
        b.append(G("a-pop", inner, d=d + 0.3))
    b.append(G("a-fi", T(486, y0 + 38, "← measure", "es eb") + T(486, y0 + 53, "(you add it up)", "es"), d=2.8))
    b.append(G("a-mv", R(60, 212, 480, 32, "eans") + T(300, 233, "Grain: one row = one district × one month × one category", "et eb", anchor="middle"), d=3.4, fy=14))
    return svg("s4", "0 0 600 252", "".join(b))

# ---------------------------------------------------------------- s5 the cube and its five operations
def fig_s5():
    b = [T(10, 20, "Roll-up and drill-down", "ettl"), T(222, 20, "Slice and dice", "ettl"), T(430, 20, "Pivot", "ettl")]
    # hierarchy ladder with real numbers
    levels = [("Region: West", "4,916.28"), ("State: Maharashtra", "2,985.87"), ("District: Pune", "873.95")]
    for i, (n, v) in enumerate(levels):
        y = 40 + i * 62
        b.append(G("a-pop", R(10, y, 176, 44, "estep") + T(18, y + 19, n, "et eb") + T(18, y + 36, f"₹{v} lakh", "es"), d=0.3 + i * 0.25))
    b.append(PATH("M196,186 L196,48", "eln a-draw", d=1.1, marker="ah-s5")); b.append(T(202, 100, "up", "es eb", d=1.1))
    b.append(T(10, 238, "climb = roll-up (add up)", "es a-fi", d=1.1)); b.append(T(10, 254, "go down = drill-down (split)", "es a-fi", d=1.3))
    # cube: front face 4x4, top and side faces
    fx, fy, c, dx, dy = 250, 92, 32, 34, -26
    for r in range(4):
        for k in range(4):
            b.append(R(fx + k * c, fy + r * c, c, c, "ecell", rx=0))
    for k in range(4):
        x = fx + k * c
        b.append(f'<path d="M{x},{fy} l{dx},{dy} h{c} l{-dx},{-dy} z" class="ecell"/>')
    for r in range(4):
        y = fy + r * c
        b.append(f'<path d="M{fx+4*c},{y} l{dx},{dy} v{c} l{-dx},{-dy} z" class="ecell"/>')
    # slice: one column (October) lit on front and top
    sl = "".join(R(fx + 2 * c, fy + r * c, c, c, "ecellon", rx=0) for r in range(4)) + f'<path d="M{fx+2*c},{fy} l{dx},{dy} h{c} l{-dx},{-dy} z" class="ecellon"/>'
    b.append(G("a-fo", G("a-fi", sl, d=1.8), d=3.1))
    b.append(G("a-fo", G("a-fi", T(fx + 64, fy + 150, "slice: month = Oct", "es eb", anchor="middle"), d=1.8), d=3.1))
    di = "".join(R(fx + k * c, fy + r * c, c, c, "ecelld", rx=0) for r in (1, 2) for k in (0, 1))
    b.append(G("a-fi", di, d=3.3))
    b.append(G("a-fi", T(fx + 64, fy + 150, "dice: 2 states × 2 items", "es eb", anchor="middle"), d=3.3))
    b.append(T(fx + 64, fy + 168, "cube: place × item × month", "es", anchor="middle"))
    # pivot: the same 4 numbers (real, Rs lakh, 2025) before and after rows and columns swap
    px, py, w0, w1 = 440, 64, 54, 48
    b.append(R(px, py, w0 + 2 * w1, 78, "etbl", rx=0)); b.append(R(px, py, w0 + 2 * w1, 26, "ehdr", rx=0))
    b.append(f'<line x1="{px}" y1="{py+52}" x2="{px+w0+2*w1}" y2="{py+52}" class="egl"/><line x1="{px+w0}" y1="{py}" x2="{px+w0}" y2="{py+78}" class="egl"/><line x1="{px+w0+w1}" y1="{py}" x2="{px+w0+w1}" y2="{py+78}" class="egl"/>')
    def grid(rows, cols, vals):
        g = "".join(T(px + w0 + 6 + j * w1, py + 17, c, "es eb") for j, c in enumerate(cols))
        for i, r in enumerate(rows):
            g += T(px + 5, py + 43 + i * 26, r, "es eb") + "".join(T(px + w0 + 6 + j * w1, py + 43 + i * 26, v, "es") for j, v in enumerate(vals[i]))
        return g
    b.append(G("a-fo", grid(["North", "South"], ["Groc.", "App."], [["1,205", "598"], ["1,386", "577"]]), d=4.4))
    b.append(G("a-fi", grid(["Groc.", "App."], ["North", "South"], [["1,205", "1,386"], ["598", "577"]]), d=4.8))
    cx = px + (w0 + 2 * w1) / 2
    b.append(T(cx, py + 104, "rows ⇄ columns", "es eb a-fi", anchor="middle", d=4.4))
    b.append(T(cx, py + 122, "same numbers,", "es a-fi", d=5.0, anchor="middle"))
    b.append(T(cx, py + 138, "new view", "es a-fi", d=5.0, anchor="middle"))
    return svg("s5", "0 0 600 262", "".join(b))

# ---------------------------------------------------------------- s6 from invoices to a dashboard
def fig_s6():
    b = [T(10, 20, "From crores of invoices to one screen", "ettl")]
    for i in range(9):
        x, y = 10 + (i % 3) * 40, 40 + (i // 3) * 40
        b.append(G("a-mv", R(x, y, 34, 30, "eslip", rx=2) + T(x + 17, y + 19, "bill", "es", anchor="middle"), d=0.2 + i * 0.08, fx=-14))
    b.append(T(70, 176, "GST invoices", "es eb", anchor="middle"))
    b.append(ARROW(134, 100, 176, 100, "s6", d=1.1))
    b.append(G("a-pop", CYL(182, 66, 120, 70) + T(242, 104, "GSTN", "et eb", anchor="middle") + T(242, 122, "warehouse", "es", anchor="middle"), d=1.3))
    b.append(ARROW(304, 100, 346, 100, "s6", d=1.9))
    b.append(R(350, 34, 244, 168, "ebox ebig", rx=10)); b.append(T(362, 54, "Dashboard", "et eb"))
    b.append(G("a-pop", R(362, 64, 104, 48, "ecount") + T(414, 84, "KPI", "es eb", anchor="middle") + T(414, 102, "collections ↑", "es", anchor="middle"), d=2.4))
    b.append(G("a-pop", R(476, 64, 106, 48, "ecount") + T(529, 84, "KPI", "es eb", anchor="middle") + T(529, 102, "on-time filing", "es", anchor="middle"), d=2.6))
    for i, h in enumerate([60, 44, 34, 26, 18]):
        b.append(G("a-grow", R(372 + i * 42, 190 - h, 30, h, "ebar", rx=2), d=3.0 + i * 0.12))
    b.append(f'<line x1="364" y1="190" x2="584" y2="190" class="egl"/>')
    b.append(T(300, 228, "Business intelligence: a manager reads the screen, not the invoices", "et eb eacc a-fi", d=3.9, anchor="middle"))
    b.append(T(300, 246, "(illustration: shapes only, no real figures)", "es a-fi", d=3.9, anchor="middle"))
    return svg("s6", "0 0 600 254", "".join(b))

# ======================================================================== WEDNESDAY
# ---------------------------------------------------------------- w1 the five tasks in five tiles
def fig_w1():
    names = ["Classification", "Regression", "Clustering", "Association", "Anomaly"]
    b = []
    for i, n in enumerate(names):
        x = 4 + i * 119
        b.append(R(x, 30, 112, 150, "ebox")); b.append(T(x + 56, 22, n, "et eb", anchor="middle"))
    # 1 classification: dots drop into two bins
    x = 4
    b.append(R(x + 6, 128, 48, 46, "ebinG") + T(x + 30, 168, "repay", "es", anchor="middle"))
    b.append(R(x + 58, 128, 48, 46, "ebinB") + T(x + 82, 168, "default", "es", anchor="middle"))
    for j, (cx, cy, good) in enumerate([(30, 50, 1), (58, 62, 0), (80, 48, 1), (44, 80, 1), (86, 86, 0)]):
        tx = (x + 22 + (j % 2) * 10 if good else x + 74 + (j % 2) * 10) - (x + cx)
        b.append(G("a-go", C(x + cx, cy, 6, "edotG" if good else "edotB"), d=0.4 + j * 0.15, tx=tx, ty=144 - cy))
    # 2 regression: points and a line
    x = 123
    pts = [(14, 150), (30, 132), (42, 138), (56, 112), (70, 104), (84, 86), (98, 70)]
    for j, (px, py) in enumerate(pts): b.append(C(x + px, py, 4, "edot a-fi", d=1.2 + j * 0.05))
    b.append(PATH(f"M{x+8},158 L{x+106},60", "eln a-draw", d=1.6))
    b.append(T(x + 56, 52, "a number", "es a-fi", d=1.8, anchor="middle"))
    # 3 clustering: scattered dots move into groups
    x = 242
    groups = [(30, 70), (82, 72), (56, 136)]
    start = [(20, 120), (90, 140), (60, 50), (40, 100), (95, 100), (25, 60), (70, 110), (50, 150), (100, 50)]
    for j, (sx, sy) in enumerate(start):
        gx, gy = groups[j % 3]
        ox, oy = [(-8, 0), (8, -4), (0, 9)][j // 3]
        b.append(G("a-go", C(x + sx, sy, 5, f"edot g{j%3}"), d=2.3, tx=gx + ox - sx, ty=gy + oy - sy))
    for gx, gy in groups: b.append(C(x + gx, gy, 20, "ering a-pop", d=3.1))
    # 4 association: basket items linked
    x = 361
    items = [("chai", 30, 60), ("sugar", 84, 60), ("milk", 30, 124), ("soap", 84, 124)]
    for n, ix, iy in items: b.append(R(x + ix - 22, iy - 12, 44, 24, "echip cA") + T(x + ix, iy + 4, n, "es", anchor="middle"))
    b.append(PATH(f"M{x+52},60 L{x+62},60", "eln a-draw", d=3.3, marker="ah-w1"))
    b.append(PATH(f"M{x+30},72 L{x+30},112", "eln a-draw", d=3.6))
    b.append(T(x + 56, 98, "bought together", "es a-fi", d=3.8, anchor="middle"))
    # 5 anomaly: one dot far from the rest
    x = 480
    for j, (px, py) in enumerate([(30, 120), (40, 132), (48, 118), (36, 144), (56, 138), (44, 106), (60, 124)]):
        b.append(C(x + px, py, 4, "edot"))
    b.append(C(x + 92, 52, 6, "edotB a-pop", d=4.3)); b.append(C(x + 92, 52, 14, "eringB a-pop", d=4.5))
    b.append(T(x + 56, 82, "unusual!", "es eb ebad a-fi", d=4.6, anchor="middle"))
    # supervised / unsupervised brackets
    b.append(G("a-fi", PATH("M8,192 v8 h226 v-8", "ebrk") + T(121, 218, "has a label → supervised", "es eb", anchor="middle"), d=5.2))
    b.append(G("a-fi", PATH("M246,192 v8 h346 v-8", "ebrk") + T(419, 218, "no label → unsupervised", "es eb", anchor="middle"), d=5.4))
    return svg("w1", "0 0 600 226", "".join(b))

# ---------------------------------------------------------------- w2 two roads meet
def fig_w2():
    b = [T(10, 20, "Two roads that met", "ettl")]
    b.append(PATH("M20,70 L330,70 C380,70 390,130 430,130 L590,130", "eroadS a-draw", d=0.2))
    b.append(PATH("M20,190 L330,190 C380,190 390,130 430,130", "eroadC a-draw", d=0.4))
    b.append(T(20, 56, "Statistics and econometrics: careful with searching", "es eb"))
    b.append(T(20, 214, "Computer science: search data on purpose", "es eb"))
    stops = [(70, 70, "1977", "Tukey: EDA", "s", 0.8), (220, 70, "1983", "Lovell: 'data mining'", "s", 1.4),
             (90, 190, "1989", "first KDD workshop", "c", 2.0), (240, 190, "1996", "Fayyad et al.: KDD", "c", 2.4)]
    for x, y, yr, txt, k, d in stops:
        b.append(G("a-pop", C(x, y, 8, "estopS" if k == "s" else "estopC") , d=d))
        ty = y + 26 if k == "s" else y - 16
        b.append(T(x, ty, f"{yr} · {txt}", "es a-fi", d=d, anchor="middle"))
    b.append(G("a-pop", R(440, 98, 150, 64, "ecount") + T(515, 120, "Machine learning", "et eb", anchor="middle") +
               T(515, 138, "in economics", "et eb", anchor="middle") + T(515, 154, "Varian 2014 · Athey 2018", "es", anchor="middle"), d=3.4))
    b.append(T(300, 246, "Today: search freely, then test on data the search never saw", "et eb eacc a-fi", d=4.2, anchor="middle"))
    return svg("w2", "0 0 600 256", "".join(b))

# ---------------------------------------------------------------- w3 a lucky noise variable and fresh data
def fig_w3():
    pv = [0.62, 0.35, 0.81, 0.47, 0.22, 0.93, 0.55, 0.12, 0.71, 0.39, 0.66, 0.84, 0.03, 0.51, 0.28, 0.77, 0.44, 0.17, 0.9, 0.58]
    b = [T(10, 20, "20 noise variables, one search", "ettl"), T(460, 20, "Fresh data", "ettl")]
    x0, base, H = 40, 200, 160
    b.append(f'<line x1="{x0-6}" y1="{base}" x2="{x0+20*20}" y2="{base}" class="egl"/>')
    b.append(T(x0 - 10, base - H + 4, "p=1", "es", anchor="end")); b.append(T(x0 - 10, base + 4, "0", "es", anchor="end"))
    for i, p in enumerate(pv):
        h = max(3, p * H); x = x0 + i * 20
        cls = "ebar"
        b.append(G("a-grow", R(x, base - h, 14, h, cls, rx=1), d=0.3 + i * 0.06))
    yl = base - 0.05 * H
    b.append(f'<line x1="{x0-6}" y1="{yl}" x2="{x0+400}" y2="{yl}" class="elnr"/>')
    b.append(T(x0 + 404, yl + 4, "5%", "es eb ebad"))
    hit = x0 + 12 * 20
    b.append(C(hit + 7, base - 4, 16, "eringB a-pop", d=2.2))
    b.append(G("a-fi", T(hit + 7, 96, "p = 0.03", "et eb ebad", anchor="middle") + T(hit + 7, 112, "'significant!'", "es", anchor="middle") +
               PATH(f"M{hit+7},118 L{hit+7},176", "elnb"), d=2.4))
    # fresh data: same variable, new sample
    b.append(PATH(f"M{hit+30},88 C360,26 470,26 506,84", "eln a-draw", d=3.2, marker="ah-w3"))
    b.append(f'<line x1="486" y1="{base}" x2="560" y2="{base}" class="egl"/><line x1="486" y1="{yl}" x2="560" y2="{yl}" class="elnr"/>')
    b.append(G("a-grow", R(510, base - 0.58 * H, 18, 0.58 * H, "ebarB", rx=1), d=3.4))
    b.append(T(519, base - 0.58 * H - 8, "p = 0.58", "es eb", d=3.6, anchor="middle"))
    b.append(T(523, 226, "✗ the 'finding' is gone", "es eb ebad a-fi", d=4.0, anchor="middle"))
    b.append(T(250, 226, "Illustration: y and every x are pure noise", "es", anchor="middle"))
    b.append(T(300, 252, "Test where you did not search: that is the hold-out set", "et eb eacc a-fi", d=4.6, anchor="middle"))
    return svg("w3", "0 0 600 262", "".join(b))

# ---------------------------------------------------------------- w4 KDD as mining for gold
def fig_w4():
    steps = [("Selection", "pick where", "to dig"), ("Preprocessing", "wash off", "the mud"), ("Transformation", "crush it", "to size"),
             ("Data mining", "pan for", "gold"), ("Interpretation", "test the", "nugget")]
    LBL = [("Selection", ""), ("Pre-", "processing"), ("Transfor-", "mation"), ("Data", "mining"), ("Interpre-", "tation")]
    b = [T(10, 20, "KDD: from a mountain of data to a nugget of knowledge", "ettl")]
    b.append(G("a-fi", R(10, 40, 70, 150, "erock", rx=8) + T(45, 110, "Raw", "et eb", anchor="middle") + T(45, 128, "data", "et eb", anchor="middle"), d=0.1))
    x = 86
    for i, (n, ana, sub) in enumerate(steps):
        h = 150 - i * 22; y = 115 - h / 2; d = 0.5 + i * 0.7
        cls = "estep" if i != 3 else "estep eglow"
        l1, l2 = LBL[i]
        lab = T(x + 43, 112 if l2 else 119, l1, "es eb", anchor="middle") + (T(x + 43, 127, l2, "es eb", anchor="middle") if l2 else "")
        b.append(G("a-mv", R(x, y, 86, h, cls) + lab, d=d, fx=-16))
        b.append(T(x + 43, 210, ana, "es a-fi", d=d, anchor="middle"))
        b.append(T(x + 43, 225, sub, "es a-fi", d=d, anchor="middle"))
        x += 94
    b.append(G("a-pop", C(574, 115, 14, "egold") + T(574, 150, "Know-", "es eb", anchor="middle") + T(574, 164, "ledge", "es eb", anchor="middle"), d=4.0))
    b.append(T(300, 252, "Data mining is only step 4: the other four make its answer worth trusting", "et eb eacc a-fi", d=4.6, anchor="middle"))
    return svg("w4", "0 0 600 262", "".join(b))

# ---------------------------------------------------------------- w5 the six CRISP-DM phases as six questions
def fig_w5():
    ph = [("Business", "understanding", "Why are we doing this?"), ("Data", "understanding", "What data do we have?"),
          ("Data", "preparation", "Make it usable"), ("Modelling", "", "Build the model"),
          ("Evaluation", "", "Does it meet the goal?"), ("Deployment", "", "Use it every day")]
    b = []
    for i, (a, c, q) in enumerate(ph):
        x = 6 + i * 99; d = 0.3 + i * 0.5
        inner = R(x, 70, 90, 56, "estep") + T(x + 45, 92 if c else 102, a, "es eb", anchor="middle")
        if c: inner += T(x + 45, 108, c, "es eb", anchor="middle")
        b.append(G("a-pop", inner, d=d))
        b.append(G("a-fi", T(x + 45, 144, q.split(" ")[0] + " " + " ".join(q.split(" ")[1:3]), "es", anchor="middle") +
                   T(x + 45, 158, " ".join(q.split(" ")[3:]), "es", anchor="middle"), d=d + 0.1))
        if i < 5: b.append(ARROW(x + 90, 98, x + 99, 98, "w5", d=d + 0.3))
    # feedback loops
    b.append(PATH("M141,70 C141,44 51,44 51,66", "elnb a-draw", d=3.4, marker="ah-w5"))
    b.append(PATH("M447,70 C447,30 51,30 51,66", "elnb a-draw", d=3.9, marker="ah-w5"))
    b.append(T(250, 30, "not good enough? start again", "es eb ebad a-fi", d=3.9, anchor="middle"))
    b.append(PATH("M591,98 H597 V174 H1 V98 H4", "eln a-draw", d=4.5, marker="ah-w5"))
    b.append(T(300, 192, "after deployment, new questions start the next round", "es a-fi", d=4.7, anchor="middle"))
    b.append(T(300, 222, "Real projects spend most of their time in the first three phases", "et eb eacc a-fi", d=5.2, anchor="middle"))
    return svg("w5", "0 0 600 266", T(10, 18, "Six phases, six questions, and the way back", "ettl") + '<g transform="translate(0,24)">' + "".join(b) + "</g>")

# ---------------------------------------------------------------- w6 the 70:30 trap and the cost matrix
def fig_w6():
    b = [T(10, 20, "10 past applicants: the label is what happened", "ettl")]
    good = [1, 1, 0, 1, 1, 1, 0, 1, 1, 0]
    for i, g in enumerate(good):
        cx = 26 + i * 30
        b.append(C(cx, 52, 11, "edotG" if g else "edotB"))
        b.append(T(cx, 80, "good" if g else "bad", "es a-fi" + ("" if g else " ebad"), d=0.4, anchor="middle"))
    b.append(T(10, 104, "7 good : 3 bad (German Credit: 700 : 300)", "et a-fi", d=0.9))
    b.append(G("a-fi", R(10, 118, 300, 30, "eslip") + T(20, 138, "Lazy rule: approve everyone", "et eb"), d=1.6))
    for i, g in enumerate(good):
        b.append(T(26 + i * 30, 56, "✓", "et eb egood a-pop" if g else "et eb ebad a-pop", d=1.9 + i * 0.05, anchor="middle"))
    b.append(T(10, 172, "Accuracy 70%… but all 3 bad loans approved", "et eb a-fi", d=2.4))
    b.append(T(10, 192, "Accuracy alone hides the costly mistakes", "es ebad a-fi", d=2.6))
    # cost matrix
    mx, my = 360, 40
    cm = G("a-fi", T(mx + 115, my - 8, "Cost matrix (from the dataset)", "es eb", anchor="middle") +
           R(mx, my, 230, 110, "etbl", rx=0) + R(mx, my, 230, 26, "ehdr", rx=0) +
           f'<line x1="{mx}" y1="{my+68}" x2="{mx+230}" y2="{my+68}" class="egl"/><line x1="{mx+90}" y1="{my}" x2="{mx+90}" y2="{my+110}" class="egl"/><line x1="{mx+160}" y1="{my}" x2="{mx+160}" y2="{my+110}" class="egl"/>' +
           T(mx + 6, my + 17, "actual ↓ / we", "es eb") + T(mx + 96, my + 17, "approve", "es eb") + T(mx + 166, my + 17, "reject", "es eb") +
           T(mx + 6, my + 52, "good", "et eb egood") + T(mx + 6, my + 94, "bad", "et eb ebad") +
           T(mx + 125, my + 52, "0", "et", anchor="middle") + T(mx + 195, my + 52, "1", "et", anchor="middle") +
           T(mx + 195, my + 94, "0", "et", anchor="middle"), d=3.2)
    b.append(cm)
    b.append(G("a-pop", R(mx + 92, my + 70, 66, 38, "ewarnF") + T(mx + 125, my + 96, "5", "et eb ebad", anchor="middle"), d=3.8))
    b.append(T(mx + 115, my + 132, "approving a bad loan costs 5×", "es eb ebad a-fi", d=4.0, anchor="middle"))
    b.append(G("a-mv", R(10, 212, 580, 34, "eans") + T(300, 234, "1,000 applicants: approve all costs 300 × 5 = 1,500 · reject all costs 700 × 1 = 700", "et eb", anchor="middle"), d=4.6, fy=14))
    return svg("w6", "0 0 600 254", "".join(b))

# ======================================================================== text of each block
# words: every keyword appears in exactly one block on the page (checked below)
EASY = {
 "s1": dict(marks=[0.4, 2.6, 4.1], fig=fig_s1,
   story="Think of a busy shop counter and the owner's year-end accounts. The cashier writes <b>one bill at a time</b>, all day, and must never lose one. At year end the accountant reads <b>every bill of the year</b> to answer one question. One job is many tiny writes, the other is one huge read, so they get different systems.",
   steps=["The till writes one row per sale: a <b>transaction</b>. Many tills write at the same time.", "Head office asks one <b>analytical query</b>: it scans all 1,152 fact rows.", "Only one summary comes back: the year's total, ₹13,083 lakh."],
   words=[("transaction", "one small unit of business, such as one sale or one UPI payment"), ("analytical query", "a question that reads and adds up many rows"), ("operational system", "the system that runs the business day to day")]),
 "s2": dict(marks=[0.3, 1.4, 3.4, 4.4], fig=fig_s2,
   story="A wholesale <b>godown</b> takes deliveries from many trucks, stacks the goods on labelled shelves, and does not throw last year's stock away. Each shop in the chain gets a small cupboard of just what it sells. A data warehouse is that godown for data, and a <b>data mart</b> is one shop's cupboard.",
   steps=["Tills, billing and HR each send their data in.", "The warehouse stacks it by year and month, and keeps the history: rows are added, not edited.", "Small <b>data marts</b> give each team only what it needs.", "<b>Metadata</b> says what every column means and when it was loaded."],
   words=[("data warehouse", "one integrated store of history, built for analysis"), ("data mart", "a small warehouse for one team or subject"), ("metadata", "data about the data: meaning, units, source, load date"), ("snapshot", "the data as it stood at one date, kept for later comparison")]),
 "s3": dict(marks=[0.2, 1.6, 3.9, 4.8], fig=fig_s3,
   story="Cooking for a wedding: vegetables come from three markets in different sacks (<b>extract</b>). In the back kitchen you wash, peel and cut them to one size (<b>transform</b>). Only then does food go on the plates (<b>load</b>). The back kitchen is the <b>staging area</b>: guests never see the mess.",
   steps=["Extract: the three regional files are copied as they are.", "Transform: in the staging area, each problem is fixed by a written rule. These are real rows from Tuesday's raw files.", "Load: the clean rows go into the fact table.", "Reconcile: the warehouse totals are checked against an independent source."],
   words=[("staging area", "a work table where raw rows are cleaned before loading"), ("transformation rule", "a written fix, such as 'Maharastra → Maharashtra', applied the same way every load"), ("reconciliation", "checking the loaded totals against another source"), ("audit trail", "a log of what was changed, in how many rows")]),
 "s4": dict(marks=[0.3, 1.2, 2.8, 3.4], fig=fig_s4,
   story="A shop bill says <i>'item 3, branch 24, 31.06'</i>. The codes are short; a price list and a branch list tell you what 3 and 24 mean. The fact table is the pile of bills: codes plus amounts. The <b>dimension tables</b> are the lists you look the codes up in.",
   steps=["One real row: Kolkata, Grocery, October 2025, ₹31.06 lakh. It holds three keys and one number.", "Each key points to one row of a dimension table, which describes it in words.", "The number is the <b>measure</b>: the thing you add up.", "The <b>grain</b> says what one row means. Decide it first; everything else follows."],
   words=[("fact table", "the central table of keys and measures"), ("dimension table", "a lookup table of descriptions: when, what, where"), ("measure", "a number you add up, such as sales"), ("surrogate key", "a plain number the warehouse gives each dimension row, such as geo_key 24"), ("grain", "what one fact row stands for"), ("star / snowflake schema", "dimensions as flat tables (star) or split further, such as district → state → region (snowflake)")]),
 "s5": dict(marks=[0.3, 1.8, 3.3, 4.4], fig=fig_s5,
   story="A <b>Rubik's cube</b> of numbers: one direction is place, one is product, one is month, and every small block holds a total. You can zoom out or in (roll-up, drill-down), cut out one layer (slice), cut out a small block (dice), or turn the cube to look at it from another side (pivot).",
   steps=["Roll-up climbs the <b>hierarchy</b>: Pune → Maharashtra → West, adding as it goes. Drill-down walks back down.", "Slice: keep one layer, such as October only.", "Dice: keep a small block, such as 2 states × 2 categories.", "Pivot: swap rows and columns. The numbers stay the same."],
   words=[("data cube", "the facts arranged with one axis per dimension"), ("cell", "one block of the cube: one total"), ("hierarchy", "levels inside a dimension: district → state → region"), ("member", "one value of a dimension, such as 'October' or 'West'")]),
 "s6": dict(marks=[0.2, 1.3, 2.4, 3.9], fig=fig_s6,
   story="A cricket captain does not watch every ball of every past match. They read a scorecard: run rate, wickets, a small chart. <b>Business intelligence</b> is the scorecard for a firm or a government: the warehouse does the counting, the manager reads a few numbers.",
   steps=["Each invoice is an OLTP record in a firm's system.", "The tax network collects them into a warehouse.", "A <b>dashboard</b> shows a few <b>KPIs</b> and charts.", "The decision is made from the screen, not from the raw invoices."],
   words=[("business intelligence (BI)", "reports and dashboards built on a warehouse"), ("dashboard", "one screen of the key charts and numbers"), ("KPI", "key performance indicator: a number that tracks a goal")]),
 "w1": dict(marks=[0.4, 1.2, 2.3, 3.3, 4.3, 5.2], fig=fig_w1,
   story="A doctor reading thousands of past patient files learns to spot who is likely to fall ill, how high a blood test will be, which patients are alike, which symptoms come together, and which file looks strange. Those are the five <b>tasks</b> of data mining. Each looks for a different kind of <b>pattern</b>.",
   steps=["Classification puts a case in a group: repay or default.", "Regression predicts a number.", "Clustering finds cases that are alike, with no groups given in advance.", "Association rules find things that go together in a basket.", "Anomaly detection flags the case that does not fit.", "If past cases carry the answer (a <b>label</b>), the task is <b>supervised</b>; if not, <b>unsupervised</b>."],
   words=[("pattern", "a regularity in the data that is useful and holds beyond the sample"), ("label", "the known answer for each past case, such as good or bad loan"), ("supervised learning", "learning from cases with labels"), ("unsupervised learning", "finding structure in cases without labels")]),
 "w2": dict(marks=[0.8, 2.0, 3.4, 4.2], fig=fig_w2,
   story="Two groups walked towards the same place from different sides. Statisticians said <b>look carefully</b> and warned that searching can fool you. Computer scientists said <b>search on purpose</b> and built tools to do it fast. Machine learning in economics is where the two roads meet.",
   steps=["Statistics road: Tukey's exploratory data analysis (1977), then Lovell's warning about 'data mining' (1983).", "Computer-science road: the first KDD workshop (1989) and the KDD process paper (1996).", "The roads meet: economists adopt machine learning (Varian 2014, Athey 2018).", "The rule that came out of it: search, then test on fresh data."],
   words=[("exploratory data analysis (EDA)", "looking at the data with plots and summaries before any model"), ("machine learning", "methods that learn a rule from data and are judged by how well they predict")]),
 "w3": dict(marks=[0.3, 2.2, 3.2, 4.6], fig=fig_w3,
   story="Twenty students guess every answer on a multiple-choice quiz. By luck, one of them scores very well. Calling that student a genius is a mistake: give them a <b>new quiz</b> and the luck is gone. Trying many variables and keeping the best one is the same game.",
   steps=["Twenty noise variables are each tested once. Most p-values are large.", "One falls below 5% by luck alone: a <b>false positive</b>.", "The same variable is tested on new data.", "Its p-value is large again. A pattern found by searching must be checked where you did not search."],
   words=[("specification search", "trying many models and keeping the one that looks best"), ("data snooping", "letting the data you test on also choose the model; also called data dredging"), ("false positive", "a 'finding' that is only luck"), ("multiple testing", "running many tests, so that some pass by chance"), ("overfitting", "a model that fits the noise of its own sample and fails on new data"), ("hold-out (test) set", "data kept aside and used only for the final check")]),
 "w4": dict(marks=[0.1, 0.5, 1.2, 1.9, 2.6, 3.3, 4.0], fig=fig_w4,
   story="Gold mining: you choose a hillside, wash away the mud, crush the rock, pan for gold, and finally test the nugget to check it is not fool's gold. <b>KDD</b> (knowledge discovery in databases) is the same route for data. <b>Data mining</b> is only the panning step.",
   steps=["Start: a mountain of raw data.", "<b>Selection</b>: choose the rows and columns for the question.", "<b>Preprocessing</b>: remove errors, fill or flag gaps, drop duplicates.", "<b>Transformation</b>: build the variables the method needs.", "Data mining: run the method that finds the pattern.", "<b>Interpretation</b>: is the pattern real, new and useful?", "What survives is <b>knowledge</b>."],
   words=[("KDD", "knowledge discovery in databases: the whole five-step route"), ("target data", "the part of the data selected for the question"), ("knowledge", "a pattern that is valid, new, useful and understandable")]),
 "w5": dict(marks=[0.3, 0.8, 1.3, 1.8, 2.3, 2.8, 3.4, 4.5], fig=fig_w5,
   story="Planning a college fest: first decide what the fest is for, check what money and halls you have, prepare them, run the events, ask whether the fest met its goal, and then make it a yearly event. If the halls are not enough, you go back and re-plan. <b>CRISP-DM</b> is this plan for a data project.",
   steps=["<b>Business understanding</b>: what decision will this help, and how is success measured?", "<b>Data understanding</b>: what data exists, and what does it look like?", "<b>Data preparation</b>: clean, join and build the variables.", "<b>Modelling</b>: choose and fit the methods.", "<b>Evaluation</b>: does the model meet the business goal on new data?", "<b>Deployment</b>: put it to work, and watch it.", "The arrows go back as well as forward.", "Each round raises new questions for the next."],
   words=[("CRISP-DM", "CRoss-Industry Standard Process for Data Mining: six phases in a cycle"), ("phase", "one stage of the project, with its own tasks and outputs"), ("deployment", "putting the model into daily use"), ("iteration", "going round the cycle again with what you learned")]),
 "w6": dict(marks=[0.3, 1.6, 3.2, 4.6], fig=fig_w6,
   story="A smoke alarm that never rings is right on most days, because most days there is no fire. It is still useless. A credit model that approves everyone is right for 70% of applicants, and wrong on exactly the loans that hurt the bank.",
   steps=["The <b>target</b> is the label to predict: did the loan go good or bad?", "The lazy rule 'approve everyone' scores 70% accuracy: that is the <b>baseline</b> any model must beat.", "The <b>cost matrix</b> says a wrong approval costs 5 times a wrong rejection.", "So the goal is low cost, not high accuracy, and it must be written down in business understanding."],
   words=[("target variable", "the outcome the model predicts"), ("class imbalance", "one outcome far more common than the other, here 70 : 30"), ("baseline", "the simplest rule a model must beat"), ("accuracy", "the share of cases predicted correctly"), ("cost matrix", "the price of each kind of mistake")]),
}

# check: no keyword is explained twice on the page
_all = [w.lower() for e in EASY.values() for w, _ in e["words"]]
_dup = sorted({w for w in _all if _all.count(w) > 1})
assert not _dup, f"keywords repeated: {_dup}"

def block(sid, e):
    words = "".join(f'<span class="eword"><b>{w}</b> = {m}</span>' for w, m in e["words"])
    words = f'<div class="ewords"><span class="lab-title">Words to know</span>{words}</div>' if words else ""
    steps = "".join(f'<li class="a-fi" data-t="{m}" style="--d:{m}s" tabindex="0" title="Jump to this step">{t}</li>'
                    for t, m in zip(e["steps"], e["marks"]))
    assert len(e["steps"]) == len(e["marks"]), sid
    return (f'<!--easy-start {sid}--><div class="easy" id="easy-{sid}"><div class="easy-head"><span class="easy-tag">In plain words</span>'
            f'<span class="note">Show this picture first, then the key points.</span>'
            f'<button class="btn small replay" type="button">Replay animation</button></div>'
            f'<div class="easy-grid"><div class="easy-text"><p class="story">{e["story"]}</p>{words}</div>'
            f'<figure class="fig" data-marks="{",".join(str(m) for m in e["marks"])}"><div class="anim">{e["fig"]()}'
            f'<div class="eplay" hidden><button type="button" class="ep-play" aria-label="Pause">❚❚</button>'
            f'<button type="button" class="ep-step" title="Play the next step, then stop">Step ›</button>'
            f'<input type="range" class="ep-bar" min="0" max="1000" value="0" aria-label="Animation position">'
            f'<button type="button" class="ep-speed" title="Slow motion for class">0.5×</button></div>'
            f'<ol class="esteps">{steps}</ol></div></figure></div></div><!--easy-end {sid}-->')

def strip(day, sids):
    chips = "".join(f'<a class="kwchip" href="#easy-{sid}">{H.escape(w)}</a>' for sid in sids for w, _ in EASY[sid]["words"])
    return (f'<!--kw-start {day}--><div class="kwstrip"><span class="lab-title">Keywords today · click one to jump to its picture</span>'
            f'<div class="kwchips">{chips}</div></div><!--kw-end {day}-->')

# extra CSS for Week 2's pictures, on top of the Week 1 easy CSS
CSS2 = r"""
/* week 2 picture classes */
.easy svg .erow2{fill:var(--sunk);stroke:var(--line)}
.easy svg .eshelf{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.2}
.easy svg .ecell{fill:var(--surface);stroke:var(--ink-2);stroke-width:1}
.easy svg .ecellon{fill:var(--mark);stroke:var(--pk);stroke-width:1.4}
.easy svg .ecelld{fill:var(--fk-soft);stroke:var(--fk);stroke-width:1.6}
.easy svg .ebar{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1}
.easy svg .ebarB{fill:var(--bad-soft);stroke:var(--bad);stroke-width:1.2}
.easy svg .elnr{stroke:var(--bad);stroke-width:1.6;stroke-dasharray:6 4}
.easy svg .edot{fill:var(--ink-2)} .easy svg .edotG{fill:var(--good)} .easy svg .edotB{fill:var(--bad)}
.easy svg .g0{fill:var(--accent)} .easy svg .g1{fill:var(--fk)} .easy svg .g2{fill:var(--pk)}
.easy svg .ering{fill:none;stroke:var(--ink-2);stroke-width:1.3;stroke-dasharray:4 3}
.easy svg .eringB{fill:none;stroke:var(--bad);stroke-width:2.2}
.easy svg .ebinG{fill:var(--good-soft);stroke:var(--good)} .easy svg .ebinB{fill:var(--bad-soft);stroke:var(--bad)}
.easy svg .ebrk{fill:none;stroke:var(--ink-2);stroke-width:1.4}
.easy svg .eroadS{fill:none;stroke:var(--accent);stroke-width:6;stroke-linecap:round;opacity:.55}
.easy svg .eroadC{fill:none;stroke:var(--good);stroke-width:6;stroke-linecap:round;opacity:.55}
.easy svg .estopS{fill:var(--surface);stroke:var(--accent);stroke-width:3} .easy svg .estopC{fill:var(--surface);stroke:var(--good);stroke-width:3}
.easy svg .erock{fill:var(--sunk);stroke:var(--ink-2);stroke-width:1.4}
.easy svg .eglow{fill:var(--mark);stroke:var(--pk);stroke-width:2}
.easy svg .egold{fill:#f2c230;stroke:#a77a00;stroke-width:2}
.easy svg .ewarnF{fill:var(--bad-soft);stroke:var(--bad);stroke-width:2}
@keyframes e-grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
.easy .a-grow{animation:e-grow .6s ease var(--d,0s) both;transform-box:fill-box;transform-origin:bottom}
/* keywords: the highlighter stroke inside the plain-words blocks too */
.easy .story b,.easy .esteps b,.eword b{background-image:linear-gradient(var(--mark),var(--mark));background-repeat:no-repeat;background-position:0 88%;background-size:100% 42%;padding:0 2px;border-radius:2px;color:var(--ink)}
.sweep .easy .story b,.sweep .eword b{animation:sweep .9s cubic-bezier(.3,.8,.3,1) both}
.sweep .eword:nth-child(3) b{animation-delay:.15s}.sweep .eword:nth-child(4) b{animation-delay:.3s}.sweep .eword:nth-child(5) b{animation-delay:.45s}.sweep .eword:nth-child(n+6) b{animation-delay:.6s}
.eword{border:1px solid var(--line);background:var(--paper)}
.eword b{font-weight:700}
.kwstrip{margin:12px 0 4px;padding:10px 12px;border:1px dashed var(--line);border-radius:var(--r);background:var(--paper)}
.kwchips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.kwchip{font-size:.85rem;text-decoration:none;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:2px 10px;background-image:linear-gradient(var(--mark),var(--mark));background-repeat:no-repeat;background-position:0 88%;background-size:0% 40%;transition:background-size .3s}
.kwchip:hover,.kwchip:focus{background-size:100% 40%;border-color:var(--pk)}
.easy.flash{box-shadow:0 0 0 4px var(--mark)}
"""

# ---------------------------------------------------------------- apply
css1 = re.search(r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", w1, re.S).group(0)
js1 = re.search(r"<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", w1, re.S).group(0)
css = css1.replace("/*easy-css-end*/", CSS2 + "/*easy-css-end*/")
# keyword chips: jump to the picture, then flash it
js = js1.replace("/*easy-js-end*/", """document.querySelectorAll(".kwchip").forEach(function(a){ a.addEventListener("click", function(){
  var t = document.querySelector(a.getAttribute("href")); if (!t) return; setTimeout(function(){ t.classList.add("flash"); setTimeout(function(){ t.classList.remove("flash"); }, 1400); }, 300); }); });
/*easy-js-end*/""")

s = re.sub(r"<!--easy-start (\w+)-->.*?<!--easy-end \1-->", "", s, flags=re.S)
s = re.sub(r"<!--kw-start (\w+)-->.*?<!--kw-end \1-->", "", s, flags=re.S)
s = re.sub(r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", "", s, flags=re.S)
s = re.sub(r"\n?<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", "", s, flags=re.S)

for sid, e in EASY.items():
    j = s.index(f"<!--teach-start {sid}-->")
    s = s[:j] + block(sid, e) + s[j:]

for day, sids in [("mon", ["s1", "s2", "s3", "s4", "s5", "s6"]), ("wed", ["w1", "w2", "w3", "w4", "w5", "w6"])]:
    i = s.index(f'<div class="day" data-day="{day}"')
    k = s.index('<p class="keys">', i) if day == "mon" else s.index("</details></div>", i) + len("</details>")
    s = s[:k] + strip(day, sids) + s[k:]

k = s.index("</style>"); s = s[:k] + css + s[k:]
k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + js + s[k:]
open(P, "w", encoding="utf-8").write(s)
print("easy blocks:", s.count("<!--easy-start"), "| keywords:", len(_all), "(all unique) | KB:", len(s.encode()) // 1024)
