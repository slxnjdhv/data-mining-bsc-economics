"""Week 4: add an 'In plain words' block to every Monday theory station (s1-s8; s9 is the exit ticket).
Each block = everyday analogy + 'Words to know' (every keyword explained ONCE on the whole page) + an animated
SVG picture with numbered steps and the Week 1 player (Play/Pause, Step, slider, 0.5x).
Also adds a 'Keywords today' strip under the Monday heading that links each keyword to the station that explains it.
The player CSS and JS are taken from the built Week 1 page, so all weeks behave the same.
Numbers in the pictures are real NFHS-5 Phase 1 values from Tuesday's lab outputs, except where marked as made up
(the Simpson wages are the fictional example used in the notes).

Usage:  python web/content/patch_easy_week04.py [page.html]     (default: web/week04_eda_dashboards.html)
Safe to re-run: old Monday blocks, the Monday strip, and this script's CSS and JS are removed first.
Only Monday markers are touched, so Tuesday and Wednesday additions on the same page are left alone.
Run patch_points_week04.py after this script."""
import os, re, sys, csv, json, random, html as H

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.dirname(HERE)
ROOT = os.path.dirname(WEB)
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WEB, "week04_eda_dashboards.html")
W1 = os.path.join(WEB, "week01_databases_sql.html")
OUT = os.path.join(ROOT, "labs", "week04", "l1_eda_nfhs_dashboard", "outputs")
FIGJ = os.path.join(ROOT, "notes", "week04_img", "figures.json")
KEYJ = os.path.join(ROOT, "labs", "week04", "web_steps.json")

sys.path.insert(0, HERE)
from easy_svg import T, R, C, G, PATH, ARROW, svg

s = open(P, encoding="utf-8").read()
w1 = open(W1, encoding="utf-8").read()

# ======================================================================== real data
KEY = json.load(open(KEYJ, encoding="utf-8"))["key"]
FIG = json.load(open(FIGJ, encoding="utf-8"))
DIST = list(csv.DictReader(open(os.path.join(OUT, "districts_wide_for_calc.csv"), encoding="utf-8")))
STATES = {r["state_short"]: r for r in csv.DictReader(open(os.path.join(OUT, "stunting_by_state.csv"), encoding="utf-8"))}
stunt = [float(r["stunted_pct"]) for r in DIST]
oop = [float(r["oop_delivery_rs"]) for r in DIST if r["oop_delivery_rs"]]
assert len(stunt) == KEY["n_dist"] == 341

def hist(vals, edges):
    c = [0] * (len(edges) - 1)
    for v in vals:
        for i in range(len(edges) - 1):
            if edges[i] <= v < edges[i + 1] or (i == len(edges) - 2 and v == edges[-1]):
                c[i] += 1; break
    return c

def fmt(n): return f"{n:,.0f}"
MINUS = "−"
def sg(v, nd=2): return (MINUS if v < 0 else "") + f"{abs(v):.{nd}f}"

# ======================================================================== MONDAY pictures
# ---------------------------------------------------------------- s1 the EDA journey
def fig_s1():
    b = [T(10, 20, "The EDA journey, on real NFHS-5 data", "ettl")]
    b.append(PATH("M30,78 H530 C580,78 580,190 530,190 H30", "eroad"))
    stops = [(90, 78, "Question", "Where should a", "nutrition drive start?"),
             (290, 78, "Shape", "35,464 rows →", f"{KEY['n_dist']} districts"),
             (490, 78, "One variable", "stunting runs from", f"{KEY['min']}% to {KEY['max']}%"),
             (490, 190, "Two variables", "more schooled women,", "less stunting"),
             (290, 190, "Groups", f"Bihar median {KEY['top_state_median']}%,", f"Kerala {STATES['Kerala']['median']}%"),
             (90, 190, "Findings", f"start with the {KEY['n40']} districts", "where 40%+ are stunted")]
    for i, (x, y, name, l1, l2) in enumerate(stops):
        d = 0.3 + i * 0.7
        b.append(G("a-pop", C(x, y, 13, "estop") + T(x, y + 5, str(i + 1), "et eb", anchor="middle"), d=d))
        b.append(G("a-fi", T(x, y - 22, name, "et eb", anchor="middle") + T(x, y + 32, l1, "es", anchor="middle")
                   + T(x, y + 46, l2, "es", anchor="middle"), d=d + 0.1))
    b.append(G("a-pop", R(60, 246, 480, 28, "eslip") +
               T(300, 265, "Step 6 gives a hypothesis: test it before you trust it", "et eb", anchor="middle"), d=4.5))
    return svg("s1", "0 0 600 282", "".join(b))

# ---------------------------------------------------------------- s2 histogram, box plot, log scale
def fig_s2():
    b = [T(10, 20, "Stunted children, % (341 districts)", "ettl"), T(320, 20, "Cost per delivery, Rs", "ettl")]
    # left: histogram of real stunting values in 5-point bins
    X = lambda v: 30 + (v - 15) * 250 / 45
    edges = list(range(15, 65, 5))
    cnt = hist(stunt, edges)
    sc = 95 / max(cnt)
    b.append(T(10, 36, "districts in each 5-point bin", "es"))
    for i, c in enumerate(cnt):
        h = max(1.5, c * sc)
        b.append(G("a-grow", R(X(edges[i]) + 1, 140 - h, X(edges[i + 1]) - X(edges[i]) - 2, h, "ebar", rx=1), d=0.3 + i * 0.1))
    b.append(f'<line x1="26" y1="140" x2="284" y2="140" class="eaxis"/>')
    for v in (15, 30, 45, 60): b.append(T(X(v), 153, str(v), "es", anchor="middle"))
    # box plot on the same axis
    q1, med, q3 = KEY["q1"], KEY["median"], KEY["q3"]
    hi_lim = q3 + 1.5 * KEY["iqr"]; lo_lim = q1 - 1.5 * KEY["iqr"]
    w_hi = max(v for v in stunt if v <= hi_lim); w_lo = min(v for v in stunt if v >= lo_lim)
    outs = sorted(v for v in stunt if v > hi_lim or v < lo_lim)
    bx = (f'<line x1="{X(w_lo)}" y1="180" x2="{X(q1)}" y2="180" class="eaxis"/><line x1="{X(q3)}" y1="180" x2="{X(w_hi)}" y2="180" class="eaxis"/>'
          f'<line x1="{X(w_lo)}" y1="173" x2="{X(w_lo)}" y2="187" class="eaxis"/><line x1="{X(w_hi)}" y1="173" x2="{X(w_hi)}" y2="187" class="eaxis"/>'
          + R(X(q1), 170, X(q3) - X(q1), 20, "ecount", rx=2) + f'<line x1="{X(med)}" y1="168" x2="{X(med)}" y2="192" class="emed"/>')
    b.append(G("a-fi", bx, d=1.8))
    b.append(G("a-pop", "".join(C(X(v), 180, 3.5, "edotB") for v in outs), d=2.6))
    lab = (T(X(q1) + 2, 206, f"Q1 {q1}", "es eb", anchor="end") + T(X(q3) - 2, 206, f"Q3 {q3}", "es eb")
           + PATH(f"M{X(med)},194 L{X(med)},208", "ebrk") + T(X(med), 220, f"median {med}", "es eb", anchor="middle")
           + PATH(f"M{X(q1)},227 v5 H{X(q3)} v-5", "ebrk") + T(X(med), 246, f"IQR = {KEY['iqr']} (the middle half)", "es", anchor="middle")
           + T(X(w_lo) + 2, 166, "whisker", "es"))
    b.append(G("a-fi", lab, d=2.2))
    b.append(G("a-fi", T(266, 206, f"{len(outs)} outliers", "es eb ebad", anchor="middle"), d=2.7))
    # right: money, raw then log
    X2 = lambda v: 330 + v / 1000 * 12.5
    e2 = list(range(0, 20001, 2000)); c2 = hist(oop, e2); s2c = 95 / max(c2)
    raw = "".join(G("a-grow", R(X2(e2[i]) + 1, 140 - max(1.5, c * s2c), 23, max(1.5, c * s2c), "ebar", rx=1), d=3.0 + i * 0.06) for i, c in enumerate(c2))
    mean, medo = KEY["oop_mean"], KEY["oop_median"]
    raw += (f'<line x1="{X2(medo)}" y1="40" x2="{X2(medo)}" y2="140" class="emedl"/><line x1="{X2(mean)}" y1="40" x2="{X2(mean)}" y2="140" class="emeanl"/>'
            + T(X2(medo) - 3, 36, f"median {fmt(medo)}", "es eb eacc", anchor="end") + T(X2(mean) + 3, 36, f"mean {fmt(mean)}", "es eb ebad"))
    raw += T(470, 92, "long right tail", "es eb ebad") + PATH("M462,104 L574,126", "elnbad") + T(470, 70, f"skewness {KEY['skew_oop']}", "es eb")
    for v, t in ((0, "0"), (10000, "10,000"), (20000, "20,000")): raw += T(X2(v), 153, t, "es", anchor="middle")
    b.append(f'<line x1="326" y1="140" x2="584" y2="140" class="eaxis"/>')
    b.append(G("a-fo", raw, d=4.7))
    import math
    X3 = lambda lv: 330 + (lv - 2.7) * 156.25
    e3 = [2.7 + 0.2 * i for i in range(9)]
    c3 = hist([math.log10(v) for v in oop], e3); s3c = 95 / max(c3)
    lg = "".join(G("a-grow", R(X3(e3[i]) + 1, 140 - max(1.5, c * s3c), 29.25, max(1.5, c * s3c), "ebar", rx=1), d=5.0 + i * 0.06) for i, c in enumerate(c3))
    for v, t in ((500, "500"), (1000, "1k"), (2000, "2k"), (5000, "5k"), (10000, "10k"), (20000, "20k")):
        lg += T(X3(math.log10(v)), 153, t, "es", anchor="middle")
    lg += T(584, 64, f"skewness {sg(KEY['skew_logoop'])}", "es eb egood", anchor="end")
    b.append(G("a-fi", lg, d=4.9))
    b.append(G("a-fi", T(330, 178, f"Mean {fmt(mean)} > median {fmt(medo)}:", "es eb") + T(330, 193, "the tail pulls the mean up.", "es"), d=3.9))
    b.append(G("a-fi", T(330, 220, "Log scale: 500 → 1k → 2k, equal steps,", "es eb") + T(330, 235, f"each one ×2. Top district Rs {fmt(KEY['oop_max'])}.", "es"), d=5.4))
    return svg("s2", "0 0 600 256", "".join(b))

# ---------------------------------------------------------------- s3 scatter, r, confounder
def fig_s3():
    b = [T(10, 20, "60 of the 341 districts (real)", "ettl"), T(320, 20, "What r measures", "ettl")]
    XS = lambda v: 40 + (v - 10) * 3
    YS = lambda v: 200 - (v - 15) * 160 / 45
    b.append(f'<line x1="40" y1="200" x2="282" y2="200" class="eaxis"/><line x1="40" y1="40" x2="40" y2="200" class="eaxis"/>')
    for v in (10, 30, 50, 70, 90): b.append(T(XS(v), 214, str(v), "es", anchor="middle"))
    for v in (20, 40, 60): b.append(T(34, YS(v) + 4, str(v), "es", anchor="end"))
    b.append(T(161, 230, "women with 10+ years of school, %", "es", anchor="middle"))
    b.append(T(46, 36, "stunted children, %", "es"))
    rows = sorted(DIST, key=lambda r: r["District"])
    pick = rows[::max(1, len(rows) // 60)][:60]
    for i, r in enumerate(pick):
        b.append(C(round(XS(float(r["women_school10_pct"])), 1), round(YS(float(r["stunted_pct"])), 1), 3, "edot a-fi", d=round(0.3 + i * 0.025, 3)))
    a, sl = KEY["intercept"], KEY["slope"]
    b.append(PATH(f"M{XS(10)},{YS(a + sl * 10):.1f} L{XS(90)},{YS(a + sl * 90):.1f}", "elnreg a-draw", d=2.0))
    b.append(G("a-pop", T(278, 60, f"r = {sg(KEY['r'])}", "et eb eacc", anchor="end"), d=2.4))
    b.append(T(278, 76, "line slopes down", "es a-fi", d=2.4, anchor="end"))
    # three made-up clouds
    import random
    rnd = random.Random(4)
    for k, (rr, lab) in enumerate([(0.9, "r ≈ +0.9"), (0.0, "r ≈ 0"), (-0.9, "r ≈ " + MINUS + "0.9")]):
        x0 = 322 + k * 92; inner = R(x0, 32, 80, 62, "ebox", rx=4)
        for j in range(14):
            u = rnd.uniform(-1, 1); e = rnd.uniform(-1, 1)
            v = rr * u + (1 - abs(rr)) ** 0.5 * e * (0.35 if rr else 1)
            inner += C(round(x0 + 40 + u * 32, 1), round(63 - max(-1, min(1, v)) * 24, 1), 2.4, "edot")
        inner += T(x0 + 40, 110, lab, "es eb", anchor="middle")
        b.append(G("a-fi", inner, d=2.8 + k * 0.25))
    b.append(T(456, 125, "(made-up dots) close to a line = r near ±1", "es a-fi", d=3.5, anchor="middle"))
    # confounder
    b.append(G("a-pop", R(395, 150, 130, 30, "eslip") + T(460, 170, "income & services", "es eb", anchor="middle"), d=4.0))
    b.append(G("a-fi", R(320, 222, 110, 28, "ebox") + T(375, 241, "schooling", "es eb", anchor="middle")
               + R(482, 222, 108, 28, "ebox") + T(536, 241, "stunting", "es eb", anchor="middle"), d=4.0))
    b.append(ARROW(430, 182, 384, 219, "s3", d=4.3)); b.append(ARROW(490, 182, 530, 219, "s3", d=4.3))
    b.append(G("a-fi", PATH("M433,236 L479,236", "elnb") + T(456, 230, "?", "et eb ebad", anchor="middle"), d=4.8))
    b.append(T(456, 268, "goes with ≠ causes", "et eb ebad a-fi", d=5.0, anchor="middle"))
    return svg("s3", "0 0 600 276", "".join(b))

# ---------------------------------------------------------------- s4 Simpson's paradox (fictional wages)
def fig_s4():
    sp = FIG["simpson"]; rows = {(r["state"], r["group"]): r for r in sp["rows"]}
    A0, A1 = rows[("State A", "No degree")], rows[("State A", "Graduate")]
    B0, B1 = rows[("State B", "No degree")], rows[("State B", "Graduate")]
    oa, ob = sp["overall"]["State A"], sp["overall"]["State B"]
    base, k = 192, 0.115
    b = [T(10, 20, "Made-up wages: who pays more, State A or State B?", "ettl")]
    b.append(T(95, 44, "1 · All workers", "es eb", anchor="middle"))
    b.append(T(305, 44, "2 · Same education", "es eb", anchor="middle"))
    b.append(T(510, 44, "3 · Who works there", "es eb", anchor="middle"))
    for x1, x2 in ((20, 180), (210, 400), (430, 590)): b.append(f'<line x1="{x1}" y1="{base}" x2="{x2}" y2="{base}" class="eaxis"/>')
    # panel 1: totals
    for i, (v, cls, n) in enumerate([(oa, "ebarA", "State A"), (ob, "ebarF", "State B")]):
        x = 40 + i * 70; h = v * k
        b.append(G("a-grow", R(x, base - h, 44, h, cls, rx=2), d=0.3 + i * 0.2))
        b.append(T(x + 22, base - h - 6, f"Rs {v:.0f}", "es eb a-fi", d=0.7 + i * 0.2, anchor="middle"))
        b.append(T(x + 22, base + 14, n, "es", anchor="middle"))
    b.append(T(95, 226, "B looks better", "es eb ebad a-fi", d=1.2, anchor="middle"))
    # panel 2: within groups
    for g, (a_, b_, gx, gname) in enumerate([(A0, B0, 216, "no degree"), (A1, B1, 310, "graduate")]):
        for j, (r, cls) in enumerate([(a_, "ebarA"), (b_, "ebarF")]):
            x = gx + j * 40; h = r["wage"] * k
            b.append(G("a-grow", R(x, base - h, 34, h, cls, rx=2), d=1.6 + g * 0.4 + j * 0.15))
            b.append(T(x + 17, base - h - 6, fmt(r["wage"]), "es eb a-fi", d=1.9 + g * 0.4 + j * 0.15, anchor="middle"))
            b.append(T(x + 17, base + 14, "A" if j == 0 else "B", "es eb", anchor="middle"))
        b.append(T(gx + 37, base + 28, gname, "es", anchor="middle"))
    b.append(T(305, 238, "A pays more in each group ✓", "es eb egood a-fi", d=2.7, anchor="middle"))
    # panel 3: 100% stacked composition
    H_ = 115
    for i, (r0, r1, n) in enumerate([(A0, A1, "State A"), (B0, B1, "State B")]):
        x = 448 + i * 76; tot = r0["workers"] + r1["workers"]
        h0 = H_ * r0["workers"] / tot; h1 = H_ - h0
        inner = (R(x, base - h0, 50, h0, "ebarG", rx=0) + R(x, base - H_, 50, h1, "ebarP", rx=0)
                 + T(x + 25, base - h0 / 2 + 4, fmt(r0["workers"]), "es eb", anchor="middle")
                 + T(x + 25, base - h0 - h1 / 2 + 4, fmt(r1["workers"]), "es eb", anchor="middle"))
        b.append(G("a-grow", inner, d=3.0 + i * 0.3))
        b.append(T(x + 25, base + 14, n, "es", anchor="middle"))
    b.append(G("a-fi", R(436, 56, 10, 10, "ebarP", rx=0) + T(450, 65, "graduates", "es") + R(516, 56, 10, 10, "ebarG", rx=0) + T(530, 65, "no degree", "es"), d=3.0))
    b.append(T(510, 226, "B has far more graduates", "es eb a-fi", d=3.6, anchor="middle"))
    b.append(G("a-mv", R(20, 248, 560, 28, "eans")
               + T(160, 267, f"A: 0.8 × {A0['wage']} + 0.2 × {fmt(A1['wage'])} = {oa:.0f}", "et eb", anchor="middle")
               + T(440, 267, f"B: 0.3 × {B0['wage']} + 0.7 × {B1['wage']} = {ob:.0f}", "et eb", anchor="middle"),
               d=4.4, fy=12))
    return svg("s4", "0 0 600 282", "".join(b))

# ---------------------------------------------------------------- s5 question -> chart
def icon(kind, x, y):
    """A tiny chart, 80 x 28, for the chart-choice table."""
    o = R(x, y, 80, 28, "ebox", rx=3)
    if kind == "hist":
        for i, h in enumerate([6, 14, 20, 15, 8, 4]): o += R(x + 8 + i * 11, y + 25 - h, 10, h, "ebar", rx=0)
    elif kind == "bar":
        for i, w in enumerate([60, 46, 34, 22]): o += R(x + 8, y + 3 + i * 6, w, 4.5, "ebarA" if i == 0 else "ebarGrey", rx=0)
    elif kind == "scatter":
        for px, py in [(12, 22), (20, 19), (28, 20), (34, 15), (44, 14), (52, 10), (60, 9), (68, 6)]: o += C(x + px, y + py, 2, "edot")
        o += f'<line x1="{x+8}" y1="{y+24}" x2="{x+72}" y2="{y+5}" class="elnreg"/>'
    elif kind == "line":
        o += f'<polyline points="{x+6},{y+21} {x+18},{y+18} {x+30},{y+20} {x+42},{y+13} {x+54},{y+15} {x+66},{y+6} {x+74},{y+9}" class="eline"/>'
    elif kind == "stack":
        for i, (w, c) in enumerate([(30, "ebarA"), (22, "ebarF"), (14, "ebarP")]):
            o += R(x + 8 + sum([30, 22, 14][:i]), y + 8, w, 12, c, rx=0)
    elif kind == "table":
        for r in range(3):
            for c in range(3): o += R(x + 10 + c * 20, y + 4 + r * 7, 20, 7, "ehdr" if r == 0 else "erowb", rx=0)
    return o

def fig_s5():
    rows = [("How are the values spread?", "hist", "histogram or box plot"),
            ("Which group is highest?", "bar", "sorted bar"),
            ("Do two things move together?", "scatter", "scatter plot"),
            ("How did it change over time?", "line", "line chart"),
            ("What share of the whole?", "stack", "stacked bar"),
            ("What is the exact number?", "table", "table")]
    b = [T(10, 20, "Your question", "ettl"), T(360, 20, "The chart that answers it", "ettl")]
    for i, (q, kind, name) in enumerate(rows):
        y = 34 + i * 38; d = 0.3 + i * 0.6
        b.append(G("a-mv", R(10, y, 236, 28, "eslip") + T(20, y + 19, q, "et"), d=d, fx=-16))
        b.append(ARROW(250, y + 14, 352, y + 14, "s5", d=d + 0.2))
        b.append(G("a-pop", icon(kind, 358, y), d=d + 0.45))
        b.append(T(448, y + 19, name, "et eb a-fi", d=d + 0.5))
    b.append(T(300, 272, "Question first, chart second", "et eb eacc a-fi", d=4.2, anchor="middle"))
    return svg("s5", "0 0 600 280", "".join(b))

# ---------------------------------------------------------------- s6 a truncated axis (real means)
def fig_s6():
    tr = FIG["trunc"]; bi, ke, b0 = tr["states"]["Bihar"], tr["states"]["Kerala"], tr["base"]
    b = [T(20, 20, f"Axis starts at {b0}: misleading", "ettl"), T(320, 20, "Axis starts at 0: honest", "ettl")]
    base, top = 200, 44
    # left: truncated
    kL = (base - top) / (45 - b0); YL = lambda v: base - (v - b0) * kL
    b.append(f'<line x1="60" y1="{base}" x2="270" y2="{base}" class="eaxis"/><line x1="60" y1="{top-4}" x2="60" y2="{base}" class="eaxis"/>')
    for v in (20, 30, 40): b.append(T(48, YL(v) + 4, str(v), "es", anchor="end"))
    b.append(PATH(f"M54,{base+6} l6,-4 l-6,-4 l6,-4", "ebrkB"))
    for i, (v, n) in enumerate([(bi, "Bihar"), (ke, "Kerala")]):
        x = 90 + i * 100; h = base - YL(v)
        b.append(G("a-grow", R(x, base - h, 60, h, "ebarA" if i == 0 else "ebarGrey", rx=2), d=0.3 + i * 0.3))
        b.append(T(x + 30, base - h - 6, f"{v}%", "es eb a-fi", d=0.8 + i * 0.3, anchor="middle"))
        b.append(T(x + 30, base + 16, n, "es eb", anchor="middle"))
    b.append(G("a-pop", G("a-shake", R(60, 226, 220, 26, "ewarnF") + T(170, 244, f"drawn {bi-b0:.1f} vs {ke-b0:.1f}: looks {tr['drawn_ratio']}×", "es eb ebad", anchor="middle"), d=1.9), d=1.5))
    # right: from zero
    kR = (base - top) / 45; YR = lambda v: base - v * kR
    b.append(f'<line x1="360" y1="{base}" x2="570" y2="{base}" class="eaxis"/><line x1="360" y1="{top-4}" x2="360" y2="{base}" class="eaxis"/>')
    for v in (0, 20, 40): b.append(T(354, YR(v) + 4, str(v), "es", anchor="end"))
    b.append(G("a-fi", R(361, YR(b0), 208, base - YR(b0), "ehid", rx=0) + T(542, YR(b0) + 30, "cut off", "es eb ebad", anchor="middle") + T(542, YR(b0) + 44, "on the left", "es eb ebad", anchor="middle"), d=3.6))
    b.append(f'<line x1="361" y1="{YR(b0)}" x2="569" y2="{YR(b0)}" class="ecut a-fi" style="--d:3.6s"/>')
    for i, (v, n) in enumerate([(bi, "Bihar"), (ke, "Kerala")]):
        x = 382 + i * 78; h = base - YR(v)
        b.append(G("a-grow", R(x, base - h, 54, h, "ebarA" if i == 0 else "ebarGrey", rx=2), d=2.6 + i * 0.3))
        b.append(T(x + 27, base - h - 6, f"{v}%", "es eb a-fi", d=3.1 + i * 0.3, anchor="middle"))
        b.append(T(x + 27, base + 16, n, "es eb", anchor="middle"))
    b.append(G("a-pop", R(360, 226, 210, 26, "eans") + T(465, 244, f"{bi} ÷ {ke} = {tr['true_ratio']}× (true)", "es eb egood", anchor="middle"), d=4.2))
    b.append(T(300, 274, "A bar's length is its value, so bar axes start at 0", "et eb eacc a-fi", d=4.8, anchor="middle"))
    return svg("s6", "0 0 600 282", "".join(b))

# ---------------------------------------------------------------- s7 a dashboard filling in
def fig_s7():
    b = [R(10, 8, 580, 254, "ebox ebig", rx=8)]
    b.append(G("a-pop", R(20, 16, 560, 28, "ehla", rx=4) + T(30, 35, "Where should a nutrition drive start?", "ettl"), d=0.3))
    b.append(T(570, 35, "← the decision", "es eb a-fi", d=0.6, anchor="end"))
    kpis = [(str(KEY["n_dist"]), "districts (Phase 1)", "ecount"), (f"{KEY['median']}%", "median stunting", "ecount"),
            (str(KEY["n40"]), "districts at 40%+", "ewarnF"), (sg(KEY["r"]), "r: schooling, stunting", "ecount")]
    for i, (v, l, c) in enumerate(kpis):
        x = 38 + i * 137
        b.append(G("a-pop", R(x, 52, 130, 50, c, rx=5) + T(x + 65, 77, v, "ebign" + (" ebad" if c == "ewarnF" else ""), anchor="middle")
                   + T(x + 65, 94, l, "es", anchor="middle"), d=1.0 + i * 0.2))
    # main comparison: median stunting by state (real), two high states highlighted
    b.append(T(38, 124, "Median stunting by state, %", "es eb a-fi", d=2.0))
    picks = ["Bihar", "Meghalaya", "Gujarat", "Assam", "Maharashtra", "Kerala"]
    for i, st in enumerate(picks):
        v = float(STATES[st]["median"]); y = 132 + i * 18; w = v * 4.4
        hi = v >= 40
        b.append(G("a-fi", T(96, y + 11, st if st != "Kerala" else "… Kerala", "es", anchor="end"), d=2.0))
        b.append(G("a-grow-x", R(100, y, w, 12, "ebarHi" if hi else "ebarGrey", rx=1), d=2.1 + i * 0.1))
        b.append(T(104 + w, y + 10, f"{v}", "es" + (" eb" if hi else ""), d=2.4 + i * 0.1))
    b.append(f'<line x1="345" y1="114" x2="345" y2="250" class="egl"/>')
    # detail: scatter and a top-districts table
    det = T(370, 124, "Detail", "es eb") + '<polyline points="356,134 356,250 456,250" class="eaxis"/>'
    rows = sorted(DIST, key=lambda r: r["District"])[::17]          # 21 real districts
    for r in rows:
        xx, yy = float(r["women_school10_pct"]), float(r["stunted_pct"])
        det += C(round(358 + (xx - 10) * 1.2, 1), round(244 - (yy - 15) * 2.4, 1), 2.2, "edot")
    a, sl = KEY["intercept"], KEY["slope"]
    det += f'<line x1="358" y1="{244-(a+sl*10-15)*2.4:.1f}" x2="454" y2="{244-(a+sl*90-15)*2.4:.1f}" class="elnreg"/>'
    top = list(csv.DictReader(open(os.path.join(OUT, "top10_stunting_districts.csv"), encoding="utf-8")))[:4]
    det += R(462, 132, 118, 18, "ehdr", rx=0) + T(468, 145, "Top districts", "es eb")
    for i, r in enumerate(top):
        y = 150 + i * 20
        nm = r["District"] if len(r["District"]) <= 11 else r["District"][:10] + "…"
        det += R(462, y, 118, 20, "erowb", rx=0) + T(468, y + 14, nm, "es") + T(576, y + 14, r["stunted_pct"], "es eb", anchor="end")
    b.append(G("a-fi", det, d=3.2))
    b.append(G("a-fi", T(300, 276, "Source: NFHS-5 district fact sheets, Phase 1 only (341 districts)", "es", anchor="middle"), d=4.0))
    for n, (x, y) in enumerate([(24, 77), (24, 120), (358, 120)]):
        b.append(G("a-pop", C(x, y, 9, "ebadge") + T(x, y + 4, str(n + 1), "es eb ewhite", anchor="middle"), d=4.4 + n * 0.25))
    return svg("s7", "0 0 600 284", "".join(b))

# ---------------------------------------------------------------- s8 clutter -> clean, with a so-what title
def fig_s8():
    cnt = {}
    for r in DIST:
        if float(r["stunted_pct"]) >= 40: cnt[r["State"]] = cnt.get(r["State"], 0) + 1
    assert sum(cnt.values()) == KEY["n40"]
    short = {"Dadra & Nagar Haveli and Daman & Diu": "DNH & DD", "Himachal Pradesh": "Himachal P."}
    top = sorted(cnt.items(), key=lambda kv: -kv[1])[:6]
    b = []
    for i, (q, a) in enumerate([("Who?", "state nutrition mission"), ("Do what?", "pick where to start"), ("How?", "one projected slide")]):
        x = 10 + i * 196
        b.append(G("a-mv", R(x, 4, 188, 24, "eslip") + T(x + 8, 21, f'<tspan class="eb">{q}</tspan> {a}', "es"), d=0.3 + i * 0.2, fy=-8))
    # titles
    b.append(T(20, 52, "Stunting by state, NFHS-5", "et a-fo", d=4.2))
    b.append(G("a-fi", T(20, 48, f"Bihar has {cnt['Bihar']} of the {KEY['n40']} Phase 1 districts", "ettl")
               + T(20, 66, "where 40% or more of children are stunted", "ettl"), d=4.4))
    # clutter layer
    clut = R(12, 36, 576, 214, "ejunkbox", rx=0)
    for v in range(0, 30, 5):
        x = 150 + v * 9
        clut += f'<line x1="{x}" y1="78" x2="{x}" y2="208" class="egrid"/>' + T(x, 220, str(v), "es", anchor="middle")
    clut += R(486, 84, 96, 104, "ebox", rx=0) + T(494, 100, "Legend", "es eb")
    for i, (st, _) in enumerate(top):
        clut += R(494, 108 + i * 13, 9, 9, f"ej{i}", rx=0) + T(508, 116 + i * 13, short.get(st, st)[:11], "es")
    clut += T(300, 238, "Number of districts with stunting 40%+", "es", anchor="middle")
    b.append(G("a-fo", G("a-fi", clut, d=1.0), d=2.4))
    for i, (st, n) in enumerate(top):
        y = 82 + i * 21; w = n * 9
        b.append(T(144, y + 13, short.get(st, st), "es" + (" eb" if i == 0 else ""), anchor="end"))
        b.append(R(150, y, w, 15, "ebarHi" if i == 0 else "ebarGrey", rx=1))
        b.append(G("a-fo", G("a-fi", R(150, y, w, 15, f"ej{i}", rx=1), d=1.0), d=2.6 + i * 0.05))
        b.append(T(156 + w, y + 12, str(n), "es eb" if i == 0 else "es"))
    b.append(G("a-pop", T(156 + top[0][1] * 9 + 22, 94, "← colour = the point", "es eb eacc"), d=3.2))
    b.append(G("a-fi", R(20, 236, 560, 24, "eans") + T(300, 253, "Limit: Phase 1 states only; a count, not a cause. Decision: start in Bihar.", "es eb", anchor="middle"), d=5.0))
    return svg("s8", "0 0 600 266", "".join(b))

# ======================================================================== one small picture per keyword (Words to know cards)
def slug(w): return re.sub(r"[^a-z0-9]+", "-", w.lower()).strip("-")
def wsvg(w, body):
    k = slug(w)
    defs = (f'<defs><marker id="ah-k-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="eah"/></marker></defs>')
    return f'<svg viewBox="0 0 140 90" role="img" aria-hidden="true">{defs}{body}</svg>'
def wA(w, x1, y1, x2, y2, d=0, cls="eln"):
    return G("a-fi", f'<path d="M{x1},{y1} L{x2},{y2}" class="{cls}" marker-end="url(#ah-k-{slug(w)})"/>', d=d)
def ax(x=10, y=8, w=124, h=64): return f'<polyline points="{x},{y} {x},{y+h} {x+w},{y+h}" class="eaxis"/>'
def mbars(vals, x0=14, base=72, w=12, gap=2, hmax=56, cls="ebar", d0=0.1, step=0.08):
    m = max(vals); return "".join(G("a-grow", R(x0 + i * (w + gap), base - v / m * hmax, w, v / m * hmax, cls, rx=0), d=round(d0 + i * step, 2)) for i, v in enumerate(vals))
HC = hist(stunt, list(range(15, 65, 5)))        # real: districts per 5-point bin of stunting
_rnd = random.Random(11)

def k_eda(w):
    return (R(6, 10, 56, 50, "erowb", rx=0) + "".join(f'<line x1="6" y1="{10+i*10}" x2="62" y2="{10+i*10}" class="egl"/>' for i in range(1, 5))
            + G("a-go", C(20, 24, 9, "elens") + '<line x1="26" y1="30" x2="33" y2="37" class="elensh"/>', d=0.2, tx=24, ty=16)
            + wA(w, 66, 36, 82, 36, d=1.2) + mbars([3, 7, 10, 8, 4], x0=86, base=60, w=9, gap=1, hmax=44, d0=1.4)
            + T(70, 84, "look before you model", "es eb eacc a-fi", d=1.9, anchor="middle"))
def k_variable(w):
    o = R(10, 8, 120, 60, "erowb", rx=0) + R(10, 8, 120, 14, "ehdr", rx=0)
    o += G("a-fi", R(70, 8, 40, 60, "ehl", rx=0), d=0.5)
    for x, h in ((14, "district"), (74, "stunt %")): o += T(x, 19, h, "es eb")
    for i, v in enumerate(["42.7", "22.4", "37.8"]): o += T(76, 36 + i * 14, v, "es")
    return o + T(70, 84, "one column = a variable", "es eb eacc a-fi", d=1.0, anchor="middle")
def k_unit(w):
    o = R(10, 8, 120, 60, "erowb", rx=0) + "".join(f'<line x1="10" y1="{8+i*12}" x2="130" y2="{8+i*12}" class="egl"/>' for i in range(1, 5))
    o += G("a-go", R(10, 32, 120, 12, "ehl", rx=0), d=0.3, ty=0) + T(14, 42, "Patna  · 1 district", "es eb a-fi", d=0.6)
    return o + T(70, 84, "one row = one district", "es eb eacc a-fi", d=1.0, anchor="middle")
def k_hyp(w):
    return (G("a-pop", R(6, 26, 54, 28, "eslip") + T(33, 45, "idea?", "es eb", anchor="middle"), d=0.2) + wA(w, 62, 40, 80, 40, d=0.7)
            + G("a-pop", R(82, 26, 52, 28, "ebox") + T(108, 45, "test it", "es eb", anchor="middle"), d=0.9)
            + T(70, 80, "not yet proven", "es eb ebad a-fi", d=1.3, anchor="middle"))
def k_distribution(w):
    o = f'<line x1="8" y1="72" x2="132" y2="72" class="eaxis"/>'
    cols = [1, 2, 4, 5, 4, 2, 1]; k = 0
    for i, n in enumerate(cols):
        for j in range(n):
            o += G("a-go", C(22 + i * 16, 4, 4.5, "edotA"), d=round(0.1 + k * 0.05, 2), tx=0, ty=63 - j * 10); k += 1
    return o + T(70, 86, "how values spread out", "es eb eacc a-fi", d=1.4, anchor="middle")
def k_hist(w):
    return ax() + mbars(HC, x0=14, w=12, gap=1) + T(70, 86, "count per range (real)", "es eb eacc a-fi", d=1.2, anchor="middle")
def k_bin(w):
    o = ax() + mbars(HC, x0=14, w=12, gap=1, cls="ebarFaint2", d0=0, step=0)
    m = max(HC); h = HC[3] / m * 56
    o += G("a-pop", R(14 + 3 * 13, 72 - h, 12, h, "ebarHi", rx=0), d=0.5)
    o += G("a-fi", T(59, 88, f"30–35%: {HC[3]} districts", "es eb", anchor="middle"), d=0.8)
    return o
def k_density(w):
    o = ax() + mbars(HC, x0=14, w=12, gap=1, cls="ebarFaint2", d0=0, step=0)
    m = max(HC); pts = [(14, 72)] + [(20 + i * 13, 72 - c / m * 56) for i, c in enumerate(HC)] + [(134, 72)]
    dd = f"M{pts[0][0]},{pts[0][1]}" + "".join(f" Q{(pts[i-1][0]+pts[i][0])/2:.1f},{pts[i-1][1]:.1f} {pts[i][0]:.1f},{pts[i][1]:.1f}" for i in range(1, len(pts)))
    return o + PATH(dd, "edens2 a-draw", d=0.3) + T(70, 86, "a smoothed histogram", "es eb eacc a-fi", d=1.3, anchor="middle")
def k_box(w):
    X = lambda v: 10 + (v - 15) * 120 / 45
    q1, md, q3 = KEY["q1"], KEY["median"], KEY["q3"]
    o = G("a-pop", R(X(q1), 22, X(q3) - X(q1), 26, "ecount", rx=2) + f'<line x1="{X(md):.1f}" y1="20" x2="{X(md):.1f}" y2="50" class="emed"/>', d=0.1)
    o += G("a-grow-x", f'<line x1="{X(q3):.1f}" y1="35" x2="{X(55.3):.1f}" y2="35" class="eaxis"/>', d=0.6)
    o += f'<g class="a-fi" style="--d:0.6s"><line x1="{X(15.5):.1f}" y1="35" x2="{X(q1):.1f}" y2="35" class="eaxis"/></g>'
    o += G("a-pop", C(X(57.6), 35, 3, "edotB") + C(X(59), 35, 3, "edotB"), d=1.1)
    o += T(X(md), 64, "median", "es eb a-fi", d=0.4, anchor="middle")
    return o + T(70, 84, "box = middle half", "es eb eacc a-fi", d=1.4, anchor="middle")
def k_median(w):
    hs = [14, 22, 30, 40, 52]; o = f'<line x1="10" y1="66" x2="130" y2="66" class="eaxis"/>'
    for i, h in enumerate(hs):
        o += G("a-grow", R(18 + i * 22, 66 - h, 16, h, "ebarHi" if i == 2 else "ebarGrey", rx=1), d=0.1 + i * 0.1)
    o += G("a-pop", T(70, 82, "middle one", "es eb eacc", anchor="middle"), d=0.9)
    return o
def k_quart(w):
    o = f'<line x1="8" y1="40" x2="132" y2="40" class="eaxis"/>'
    xs = [14, 22, 30, 38, 46, 54, 62, 70, 80, 92, 110, 126]
    for i, x in enumerate(xs): o += C(x, 40, 3, "edot a-fi", d=round(0.05 * i, 2))
    for x, t in ((34, "Q1"), (62, "med"), (94, "Q3")): o += G("a-pop", f'<line x1="{x}" y1="28" x2="{x}" y2="52" class="emedl"/>' + T(x, 22, t, "es eb", anchor="middle"), d=0.8)
    o += G("a-fi", PATH("M34,58 v5 H94 v-5", "ebrk") + T(64, 78, "IQR = Q3 − Q1", "es eb eacc", anchor="middle"), d=1.3)
    return o
def k_outlier(w):
    o = ""
    for i in range(12): o += C(round(30 + _rnd.uniform(-14, 14), 1), round(46 + _rnd.uniform(-14, 14), 1), 3, "edot")
    o += G("a-pop", C(118, 18, 4, "edotB") + C(118, 18, 10, "eringB"), d=0.5) + T(118, 44, "far", "es eb ebad a-fi", d=0.8, anchor="middle")
    return o + T(70, 84, "far from the rest", "es eb eacc a-fi", d=1.0, anchor="middle")
def k_skew(w):
    return (G("a-pop", PATH("M8,66 C18,66 26,12 38,12 C52,12 70,62 132,64 L132,66 Z", "eshape2"), d=0.1)
            + f'<g class="a-fi" style="--d:0.6s"><line x1="44" y1="8" x2="44" y2="70" class="emedl"/><line x1="56" y1="8" x2="56" y2="70" class="emeanl"/></g>'
            + wA(w, 76, 42, 126, 56, d=0.9, cls="elnbad") + T(98, 36, "long tail", "es eb ebad a-fi", d=0.9, anchor="middle")
            + T(70, 84, "positive: mean > median", "es eb eacc a-fi", d=1.3, anchor="middle"))
def k_log(w):
    o = f'<line x1="8" y1="40" x2="132" y2="40" class="eaxis"/>'
    for i, t in enumerate(["1", "10", "100", "1k", "10k"]):
        x = 14 + i * 28
        o += G("a-pop", f'<line x1="{x}" y1="34" x2="{x}" y2="46" class="eaxis"/>' + T(x, 60, t, "es eb", anchor="middle"), d=0.1 + i * 0.2)
        if i: o += T(x - 14, 28, "×10", "es eacc a-fi", d=0.3 + i * 0.2, anchor="middle")
    return o + T(70, 84, "equal steps = equal ratios", "es eb eacc a-fi", d=1.3, anchor="middle")
SCAT = [(10 + (float(r["women_school10_pct"]) - 10) * 124 / 80, 72 - (float(r["stunted_pct"]) - 15) * 64 / 45) for r in sorted(DIST, key=lambda r: r["District"])[::22]]
def k_scatter(w):
    return ax() + "".join(C(round(x, 1), round(y, 1), 2.6, "edot a-pop", d=round(0.1 + i * 0.06, 2)) for i, (x, y) in enumerate(SCAT)) + T(70, 86, "one dot per district", "es eb eacc a-fi", d=1.3, anchor="middle")
def k_reg(w):
    a, sl = KEY["intercept"], KEY["slope"]; Y = lambda v: 72 - (a + sl * v - 15) * 64 / 45
    return (ax() + "".join(C(round(x, 1), round(y, 1), 2.4, "edot") for x, y in SCAT)
            + PATH(f"M10,{Y(10):.1f} L134,{Y(90):.1f}", "elnreg a-draw", d=0.3) + T(70, 86, "best straight line", "es eb eacc a-fi", d=1.0, anchor="middle"))
def k_r(w):
    o = ""
    for i in range(12):
        x = 16 + i * 10; y0 = 40 + _rnd.uniform(-26, 26); y1 = 14 + i * 4.6
        o += G("a-go", C(x, round(y0, 1), 2.6, "edotA"), d=0.6, tx=0, ty=round(y1 - y0, 1))
    o += T(24, 80, "r ≈ 0", "es eb a-fo", d=0.8) + T(24, 80, "r → +1", "es eb eacc a-fi", d=1.4)
    return o + T(132, 80, "tight line", "es a-fi", d=1.4, anchor="end")
def k_conf(w):
    return (G("a-pop", R(40, 4, 60, 22, "eslip") + T(70, 19, "income", "es eb", anchor="middle"), d=0.1)
            + G("a-pop", R(2, 56, 58, 22, "ebox") + T(31, 71, "school", "es", anchor="middle") + R(80, 56, 58, 22, "ebox") + T(109, 71, "stunting", "es", anchor="middle"), d=0.3)
            + wA(w, 56, 27, 36, 54, d=0.6) + wA(w, 84, 27, 104, 54, d=0.6)
            + G("a-fi", PATH("M62,67 L78,67", "elnb") + T(70, 62, "?", "es eb ebad", anchor="middle"), d=1.1))
def k_rev(w):
    return (G("a-pop", R(4, 30, 50, 24, "ebox") + T(29, 46, "police", "es eb", anchor="middle") + R(86, 30, 50, 24, "ebox") + T(111, 46, "crime", "es eb", anchor="middle"), d=0.1)
            + G("a-fo", wA(w, 56, 42, 84, 42, d=0.3), d=1.0) + T(70, 24, "police → crime?", "es a-fo", d=1.0, anchor="middle")
            + G("a-fi", f'<path d="M84,42 L56,42" class="elnbad" marker-end="url(#ah-k-{slug(w)})"/>', d=1.2)
            + T(70, 76, "crime brings police", "es eb ebad a-fi", d=1.3, anchor="middle"))
def k_eco(w):
    o = G("a-pop", C(44, 40, 30, "ering") + T(44, 44, "avg 34%", "es eb", anchor="middle"), d=0.1)
    for i, (dx, dy, c) in enumerate([(-14, -16, "edotG"), (12, -18, "edotB"), (-20, 10, "edotB"), (16, 14, "edotG"), (0, 22, "edot")]):
        o += C(44 + dx, 40 + dy, 3.4, c + " a-pop", d=round(0.6 + i * 0.1, 2))
    return o + T(108, 36, "people", "es eb a-fi", d=1.0, anchor="middle") + T(108, 52, "all differ", "es a-fi", d=1.0, anchor="middle") + T(70, 86, "avg ≠ each person", "es eb eacc a-fi", d=1.3, anchor="middle")
def k_simpson(w):
    return (f'<line x1="6" y1="66" x2="134" y2="66" class="eaxis"/>' + T(30, 80, "total", "es eb", anchor="middle") + T(102, 80, "each group", "es eb", anchor="middle")
            + G("a-grow", R(14, 66 - 26, 14, 26, "ebarA", rx=0), d=0.1) + G("a-grow", R(32, 66 - 39, 14, 39, "ebarF", rx=0), d=0.2)
            + T(30, 20, "B wins", "es eb ebad a-fi", d=0.5, anchor="middle")
            + "".join(G("a-grow", R(x, 66 - h, 12, h, c, rx=0), d=0.9 + i * 0.1) for i, (x, h, c) in enumerate([(72, 20, "ebarA"), (86, 19, "ebarF"), (104, 50, "ebarA"), (118, 47, "ebarF")]))
            + T(102, 10, "A wins both", "es eb egood a-fi", d=1.4, anchor="middle"))
def k_comp(w):
    o = ""
    for i, (g, n) in enumerate([(2, "A"), (7, "B")]):
        x = 30 + i * 60
        o += G("a-grow", R(x, 70 - 52 * (10 - g) / 10, 30, 52 * (10 - g) / 10, "ebarG", rx=0) + R(x, 18, 30, 52 * g / 10, "ebarP", rx=0), d=0.2 + i * 0.4)
        o += T(x + 15, 84, n, "es eb", anchor="middle")
    return o + G("a-fi", R(22, 4, 9, 9, "ebarP", rx=0) + T(34, 12, "graduates", "es") + R(88, 4, 9, 9, "ebarG", rx=0) + T(100, 12, "other", "es"), d=1.0)
def k_wavg(w):
    X = lambda v: 10 + (v - 350) * 120 / 700
    o = f'<line x1="8" y1="44" x2="132" y2="44" class="eaxis"/>' + T(X(400), 72, "Rs 400", "es", anchor="middle") + T(X(1000) - 6, 72, "Rs 1,000", "es", anchor="middle")
    o += G("a-pop", C(X(400), 44, 12, "ebarG"), d=0.1) + T(X(400), 24, "800", "es eb a-fi", d=0.2, anchor="middle")
    o += G("a-pop", C(X(1000), 44, 6, "ebarP"), d=0.3) + T(X(1000), 30, "200", "es eb a-fi", d=0.4, anchor="middle")
    o += G("a-go", PATH(f"M{X(700):.1f},50 l-5,8 h10 z", "eptr2"), d=0.8, tx=round(X(520) - X(700), 1)) 
    return o + T(70, 84, "pulled to the big group: 520", "es eb eacc a-fi", d=1.6, anchor="middle")
def k_smallmult(w):
    o = ""
    for i, pts in enumerate([[60, 50, 44, 30], [60, 56, 40, 36], [56, 54, 52, 40]]):
        x = 6 + i * 45
        o += G("a-pop", R(x, 10, 40, 60, "ebox", rx=2) + f'<polyline points="{" ".join(f"{x+5+j*10},{p}" for j, p in enumerate(pts))}" class="eline"/>', d=0.1 + i * 0.3)
    return o + T(70, 86, "same chart, same axes", "es eb eacc a-fi", d=1.2, anchor="middle")
def k_numeric(w):
    o = f'<line x1="10" y1="40" x2="130" y2="40" class="eaxis"/>' + "".join(f'<line x1="{10+i*12}" y1="{34 if i%5==0 else 37}" x2="{10+i*12}" y2="40" class="eaxis"/>' for i in range(11))
    o += G("a-go", PATH("M10,46 l-5,9 h10 z", "eptr2"), d=0.3, tx=60) + T(70, 70, "33.8", "et eb a-fi", d=1.0, anchor="middle")
    return o + T(70, 86, "a measured number", "es eb eacc a-fi", d=1.2, anchor="middle")
def k_cat(w):
    o = ""
    for i, (n, c) in enumerate([("Bihar", "cA"), ("Kerala", "cM"), ("Goa", "cH")]):
        o += G("a-pop", R(6 + i * 45, 22, 40, 22, f"echip {c}") + T(26 + i * 45, 37, n, "es", anchor="middle"), d=0.1 + i * 0.25)
    return o + T(70, 70, "names, not numbers", "es eb eacc a-fi", d=1.0, anchor="middle")
TS = [(14, 56), (28, 50), (42, 54), (56, 40), (70, 44), (84, 30), (98, 34), (112, 22), (126, 26)]
def k_ts(w):
    return ax() + "".join(C(x, y, 3, "edotA a-pop", d=round(0.1 + i * 0.12, 2)) for i, (x, y) in enumerate(TS)) + T(70, 86, "time →", "es eb eacc a-fi", d=1.2, anchor="middle")
def k_line(w):
    return ax() + "".join(C(x, y, 2.4, "edotA") for x, y in TS) + PATH("M" + " L".join(f"{x},{y}" for x, y in TS), "eline a-draw", d=0.2) + T(70, 86, "dots joined in time order", "es eb eacc a-fi", d=1.2, anchor="middle")
def k_axis(w):
    return (PATH("M28,6 L28,70 L134,70", "eaxisB a-draw", d=0.1) + "".join(G("a-fi", f'<line x1="24" y1="{70-i*20}" x2="28" y2="{70-i*20}" class="eaxis"/>' + T(21, 74 - i * 20, str(i * 20), "es", anchor="end"), d=0.6 + i * 0.1) for i in range(4))
            + T(80, 86, "the ruler of a chart", "es eb eacc a-fi", d=1.1, anchor="middle"))
def k_trunc(w):
    return (f'<line x1="20" y1="72" x2="100" y2="72" class="eaxis"/>' + R(30, 12, 26, 60, "ebarA", rx=0) + R(64, 52, 26, 20, "ebarGrey", rx=0)
            + G("a-fi", R(26, 54, 68, 18, "ehid2", rx=0) + PATH("M20,64 l6,-4 l-6,-4 l6,-4", "ebrkB"), d=0.5)
            + T(98, 66, "hidden", "es eb ebad a-fi", d=0.7) + T(70, 86, "axis not from 0", "es eb eacc a-fi", d=1.1, anchor="middle"))
def k_dual(w):
    return (f'<polyline points="16,6 16,70 124,70 124,6" class="eaxis"/>' + T(12, 14, "A", "es eb eacc", anchor="end") + T(128, 14, "B", "es eb epk")
            + PATH("M16,60 L52,52 L88,42 L124,30", "eline a-draw", d=0.2) + PATH("M16,30 L52,40 L88,46 L124,58", "elineB a-draw", d=0.6)
            + T(70, 86, "two rulers, one chart", "es eb eacc a-fi", d=1.2, anchor="middle"))
def k_cherry(w):
    pts = [(10, 30), (24, 40), (38, 36), (52, 50), (66, 58), (80, 64), (94, 56), (108, 46), (122, 38)]
    return (PATH("M" + " L".join(f"{x},{y}" for x, y in pts), "eline a-draw", d=0.1) + G("a-fi", R(88, 12, 40, 60, "ehl2", rx=2), d=0.9)
            + T(108, 8, "shown", "es eb ebad a-fi", d=1.0, anchor="middle") + T(60, 86, "only the part that suits", "es eb eacc a-fi", d=1.2, anchor="middle"))
def k_dash(w):
    o = R(6, 4, 128, 72, "ebox ebig", rx=4) + G("a-pop", R(12, 9, 116, 10, "ehla", rx=2), d=0.1)
    for i in range(4): o += G("a-pop", R(12 + i * 29.5, 24, 26, 14, "ewarnF" if i == 2 else "ecount", rx=2), d=0.4 + i * 0.1)
    o += G("a-grow-x", R(12, 44, 60, 6, "ebarHi", rx=0) + R(12, 54, 44, 6, "ebarGrey", rx=0) + R(12, 64, 36, 6, "ebarGrey", rx=0), d=1.0)
    o += G("a-fi", R(80, 44, 48, 26, "ehdr", rx=2), d=1.2)
    return o + T(70, 88, "one screen, one decision", "es eb eacc a-fi", d=1.4, anchor="middle")
def k_kpi(w):
    return (G("a-pop", R(18, 8, 104, 52, "ewarnF", rx=6) + T(70, 38, str(KEY["n40"]), "ebign ebad", anchor="middle") + T(70, 53, "districts 40%+", "es", anchor="middle"), d=0.2)
            + T(70, 80, "a headline number", "es eb eacc a-fi", d=0.9, anchor="middle"))
def k_decq(w):
    return (G("a-pop", R(6, 10, 128, 22, "ehla", rx=3) + T(70, 25, "Where to start?", "es eb eacc", anchor="middle"), d=0.1)
            + wA(w, 70, 34, 70, 50, d=0.6) + G("a-pop", R(30, 52, 80, 22, "eans") + T(70, 67, "✓ decide", "es eb egood", anchor="middle"), d=0.9))
def k_order(w):
    o = R(6, 6, 128, 16, "ehdr", rx=2) + R(6, 26, 80, 46, "ehdr", rx=2) + R(90, 26, 44, 46, "ehdr", rx=2)
    o += PATH("M14,14 L126,14 L16,40 L110,40", "eeye2 a-draw", d=0.2)
    for i, (x, y) in enumerate([(14, 14), (20, 50), (112, 50)]): o += G("a-pop", C(x, y, 6, "ebadge") + T(x, y + 4, str(i + 1), "es eb ewhite", anchor="middle"), d=0.5 + i * 0.4)
    return o + T(70, 86, "top left first", "es eb eacc a-fi", d=1.6, anchor="middle")
def k_aud(w):
    o = ""
    for i in range(3):
        x = 34 + i * 36
        o += G("a-pop", C(x, 22, 8, "ebarP") + PATH(f"M{x-13},56 Q{x},30 {x+13},56 Z", "ebarP"), d=0.1 + i * 0.25)
    return o + T(70, 78, "who will read it?", "es eb eacc a-fi", d=1.0, anchor="middle")
def k_big(w):
    o = ""
    for i, (x, y) in enumerate([(14, 10), (60, 6), (110, 12), (24, 34), (116, 36)]):
        o += G("a-fo", G("a-go", R(x, y, 16, 12, "echip cA"), d=0.3 + i * 0.06, tx=62 - x, ty=56 - y), d=1.1)
    o += G("a-pop", R(14, 52, 112, 22, "eans") + T(70, 67, "one sentence", "es eb", anchor="middle"), d=1.2)
    return o + T(70, 88, "the message to remember", "es eacc a-fi", d=1.5, anchor="middle")
def k_junk(w):
    o = R(6, 4, 128, 70, "ejunkbox", rx=0) + "".join(f'<line x1="{20+i*22}" y1="8" x2="{20+i*22}" y2="70" class="egrid"/>' for i in range(6))
    for i, c in enumerate(["ej0", "ej1", "ej2"]):
        o += R(18, 14 + i * 18, 90 - i * 24, 12, "eshadow", rx=0) + R(14, 10 + i * 18, 90 - i * 24, 12, c, rx=0)
    o = G("a-shake", o, d=0.5)
    return o + T(70, 88, "ink with no data", "es eb ebad a-fi", d=0.9, anchor="middle")
def k_declutter(w):
    junk = R(6, 4, 128, 70, "ejunkbox", rx=0) + "".join(f'<line x1="{20+i*22}" y1="8" x2="{20+i*22}" y2="70" class="egrid"/>' for i in range(6))
    o = G("a-fo", junk, d=0.6)
    for i in range(3):
        o += R(14, 10 + i * 18, 90 - i * 24, 12, "ebarHi" if i == 0 else "ebarGrey", rx=0)
        o += G("a-fo", R(14, 10 + i * 18, 90 - i * 24, 12, ["ej0", "ej1", "ej2"][i], rx=0), d=0.9)
    return o + T(70, 88, "remove, then focus", "es eb eacc a-fi", d=1.3, anchor="middle")
def k_sowhat(w):
    return (T(8, 16, "Stunting by state", "es") + PATH("M6,12 L104,12", "elnbad a-draw", d=0.4)
            + G("a-fi", T(8, 40, "Bihar has 27 of", "es eb eacc") + T(8, 56, "the 80 worst districts", "es eb eacc"), d=0.9)
            + T(70, 82, "say the finding", "es eb egood a-fi", d=1.3, anchor="middle"))
def k_story(w):
    o = ""
    for i, t in enumerate(["context", "chart", "decide"]):
        x = 2 + i * 48
        o += G("a-pop", R(x, 28, 42, 24, "eans" if i == 2 else "estep") + T(x + 21, 44, t, "es", anchor="middle"), d=0.1 + i * 0.4)
        if i < 2: o += wA(w, x + 43, 40, x + 49, 40, d=0.3 + i * 0.4)
    return o + T(70, 78, "lead to a decision", "es eb eacc a-fi", d=1.3, anchor="middle")

WPIC = {"exploratory data analysis (EDA)": k_eda, "variable": k_variable, "unit of observation": k_unit, "hypothesis": k_hyp,
        "distribution": k_distribution, "histogram": k_hist, "bin": k_bin, "density curve": k_density, "box plot": k_box, "median": k_median,
        "quartiles (Q1, Q3) and IQR": k_quart, "outlier": k_outlier, "skewness": k_skew, "log scale": k_log,
        "scatter plot": k_scatter, "regression line": k_reg, "correlation (r)": k_r, "confounder": k_conf, "reverse causation": k_rev, "ecological fallacy": k_eco,
        "Simpson's paradox": k_simpson, "composition": k_comp, "weighted average": k_wavg, "small multiples": k_smallmult,
        "numeric variable": k_numeric, "categorical variable": k_cat, "time series": k_ts, "line chart": k_line,
        "axis": k_axis, "truncated axis": k_trunc, "dual axes": k_dual, "cherry-picking": k_cherry,
        "dashboard": k_dash, "KPI": k_kpi, "decision question": k_decq, "reading order": k_order,
        "audience": k_aud, "big idea": k_big, "chart junk": k_junk, "declutter": k_declutter, "so-what title": k_sowhat, "data storytelling": k_story}


# ======================================================================== text of each block
# words: every keyword appears in exactly one block on the page (checked below)
EASY = {
 "s1": dict(marks=[0.3, 1.0, 1.7, 2.4, 3.1, 3.8], fig=fig_s1,
   story="A doctor meeting a new patient does not operate first. She takes the pulse, looks, asks questions, and only then orders tests. <b>Exploratory data analysis</b> is that first check-up for a dataset: look at it from every side before you build any model.",
   steps=["<b>Question</b>: what decision should the data help? Here: where to start a nutrition drive.",
          "<b>Shape</b>: what is one row? NFHS-5 comes as 35,464 rows, one per district and indicator; we turn it into 341 district rows.",
          "<b>One variable</b>: look at each column alone. Stunting runs from 15.5% to 59.0%.",
          "<b>Two variables</b>: look at pairs. Districts with more schooled women have less stunting.",
          "<b>Groups</b>: compare states. Bihar's median is 42.7%, Kerala's 22.4%.",
          "<b>Findings</b>: write down what you saw. It is a <b>hypothesis</b> until a model, new data or a better design checks it."],
   words=[("exploratory data analysis (EDA)", "looking at data with charts and simple numbers before any model"),
          ("variable", "one column of the data, such as % of children stunted"),
          ("unit of observation", "what one row stands for; here one district"),
          ("hypothesis", "an idea to test, not yet a proven result")]),
 "s2": dict(marks=[0.3, 1.8, 2.6, 3.0, 4.9], fig=fig_s2,
   story="Line up all students of a class by height. A few are very short, a few very tall, most are in the middle. That spread is the <b>distribution</b>. A histogram is the photo of the line-up taken from the side; a box plot is a short summary of the same line-up.",
   steps=["Histogram: the 341 districts are dropped into 5-point <b>bins</b>. Bar height = how many districts fall in that range.",
          "Box plot on the same axis: the box runs from Q1 to Q3, the thick line is the <b>median</b>, the whiskers reach the last points within 1.5 × IQR.",
          "Two districts lie beyond the whisker, so they are drawn as dots: <b>outliers</b>.",
          "Money is different: cost per delivery has a long right tail. The mean (Rs 4,214) sits above the median (Rs 3,671).",
          "On a <b>log scale</b> the tail is pulled in and the middle spreads out. Skewness falls from 1.84 to −0.25."],
   words=[("distribution", "how the values of one variable are spread out"),
          ("histogram", "bars that count how many values fall in each range"),
          ("bin", "one range of values in a histogram, such as 30–35%"),
          ("density curve", "a smooth line drawn over a histogram; it shows the shape, not real counts"),
          ("box plot", "a box from Q1 to Q3 with a line at the median, whiskers, and dots for outliers"),
          ("median", "the middle value when all values are sorted"),
          ("quartiles (Q1, Q3) and IQR", "Q1 has a quarter of values below it, Q3 three quarters; IQR = Q3 − Q1, the middle half"),
          ("outlier", "a value far from the rest; in a box plot, beyond 1.5 × IQR from the box"),
          ("skewness", "a number for lopsidedness: positive means a long right tail"),
          ("log scale", "an axis where each equal step multiplies the value, such as ×2 or ×10")]),
 "s3": dict(marks=[0.3, 2.0, 2.8, 4.0], fig=fig_s3,
   story="Ice-cream sales and drowning go up together in summer. Ice cream does not cause drowning: hot weather drives both. A scatter plot shows that two things move together; it cannot tell you why.",
   steps=["Each dot is one real district: women's schooling across, stunting up. The dots form a cloud that falls to the right.",
          f"The <b>regression line</b> is the best straight line through the cloud. Here r = {sg(KEY['r'])}: a clear but loose downward link.",
          "<b>r</b> only says how close the dots are to a straight line: near +1 or −1 is tight, near 0 is no straight-line link.",
          "A <b>confounder</b> such as income and services can raise schooling and lower stunting at the same time. The arrow between them is a question, not a fact."],
   words=[("scatter plot", "a chart with one dot per unit and two numeric variables on the axes"),
          ("regression line", "the straight line that best fits the dots"),
          ("correlation (r)", "a number from −1 to +1 for how close dots lie to a straight line"),
          ("confounder", "a third factor that drives both variables, creating a link that is not a cause"),
          ("reverse causation", "the effect actually runs the other way: Y causes X"),
          ("ecological fallacy", "reading district averages as if they described each person")]),
 "s4": dict(marks=[0.3, 1.6, 3.0, 4.4], fig=fig_s4,
   story="Two cricket teams: Team A has the better batting average against both fast and spin bowlers. Yet Team B has the better overall average, because B faced mostly spin, which is easier. Who you faced changes the total. That is <b>Simpson's paradox</b>.",
   steps=["All workers together: State B's average wage (Rs 779) is higher than State A's (Rs 520).",
          "Compare like with like: among non-graduates A pays 400 vs 380, among graduates 1,000 vs 950. A pays more in both groups.",
          "The <b>composition</b> differs: 70% of B's workers are graduates, only 20% of A's. Graduates earn more everywhere.",
          "Each total is a <b>weighted average</b> of the group wages, so the mix, not the pay, makes B look better. (Fictional numbers.)"],
   words=[("Simpson's paradox", "a comparison of totals that reverses inside every group"),
          ("composition", "the mix of groups inside a total, such as the share of graduates"),
          ("weighted average", "an average where each group counts by its size"),
          ("small multiples", "the same small chart repeated for each group, all on the same axes")]),
 "s5": dict(marks=[0.3, 0.9, 1.5, 2.1, 2.7, 3.3], fig=fig_s5,
   story="A tailor first asks what the clothes are for, a wedding or the office, and only then picks the cloth. A chart is the same: first say what you want to know, then pick the chart that answers that question.",
   steps=["Spread of one variable → histogram or box plot.",
          "Which group is highest → bars sorted from high to low.",
          "Do two numeric variables move together → scatter plot.",
          "Change over time → <b>line chart</b>, with time across.",
          "Parts of a whole → stacked bar, or a pie with only 2–4 slices.",
          "Exact values to look up → a table."],
   words=[("numeric variable", "a variable measured as a number, such as stunting %"),
          ("categorical variable", "a variable made of names or groups, such as state"),
          ("time series", "the same measure recorded again and again over time"),
          ("line chart", "points joined in time order, best for change over time")]),
 "s6": dict(marks=[0.3, 1.5, 2.6, 3.6, 4.2], fig=fig_s6,
   story="A shopkeeper's photo of his shop, taken from a low angle, makes it look like a mall. The shop is the same; the camera angle lies. A chart's <b>axis</b> is its camera angle.",
   steps=["Real NFHS-5 means: Bihar 42.6%, Kerala 23.3%. On the left the axis starts at 20.",
          "The bars are 22.6 and 3.3 units long, so Bihar looks 6.8 times as high.",
          "On the right the axis starts at 0 and the bars show the full values.",
          "The shaded band is the part the left chart cut away.",
          "True ratio 42.6 ÷ 23.3 = 1.83. A bar's length is its value: bar axes start at 0."],
   words=[("axis", "the ruler along the side or bottom of a chart"),
          ("truncated axis", "an axis that does not start at 0, cutting part of each bar away"),
          ("dual axes", "two different y-axes on one chart, one on each side"),
          ("cherry-picking", "showing only the part of the data, such as the years, that suits your story")]),
 "s7": dict(marks=[0.3, 1.0, 2.0, 3.2, 4.0], fig=fig_s7,
   story="A car's dashboard shows only what the driver needs right now: speed, fuel, a red warning light. It does not show the engine's full history. A data dashboard is the same: a few numbers and charts for <b>one decision</b>.",
   steps=["The title is the <b>decision question</b>: where should a nutrition drive start?",
          "<b>KPI tiles</b> come first: four big numbers with labels. Only the call to action is red: 80 districts at 40%+.",
          "The main comparison: median stunting by state. Only the two states above 40% are in colour; the rest are grey.",
          "Detail last: the scatter and a table of the worst districts.",
          "The source and coverage go on the page. The badges show the <b>reading order</b>: 1, 2, 3."],
   words=[("dashboard", "one screen of a few numbers and charts that supports one decision"),
          ("KPI", "key performance indicator: a headline number that tracks a goal"),
          ("decision question", "the question the reader must answer, written as the title"),
          ("reading order", "the path the eye takes: top left first, then across and down")]),
 "s8": dict(marks=[0.3, 1.0, 2.4, 3.2, 4.4], fig=fig_s8,
   story="A good news headline tells you the point before you read the story: not 'Monsoon report' but 'Monsoon 20% short: kharif sowing at risk'. A chart title should work like a headline.",
   steps=["Context first: who is the <b>audience</b>, what should they do, and how will they see it?",
          "The cluttered version: a border, gridlines, a legend, a rainbow of colours. The eye does not know where to look.",
          "<b>Declutter</b>: remove the border, gridlines and legend; label the bars directly.",
          "Focus attention: one colour for the point (Bihar), grey for the rest.",
          "The <b>so-what title</b> states the message; the last line states the limits and the decision."],
   words=[("audience", "the people who will read the chart and act on it"),
          ("big idea", "the one sentence you want the audience to remember"),
          ("chart junk", "ink that carries no data: heavy borders, 3-D effects, decoration"),
          ("declutter", "remove everything that does not help the message"),
          ("so-what title", "a title that states the finding, not just the topic"),
          ("data storytelling", "using context, a clean chart and a message to lead to a decision")]),
}

# check: no keyword is explained twice in the Monday blocks
_all = [w.lower() for e in EASY.values() for w, _ in e["words"]]
_dup = sorted({w for w in _all if _all.count(w) > 1})
assert not _dup, f"keywords repeated: {_dup}"
for sid, e in EASY.items():
    assert 3 <= len(e["steps"]) <= 6 and len(e["steps"]) == len(e["marks"]), sid

missing = [w for e in EASY.values() for w, _ in e["words"] if w not in WPIC]
assert not missing, f"keywords without a picture: {missing}"

def card(w, m):
    return (f'<figure class="wcard" id="kw-{slug(w)}" title="Click to replay">{wsvg(w, WPIC[w](w))}'
            f'<figcaption class="wt"><b>{w}</b> = {m}</figcaption></figure>')

def block(sid, e):
    words = "".join(card(w, m) for w, m in e["words"])
    words = f'<div class="wwords"><span class="lab-title">Words to know · each picture plays when you scroll to it; click to replay</span><div class="wcards">{words}</div></div>' if words else ""
    steps = "".join(f'<li class="a-fi" data-t="{m}" style="--d:{m}s" tabindex="0" title="Jump to this step">{t}</li>'
                    for t, m in zip(e["steps"], e["marks"]))
    return (f'<!--easy-start {sid}--><div class="easy" id="easy-{sid}"><div class="easy-head"><span class="easy-tag">In plain words</span>'
            f'<span class="note">Show this picture first, then the key points.</span>'
            f'<button class="btn small replay" type="button">Replay animation</button></div>'
            f'<div class="easy-grid"><div class="easy-text"><p class="story">{e["story"]}</p></div>'
            f'<figure class="fig" data-marks="{",".join(str(m) for m in e["marks"])}"><div class="anim">{e["fig"]()}'
            f'<div class="eplay" hidden><button type="button" class="ep-play" aria-label="Pause">❚❚</button>'
            f'<button type="button" class="ep-step" title="Play the next step, then stop">Step ›</button>'
            f'<input type="range" class="ep-bar" min="0" max="1000" value="0" aria-label="Animation position">'
            f'<button type="button" class="ep-speed" title="Slow motion for class">0.5×</button></div>'
            f'<ol class="esteps">{steps}</ol></div></figure></div>{words}</div><!--easy-end {sid}-->')

def strip(day, sids):
    chips = "".join(f'<a class="kwchip" href="#kw-{slug(w)}">{H.escape(w)}</a>' for sid in sids for w, _ in EASY[sid]["words"])
    return (f'<!--kw-start {day}--><div class="kwstrip"><span class="lab-title">Keywords today · click one to jump to its picture card</span>'
            f'<div class="kwchips">{chips}</div></div><!--kw-end {day}-->')

# extra CSS for Week 4's Monday pictures, on top of the Week 1 easy CSS (own markers, so other days' scripts keep theirs)
CSS4 = r"""/*easy4m-css-start*/
.easy svg .eroad{fill:none;stroke:var(--sunk);stroke-width:14;stroke-linecap:round;stroke-linejoin:round}
.easy svg .estop{fill:var(--surface);stroke:var(--accent);stroke-width:2.5}
.easy svg .eaxis{stroke:var(--ink-2);stroke-width:1.3;fill:none}
.easy svg .egrid{stroke:var(--line);stroke-width:1;stroke-dasharray:3 3}
.easy svg .ebar{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1}
.easy svg .ebarA{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.2}
.easy svg .ebarF{fill:var(--fk-soft);stroke:var(--fk);stroke-width:1.2}
.easy svg .ebarG{fill:var(--sunk);stroke:var(--ink-2);stroke-width:1}
.easy svg .ebarP{fill:var(--pk-soft);stroke:var(--pk);stroke-width:1}
.easy svg .ebarGrey{fill:#d4d7dc;stroke:#a9aeb6;stroke-width:1}
.easy svg .ebarHi{fill:var(--accent);stroke:var(--accent);stroke-width:1}
.easy svg .ej0{fill:#e6194b}.easy svg .ej1{fill:#f58231}.easy svg .ej2{fill:#ffe119}.easy svg .ej3{fill:#3cb44b}.easy svg .ej4{fill:#42d4f4}.easy svg .ej5{fill:#911eb4}
.easy svg .ejunkbox{fill:none;stroke:var(--ink);stroke-width:3}
.easy svg .ehid{fill:var(--bad-soft);opacity:.7}
.easy svg .ecut{stroke:var(--bad);stroke-width:1.5;stroke-dasharray:6 4}
.easy svg .emed{stroke:var(--ink);stroke-width:3}
.easy svg .emedl{stroke:var(--accent);stroke-width:1.6;stroke-dasharray:5 3}
.easy svg .emeanl{stroke:var(--bad);stroke-width:1.6;stroke-dasharray:2 3}
.easy svg .elnbad{fill:none;stroke:var(--bad);stroke-width:1.6}
.easy svg .elnreg{fill:none;stroke:var(--bad);stroke-width:2.2}
.easy svg .eline{fill:none;stroke:var(--accent);stroke-width:2;stroke-linejoin:round}
.easy svg .edot{fill:var(--ink-2)} .easy svg .edotB{fill:var(--bad)} .easy svg .edotG{fill:var(--good)}
.easy svg .ebrk{fill:none;stroke:var(--ink-2);stroke-width:1.3}
.easy svg .ebrkB{fill:none;stroke:var(--bad);stroke-width:1.6}
.easy svg .ewarnF{fill:var(--bad-soft);stroke:var(--bad);stroke-width:1.6}
.easy svg .ebign{font-size:21px;font-weight:700;fill:var(--ink);font-family:var(--f-display)}
.easy svg .ebign.ebad{fill:var(--bad)}
.easy svg .ebadge{fill:var(--ink)} .easy svg .ewhite{fill:#fff}
@keyframes e-grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes e-growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.easy .a-grow{animation:e-grow .6s ease var(--d,0s) both;transform-box:fill-box;transform-origin:bottom}
.easy .a-grow-x{animation:e-growx .7s ease var(--d,0s) both;transform-box:fill-box;transform-origin:left}
/* keywords: the highlighter stroke inside the plain-words blocks too */
.easy .story b,.easy .esteps b,.eword b{background-image:linear-gradient(var(--mark),var(--mark));background-repeat:no-repeat;background-position:0 88%;background-size:100% 42%;padding:0 2px;border-radius:2px;color:var(--ink)}
.eword{border:1px solid var(--line);background:var(--paper)}
.eword b{font-weight:700}
.kwstrip{margin:12px 0 4px;padding:10px 12px;border:1px dashed var(--line);border-radius:var(--r);background:var(--paper)}
.kwchips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.kwchip{font-size:.85rem;text-decoration:none;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:2px 10px;background-image:linear-gradient(var(--mark),var(--mark));background-repeat:no-repeat;background-position:0 88%;background-size:0% 40%;transition:background-size .3s}
.kwchip:hover,.kwchip:focus{background-size:100% 40%;border-color:var(--pk)}
.easy.flash{box-shadow:0 0 0 4px var(--mark)}
/* Words to know: one card per keyword, each with its own small animated picture */
.wwords{margin-top:14px;border-top:1px dashed var(--line);padding-top:10px}
.wwords .lab-title{display:block;margin:0 0 8px}
.wcards{display:grid;grid-template-columns:repeat(auto-fill,minmax(178px,1fr));gap:10px}
.wcard{margin:0;border:1px solid var(--line);border-radius:8px;background:var(--paper);padding:6px 8px 8px;cursor:pointer;position:relative;scroll-margin-top:90px;transition:box-shadow .3s}
.wcard svg{width:100%;height:auto;display:block;font-family:var(--f-body);overflow:visible}
.wcard .wt{font-size:.86rem;line-height:1.4;margin-top:6px;color:var(--ink-2)}
.wcard .wt b{color:var(--ink);font-weight:700;background-image:linear-gradient(var(--mark),var(--mark));background-repeat:no-repeat;background-position:0 88%;background-size:100% 42%;padding:0 2px;border-radius:2px}
.wcard::after{content:"⟲";position:absolute;right:7px;top:4px;font-size:.75rem;color:var(--ink-2);opacity:0;transition:opacity .2s}
.wcard:hover::after{opacity:1}
.wcard.flash{box-shadow:0 0 0 4px var(--mark);border-color:var(--pk)}
.wcard:not(.play) *{animation-play-state:paused!important}
body.teaching .wcard .wt{font-size:1rem}
@media (prefers-reduced-motion:reduce){.wcard *{animation-duration:1ms!important;animation-delay:0s!important}}
@media print{.wcard *{animation:none!important}}
.easy svg .elens{fill:rgba(255,255,255,.35);stroke:var(--ink);stroke-width:2.2} .easy svg .elensh{stroke:var(--ink);stroke-width:3.5;stroke-linecap:round}
.easy svg .ebarFaint2{fill:var(--sunk);stroke:var(--line);stroke-width:1}
.easy svg .edens2{fill:none;stroke:var(--accent);stroke-width:2.4}
.easy svg .eshape2{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.4}
.easy svg .edotA{fill:var(--accent)} .easy svg .eptr2{fill:var(--accent)}
.easy svg .ering{fill:none;stroke:var(--ink-2);stroke-width:1.4;stroke-dasharray:4 3} .easy svg .eringB{fill:none;stroke:var(--bad);stroke-width:2}
.easy svg .ehid2{fill:var(--paper);opacity:.9} .easy svg .ehl2{fill:var(--mark);opacity:.55}
.easy svg .eaxisB{fill:none;stroke:var(--ink);stroke-width:2}
.easy svg .elineB{fill:none;stroke:var(--pk);stroke-width:2;stroke-linejoin:round} .easy svg .epk{fill:var(--pk)}
.easy svg .eshadow{fill:#9aa0a8;opacity:.6}
.easy svg .eeye2{fill:none;stroke:var(--bad);stroke-width:1.8;stroke-dasharray:5 3}
/*easy4m-css-end*/"""

JS4 = """<script>/*easy4m-js-start*/
(function(){
  // Words to know cards: play when scrolled into view, replay on click
  function play(c){ c.classList.add("play"); if (!c.getAnimations) return;
    c.getAnimations({subtree:true}).forEach(function(a){ a.currentTime = 0; a.play(); }); }
  var cards = document.querySelectorAll('.day[data-day="mon"] .wcard');
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function(es){ es.forEach(function(en){
    if (en.isIntersecting){ play(en.target); io.unobserve(en.target); } }); }, {threshold:.5}) : null;
  cards.forEach(function(c){ if (io) io.observe(c); else c.classList.add("play"); c.addEventListener("click", function(){ play(c); }); });
  // keyword chips: jump to the word's card, then flash it and play its picture
  document.querySelectorAll('.day[data-day="mon"] .kwchip').forEach(function(a){ a.addEventListener("click", function(){
    var t = document.querySelector(a.getAttribute("href")); if (!t) return;
    setTimeout(function(){ if (io) io.unobserve(t); play(t); t.classList.add("flash"); setTimeout(function(){ t.classList.remove("flash"); }, 1600); }, 350); }); });
})();
/*easy4m-js-end*/</script>"""

# ---------------------------------------------------------------- apply
css1 = re.search(r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", w1, re.S).group(0)
js1 = re.search(r"<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", w1, re.S).group(0)

MON = list(EASY)
s = re.sub(r"<!--easy-start (s\d)-->.*?<!--easy-end \1-->", "", s, flags=re.S)        # Monday blocks only
s = re.sub(r"<!--kw-start mon-->.*?<!--kw-end mon-->", "", s, flags=re.S)
s = re.sub(r"/\*easy4m-css-start\*/.*?/\*easy4m-css-end\*/", "", s, flags=re.S)
s = re.sub(r"\n?<script>/\*easy4m-js-start\*/.*?/\*easy4m-js-end\*/</script>", "", s, flags=re.S)

# the shared Week 1 player: keep exactly one copy (refresh it if present, add it if not)
def one_copy(s, pat, fresh, where):
    """Keep exactly one copy of a shared block. A copy that another day's script extended (it contains the Week 1
    text plus more) is kept as it is; a plain or outdated copy is replaced with the Week 1 original."""
    found = [m.group(0) for m in re.finditer(pat, s, re.S)]
    if not found:
        k = s.index("</style>") if where == "css" else s.rindex("</script>") + len("</script>")
        return s[:k] + ("" if where == "css" else "\n") + fresh + s[k:]
    keep = next((f for f in found if f != fresh and fresh[:-20].split("*/", 1)[1][:200] in f and len(f) > len(fresh)), fresh)
    first = True
    def rep(m):
        nonlocal first
        if first: first = False; return keep
        return ""
    return re.sub(pat, rep, s, flags=re.S)

s = one_copy(s, r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", css1, "css")
s = one_copy(s, r"\n?<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", js1, "js")

for sid, e in EASY.items():
    j = s.index(f"<!--teach-start {sid}-->")
    s = s[:j] + block(sid, e) + s[j:]

i = s.index('<div class="day" data-day="mon"')
k = s.index('<p class="keys">', i)
s = s[:k] + strip("mon", MON) + s[k:]

k = s.index("</style>"); s = s[:k] + CSS4 + s[k:]
k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS4 + s[k:]

# warn if another day already explains one of Monday's keywords
others = [w.lower() for w in re.findall(r'<span class="eword"><b>(.*?)</b>', s)]
clash = sorted({w for w in _all if others.count(w) > 1})
if clash: print("WARNING: keyword also explained on another day:", clash)

open(P, "w", encoding="utf-8").write(s)
print("Monday easy blocks:", sum(s.count(f"<!--easy-start {x}-->") for x in MON), "| keywords:", len(_all), "(all unique) | KB:", len(s.encode()) // 1024)
