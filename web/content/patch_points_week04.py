"""Week 4: a small animated picture and a 'Simply put' line for every Monday key point (Stations 1-9).
The picture sits under its point; it plays when the point scrolls into view and again each time Teach mode
reveals the point. Click a picture to replay it.
Numbers are real NFHS-5 Phase 1 values from Tuesday's lab outputs; made-up examples say so in the picture.

Usage:  python web/content/patch_points_week04.py [page.html]   (default: web/week04_eda_dashboards.html)
Run after patch_easy_week04.py (it reuses that script's picture classes). Safe to re-run: only Monday points
(s1-s9) are rebuilt, so Tuesday and Wednesday additions on the same page are left alone."""
import os, re, sys, csv, json, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(HERE)
ROOT = os.path.dirname(WEB)
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WEB, "week04_eda_dashboards.html")
OUT = os.path.join(ROOT, "labs", "week04", "l1_eda_nfhs_dashboard", "outputs")
sys.path.insert(0, HERE)
from easy_svg import T, R, C, G, PATH

s = open(P, encoding="utf-8").read()
assert "/*easy4m-css-start*/" in s, "run patch_easy_week04.py first"

# ======================================================================== real data
KEY = json.load(open(os.path.join(ROOT, "labs", "week04", "web_steps.json"), encoding="utf-8"))["key"]
FIG = json.load(open(os.path.join(ROOT, "notes", "week04_img", "figures.json"), encoding="utf-8"))
DIST = list(csv.DictReader(open(os.path.join(OUT, "districts_wide_for_calc.csv"), encoding="utf-8")))
STATES = {r["state_short"]: r for r in csv.DictReader(open(os.path.join(OUT, "stunting_by_state.csv"), encoding="utf-8"))}
stunt = [float(r["stunted_pct"]) for r in DIST]
oop = sorted(float(r["oop_delivery_rs"]) for r in DIST if r["oop_delivery_rs"])
MINUS = "−"
def sg(v, nd=2): return (MINUS if v < 0 else "") + f"{abs(v):.{nd}f}"

def hist(vals, edges):
    c = [0] * (len(edges) - 1)
    for v in vals:
        for i in range(len(edges) - 1):
            if edges[i] <= v < edges[i + 1] or (i == len(edges) - 2 and v == edges[-1]):
                c[i] += 1; break
    return c

def quant(vals, q):      # linear interpolation, as pandas
    v = sorted(vals); pos = (len(v) - 1) * q; lo = int(pos); hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)

# ======================================================================== picture helpers (as Week 2)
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

def box(x, y, w, h, title, sub=None, cls="estep", tcls="es eb"):
    return R(x, y, w, h, cls) + T(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), title, tcls, anchor="middle") + \
           (T(x + w / 2, y + h / 2 + 13, sub, "es", anchor="middle") if sub else "")

def grid(x, y, cols, rows, cw, rh, cls="ecell"):
    return "".join(R(x + c * cw, y + r * rh, cw, rh, cls, rx=0) for r in range(rows) for c in range(cols))

def icon(kind, x, y):
    """A tiny chart, 80 x 28 (same as the s5 plain-words picture)."""
    o = R(x, y, 80, 28, "ebox", rx=3)
    if kind == "hist":
        for i, h in enumerate([6, 14, 20, 15, 8, 4]): o += R(x + 8 + i * 11, y + 25 - h, 10, h, "ebar", rx=0)
    elif kind == "bar":
        for i, w in enumerate([60, 46, 34, 22]): o += R(x + 8, y + 3 + i * 6, w, 4.5, "ebarHi" if i == 0 else "ebarGrey", rx=0)
    elif kind == "scatter":
        for px, py in [(12, 22), (20, 19), (28, 20), (34, 15), (44, 14), (52, 10), (60, 9), (68, 6)]: o += C(x + px, y + py, 2, "edot")
        o += f'<line x1="{x+8}" y1="{y+24}" x2="{x+72}" y2="{y+5}" class="elnreg"/>'
    elif kind == "line":
        o += f'<polyline points="{x+6},{y+21} {x+18},{y+18} {x+30},{y+20} {x+42},{y+13} {x+54},{y+15} {x+66},{y+6} {x+74},{y+9}" class="eline"/>'
    return o

# ======================================================================== s1 what EDA is for
def s1_0(f):   # look at the data before the model
    f(grid(10, 22, 4, 5, 24, 16, "erowb"), T(58, 122, "the data", "es eb", anchor="middle"))
    lens = C(28, 40, 13, "elens") + f'<line x1="37" y1="49" x2="48" y2="60" class="elensh"/>'
    f(G("a-go", lens, d=0.2, tx=48, ty=44))
    f.A(118, 62, 150, 62, d=1.2)
    f(G("a-pop", R(156, 30, 74, 62, "ebox") + "".join(R(162 + i * 11, 84 - h, 9, h, "ebar", rx=0) for i, h in enumerate([10, 24, 40, 30, 16, 8])), d=1.4))
    f(T(193, 110, "charts and", "es eb a-fi", d=1.5, anchor="middle"), T(193, 124, "summaries", "es eb a-fi", d=1.5, anchor="middle"))
    f(G("a-fi", R(246, 40, 66, 44, "erowd") + T(279, 67, "model", "es", anchor="middle") + T(279, 110, "later", "es eb ebad", anchor="middle"), d=2.0))
    f(T(160, 152, "look first, model later", "es eb eacc a-fi", d=2.4, anchor="middle"))
def s1_1(f):   # four aims
    aims = [("1 Understand", "know each column"), ("2 Check", "errors and gaps"),
            ("3 Find", "patterns, groups"), ("4 Ask", "new questions")]
    for i, (t, sub) in enumerate(aims):
        x, y = 6 + (i % 2) * 157, 6 + (i // 2) * 66
        f(G("a-pop", R(x, y, 151, 58, "ecount" if i != 3 else "eslip") + T(x + 12, y + 24, t, "et eb") + T(x + 12, y + 44, sub, "es"), d=0.2 + i * 0.45))
    f(T(160, 152, "surprises become questions", "es eacc a-fi", d=2.1, anchor="middle"))
def s1_2(f):   # the workflow chain
    names = ["Question", "Shape", "1 variable", "2 variables", "Groups", "Findings"]
    pos = [(8, 20), (114, 20), (220, 20), (220, 92), (114, 92), (8, 92)]
    for i, (n, (x, y)) in enumerate(zip(names, pos)):
        d = 0.2 + i * 0.4
        f(G("a-pop", R(x, y, 92, 34, "estep eglowS" if i in (0, 5) else "estep") + T(x + 46, y + 22, n, "es eb", anchor="middle"), d=d))
    f.A(101, 37, 113, 37, d=0.5); f.A(207, 37, 219, 37, d=0.9); f.A(266, 55, 266, 91, d=1.3)
    f.A(219, 109, 207, 109, d=1.7); f.A(113, 109, 101, 109, d=2.1)
    f(T(160, 150, "one step at a time, in this order", "es eacc a-fi", d=2.5, anchor="middle"))
def s1_3(f):   # hypothesis -> test -> result
    f(G("a-pop", R(6, 54, 104, 46, "eslip") + T(58, 74, "pattern seen", "es eb", anchor="middle") + T(58, 90, "= hypothesis", "es", anchor="middle"), d=0.2))
    for i, t in enumerate(["a model", "new data", "better design"]):
        y = 10 + i * 48
        f.A(112, 77, 140, y + 16, d=0.7 + i * 0.2)
        f(G("a-pop", box(144, y, 96, 32, t, None, "ebox"), d=0.8 + i * 0.2))
        f.A(242, y + 16, 256, 77, d=1.5)
    f(G("a-pop", R(258, 56, 56, 42, "eans") + T(286, 75, "result", "es eb", anchor="middle") + T(286, 92, "✓", "et eb egood", anchor="middle"), d=1.8))
    f(T(160, 156, "seen is not proven", "es eb ebad a-fi", d=2.2, anchor="middle"))

# ======================================================================== s2 distributions
X2 = lambda v: 20 + (v - 15) * 280 / 45
def bars(edges, cnt, base, hmax, cls="ebar", d0=0.2, step=0.06, grow=True):
    sc = hmax / max(cnt); o = []
    for i, c in enumerate(cnt):
        h = max(1.2, c * sc); x = X2(edges[i]) + 0.5; w = X2(edges[i + 1]) - X2(edges[i]) - 1
        o.append(G("a-grow", R(round(x, 1), round(base - h, 1), round(w, 1), round(h, 1), cls, rx=0), d=round(d0 + i * step, 2)) if grow else R(x, base - h, w, h, cls, rx=0))
    return "".join(o)
def s2_0(f):   # bins change the picture (real stunting)
    e1 = list(range(15, 66, 10)); e2 = [15 + 2.5 * i for i in range(19)]
    f(G("a-fo", bars(e1, hist(stunt, e1), 126, 96, d0=0.2, step=0.12) + T(300, 18, f"{len(e1)-1} wide bins", "es eb", anchor="end"), d=1.7))
    f(G("a-fi", bars(e2, hist(stunt, e2), 126, 96, d0=2.0, step=0.04) + T(300, 18, f"{len(e2)-1} narrow bins", "es eb eacc", anchor="end"), d=1.9))
    f(f'<line x1="16" y1="126" x2="304" y2="126" class="eaxis"/>')
    for v in (15, 30, 45, 60): f(T(X2(v), 140, str(v), "es", anchor="middle"))
    f(T(160, 156, "same 341 districts, stunting %", "es", anchor="middle"))
def s2_1(f):   # density curve and box plot
    e = list(range(15, 65, 5)); cnt = hist(stunt, e); sc = 70 / max(cnt)
    f(bars(e, cnt, 96, 70, cls="ebarFaint", grow=False))
    pts = [(X2(15), 96)] + [((X2(e[i]) + X2(e[i + 1])) / 2, 96 - c * sc) for i, c in enumerate(cnt)] + [(X2(62), 96)]
    dd = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts)):           # Catmull-Rom to Bezier: a smooth curve through the bar tops
        p0 = pts[max(i - 2, 0)]; p1 = pts[i - 1]; p2 = pts[i]; p3 = pts[min(i + 1, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6); c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        dd += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    f(PATH(dd, "edens a-draw", d=0.3), T(300, 18, "density curve", "es eb eacc a-fi", d=0.8, anchor="end"))
    f(f'<line x1="16" y1="96" x2="304" y2="96" class="eaxis"/>')
    q1, med, q3 = KEY["q1"], KEY["median"], KEY["q3"]; hi = q3 + 1.5 * KEY["iqr"]
    w_hi = max(v for v in stunt if v <= hi); outs = [v for v in stunt if v > hi]
    bx = (f'<line x1="{X2(min(stunt)):.1f}" y1="122" x2="{X2(q1):.1f}" y2="122" class="eaxis"/><line x1="{X2(q3):.1f}" y1="122" x2="{X2(w_hi):.1f}" y2="122" class="eaxis"/>'
          + R(round(X2(q1), 1), 112, round(X2(q3) - X2(q1), 1), 20, "ecount", rx=2) + f'<line x1="{X2(med):.1f}" y1="110" x2="{X2(med):.1f}" y2="134" class="emed"/>'
          + "".join(C(round(X2(v), 1), 122, 3.2, "edotB") for v in outs))
    f(G("a-fi", bx, d=1.6))
    f(T(160, 154, "box = middle half · red dots = beyond 1.5 × IQR", "es a-fi", d=2.0, anchor="middle"))
def s2_2(f):   # three shapes of skew
    f(T(8, 14, "blue line = median · red dotted = mean", "es"))
    shapes = [("negative", "mean < median", "M{x},100 C{a},98 {b},30 {c},30 C{e},30 {g},100 {h},100 Z", (66, 70, 40, 52), (58, 50)),
              ("≈ 0", "mean = median", "", None, (48, 48)),
              ("positive", "mean > median", "", None, (38, 46))]
    for i, (lab, sub, _, _, (md, mn)) in enumerate(shapes):
        x = 10 + i * 104; d = 0.2 + i * 0.5
        if i == 0:   p = f"M{x},100 C{x+41},98 {x+56},30 {x+68},30 C{x+78},30 {x+86},100 {x+96},100 Z"
        elif i == 1: p = f"M{x},100 C{x+30},100 {x+34},30 {x+48},30 C{x+62},30 {x+66},100 {x+96},100 Z"
        else:        p = f"M{x},100 C{x+10},100 {x+18},30 {x+28},30 C{x+40},30 {x+55},98 {x+96},100 Z"
        f(G("a-pop", PATH(p, "eshape"), d=d))
        md_x = x + (96 - md if i == 0 else md); mn_x = x + (96 - mn if i == 0 else mn)
        if i == 0: md_x, mn_x = x + 62, x + 52
        f(G("a-fi", f'<line x1="{md_x}" y1="26" x2="{md_x}" y2="104" class="emedl"/><line x1="{mn_x}" y1="26" x2="{mn_x}" y2="104" class="emeanl"/>', d=d + 0.4))
        f(T(x + 48, 122, lab, "es eb" + (" eacc" if i == 2 else ""), anchor="middle"), T(x + 48, 138, sub, "es", anchor="middle"))
    f(T(214 + 96, 154, "long right tail → mean above median", "es eb eacc a-fi", d=1.8, anchor="end"))
def s2_3(f):   # log scale spreads the crowded middle (real costs)
    sample = oop[::14]
    XR = lambda v: 20 + v / 20000 * 280
    XL = lambda v: 20 + (math.log10(v) - math.log10(500)) / (math.log10(20000) - math.log10(500)) * 280
    f(T(8, 16, "ordinary scale (Rs)", "es eb"), f'<line x1="16" y1="44" x2="304" y2="44" class="eaxis"/>')
    for v, t in ((0, "0"), (10000, "10k"), (20000, "20k")): f(T(XR(v), 58, t, "es", anchor="middle"))
    f(G("a-fi", T(8, 88, "log scale (Rs)", "es eb") + f'<line x1="16" y1="114" x2="304" y2="114" class="eaxis"/>'
        + "".join(T(round(XL(v), 1), 128, t, "es", anchor="middle") for v, t in ((500, "500"), (1000, "1k"), (2000, "2k"), (5000, "5k"), (10000, "10k"), (20000, "20k"))), d=1.0))
    for i, v in enumerate(sample):
        f(C(round(XR(v), 1), 36, 3, "edot a-fi", d=0.2))
        f(G("a-go", C(round(XR(v), 1), 36, 3, "edotA"), d=1.4 + i * 0.02, tx=round(XL(v) - XR(v), 1), ty=70))
    f(T(160, 152, "each step ×2 looks the same: 1k→2k = 5k→10k", "es eb eacc a-fi", d=2.4, anchor="middle"))

# ======================================================================== s3 relationships
def mini_axes(x, y, w, h): return f'<polyline points="{x},{y} {x},{y+h} {x+w},{y+h}" class="eaxis"/>'
def s3_0(f):   # line only when the dots follow one
    f(mini_axes(10, 12, 140, 104), mini_axes(170, 12, 140, 104))
    rows = sorted(DIST, key=lambda r: r["District"])[::16]
    for i, r in enumerate(rows):
        x = 10 + (float(r["women_school10_pct"]) - 10) * 140 / 80; y = 116 - (float(r["stunted_pct"]) - 15) * 104 / 45
        f(C(round(x, 1), round(y, 1), 2.6, "edot a-fi", d=round(0.2 + i * 0.02, 2)))
    a, sl = KEY["intercept"], KEY["slope"]
    f(PATH(f"M10,{116-(a+sl*10-15)*104/45:.1f} L150,{116-(a+sl*90-15)*104/45:.1f}", "elnreg a-draw", d=0.9))
    for i in range(15):
        u = i / 14; x = 172 + u * 136; y = 22 + 4 * 84 * (u - 0.5) ** 2
        f(C(round(x, 1), round(y, 1), 2.6, "edot a-fi", d=round(1.4 + i * 0.02, 2)))
    f(PATH("M170,72 L310,72", "elnreg a-draw", d=1.9))
    f(T(80, 136, "real districts: line fits ✓", "es eb egood a-fi", d=1.2, anchor="middle"), T(80, 152, "schooling vs stunting", "es", anchor="middle"))
    f(T(240, 136, "a curve: line misleads ✗", "es eb ebad a-fi", d=2.2, anchor="middle"), T(240, 152, "(made-up dots)", "es", anchor="middle"))
def s3_1(f):   # r = closeness to a straight line
    rnd = random.Random(7)
    for k, r in enumerate([-1, -0.5, 0, 0.5, 1]):
        cx = 160 + r * 130; inner = R(cx - 24, 8, 48, 50, "ebox", rx=3)
        for j in range(10):
            u = rnd.uniform(-1, 1); e = rnd.uniform(-1, 1)
            v = r * u + (1 - abs(r)) * e
            inner += C(round(cx + u * 18, 1), round(33 - max(-1.1, min(1.1, v)) * 19, 1), 1.9, "edot")
        f(G("a-pop", inner, d=0.2 + k * 0.2))
    f(f'<line x1="30" y1="120" x2="290" y2="120" class="eaxis"/>')
    for v, t in ((-1, MINUS + "1"), (0, "0"), (1, "+1")): f(f'<line x1="{160+v*130}" y1="116" x2="{160+v*130}" y2="124" class="eaxis"/>', T(160 + v * 130, 138, t, "es eb", anchor="middle"))
    f(T(6, 74, "tight, down", "es"), T(160, 74, "no line", "es", anchor="middle"), T(314, 74, "tight, up", "es", anchor="end"))
    ptr = PATH("M160,112 l-6,-10 h12 z", "eptr") + T(160, 96, f"NFHS: r = {sg(KEY['r'])}", "es eb eacc", anchor="middle")
    f(G("a-fi", G("a-go", ptr, d=1.6, tx=round(KEY["r"] * 130, 1), ty=0), d=1.3))
    f(T(160, 156, "how close to a line, not how steep or why", "es a-fi", d=2.4, anchor="middle"))
def s3_2(f):   # three traps
    x = 6   # confounder
    f(G("a-pop", box(x + 22, 10, 56, 24, "income", None, "eslip"), d=0.2))
    f(G("a-pop", box(x, 74, 48, 24, "phones", None, "ebox", "es") + box(x + 52, 74, 50, 24, "health", None, "ebox", "es"), d=0.4))
    f.A(x + 40, 35, x + 24, 72, d=0.6); f.A(x + 62, 35, x + 76, 72, d=0.6)
    x = 112  # reverse
    f(G("a-pop", box(x + 4, 30, 90, 24, "more police", None, "ebox") + box(x + 4, 76, 90, 24, "more crime", None, "ebox"), d=1.0))
    f.A(x + 49, 75, x + 49, 56, d=1.3, cls="elnbad")
    x = 220  # ecological
    f(G("a-pop", C(x + 48, 60, 30, "ering") + T(x + 48, 18, "district avg", "es eb", anchor="middle"), d=1.7))
    rnd = random.Random(3)
    for j in range(9):
        f(C(round(x + 48 + rnd.uniform(-22, 22), 1), round(60 + rnd.uniform(-16, 18), 1), 3, ["edotG", "edotB", "edot"][j % 3] + " a-fi", d=1.9))
    for i, (a, b) in enumerate([("confounder", "a third cause"), ("reverse", "Y drives X"), ("ecological", "avg ≠ person")]):
        f(T(57 + i * 107, 124, a, "es eb", anchor="middle"), T(57 + i * 107, 140, b, "es", anchor="middle"))
    f(T(160, 157, "each can make a link that is not a cause", "es eacc a-fi", d=2.3, anchor="middle"))
def s3_3(f):   # Anscombe's quartet
    xs = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
    Y = [[8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68],
         [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74],
         [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73],
         [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]]
    X4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
    for k in range(4):
        x0 = 8 + k * 78; xx = X4 if k == 3 else xs
        px = lambda v: x0 + (v - 3) * 70 / 17; py = lambda v: 100 - (v - 2) * 84 / 12
        f(mini_axes(x0, 14, 70, 86))
        for j, (a, b) in enumerate(zip(xx, Y[k])): f(C(round(px(a), 1), round(py(b), 1), 2.4, "edot a-fi", d=round(0.2 + k * 0.3 + j * 0.02, 2)))
        f(PATH(f"M{px(3):.1f},{py(4.5):.1f} L{px(20):.1f},{py(13):.1f}", "elnreg a-draw", d=1.6))
        f(T(x0 + 35, 116, ["I", "II", "III", "IV"][k], "es eb", anchor="middle"))
    st = FIG["anscombe"][0]
    f(T(160, 136, f"all four: mean y {st['mean of y']}, r = {st['correlation r']}, same line", "es eb a-fi", d=2.0, anchor="middle"))
    f(T(160, 154, "so always plot", "es eb eacc a-fi", d=2.4, anchor="middle"))

# ======================================================================== s4 groups and Simpson
def s4_0(f):   # box plots on one axis, sorted, with n
    XB = lambda v: 116 + (v - 15) * 192 / 45
    for i, stt in enumerate(["Bihar", "Gujarat", "Maharashtra", "Kerala"]):
        vals = [float(r["stunted_pct"]) for r in DIST if r["State"] == stt]
        q1, md, q3 = quant(vals, .25), quant(vals, .5), quant(vals, .75)
        y = 14 + i * 26
        o = (f'<line x1="{XB(min(vals)):.1f}" y1="{y+8}" x2="{XB(max(vals)):.1f}" y2="{y+8}" class="eaxis"/>'
             + R(round(XB(q1), 1), y, round(XB(q3) - XB(q1), 1), 16, "ecount", rx=2) + f'<line x1="{XB(md):.1f}" y1="{y-1}" x2="{XB(md):.1f}" y2="{y+17}" class="emed"/>')
        f(T(110, y + 12, f"{stt} ({len(vals)})", "es", anchor="end"), G("a-fi", o, d=0.3 + i * 0.3))
    f(f'<line x1="116" y1="122" x2="310" y2="122" class="eaxis"/>')
    for v in (20, 30, 40, 50, 60): f(T(XB(v), 136, str(v), "es", anchor="middle"))
    f(T(160, 154, "one axis · sorted by median · (n districts)", "es eb eacc a-fi", d=1.6, anchor="middle"))
def s4_1(f):   # the total flips inside every group (fictional)
    rows = {(r["state"], r["group"]): r["wage"] for r in FIG["simpson"]["rows"]}; ov = FIG["simpson"]["overall"]
    data = [("All workers", ov["State A"], ov["State B"]), ("No degree", rows[("State A", "No degree")], rows[("State B", "No degree")]),
            ("Graduate", rows[("State A", "Graduate")], rows[("State B", "Graduate")])]
    for i, (lab, a, b) in enumerate(data):
        y = 14 + i * 44; d = 0.2 + i * 0.6
        o = T(8, y, lab, "es eb")
        for j, (v, cls, n) in enumerate([(a, "ebarA", "A"), (b, "ebarF", "B")]):
            yy = y + 6 + j * 14
            o += T(30, yy + 10, n, "es eb", anchor="end") + R(34, yy, round(v * 0.15, 1), 11, cls, rx=1) + T(38 + v * 0.15, yy + 10, f"{v:,.0f}", "es")
        win = "B" if b > a else "A"
        o += T(314, y + 22, f"{win} higher", "es eb " + ("ebad" if i == 0 else "egood"), anchor="end")
        f(G("a-fi", o, d=d))
    f(T(160, 154, "made-up wages: the total flips in every group", "es eb eacc a-fi", d=1.8, anchor="middle"))
def s4_2(f):   # composition: who works there
    f(R(8, 6, 10, 10, "ebarG", rx=0), T(22, 15, "no degree", "es"), R(100, 6, 10, 10, "ebarP", rx=0), T(114, 15, "graduate", "es"))
    for i, (n, grads, avg) in enumerate([("State A", 2, FIG["simpson"]["overall"]["State A"]), ("State B", 7, FIG["simpson"]["overall"]["State B"])]):
        y = 46 + i * 50
        f(T(8, y + 5, n, "es eb"))
        for j in range(10):
            g = j >= 10 - grads
            f(G("a-pop", C(76 + j * 17, y, 7, "ebarP" if g else "ebarG"), d=round(0.2 + i * 0.6 + j * 0.04, 2)))
        f(G("a-pop", T(312, y + 5, f"avg Rs {avg:.0f}", "es eb", anchor="end"), d=1.6 + i * 0.2))
    f(T(160, 130, "each dot = 100 workers (made-up)", "es", anchor="middle"))
    f(T(160, 152, "more graduates → higher average", "es eb eacc a-fi", d=2.2, anchor="middle"))
def s4_3(f):   # the pattern within states (real)
    f(f'<line x1="40" y1="34" x2="290" y2="34" class="eaxis"/>', T(36, 38, "0", "es", anchor="end"))
    for i, (lab, v) in enumerate([("all 341 districts", KEY["r"]), ("within states", KEY["r_within"])]):
        x = 80 + i * 120; h = -v * 150
        f(T(x + 30, 22, lab, "es eb", anchor="middle"))
        f(G("a-growd", R(x, 34, 60, round(h, 1), "ebarA" if i == 0 else "ebarF", rx=2), d=0.3 + i * 0.5))
        f(T(x + 30, 34 + h + 16, f"r = {sg(v)}", "es eb a-fi", d=0.8 + i * 0.5, anchor="middle"))
    f(T(160, 150, "still negative inside states, but weaker", "es eb eacc a-fi", d=1.8, anchor="middle"))

# ======================================================================== s5 chart choice
def s5_0(f):   # question first
    f(G("a-pop", R(8, 44, 124, 52, "eslip") + T(70, 66, "Does A go", "es eb", anchor="middle") + T(70, 82, "with B?", "es eb", anchor="middle"), d=0.2))
    f.A(134, 70, 176, 70, d=0.7)
    for i, k in enumerate(["hist", "scatter", "line"]):
        y = 14 + i * 40
        f(G("a-fi", icon(k, 186, y), d=0.9))
        if k != "scatter": f(G("a-dim", R(186, y, 80, 28, "ehide", rx=3), d=1.5))
    f(G("a-pop", R(182, 50, 88, 36, "eframe", rx=4), d=1.5), T(276, 72, "scatter", "es eb a-fi", d=1.6))
    f(T(160, 154, "the question picks the chart", "es eb eacc a-fi", d=1.9, anchor="middle"))
def s5_1(f):   # four common questions
    cells = [("Spread?", "hist", "histogram"), ("Compare groups?", "bar", "sorted bar"),
             ("Two variables?", "scatter", "scatter"), ("Over time?", "line", "line")]
    for i, (q, k, n) in enumerate(cells):
        x, y = 6 + (i % 2) * 158, 6 + (i // 2) * 66
        f(G("a-pop", R(x, y, 150, 60, "ebox") + T(x + 8, y + 18, q, "es eb") + f'<g transform="translate({x+6},{y+28}) scale(.75)">' + icon(k, 0, 0) + "</g>"
            + T(x + 72, y + 46, n, "es eb eacc"), d=0.2 + i * 0.4))
    f(T(160, 152, "four questions, four charts", "es a-fi", d=1.9, anchor="middle"))
def pie_slice(cx, cy, r, a0, a1, cls):
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1); big = 1 if a1 - a0 > 180 else 0
    return f'<path d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{r},{r} 0 {big} 1 {x1:.1f},{y1:.1f} Z" class="{cls}"/>'
def s5_2(f):   # parts of a whole, exact values
    f(T(80, 16, "shares of a whole", "es eb", anchor="middle"))
    for i, (w, c, t) in enumerate([(70, "ebarA", "50%"), (42, "ebarF", "30%"), (28, "ebarP", "20%")]):
        x = 10 + [0, 70, 112][i]
        f(G("a-grow-x", R(x, 26, w, 22, c, rx=0), d=0.2 + i * 0.2), T(x + w / 2, 41, t, "es eb a-fi", d=0.5 + i * 0.2, anchor="middle"))
    f(G("a-pop", pie_slice(80, 96, 30, -90, 90, "ebarA") + pie_slice(80, 96, 30, 90, 198, "ebarF") + pie_slice(80, 96, 30, 198, 270, "ebarP"), d=1.0))
    f(T(80, 144, "stacked bar, or a pie", "es", anchor="middle"), T(80, 158, "with only 2–4 slices", "es", anchor="middle"))
    f(T(250, 16, "exact values", "es eb", anchor="middle"))
    tbl = R(190, 26, 120, 22, "ehdr", rx=0) + T(196, 41, "state", "es eb") + T(304, 41, "median %", "es eb", anchor="end")
    for i, stt in enumerate(["Bihar", "Gujarat", "Kerala"]):
        y = 48 + i * 22
        tbl += R(190, y, 120, 22, "erowb", rx=0) + T(196, y + 15, stt, "es") + T(304, y + 15, STATES[stt]["median"], "es eb", anchor="end")
    f(G("a-fi", tbl, d=1.6), T(250, 144, "a table, when exact", "es a-fi", d=1.9, anchor="middle"), T(250, 158, "numbers matter", "es a-fi", d=1.9, anchor="middle"))

# ======================================================================== s6 misleading charts
def s6_0(f):   # truncated vs from zero (real means)
    tr = FIG["trunc"]; bi, ke, b0 = tr["states"]["Bihar"], tr["states"]["Kerala"], tr["base"]
    base, top = 116, 22
    for p, (x0, lo, lab) in enumerate([(14, b0, f"axis from {b0}"), (174, 0, "axis from 0")]):
        f(f'<polyline points="{x0},{top-4} {x0},{base} {x0+132},{base}" class="eaxis"/>', T(x0 + 66, 12, lab, "es eb", anchor="middle"))
        k = (base - top) / (45 - lo)
        for j, (v, n) in enumerate([(bi, "Bihar"), (ke, "Kerala")]):
            h = (v - lo) * k; x = x0 + 16 + j * 60
            f(G("a-grow", R(round(x, 1), round(base - h, 1), 44, round(h, 1), "ebarA" if j == 0 else "ebarGrey", rx=1), d=0.2 + p * 1.2 + j * 0.2))
            f(T(x + 22, base + 14, n, "es", anchor="middle"))
    f(T(80, 152, f"looks {tr['drawn_ratio']}×", "et eb ebad a-pop", d=0.9, anchor="middle"), T(240, 152, f"really {tr['true_ratio']}×", "et eb egood a-pop", d=2.1, anchor="middle"))
def s6_1(f):   # dual axes (made-up lines)
    f(T(135, 12, "(made-up lines)", "es", anchor="middle"))
    f(f'<polyline points="40,16 40,112 230,112 230,16" class="eaxis"/>')
    f(T(36, 20, "A", "es eb eacc", anchor="end"), T(234, 20, "B", "es eb epk"))
    f(f'<polyline points="40,96 78,88 116,80 154,70 192,62 230,54" class="eline"/>')
    lineB = f'<polyline points="40,104 78,100 116,92 154,84 192,72 230,60" class="elineB"/>'
    f(G("a-go", lineB, d=1.0, ty=-36))
    f(G("a-fi", lines(240, 84, ["right axis", "rescaled"], "es eb epk", anchor="start"), d=1.0))
    f(G("a-pop", C(78, 66, 8, "eringB"), d=1.8))
    f(T(160, 136, "move one axis → the lines cross anywhere", "es eb ebad a-fi", d=1.6, anchor="middle"))
    f(T(160, 154, "fix: two panels, or index both to 100", "es eb egood a-fi", d=2.2, anchor="middle"))
def s6_2(f):   # 3-D pie vs sorted bar (made-up shares)
    cx, cy, rx, ry, dep = 78, 58, 66, 28, 16
    p = lambda a, dy=0: (cx + rx * math.cos(math.radians(a)), cy + dy + ry * math.sin(math.radians(a)))
    sl = [("A", 28, 129.6, 230.4, "ebarA"), ("B", 26, 230.4, 324, "ebarF"), ("C", 24, 324, 410.4, "ebarP"), ("D", 22, 50.4, 129.6, "ebarBad")]
    (x0, y0), (x1, y1) = p(0), p(180)
    side = f'<path d="M{x0:.1f},{y0:.1f} A{rx},{ry} 0 0 1 {x1:.1f},{y1:.1f} L{x1:.1f},{y1+dep:.1f} A{rx},{ry} 0 0 0 {x0:.1f},{y0+dep:.1f} Z" class="eside"/>'
    (a0x, a0y), (a1x, a1y) = p(50.4), p(129.6)
    side += f'<path d="M{a0x:.1f},{a0y:.1f} A{rx},{ry} 0 0 1 {a1x:.1f},{a1y:.1f} L{a1x:.1f},{a1y+dep:.1f} A{rx},{ry} 0 0 0 {a0x:.1f},{a0y+dep:.1f} Z" class="esideB"/>'
    pie = side
    for n, v, a, b, c in sl:
        (ax, ay), (bx, by) = p(a), p(b)
        pie += f'<path d="M{cx},{cy} L{ax:.1f},{ay:.1f} A{rx},{ry} 0 {1 if b-a>180 else 0} 1 {bx:.1f},{by:.1f} Z" class="{c}"/>'
        m = math.radians((a + b) / 2); pie += T(round(cx + rx * 0.6 * math.cos(m), 1), round(cy + ry * 0.6 * math.sin(m) + 4, 1), n, "es eb", anchor="middle")
    f(G("a-pop", pie, d=0.2), T(78, 12, "3-D pie", "es eb", anchor="middle"))
    f(T(250, 12, "sorted bar", "es eb", anchor="middle"))
    for i, (n, v, a, b, c) in enumerate(sorted(sl, key=lambda t: -t[1])):
        y = 22 + i * 22
        f(T(180, y + 12, n, "es eb", anchor="end"), G("a-grow-x", R(184, y, v * 3.6, 15, c, rx=1), d=1.0 + i * 0.15), T(188 + v * 3.6, y + 12, f"{v}%", "es", d=1.2 + i * 0.15))
    f(T(160, 130, "front slice D looks biggest, but is the smallest", "es eb ebad a-fi", d=1.8, anchor="middle"))
    f(T(160, 150, "(made-up shares)", "es", anchor="middle"))
def s6_3(f):   # other tricks
    # cherry-picked window
    pts = [(8, 30), (16, 36), (24, 34), (32, 46), (40, 50), (48, 58), (56, 66), (64, 76), (72, 70), (80, 64), (88, 58), (96, 52)]
    f(f'<polyline points="{" ".join(f"{x+4},{y}" for x, y in pts)}" class="eline"/>')
    f(G("a-fi", R(74, 20, 32, 74, "ehl", rx=2) + f'<polyline points="{" ".join(f"{x+4},{y}" for x, y in pts[-4:])}" class="elnreg"/>', d=0.5))
    f(T(90, 106, "only this shown", "es eb ebad a-fi", d=0.8, anchor="middle"))
    # missing units
    f(G("a-pop", T(160, 66, "45", "ebign", anchor="middle") + T(184, 52, "?", "et eb ebad"), d=1.1))
    f(T(160, 90, "% ? Rs ? lakh ?", "es a-fi", d=1.3, anchor="middle"))
    # bubbles by radius
    f(G("a-pop", C(236, 64, 10, "ebarA"), d=1.6), G("a-pop", C(280, 56, 20, "ebarA"), d=1.8))
    f(T(236, 92, "1", "es eb", anchor="middle"), T(280, 92, "2", "es eb", anchor="middle"))
    f(T(258, 106, "radius ×2 → area ×4", "es eb ebad a-fi", d=2.0, anchor="middle"))
    for i, (a, b) in enumerate([("cherry-picked", "time window"), ("missing", "units"), ("bubbles sized", "by radius")]):
        f(T(55 + i * 105, 128, a, "es eb", anchor="middle"), T(55 + i * 105, 144, b, "es", anchor="middle"))

# ======================================================================== s7 dashboards
def s7_0(f):   # the title is the decision
    f(R(8, 8, 304, 108, "ebox ebig", rx=6))
    f(G("a-pop", R(14, 14, 292, 26, "ehla", rx=3) + T(22, 32, "Where should a nutrition drive start?", "es eb eacc"), d=0.2))
    sketch = "".join(R(14 + i * 74, 46, 68, 22, "ehdr", rx=3) for i in range(4)) + R(14, 74, 170, 36, "ehdr", rx=3) + R(190, 74, 116, 36, "ehdr", rx=3)
    f(G("a-fi", sketch, d=0.8))
    f.A(160, 118, 160, 134, d=1.3)
    f(T(160, 152, "one question → one decision", "es eb eacc a-fi", d=1.4, anchor="middle"))
def s7_1(f):   # KPI tiles (real)
    kp = [(str(KEY["n_dist"]), ["districts", "(Phase 1)"], "ecount"), (f"{KEY['median']}%", ["median", "stunting"], "ecount"),
          (str(KEY["n40"]), ["districts", "at 40%+"], "ewarnF"), (sg(KEY["r"]), ["r, school", "& stunting"], "ecount")]
    for i, (v, lb, c) in enumerate(kp):
        x = 6 + i * 78
        f(G("a-pop", R(x, 20, 74, 96, c, rx=5) + T(x + 37, 54, v, "ebign2" + (" ebad" if c == "ewarnF" else ""), anchor="middle")
            + lines(x + 37, 80, lb), d=0.2 + i * 0.3))
    f(T(160, 148, "big numbers first · red only where to act", "es eb eacc a-fi", d=1.6, anchor="middle"))
def s7_2(f):   # reading order
    boxes = [(10, 8, 300, 28, "KPI tiles"), (10, 44, 180, 76, "main comparison"), (198, 44, 112, 36, "detail"), (198, 86, 112, 34, "table")]
    for i, (x, y, w, h, n) in enumerate(boxes):
        f(G("a-fi", R(x, y, w, h, "ehdr", rx=4) + T(x + w / 2 + 10, y + h - 7, n, "es eb", anchor="middle"), d=0.1))
        f(G("a-pop", C(x + 10, y + 10, 8, "ebadge") + T(x + 10, y + 14, str(i + 1), "es eb ewhite", anchor="middle"), d=0.5 + i * 0.4))
    f(PATH("M30,15 L290,15 L40,54 L220,54 L220,98", "eeye a-draw", d=0.5))
    f(T(160, 146, "top left first, then across and down", "es eb eacc a-fi", d=2.2, anchor="middle"))
def s7_3(f):   # colour for meaning (real medians)
    picks = ["Bihar", "Meghalaya", "Gujarat", "Assam", "Kerala"]
    for i, stt in enumerate(picks):
        v = float(STATES[stt]["median"]); y = 8 + i * 20; w = v * 4.6; hi = v >= 40
        f(T(80, y + 12, stt, "es" + (" eb" if hi else ""), anchor="end"))
        f(R(84, y, round(w, 1), 14, "ebarHi" if hi else "ebarGrey", rx=1))
        f(G("a-fo", R(84, y, round(w, 1), 14, f"ej{i}", rx=1), d=1.0 + i * 0.05))
        f(T(88 + w, y + 11, str(v), "es"))
    f(T(160, 126, "Source: NFHS-5, Phase 1 districts", "es a-fi", d=1.6, anchor="middle"))
    f(T(160, 148, "grey for context, one colour for the point", "es eb eacc a-fi", d=1.9, anchor="middle"))

# ======================================================================== s8 storytelling
def s8_0(f):   # who, what, how
    cards = [("Who?", ["state nutrition", "mission"]), ("Do what?", ["pick districts", "for the drive"]), ("How?", ["one slide in", "a meeting"])]
    for i, (q, a) in enumerate(cards):
        x = 6 + i * 104
        f(G("a-pop", R(x, 14, 98, 96, "eslip") + T(x + 49, 38, q, "et eb", anchor="middle") + lines(x + 49, 64, a), d=0.2 + i * 0.4))
    f(T(160, 144, "know them before you draw", "es eb eacc a-fi", d=1.6, anchor="middle"))
def s8_1(f):   # many facts → one big idea
    chips = [("skew 0.21", 8, 8), ("r = " + sg(KEY["r"]), 112, 14), ("Bihar 27", 220, 6), ("IQR 11.3", 30, 46), ("80 districts", 150, 50), ("Kerala low", 238, 42)]
    for i, (t, x, y) in enumerate(chips):
        w = len(t) * 7 + 14
        f(G("a-fo", G("a-go", R(x, y, w, 24, "echip cA") + T(x + w / 2, y + 16, t, "es", anchor="middle"), d=0.6 + i * 0.08, tx=160 - (x + w / 2), ty=110 - y), d=1.4))
    f(G("a-pop", R(6, 92, 308, 52, "eans") + T(160, 113, "Start the drive in Bihar: 27 of the", "es eb", anchor="middle")
        + T(160, 131, f"{KEY['n40']} worst districts are there.", "es eb", anchor="middle"), d=1.6))
    f(T(160, 158, "one sentence, with a point of view", "es eacc a-fi", d=2.0, anchor="middle"))
def s8_2(f):   # declutter
    v = [27, 11, 9, 7]
    c = R(6, 8, 140, 112, "ejunkbox", rx=0)
    for k in range(5): c += f'<line x1="{20+k*28}" y1="14" x2="{20+k*28}" y2="104" class="egrid"/>'
    for i, n in enumerate(v): c += R(20, 18 + i * 22, n * 3.4, 14, f"ej{i}", rx=0)
    c += R(110, 14, 32, 40, "ebox", rx=0) + "".join(R(114, 18 + i * 9, 6, 6, f"ej{i}", rx=0) for i in range(4))
    f(c, T(76, 140, "before", "es eb ebad", anchor="middle"))
    f.A(150, 64, 170, 64, d=0.6)
    names = ["Bihar", "Gujarat", "Assam", "Karnataka"]
    for i, n in enumerate(v):
        y = 18 + i * 22
        f(G("a-fi", T(226, y + 11, names[i], "es" + (" eb" if i == 0 else ""), anchor="end"), d=0.8))
        f(G("a-grow-x", R(230, y, n * 2.2, 14, "ebarHi" if i == 0 else "ebarGrey", rx=1), d=0.9 + i * 0.1))
        f(T(234 + n * 2.2, y + 11, str(n), "es a-fi", d=1.2))
    f(T(250, 140, "after", "es eb egood a-fi", d=1.2, anchor="middle"))
    f(T(160, 157, "remove junk · label directly · one highlight", "es eacc a-fi", d=1.6, anchor="middle"))
def s8_3(f):   # the so-what title
    f(T(10, 18, "Stunting by state, NFHS-5", "es"), PATH("M8,14 L172,14", "elnbad a-draw", d=0.5))
    f(T(186, 18, "only the topic", "es ebad a-fi", d=0.7))
    f(G("a-fi", T(10, 42, "Bihar has 27 of the 80 districts with", "es eb eacc") + T(10, 58, "40%+ stunting: start the drive there", "es eb eacc"), d=1.0))
    for i, (n, w) in enumerate([("Bihar", 27), ("Gujarat", 11), ("Assam", 9)]):
        y = 70 + i * 16
        f(T(62, y + 10, n, "es" + (" eb" if i == 0 else ""), anchor="end"), R(66, y, w * 6, 12, "ebarHi" if i == 0 else "ebarGrey", rx=1), T(70 + w * 6, y + 10, str(w), "es"))
    f(G("a-fi", R(8, 124, 304, 26, "eans") + T(160, 141, "limit: Phase 1 states only; a count, not a cause", "es eb", anchor="middle"), d=1.8))

# ======================================================================== s9 exit ticket
def s9_0(f):   # five ideas checked
    for i, t in enumerate(["skew: mean vs median", "correlation is not cause", "Simpson's paradox", "bar axes start at 0", "one dashboard, one decision"]):
        y = 10 + i * 24
        f(R(14, y, 18, 18, "ebox", rx=3), T(42, y + 14, t, "es"))
        f(T(23, y + 15, "✓", "et eb egood a-pop", d=0.3 + i * 0.3, anchor="middle"))
    f(T(160, 150, "five quick questions", "es eb eacc a-fi", d=1.9, anchor="middle"))
def s9_1(f):   # check seaborn tonight
    f(R(60, 14, 200, 96, "ebox ebig", rx=6), PATH("M40,118 L280,118 L268,110 L52,110 Z", "eside"))
    f(T(76, 44, ">>> import seaborn", "es em"))
    f(T(76, 70, "✓ no error: ready", "es eb egood a-fi", d=0.8))
    f(G("a-pop", R(196, 76, 56, 24, "eslip") + T(224, 92, "Lab L1", "es eb", anchor="middle"), d=1.2))
    f(T(160, 146, "check tonight, not in the lab", "es eb eacc a-fi", d=1.6, anchor="middle"))

# ======================================================================== the 'Simply put' lines
POINTS = {
 "s1": [(s1_0, "Look at the data with pictures and simple numbers before any model."),
        (s1_1, "Know each column, spot errors, see patterns, write new questions."),
        (s1_2, "Go from the question to the shape of the data, then one variable, two, groups, and findings."),
        (s1_3, "What you see is a guess to test, not a proven fact.")],
 "s2": [(s2_0, "Count how many values fall in each range; change the ranges and the shape can change."),
        (s2_1, "A density curve smooths the bars; a box plot shows the middle half and the unusual points."),
        (s2_2, "A long tail to the right pulls the mean above the median."),
        (s2_3, "On a log scale each step multiplies, so the crowded middle spreads out.")],
 "s3": [(s3_0, "One dot per district; draw a straight line only if the dots follow one."),
        (s3_1, "r tells how tightly the dots hug a straight line; it does not tell how steep, or why."),
        (s3_2, "A third factor, a reversed arrow or averages can create a link that is not a cause."),
        (s3_3, "Same summary numbers, very different pictures: always plot the data.")],
 "s4": [(s4_0, "Put the groups side by side on one scale, sorted, with how many are in each."),
        (s4_1, "The winner overall can lose in every group."),
        (s4_2, "B has more graduates, and graduates earn more, so B's average is higher."),
        (s4_3, "Check the pattern inside groups too; here it holds, but weaker.")],
 "s5": [(s5_0, "Decide what you want to know first; the chart follows."),
        (s5_1, "Spread: histogram. Compare: sorted bar. Two variables: scatter. Time: line."),
        (s5_2, "Shares: a stacked bar or a small pie. Exact numbers: a table.")],
 "s6": [(s6_0, "Bars must start at 0, or the picture lies about the size."),
        (s6_1, "With two y-axes, the author can make the lines cross anywhere."),
        (s6_2, "3-D and pies distort sizes; a sorted bar is easier to read."),
        (s6_3, "Check the time window, the units, and how bubble sizes are drawn.")],
 "s7": [(s7_0, "Write the decision question as the title."),
        (s7_1, "Lead with a few big numbers; colour red only what needs action."),
        (s7_2, "Put things where the eye looks first, in order of importance."),
        (s7_3, "Grey for context, one colour for the point, and always give the source.")],
 "s8": [(s8_0, "Know your audience, what they must do, and how they will see it."),
        (s8_1, "Say the main message in one sentence that takes a side."),
        (s8_2, "Remove what does not help, and make the eye go to one thing."),
        (s8_3, "The title says what the chart means and what to do; then state the limits.")],
 "s9": [(s9_0, "Five quick questions on today's big ideas."),
        (s9_1, "Check tonight that your laptop runs seaborn.")],
}

# ======================================================================== CSS and JS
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
.pfig:not(.play) *{animation-play-state:paused!important}
body.teaching .points .simply{font-size:1.05rem}
body.teaching .pfig{max-width:620px}
@media print{.pfig *{animation:none!important}}
/*pts-css-end*/"""

CSS4 = r"""/*pts4m-css-start*/
.pfig svg .elens{fill:rgba(255,255,255,.35);stroke:var(--ink);stroke-width:2.5} .pfig svg .elensh{stroke:var(--ink);stroke-width:4;stroke-linecap:round}
.pfig svg .ebarFaint{fill:var(--sunk);stroke:var(--line);stroke-width:1}
.pfig svg .edens{fill:none;stroke:var(--accent);stroke-width:2.5}
.pfig svg .eshape{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5}
.pfig svg .edotA{fill:var(--accent)}
.pfig svg .eptr{fill:var(--accent)}
.pfig svg .ering{fill:none;stroke:var(--ink-2);stroke-width:1.4;stroke-dasharray:4 3}
.pfig svg .eringB{fill:none;stroke:var(--bad);stroke-width:2.2}
.pfig svg .ehide{fill:var(--paper);opacity:.85}
.pfig svg .elineB{fill:none;stroke:var(--pk);stroke-width:2;stroke-linejoin:round}
.pfig svg .epk{fill:var(--pk)}
.pfig svg .eside{fill:var(--line);stroke:var(--ink-2);stroke-width:1}
.pfig svg .esideB{fill:var(--bad);opacity:.55}
.pfig svg .ebarBad{fill:var(--bad-soft);stroke:var(--bad);stroke-width:1.2}
.pfig svg .eeye{fill:none;stroke:var(--bad);stroke-width:2;stroke-dasharray:6 4}
.pfig svg .eglowS{fill:var(--mark)}
.pfig svg .ebign2{font-size:18px;font-weight:700;fill:var(--ink);font-family:var(--f-display)} .pfig svg .ebign2.ebad{fill:var(--bad)}
@keyframes e-growd{from{transform:scaleY(0)}to{transform:scaleY(1)}}
.pfig .a-growd{animation:e-growd .7s ease var(--d,0s) both;transform-box:fill-box;transform-origin:top}
.pfig .a-dim{animation:e-fi .5s ease var(--d,0s) both}
/*pts4m-css-end*/"""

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

# copy the plain-words shape classes (.easy svg .x) and animation classes (.easy .a-x) to the key-point pictures
src = "".join(m for m in re.findall(r"/\*easy-css-start\*/(.*?)/\*easy-css-end\*/", s, re.S)) + \
      "".join(re.findall(r"/\*easy4m-css-start\*/(.*?)/\*easy4m-css-end\*/", s, re.S))
shared = []
for rule in re.findall(r"[^{}]+\{[^{}]*\}", re.sub(r"/\*.*?\*/", "", re.sub(r"@keyframes[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", src), flags=re.S)):
    sel = rule.split("{")[0].strip()
    if sel.startswith(".easy svg .") or sel.startswith(".easy .a-"):
        if sel in (".easy svg .et", ".easy svg .es", ".easy svg .eb", ".easy svg .em"): continue   # text sizes set above
        shared.append(rule.strip().replace(".easy svg", ".pfig svg").replace(".easy .a-", ".pfig .a-"))
CSS4 = CSS4.replace("/*pts4m-css-start*/", "/*pts4m-css-start*/\n" + "\n".join(shared))

# ---------------------------------------------------------------- apply
MON = list(POINTS)
s = re.sub(r"/\*pts4m-css-start\*/.*?/\*pts4m-css-end\*/", "", s, flags=re.S)
# the generic point-picture CSS/JS is shared with other days: keep one copy (ours if none is there)
if "/*pts-css-start*/" not in s:
    k = s.index("</style>"); s = s[:k] + CSS + s[k:]
while s.count("/*pts-css-start*/") > 1: s = re.sub(r"/\*pts-css-start\*/.*?/\*pts-css-end\*/", "", s, count=1, flags=re.S)
if "/*pts-js-start*/" not in s:
    k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
while s.count("/*pts-js-start*/") > 1: s = re.sub(r"\n?<script>/\*pts-js-start\*/.*?/\*pts-js-end\*/</script>", "", s, count=1, flags=re.S)

UNDO = re.compile(r'<li class="ptv"><div class="ptxt">(.*?)<div class="simply">.*?</div></div><figure class="pfig".*?</figure></li>', re.S)
n = 0
for sid, pts in POINTS.items():
    a = s.index(f"<!--teach-start {sid}-->"); b = s.index(f"<!--teach-end {sid}-->", a)
    blk = UNDO.sub(r"<li>\1</li>", s[a:b])          # undo an earlier run, in this Monday station only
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

EXPECTED = 33
assert n == EXPECTED == sum(len(v) for v in POINTS.values()), (n, EXPECTED)
k = s.index("</style>"); s = s[:k] + CSS4 + s[k:]
open(P, "w", encoding="utf-8").write(s)
print("Monday key-point pictures:", n, "| KB:", len(s.encode()) // 1024)
