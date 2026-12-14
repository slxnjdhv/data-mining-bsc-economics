"""Week 2: a small animated picture and a 'Simply put' line for every theory key point
(Monday Stations 1-6, Wednesday Stations 1-4). The picture sits beside its point; it plays when the point
scrolls into view and again each time Teach mode reveals the point. Click a picture to replay it.
Runs after patch_easy_week02.py (it reuses that block's animation CSS). Safe to re-run.
Numbers in the pictures are real values from Tuesday's warehouse (labs/week02/tue_olap_etl)."""
import os, re, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from easy_svg import T, R, C, G, PATH, CYL

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(WEB, "week02_warehouses_olap.html")
sys.path.insert(0, os.path.join(os.path.dirname(WEB), "labs", "week02", "tue_olap_etl", "mysql"))
from results import cells   # the real data-quality log, MySQL 8.4 on DB Fiddle (lab Step E11)
s = open(P, encoding="utf-8").read()
log = cells("e11")
nfix = lambda src, fix: next(int(r[2]) for r in log if r[0] == src and r[1] == fix)

VB = "0 0 320 160"
def svg(pid, body):
    defs = (f'<defs><marker id="ah-{pid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="eah"/></marker></defs>')
    return f'<svg viewBox="{VB}" role="img" aria-hidden="true">{defs}{body}</svg>'

class F:
    """Collects the pieces of one picture; A() draws an arrow with this picture's arrowhead."""
    def __init__(self, pid): self.pid, self.b = pid, []
    def __call__(self, *parts): self.b.extend(parts); return self
    def A(self, x1, y1, x2, y2, d=0, cls="eln", curve=None):
        dd = f"M{x1},{y1} Q{curve[0]},{curve[1]} {x2},{y2}" if curve else f"M{x1},{y1} L{x2},{y2}"
        self.b.append(G("a-fi", f'<path d="{dd}" class="{cls}" marker-end="url(#ah-{self.pid})"/>', d=d)); return self
    def out(self): return svg(self.pid, "".join(self.b))

def lines(x, y, txts, cls="es", d=None, anchor="middle", gap=16):
    return "".join(T(x, y + i * gap, t, cls, d=d, anchor=anchor) for i, t in enumerate(txts))

def box(x, y, w, h, title, sub=None, cls="estep", tcls="et eb"):
    return R(x, y, w, h, cls) + T(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 2), title, tcls, anchor="middle") + \
           (T(x + w / 2, y + h / 2 + 15, sub, "es", anchor="middle") if sub else "")

def grid(x, y, cols, rows, cw, rh, cls="ecell"):
    return "".join(R(x + c * cw, y + r * rh, cw, rh, cls, rx=0) for r in range(rows) for c in range(cols))

# ======================================================================== MONDAY
def s1_0(f):   # each event becomes a row
    for i, ev in enumerate(["loan issued", "sale rung up", "UPI paid"]):
        f(G("a-go", R(10, 14, 110, 28, "eslip") + T(65, 33, ev, "es eb", anchor="middle"), d=0.2 + i * 0.7, tx=170, ty=30 + i * 30))
    f(T(190, 20, "table", "es eb"), R(180, 40, 130, 96, "etbl", rx=4))
    f(T(10, 150, "event happens → row written", "es eacc"))
def s1_1(f):   # many tiny jobs, fast, safe
    f(CYL(220, 50, 80, 70), T(260, 92, "OLTP", "et eb", anchor="middle"))
    for i in range(5):
        y = 20 + i * 26
        f(G("a-mv", R(10, y, 70, 20, "echip cA") + T(45, y + 15, "till " + str(i + 1), "es", anchor="middle"), d=0.1 * i, fx=-10))
        f.A(82, y + 10, 214, 86, d=0.4 + 0.12 * i)
    f(G("a-pop", T(260, 146, "0.01 s each ✓ saved", "es eb egood", anchor="middle"), d=1.4))
def s1_2(f):   # one big question reads everything
    f(grid(10, 14, 8, 8, 18, 15, "erow2"))
    f(G("a-fi", G("a-go", R(8, 12, 148, 17, "ehl", rx=2), d=0.5, ty=105), d=0.3))
    f.A(162, 74, 200, 74, d=1.5)
    f(G("a-pop", box(204, 46, 106, 56, "Σ total", "by state, 2025", "ecount"), d=1.7))
    f(T(10, 150, "1 query, every row read", "es eacc"))
def s1_3(f):   # copy to a warehouse so tills stay fast
    f(CYL(20, 40, 90, 70), T(65, 80, "OLTP", "et eb", anchor="middle"), T(65, 98, "tills", "es", anchor="middle"))
    f(G("a-fo", G("a-shake", T(65, 26, "big query → slow!", "es eb ebad", anchor="middle"), d=0.4), d=1.4))
    f.A(114, 80, 196, 80, d=1.5)
    f(T(155, 70, "copy", "es eb", anchor="middle", d=1.5))
    f(G("a-pop", CYL(200, 40, 100, 70, "eans") + T(250, 80, "Warehouse", "es eb", anchor="middle"), d=1.8))
    f(T(250, 140, "analysis here", "es eb egood a-fi", d=2.2, anchor="middle"), T(65, 140, "tills stay fast", "es eb egood a-fi", d=2.2, anchor="middle"))

def s2_0(f):   # Inmon's four properties
    f(R(10, 30, 70, 96, "eslip", rx=3), lines(45, 64, ["Inmon", "1992"], "es eb"), T(45, 110, "book", "es", anchor="middle"))
    for i, p in enumerate(["Subject-oriented", "Integrated", "Time-variant", "Non-volatile"]):
        f(G("a-pop", R(100, 12 + i * 36, 210, 28, "ecount") + T(205, 31 + i * 36, p, "es eb", anchor="middle"), d=0.4 + i * 0.4))
def s2_1(f):   # regroup by subject
    f(T(60, 16, "by program", "es eb", anchor="middle"), T(250, 16, "by subject", "es eb", anchor="middle"))
    f(box(10, 24, 100, 56, "", None, "ebox"), T(60, 40, "Billing", "es", anchor="middle"))
    f(box(10, 92, 100, 56, "", None, "ebox"), T(60, 108, "Inventory", "es", anchor="middle"))
    f(box(200, 24, 110, 56, "", None, "eans"), T(255, 40, "Sales", "es eb", anchor="middle"))
    f(box(200, 92, 110, 56, "", None, "eans"), T(255, 108, "Customers", "es eb", anchor="middle"))
    chips = [(20, 50, "sale", 0), (64, 50, "cust", 1), (20, 118, "sale", 0), (64, 118, "cust", 1)]
    for i, (x, y, t, k) in enumerate(chips):
        tx, ty = (214 + (i // 2) * 46) - x, (50 if k == 0 else 118) - y
        f(G("a-go", R(x, y, 40, 22, "echip " + ("cA" if k == 0 else "cM")) + T(x + 20, y + 15, t, "es", anchor="middle"), d=0.5 + i * 0.25, tx=tx, ty=ty))
def s2_2(f):   # integrated: one spelling, one unit
    for i, t in enumerate(["Maharastra", "MAHARASHTRA", "Maharashtra "]):
        f(G("a-go", T(10, 26 + i * 22, t, "es em ebad"), d=0.6 + i * 0.15, tx=0, ty=0))
    f(PATH("M120,14 L170,50 L120,84", "ebrk"), f.A(170, 50, 196, 50, d=0.8) and "")
    f(G("a-pop", R(198, 36, 112, 28, "eans") + T(254, 55, "Maharashtra", "es eb", anchor="middle"), d=1.0))
    for i, t in enumerate(["Rs '000", "rupees", "lakh"]):
        f(T([10, 72, 124][i], 120, t, "es em ebad"))
    f.A(170, 116, 196, 116, d=1.6)
    f(G("a-pop", R(198, 102, 112, 28, "eans") + T(254, 121, "Rs lakh", "es eb", anchor="middle"), d=1.8))
def s2_3(f):   # time-variant: history kept
    f(T(70, 16, "till system", "es eb", anchor="middle"), T(240, 16, "warehouse", "es eb", anchor="middle"))
    f(R(20, 40, 100, 40, "ebox"), T(40, 66, "price", "es"))
    f(G("a-fo", T(110, 66, "40", "et eb", anchor="end"), d=0.8), G("a-fi", T(110, 66, "45", "et eb ebad", anchor="end"), d=1.0))
    f(T(70, 100, "old value lost", "es ebad a-fi", d=1.2, anchor="middle"))
    f(R(180, 30, 130, 26, "ehdr", rx=0), T(190, 48, "month", "es eb"), T(270, 48, "price", "es eb"))
    for i, (m, p) in enumerate([("2024-10", "40"), ("2025-10", "45")]):
        f(G("a-mv", R(180, 56 + i * 26, 130, 26, "erowb", rx=0) + T(190, 74 + i * 26, m, "es em") + T(270, 74 + i * 26, p, "es"), d=0.6 + i * 0.6, fy=-10))
    f(T(245, 130, "both kept, dated", "es eb egood a-fi", d=1.8, anchor="middle"))
def s2_4(f):   # non-volatile
    for i in range(3):
        f(R(30, 20 + i * 26, 170, 26, "erowb", rx=0), T(40, 38 + i * 26, f"2025-0{i+1} row", "es"), T(186, 38 + i * 26, "🔒", "es", anchor="middle"))
    f(G("a-fi", G("a-shake", T(250, 44, "✎ edit?", "et eb ebad"), d=0.8), d=0.3))
    f(T(250, 64, "refused", "es ebad a-fi", d=1.2))
    f(G("a-mv", R(30, 98, 170, 26, "eans", rx=0) + T(40, 116, "2025-04 row: added", "es eb"), d=1.6, fy=20))
    f(T(115, 150, "add new, never change old", "es eacc a-fi", d=2.0, anchor="middle"))

def s3_0(f):   # E -> T -> L
    for i, (n, sub) in enumerate([("E", "copy"), ("T", "clean"), ("L", "store")]):
        x = 10 + i * 108
        f(G("a-pop", R(x, 50, 84, 60, "estep eglow" if i == 1 else "estep") + T(x + 42, 82, n, "et eb", anchor="middle") + T(x + 42, 100, sub, "es", anchor="middle"), d=0.2 + i * 0.5))
        if i < 2: f.A(x + 86, 80, x + 106, 80, d=0.5 + i * 0.5)
    f(G("a-go", C(20, 34, 7, "edotB"), d=1.6, tx=230, ty=0))
    f(T(160, 140, "the same row, three stops", "es eacc a-fi", d=2.0, anchor="middle"))
def s3_1(f):   # extract copies, unchanged
    for i, h in enumerate(["State", "st", "state_name"]):
        y = 20 + i * 42
        f(R(10, y, 100, 30, "eslip"), T(60, y + 20, h, "es em", anchor="middle"))
        f(G("a-go", R(10, y, 100, 30, "eslip") + T(60, y + 20, h, "es em", anchor="middle"), d=0.4 + i * 0.3, tx=190, ty=0))
    f(T(260, 156, "staging: copied as is", "es eb", anchor="middle"))
def s3_2(f):   # transform checklist
    for i, t in enumerate(["drop total rows", "one date format", "one unit", "fix spellings", "remove duplicates"]):
        f(G("a-mv", T(20, 22 + i * 24, "✓", "et eb egood") + T(42, 22 + i * 24, t, "es"), d=0.2 + i * 0.35, fx=-10))
    f(G("a-pop", R(196, 120, 114, 30, "eans") + T(253, 140, "check, then load", "es eb", anchor="middle"), d=2.1))
def s3_3(f):   # load on a schedule
    f(R(10, 30, 90, 90, "ebox"), R(10, 30, 90, 22, "ehdr", rx=0), T(55, 46, "schedule", "es eb", anchor="middle"))
    f(lines(55, 76, ["every night", "or month"], "es eb"))
    f.A(104, 76, 150, 76, d=0.5)
    f(G("a-pop", box(156, 54, 70, 44, "fact", None, "ecount"), d=0.8))
    for i, n in enumerate(["dim", "dim", "dim"]):
        f(G("a-pop", box(250, 16 + i * 46, 60, 34, n, None, "ebox", "es eb"), d=1.0 + i * 0.15))
        f(G("a-fi", f'<line x1="226" y1="76" x2="250" y2="{33+i*46}" class="egl"/>', d=1.0 + i * 0.15))
def s3_4(f):   # quality log, real counts
    rows = [("pos_south", "duplicates removed", nfix("pos_south", "duplicate row removed")),
            ("pos_east", "Grand Total row", nfix("pos_east", "Grand Total row removed")),
            ("pos_northwest", "state spellings", nfix("pos_northwest", "state spelling standardised"))]
    f(R(6, 10, 308, 24, "ehdr", rx=0), T(12, 27, "source", "es eb"), T(118, 27, "fix", "es eb"), T(306, 27, "rows", "es eb", anchor="end"))
    for i, (a, b, n) in enumerate(rows):
        y = 34 + i * 26
        f(G("a-mv", R(6, y, 308, 26, "erowb", rx=0) + T(12, y + 17, a, "es em") + T(118, y + 17, b, "es") + T(306, y + 17, str(n), "es eb", anchor="end"), d=0.3 + i * 0.5, fy=-8))
    f(T(160, 140, "the receipt for every number", "es eacc a-fi", d=1.9, anchor="middle"))

def s4_0(f):   # fact in the middle, dimensions around
    f(G("a-pop", box(120, 58, 80, 44, "fact", None, "ecount"), d=0.2))
    for i, (n, x, y) in enumerate([("when", 14, 14), ("what", 230, 14), ("where", 122, 120)]):
        f(G("a-pop", box(x, y, 76, 30, n, None, "ebox", "es eb"), d=0.6 + i * 0.3))
        f(G("a-fi", f'<line x1="160" y1="80" x2="{x+38}" y2="{y+15}" class="egl"/>', d=0.6 + i * 0.3))
    f(T(250, 150, "Kimball, 1996", "es", anchor="middle"))
def s4_1(f):   # measures add up
    f(R(40, 14, 240, 26, "ehdr", rx=0), T(50, 32, "month", "es eb"), T(270, 32, "sales_lakh", "es eb", anchor="end"))
    for i, (m, v) in enumerate([("Jan 2025", "29.92"), ("Oct 2025", "31.06")]):
        f(G("a-mv", R(40, 40 + i * 26, 240, 26, "erowb", rx=0) + T(50, 58 + i * 26, m, "es") + T(270, 58 + i * 26, v, "es em", anchor="end"), d=0.3 + i * 0.4, fy=-8))
    f(G("a-fi", R(198, 39, 84, 54, "eframe", rx=3), d=1.1))
    f(G("a-pop", R(160, 102, 120, 30, "ecount") + T(220, 122, "Σ = 60.98", "es eb", anchor="middle"), d=1.4))
    f(T(160, 154, "Kolkata, Grocery (real rows)", "es", anchor="middle"))
def s4_2(f):   # dimensions: when / what / where
    for i, (ic, n, lv) in enumerate([("📅", "when", "month, quarter"), ("📦", "what", "category"), ("📍", "where", "district, state")]):
        x = 6 + i * 106
        f(G("a-pop", R(x, 20, 96, 100, "ebox") + T(x + 48, 54, ic, "et", anchor="middle") + T(x + 48, 80, n, "et eb", anchor="middle") + T(x + 48, 102, lv, "es", anchor="middle"), d=0.2 + i * 0.4))
    f(T(160, 146, "group by them · filter by them", "es eacc a-fi", d=1.5, anchor="middle"))
def s4_3(f):   # grain: 24 x 12 x 4
    for i, (n, l) in enumerate([("24", "districts"), ("12", "months"), ("4", "categories")]):
        x = 6 + i * 82
        f(G("a-pop", R(x, 30, 72, 54, "ecount") + T(x + 36, 56, n, "et eb", anchor="middle") + T(x + 36, 74, l, "es", anchor="middle"), d=0.2 + i * 0.4))
        f(T(x + 77, 62, "×" if i < 2 else "=", "et eb", anchor="middle", d=0.4 + i * 0.4))
    f(G("a-pop", R(256, 30, 60, 54, "eans") + T(286, 56, "1,152", "et eb", anchor="middle") + T(286, 74, "rows", "es", anchor="middle"), d=1.5))
    f(T(160, 120, "1 row = 1 district · 1 month · 1 category", "es eb a-fi", d=2.0, anchor="middle"))
def s4_4(f):   # surrogate keys
    for i, t in enumerate(["MH-PUN", "PN01", "Pune"]):
        f(R(10, 20 + i * 40, 90, 28, "eslip"), T(55, 39 + i * 40, t, "es em", anchor="middle"))
        f.A(102, 34 + i * 40, 196, 74, d=0.4 + i * 0.2)
    f(T(55, 150, "3 source codes", "es", anchor="middle"))
    f(G("a-pop", R(200, 54, 110, 40, "ecount") + T(255, 79, "geo_key = 9", "es eb", anchor="middle"), d=1.2))
    f(T(255, 120, "one plain number,", "es a-fi", d=1.5, anchor="middle"), T(255, 136, "the warehouse's own", "es a-fi", d=1.5, anchor="middle"))
def s4_5(f):   # star -> snowflake
    f(G("a-fo", R(20, 50, 130, 60, "ebox") + T(85, 72, "dim_geography", "es eb", anchor="middle") + T(85, 92, "district·state·region", "es", anchor="middle"), d=1.0))
    f(T(85, 30, "star: one flat table", "es eb a-fo", d=1.0, anchor="middle"))
    for i, n in enumerate(["district", "state", "region"]):
        f(G("a-pop", box(14 + i * 104, 64, 84, 32, n, None, "ebox", "es eb"), d=1.3 + i * 0.3))
        if i < 2: f.A(100 + i * 104, 80, 116 + i * 104, 80, d=1.5 + i * 0.3)
    f(T(160, 130, "snowflake: split into a chain", "es eb a-fi", d=2.0, anchor="middle"))

def s5_0(f):   # table folds into a cube
    for i in range(5): f(G("a-fo", R(10, 20 + i * 18, 120, 14, "erow2", rx=2), d=0.8 + i * 0.08))
    f(T(70, 130, "fact rows", "es a-fo", d=1.2, anchor="middle"))
    x, y, c = 170, 50, 26
    cube = grid(x, y, 3, 3, c, c) + "".join(f'<path d="M{x+k*c},{y} l20,-16 h{c} l-20,16 z" class="ecell"/>' for k in range(3)) + \
           "".join(f'<path d="M{x+3*c},{y+r*c} l20,-16 v{c} l-20,16 z" class="ecell"/>' for r in range(3))
    f(G("a-pop", cube, d=1.2))
    f(T(220, 150, "each block = one total", "es eb a-fi", d=1.8, anchor="middle"))
def s5_1(f):   # roll-up: Maharashtra's districts add to one bar (real)
    d = [("Mumbai S.", 1197.52), ("Pune", 873.95), ("Nagpur", 514.81), ("Nashik", 399.59)]
    sc = 0.042; base = 140; y = base
    for i, (n, v) in enumerate(d):
        h = v * sc
        f(G("a-go", R(14 + i * 40, base - h, 30, h, "ebar g" + str(i), rx=1), d=0.6 + i * 0.25, tx=220 - (14 + i * 40), ty=(y - h) - (base - h)))
        y -= h
        f(T(29 + i * 40, base + 14, n.split(" ")[0][:6], "es a-fo", d=0.6 + i * 0.25, anchor="middle"))
        f(T(258, y + h / 2 + 4, n, "es a-fi", d=1.8))
    f(T(235, base + 14, "Maharashtra", "es eb a-fi", d=1.8, anchor="middle"), T(235, y - 6, "2,985.87", "es eb a-fi", d=1.8, anchor="middle"))
def s5_2(f):   # drill-down: West Q4 into months (real)
    sc = 0.075; base = 140
    f(R(30, base - 1429.22 * sc, 60, 1429.22 * sc, "ebar", rx=1), T(60, base + 14, "Q4", "es eb", anchor="middle"), T(60, base - 1429.22 * sc - 6, "1,429.22", "es eb", anchor="middle"))
    f.A(96, 90, 132, 90, d=0.8)
    for i, (m, v) in enumerate([("Oct", 549.98), ("Nov", 464.05), ("Dec", 415.19)]):
        h = v * sc
        f(G("a-grow", R(140 + i * 58, base - h, 44, h, "ebar g" + str(i), rx=1), d=1.2 + i * 0.25))
        f(T(162 + i * 58, base + 14, m, "es eb a-fi", d=1.2 + i * 0.25, anchor="middle"), T(162 + i * 58, base - h - 6, f"{v:,.0f}", "es a-fi", d=1.4 + i * 0.25, anchor="middle"))
    f(T(250, 18, "West, Rs lakh", "es", anchor="middle"))
def s5_3(f):   # slice the loaf, dice the cubes
    f(R(14, 50, 120, 60, "eloaf", rx=14), T(74, 132, "slice: one layer", "es eb", anchor="middle"))
    f(G("a-go", R(98, 50, 18, 60, "ecellon", rx=3), d=0.5, tx=40, ty=0))
    for r in range(2):
        for k in range(2):
            f(G("a-pop", R(196 + k * 30, 54 + r * 30, 26, 26, "ecelld", rx=3), d=1.3 + (r * 2 + k) * 0.15))
    f(T(238, 132, "dice: a small block", "es eb a-fi", d=1.3, anchor="middle"))
def s5_4(f):   # pivot = the two labels swap places; the numbers stay
    f(grid(120, 50, 3, 3, 40, 26))
    for r in range(3):
        for k in range(3): f(T(140 + k * 40, 68 + r * 26, "·", "es", anchor="middle"))
    f(T(60, 70, "rows", "es"), T(238, 31, "columns", "es"))
    f(G("a-go", R(10, 76, 100, 28, "echip cA") + T(60, 95, "region", "es eb", anchor="middle"), d=0.6, tx=120, ty=-64))
    f(G("a-go", R(130, 12, 100, 28, "echip cM") + T(180, 31, "category", "es eb", anchor="middle"), d=0.6, tx=-120, ty=64))
    f(T(180, 150, "labels swap; the 9 numbers stay", "es eb a-fi", d=1.6, anchor="middle"))
def s5_5(f):   # two SQL levers
    for i, (ops, sql, y) in enumerate([("roll-up · drill-down", "GROUP BY", 30), ("slice · dice", "WHERE", 96)]):
        f(G("a-pop", R(6, y, 150, 36, "ebox") + T(81, y + 23, ops, "es eb", anchor="middle"), d=0.2 + i * 0.6))
        f.A(158, y + 18, 196, y + 18, d=0.5 + i * 0.6)
        f(G("a-pop", R(198, y, 116, 36, "ecount") + T(256, y + 23, sql, "es eb em", anchor="middle"), d=0.7 + i * 0.6))
    f(T(160, 156, "OLAP: Codd and colleagues, 1993", "es", anchor="middle"))

def s6_0(f):   # stores -> warehouse -> weak district
    for i in range(3):
        f(G("a-pop", R(10, 16 + i * 44, 56, 32, "echip cA") + T(38, 37 + i * 44, "store", "es", anchor="middle"), d=0.1 + i * 0.15))
        f.A(68, 32 + i * 44, 110, 80, d=0.5)
    f(G("a-pop", CYL(114, 52, 70, 56) + T(149, 90, "sales", "es eb", anchor="middle"), d=0.8))
    f.A(188, 80, 214, 80, d=1.2)
    for i in range(4):
        f(G("a-pop", R(218 + (i % 2) * 48, 40 + (i // 2) * 44, 42, 36, "ebox" if i != 3 else "ewarnF"), d=1.3 + i * 0.1))
    f(T(266, 150, "drill into the weak one", "es eb ebad a-fi", d=1.9, anchor="middle"))
def s6_1(f):   # RBI DBIE: returns -> clean time series
    for i in range(3): f(G("a-mv", R(10 + i * 12, 30 + i * 12, 60, 70, "eslip", rx=2), d=0.1 + i * 0.15, fx=-10))
    f(T(50, 136, "bank returns", "es", anchor="middle"))
    f.A(100, 70, 130, 70, d=0.6)
    f(f'<line x1="140" y1="110" x2="310" y2="110" class="egl"/>')
    f(PATH("M140,100 L170,92 L200,96 L230,80 L260,76 L290,60 L310,54", "eln a-draw", d=0.9))
    for i, c in enumerate(["bank group", "state", "quarter"]):
        f(G("a-pop", R(140 + i * 58, 124, 54, 22, "echip cM") + T(167 + i * 58, 139, c.split(" ")[0], "es", anchor="middle"), d=1.6 + i * 0.15))
    f(T(225, 22, "DBIE time series", "es eb", anchor="middle"))
def s6_2(f):   # GSTN: filing vs studying
    f(R(10, 26, 120, 90, "ebox"), T(70, 46, "GST return", "es eb", anchor="middle"))
    f(G("a-pop", T(70, 90, "✓ filed", "et eb egood", anchor="middle"), d=0.5), T(70, 140, "= a transaction", "es eb", anchor="middle"))
    for i, h in enumerate([70, 52, 40, 30]):
        f(G("a-grow", R(176 + i * 34, 116 - h, 26, h, "ebar", rx=1), d=1.0 + i * 0.12))
    f(f'<line x1="170" y1="116" x2="312" y2="116" class="egl"/>', T(242, 140, "= analysis", "es eb a-fi", d=1.4, anchor="middle"))
    f(T(242, 22, "collections by state", "es", anchor="middle"))

# ======================================================================== WEDNESDAY
def w1_0(f):   # pattern in a cloud
    import random
    rnd = random.Random(3)
    for i in range(18):
        x0, y0 = rnd.randint(20, 300), rnd.randint(20, 140)
        tx, ty = 40 + i * 14, 130 - i * 5.5
        f(G("a-go", C(x0, y0, 4, "edot"), d=0.6, tx=tx - x0, ty=ty - y0))
    f(G("a-fo", C(90, 70, 26, "eringB") + T(90, 116, "search…", "es eb", anchor="middle"), d=0.7))
    f(T(160, 22, "a pattern appears", "es eb egood a-fi", d=1.6, anchor="middle"))
def w1_1(f):   # four tests a pattern must pass
    for i, (ic, t) in enumerate([("✓", "valid: holds on new data"), ("★", "novel: not already known"), ("₹", "useful: helps a decision"), ("💬", "understandable")]):
        f(G("a-mv", R(10, 10 + i * 34, 300, 28, "ebox") + T(26, 29 + i * 34, ic, "et eb eacc", anchor="middle") + T(44, 29 + i * 34, t, "es"), d=0.2 + i * 0.4, fx=-12))
    f(T(160, 156, "KDD: Fayyad et al., 1996", "es", anchor="middle"))
def w1_2(f):   # question -> task
    qs = [("default?", "classification"), ("how much?", "regression"), ("who's alike?", "clustering"), ("bought with?", "association"), ("odd one?", "anomaly")]
    for i, (q, t) in enumerate(qs):
        y = 10 + i * 29
        f(G("a-fi", R(6, y, 104, 24, "eslip") + T(58, y + 16, q, "es", anchor="middle"), d=0.1 + i * 0.25))
        f.A(112, y + 12, 170, y + 12, d=0.3 + i * 0.25)
        f(G("a-pop", R(172, y, 140, 24, "ecount") + T(242, y + 16, t, "es eb", anchor="middle"), d=0.4 + i * 0.25))
def w1_3(f):   # evidence outweighs opinion
    f(PATH("M160,40 L160,130 M120,140 L200,140", "ebrk"))
    f(G("a-tilt", f'<line x1="60" y1="44" x2="260" y2="44" class="ebeam"/>' + R(26, 48, 80, 34, "ebox") + T(66, 70, "opinion", "es", anchor="middle") +
        R(214, 48, 92, 34, "eans") + T(260, 70, "evidence", "es eb", anchor="middle"), d=0.5))
    f(T(160, 156, "evidence, tested on unseen data", "es eb egood a-fi", d=1.5, anchor="middle"))

def w2_0(f):   # look first: a box plot drawn
    f(T(40, 30, "👁", "et", anchor="middle"), T(40, 54, "Tukey", "es eb", anchor="middle"), T(40, 70, "1977", "es", anchor="middle"))
    f(PATH("M100,80 L140,80", "eln a-draw", d=0.4), PATH("M240,80 L290,80", "eln a-draw", d=0.4))
    f(G("a-pop", R(140, 60, 100, 40, "ecount", rx=0) + f'<line x1="180" y1="60" x2="180" y2="100" class="ebeam"/>', d=0.9))
    f(C(304, 80, 4, "edotB a-pop", d=1.3), T(160, 132, "look at the data before modelling", "es eb a-fi", d=1.5, anchor="middle"))
def w2_1(f):   # many fits, one cherry-picked
    for i in range(7):
        y2 = 30 + i * 14
        f(PATH(f"M20,120 L180,{y2}", "ering a-draw", d=0.1 + i * 0.12))
    f(PATH("M20,120 L180,58", "elnb a-draw", d=1.2), T(190, 62, "★ 'the' result", "es eb ebad a-fi", d=1.3))
    f(T(160, 150, "Leamer 1978 · Lovell 1983", "es", anchor="middle"))
def w2_2(f):   # market basket, 1993
    for i, t in enumerate(["bread", "butter", "tea"]):
        f(G("a-pop", R(14 + i * 62, 40, 56, 30, "echip cA") + T(42 + i * 62, 60, t, "es", anchor="middle"), d=0.2 + i * 0.15))
    f(R(6, 30, 196, 50, "ebasket", rx=10))
    f(G("a-pop", R(210, 38, 104, 34, "ecount") + T(262, 60, "bread → butter", "es eb", anchor="middle"), d=1.1))
    f(T(160, 116, "KDD workshop 1989", "es a-fi", d=1.4, anchor="middle"), T(160, 134, "association rules 1993", "es a-fi", d=1.6, anchor="middle"))
def w2_3(f):   # industry writes a standard
    for i, n in enumerate(["SPSS", "NCR", "Daimler-Benz"]):
        f(G("a-pop", R(6, 14 + i * 44, 110, 32, "ebox") + T(61, 35 + i * 44, n, "es eb", anchor="middle"), d=0.2 + i * 0.2))
        f.A(118, 30 + i * 44, 188, 76, d=0.6 + i * 0.1)
    f(G("a-pop", R(192, 40, 118, 74, "eslip", rx=3) + T(251, 70, "CRISP-DM", "et eb", anchor="middle") + T(251, 92, "1.0 · 2000", "es", anchor="middle"), d=1.2))
def w2_4(f):   # prediction vs cause
    f(C(120, 80, 60, "ering"), C(200, 80, 60, "ering"))
    f(G("a-fi", T(96, 84, "ŷ predict", "et eb eacc", anchor="middle"), d=0.3), G("a-fi", T(226, 84, "β̂ cause", "et eb", anchor="middle"), d=0.7))
    f(G("a-pop", C(160, 80, 14, "eglow"), d=1.2))
    f(T(160, 156, "ML predicts; join with causal care", "es eb a-fi", d=1.4, anchor="middle"))

def w3_0(f):   # fishing
    f(R(10, 70, 300, 70, "epond", rx=20), T(160, 132, "candidate variables", "es", anchor="middle"))
    for i in range(6):
        x = 40 + i * 48
        f(PATH(f"M{x},10 L{x},{86 + (i % 3) * 8}", "ering a-draw", d=0.2 + i * 0.1))
    f(G("a-go", T(232, 100, "🐟", "et", anchor="middle"), d=1.2, ty=-70))
    f(T(220, 34, "t = 2.1!", "es eb ebad a-fi", d=1.6, anchor="end"))
def w3_1(f):   # 1 - 0.95^k (theory)
    base = 130
    for i, (k, p) in enumerate([(1, 5), (5, 23), (10, 40), (20, 64)]):
        h = p * 1.4
        f(G("a-grow", R(30 + i * 72, base - h, 44, h, "ebarB" if k == 20 else "ebar", rx=1), d=0.2 + i * 0.3))
        f(T(52 + i * 72, base + 16, f"k={k}", "es eb", anchor="middle"), T(52 + i * 72, base - h - 6, f"{p}%", "es eb a-fi", d=0.4 + i * 0.3, anchor="middle"))
    f(f'<line x1="20" y1="{base}" x2="310" y2="{base}" class="egl"/>')
    f(T(160, 14, "chance of a lucky 'hit' = 1 − 0.95ᵏ", "es eb", anchor="middle"))
def w3_2(f):   # two fixes
    f(G("a-pop", R(8, 30, 136, 70, "eans") + T(76, 58, "📝 plan first", "es eb", anchor="middle") + T(76, 78, "say what you'll test", "es", anchor="middle"), d=0.3))
    f(T(160, 70, "or", "et eb", anchor="middle", d=0.8))
    f(G("a-pop", R(176, 30, 136, 70, "eans") + T(244, 58, "✦ fresh data", "es eb", anchor="middle") + T(244, 78, "test where unseen", "es", anchor="middle"), d=1.0))
    f(T(160, 134, "today's name: p-hacking", "es ebad a-fi", d=1.4, anchor="middle"))
def w3_3(f):   # train / test split
    f(R(10, 40, 300, 40, "ebox", rx=4))
    f(G("a-grow-x", R(10, 40, 210, 40, "ecount", rx=4), d=0.3), T(115, 65, "choose the model", "es eb a-fi", d=0.6, anchor="middle"))
    f(G("a-fi", R(222, 40, 88, 40, "ewarnF", rx=4) + T(266, 65, "🔒 judge", "es eb", anchor="middle"), d=0.9))
    f(T(115, 100, "training part", "es a-fi", d=0.6, anchor="middle"), T(266, 100, "held-out part", "es a-fi", d=0.9, anchor="middle"))
    f(T(160, 138, "open the lock only once, at the end", "es eb eacc a-fi", d=1.5, anchor="middle"))

def w4_0(f):   # data shrinks to knowledge
    for i, (w, t) in enumerate([(300, "raw data"), (240, "selected"), (180, "clean"), (130, "transformed"), (80, "pattern")]):
        f(G("a-mv", R(160 - w / 2, 8 + i * 26, w, 22, "estep eglow" if i == 4 else "estep") + T(160, 24 + i * 26, t, "es eb", anchor="middle"), d=0.2 + i * 0.3, fy=-8))
    f(G("a-pop", C(160, 148, 8, "egold"), d=1.8))
def w4_1(f):   # six phases tick off
    for i, t in enumerate(["business understanding", "data understanding", "data preparation", "modelling", "evaluation", "deployment"]):
        f(G("a-mv", T(16, 20 + i * 24, "✓", "et eb egood") + T(38, 20 + i * 24, f"{i+1}. {t}", "es"), d=0.2 + i * 0.25, fx=-10))
def w4_2(f):   # CRISP adds the why and the use
    f(R(90, 60, 140, 34, "estep"), T(160, 82, "KDD's 5 steps", "es eb", anchor="middle"))
    f(G("a-mv", R(6, 60, 80, 34, "eans") + T(46, 82, "the why", "es eb", anchor="middle"), d=0.6, fx=20))
    f(G("a-mv", R(234, 60, 80, 34, "eans") + T(274, 82, "the use", "es eb", anchor="middle"), d=1.0, fx=-20))
    f(G("a-fi", PATH("M6,110 v8 h308 v-8", "ebrk") + T(160, 138, "CRISP-DM", "et eb eacc", anchor="middle"), d=1.5))
def w4_3(f):   # forward, then back
    xs = [30, 97, 165, 232, 298]
    for i, (x, t) in enumerate(zip(xs, ["BU", "DU", "prep", "model", "eval"])):
        f(C(x, 70, 23, "estopS"), T(x, 75, t, "es eb", anchor="middle"))
    f(G("a-go", C(30, 36, 7, "edotB"), d=0.3, tx=268, ty=0))
    f(G("a-fi", PATH("M300,92 Q165,170 30,92", "elnb") + f'<path d="M36,98 L30,92 L38,90" class="elnb"/>', d=1.3))
    f(T(165, 150, "evaluation sends you back: normal", "es eb ebad a-fi", d=1.5, anchor="middle"))

POINTS = {
 "s1": [(s1_0, "OLTP writes down each event the moment it happens."),
        (s1_1, "Thousands of small, fast jobs, and none may be lost."),
        (s1_2, "OLAP asks one big question that adds up many rows."),
        (s1_3, "Analysis runs on a separate copy, so the tills stay fast.")],
 "s2": [(s2_0, "Four properties turn a pile of data into a warehouse."),
        (s2_1, "Arrange data by the topic you study, not by the program that made it."),
        (s2_2, "One spelling, one unit, one format for everything."),
        (s2_3, "Keep every period with its date, so you can compare years."),
        (s2_4, "Add new rows; never change old ones.")],
 "s3": [(s3_0, "Copy, clean, store: in that order."),
        (s3_1, "Extract copies the data as it is. It fixes nothing."),
        (s3_2, "Every kind of problem gets its own written rule."),
        (s3_3, "Clean rows go in on a timetable."),
        (s3_4, "Write down every fix: it is the receipt for each number.")],
 "s4": [(s4_0, "Numbers in the middle, descriptions around them."),
        (s4_1, "A measure is a number you can add up."),
        (s4_2, "Dimensions are the 'by' in 'sales by month and state'."),
        (s4_3, "Decide first what one row means."),
        (s4_4, "The warehouse gives each row its own simple number."),
        (s4_5, "Star keeps each dimension flat; snowflake splits it into a chain.")],
 "s5": [(s5_0, "Picture the fact table as a block of totals."),
        (s5_1, "Roll-up adds small parts into a bigger one: Maharashtra's four districts make 2,985.87 lakh."),
        (s5_2, "Drill-down splits a total into its parts: the West's Q4 into October, November, December."),
        (s5_3, "Slice cuts one layer; dice cuts a small block."),
        (s5_4, "Pivot turns the table. The numbers do not change."),
        (s5_5, "Two SQL levers do all five moves.")],
 "s6": [(s6_0, "Tills feed the warehouse; head office looks down to the weak districts."),
        (s6_1, "Public data, already cleaned and lined up over time."),
        (s6_2, "Filing a return is a transaction; studying collections is analysis.")],
 "w1": [(w1_0, "Search a lot of data for a useful regularity."),
        (w1_1, "A pattern counts only if it is real, new, useful and clear."),
        (w1_2, "Name the question first; it tells you the task."),
        (w1_3, "Let tested evidence outweigh opinion.")],
 "w2": [(w2_0, "Look at the data before you model it."),
        (w2_1, "Picking the best of many tries makes weak results look strong."),
        (w2_2, "Computer scientists searched data on purpose, starting with shopping baskets."),
        (w2_3, "Firms agreed on one standard way to run a data mining project."),
        (w2_4, "Machine learning predicts; cause still needs an economist's care.")],
 "w3": [(w3_0, "Try many, report one: that is fishing."),
        (w3_1, "The more you try, the more lucky 'hits' you get."),
        (w3_2, "Write the plan first, or test on fresh data."),
        (w3_3, "Choose the model on one part; judge it only on the other.")],
 "w4": [(w4_0, "Each step makes the data smaller and the answer clearer."),
        (w4_1, "Six phases, from the question to daily use."),
        (w4_2, "CRISP-DM adds why we start and how the result is used."),
        (w4_3, "Going back a phase is normal, not failure.")],
}

CSS = r"""/*pts-css-start*/
.points li.ptv{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;padding:10px 0 12px;border-bottom:1px dashed var(--line)}
.points li.ptv:last-child{border-bottom:0}
.points .simply{margin-top:6px;font-size:.92rem;color:var(--ink-2);background:var(--sunk);border-radius:6px;padding:4px 9px;border-left:3px solid var(--accent)}
.points .simply span{font-weight:700;color:var(--accent);font-family:var(--f-display);margin-right:4px}
.pfig{margin:0;max-width:460px;border:1px solid var(--line);border-radius:10px;background:var(--paper);padding:4px;cursor:pointer;position:relative}
.pfig::after{content:"⟲ replay";position:absolute;right:6px;bottom:3px;font-size:.7rem;color:var(--ink-2);opacity:0;transition:opacity .2s}
.pfig:hover::after{opacity:1}
.pfig svg{width:100%;height:auto;display:block;font-family:var(--f-body);overflow:visible}
.pfig svg .et{font-size:15px;fill:var(--ink)} .pfig svg .es{font-size:12.5px;fill:var(--ink-2)}
.pfig svg .eb{font-weight:600;fill:var(--ink)} .pfig svg .em{font-family:var(--f-mono);font-size:11.5px}
.pfig svg .eacc{fill:var(--accent)} .pfig svg .ebad{fill:var(--bad)} .pfig svg .egood{fill:var(--good)}
.pfig svg .eloaf{fill:#f3e2c0;stroke:#b98a3c;stroke-width:1.5} .pfig svg .ebasket{fill:none;stroke:var(--ink-2);stroke-width:1.5;stroke-dasharray:5 3}
.pfig svg .epond{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1}
.pfig svg .ebeam{stroke:var(--ink);stroke-width:3}
.pfig svg rect.g3{fill:var(--good)}
@keyframes e-tilt{from{transform:rotate(0)}to{transform:rotate(9deg)}}
@keyframes e-rot{0%{transform:rotate(0)}100%{transform:rotate(90deg)}}
@keyframes e-growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.pfig .a-tilt{animation:e-tilt 1s ease var(--d,0s) both;transform-box:view-box;transform-origin:160px 44px}
.pfig .a-rot{animation:e-rot 1s ease var(--d,0s) both;transform-box:fill-box;transform-origin:center}
.pfig .a-grow-x{animation:e-growx .8s ease var(--d,0s) both;transform-box:fill-box;transform-origin:left}
.pfig:not(.play) *{animation-play-state:paused!important}
body.teaching .points .simply{font-size:1.05rem}
body.teaching .pfig{max-width:620px}
@media print{.pfig *{animation:none!important}}
/*pts-css-end*/"""

JS = r"""<script>/*pts-js-start*/
(function(){
  function restart(fig){ fig.classList.add("play"); if (!fig.getAnimations) return;
    fig.getAnimations({subtree:true}).forEach(function(a){ a.currentTime = 0; a.play(); }); }
  var figs = document.querySelectorAll(".pfig");
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches){ figs.forEach(function(f){ f.classList.add("play"); }); return; }
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function(es){ es.forEach(function(en){
    if (en.isIntersecting){ restart(en.target); io.unobserve(en.target); } }); }, {threshold:.5}) : null;
  figs.forEach(function(fig){
    if (io) io.observe(fig); else fig.classList.add("play");
    fig.addEventListener("click", function(){ restart(fig); });
    var li = fig.closest("li");
    // Teach mode reveals a point by adding "fresh-pt": play its picture from the start
    if (li && "MutationObserver" in window) new MutationObserver(function(){ if (li.classList.contains("fresh-pt")) restart(fig); }).observe(li, {attributes:true, attributeFilter:["class"]});
  });
})();
/*pts-js-end*/</script>"""

# copy the easy-block shape classes (.easy svg .x) and animation classes (.easy .a-x) to the key-point pictures
easy_css = re.search(r"/\*easy-css-start\*/(.*?)/\*easy-css-end\*/", s, re.S).group(1)
shared = []
for rule in re.findall(r"[^{}]+\{[^{}]*\}", re.sub(r"/\*.*?\*/", "", re.sub(r"@keyframes[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", easy_css), flags=re.S)):
    sel = rule.split("{")[0].strip()
    if sel.startswith(".easy svg .") or sel.startswith(".easy .a-") or sel.startswith(".easy svg ."):
        if sel in (".easy svg .et", ".easy svg .es", ".easy svg .eb", ".easy svg .em"): continue   # text sizes set above
        shared.append(rule.strip().replace(".easy svg", ".pfig svg").replace(".easy .a-", ".pfig .a-"))
CSS = CSS.replace("/*pts-css-end*/", "\n".join(shared) + "\n/*pts-css-end*/")

# ---------------------------------------------------------------- apply
s = re.sub(r"/\*pts-css-start\*/.*?/\*pts-css-end\*/", "", s, flags=re.S)
s = re.sub(r"\n?<script>/\*pts-js-start\*/.*?/\*pts-js-end\*/</script>", "", s, flags=re.S)
s = re.sub(r'<li class="ptv"><div class="ptxt">(.*?)<div class="simply">.*?</div></div><figure class="pfig".*?</figure></li>', r"<li>\1</li>", s, flags=re.S)

n = 0
for sid, pts in POINTS.items():
    a = s.index(f"<!--teach-start {sid}-->"); b = s.index(f"<!--teach-end {sid}-->", a)
    blk = s[a:b]
    o = blk.index('<ol class="points">') + len('<ol class="points">'); c = blk.index("</ol>", o)
    items = re.findall(r"<li>(.*?)</li>", blk[o:c], re.S)
    assert len(items) == len(pts), (sid, len(items), len(pts))
    new = ""
    for i, (txt, (fn, simply)) in enumerate(zip(items, pts)):
        f = F(f"p{sid}{i}"); fn(f)
        new += (f'<li class="ptv"><div class="ptxt">{txt}<div class="simply"><span>Simply put:</span>{simply}</div></div>'
                f'<figure class="pfig" title="Click to replay">{f.out()}</figure></li>')
        n += 1
    s = s[:a] + blk[:o] + new + blk[c:] + s[b:]

k = s.index("</style>"); s = s[:k] + CSS + s[k:]
k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
open(P, "w", encoding="utf-8").write(s)
print("key-point pictures:", n, "| KB:", len(s.encode()) // 1024)
