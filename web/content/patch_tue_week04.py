"""Week 4 Tuesday (Lab L1, EDA and a dashboard on real NFHS-5 data): explain every step card.

For each of the 13 L1 step cards (#l1-step-1 ... #l1-step-13) this adds, inside the card:
  * "Behind the scenes": an animated picture (the Week 1 player: Play / Step / slider / 0.5x, numbered captions
    that light up in sync) showing what the code does to the data, drawn with the REAL numbers of the run;
  * "Line by line": the step's code, every line (or small group of lines) clickable, with a plain-English
    explanation beside it; every technical term is explained the first time it appears; Prev / Next / All;
  * "What the output tells us": a few bullets read from the real output.
It also adds, near the top of the Tuesday tab, an "Open in Google Colab" button for the lab notebook and a direct
download link for the dataset.

The numbers come from labs/week04/l1_eda_nfhs_dashboard/outputs (districts_wide_for_calc.csv, key_numbers.json and
the other tables) and are checked with assert lines below, so the pictures cannot drift from the lab.
Player CSS/JS: if /*easy-css-start*/ is already in the page (Monday's script puts it there) it is left alone;
otherwise the Week 1 copy is taken from web/week01_databases_sql.html.

Safe to re-run (everything sits between <!--l1x-...--> markers and /*l1x-...*/ markers).
    python web/content/patch_tue_week04.py [page.html]      default: web/week04_eda_dashboards.html"""
import csv, html, json, math, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from easy_svg import st, T, R, C, G, PATH, ARROW, svg

ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "web", "week04_eda_dashboards.html")
W1 = os.path.join(ROOT, "web", "week01_databases_sql.html")
LAB = os.path.join(ROOT, "labs", "week04", "l1_eda_nfhs_dashboard")
OUTS = os.path.join(LAB, "outputs")
STEPS = {s["n"]: s for s in json.load(open(os.path.join(ROOT, "labs", "week04", "web_steps.json"), encoding="utf-8"))["steps"]["L1"]}
KEY = json.load(open(os.path.join(OUTS, "key_numbers.json"), encoding="utf-8"))
REPO = "slxnjdhv/data-mining-bsc-economics"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/labs/week04/l1_eda_nfhs_dashboard/code/lab_l1_colab.ipynb"
COLAB_SOLVED = COLAB.replace("lab_l1_colab.ipynb", "lab_l1_colab_solved.ipynb")
GH_NB = f"https://github.com/{REPO}/blob/main/labs/week04/l1_eda_nfhs_dashboard/code/lab_l1_colab_solved.ipynb"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/labs/week04/l1_eda_nfhs_dashboard/data/nfhs5_districts_long.csv"
CSV_REL = "labs/week04/l1_eda_nfhs_dashboard/data/nfhs5_districts_long.csv"

# ================================================================ the real data (from outputs/)
D = []
with open(os.path.join(OUTS, "districts_wide_for_calc.csv"), encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        D.append({k: (row[k] if k in ("State", "District") else (float(row[k]) if row[k] else None)) for k in row})
SHORT = {"Andaman and Nicobar Island": "Andaman & Nicobar", "Dadra & Nagar Haveli and Daman & Diu": "DNH & Daman Diu",
         "Jammu and Kashmir": "Jammu & Kashmir"}
for d in D: d["ss"] = SHORT.get(d["State"], d["State"])
STUNT = [d["stunted_pct"] for d in D]
SCHOOL = [d["women_school10_pct"] for d in D]
OOP = [d["oop_delivery_rs"] for d in D if d["oop_delivery_rs"] is not None]

def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return sab / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
def skew(a):            # pandas' adjusted Fisher-Pearson skewness
    n, m, s = len(a), statistics.fmean(a), statistics.stdev(a)
    return n / ((n - 1) * (n - 2)) * sum(((x - m) / s) ** 3 for x in a)
def quart(a, q):        # numpy/pandas "linear" quantile
    a = sorted(a); p = (len(a) - 1) * q; i = int(p); f = p - i
    return a[i] + (a[min(i + 1, len(a) - 1)] - a[i]) * f
def hist(a, bins, lo=None, hi=None):
    lo = min(a) if lo is None else lo; hi = max(a) if hi is None else hi; w = (hi - lo) / bins; c = [0] * bins
    for x in a: c[min(int((x - lo) / w), bins - 1)] += 1
    return c, lo, hi

N, MED = len(D), statistics.median(STUNT)
Q1, Q3 = quart(STUNT, .25), quart(STUNT, .75)
R_ALL = pearson(SCHOOL, STUNT)
SLOPE = R_ALL * statistics.stdev(STUNT) / statistics.stdev(SCHOOL)
INTER = statistics.fmean(STUNT) - SLOPE * statistics.fmean(SCHOOL)
N40 = sum(v >= 40 for v in STUNT)
BYSTATE = {}
for d in D: BYSTATE.setdefault(d["ss"], []).append(d)
MEDS = sorted(((s, statistics.median([d["stunted_pct"] for d in g]), len(g)) for s, g in BYSTATE.items()), key=lambda t: -t[1])
MEANS = sorted(((s, statistics.fmean([d["stunted_pct"] for d in g])) for s, g in BYSTATE.items()), key=lambda t: t[1])
SM = {s: (statistics.fmean([d["women_school10_pct"] for d in g]), statistics.fmean([d["stunted_pct"] for d in g])) for s, g in BYSTATE.items()}
DM = [(d["women_school10_pct"] - SM[d["ss"]][0], d["stunted_pct"] - SM[d["ss"]][1]) for d in D]
R_BETWEEN = pearson([v[0] for v in SM.values()], [v[1] for v in SM.values()])
R_WITHIN = pearson([v[0] for v in DM], [v[1] for v in DM])
WITHIN = list(csv.reader(open(os.path.join(OUTS, "within_state_correlations.csv"), encoding="utf-8")))[1:]
CORR = list(csv.reader(open(os.path.join(OUTS, "correlation_matrix.csv"), encoding="utf-8")))
TOP10 = list(csv.reader(open(os.path.join(OUTS, "top10_stunting_districts.csv"), encoding="utf-8")))[1:]
CALC = list(csv.reader(open(os.path.join(OUTS, "states_for_calc.csv"), encoding="utf-8")))[1:]
# the pictures quote these numbers: check them against the lab's real run
assert N == KEY["n_dist"] == 341 and len(BYSTATE) == KEY["n_states"] == 21
assert round(MED, 1) == KEY["median"] and round(Q1, 1) == KEY["q1"] and round(Q3, 1) == KEY["q3"]
assert N40 == KEY["n40"] and round(R_ALL, 2) == KEY["r"] and round(SLOPE, 3) == KEY["slope"] and round(INTER, 1) == KEY["intercept"]
assert round(R_BETWEEN, 2) == KEY["r_between"] and round(R_WITHIN, 2) == KEY["r_within"]
assert round(skew(STUNT), 2) == KEY["skew_stunt"] and round(skew(OOP), 2) == KEY["skew_oop"]
assert round(skew([math.log(v) for v in OOP]), 2) == KEY["skew_logoop"] and len(OOP) == 340
assert MEDS[0][0] == "Bihar" and round(MEDS[0][1], 1) == 42.7 and round(MEDS[-1][1], 1) == 21.6
assert TOP10[0][0] == "West Khasi Hills" and CALC[0][0] == "Meghalaya"

def fmt(v, nd=1): return f"{v:.{nd}f}".replace("-", "−")
def lin(v, a, b, p, q): return p + (v - a) * (q - p) / (b - a)
def dist(name): return next(d for d in D if d["District"] == name)

# ================================================================ small drawing helpers
def tbl(x, y, widths, rows, h=22, cls="et", hdr=True):
    W, H = sum(widths), h * len(rows)
    out = [R(x, y, W, H, "etbl", rx=4)]
    if hdr: out.append(f'<rect x="{x}" y="{y}" width="{W}" height="{h}" class="ehdr"/>')
    for r in range(1, len(rows)): out.append(f'<line x1="{x}" y1="{y + r * h}" x2="{x + W}" y2="{y + r * h}" class="egl"/>')
    cx = x
    for w in widths[:-1]:
        cx += w; out.append(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y + H}" class="egl"/>')
    for r, row in enumerate(rows):
        cx = x
        for c, val in enumerate(row):
            out.append(T(cx + 5, y + r * h + h * 0.7, val, cls + (" eb" if r == 0 and hdr else "")))
            cx += widths[c]
    return "".join(out)
def L(x1, y1, x2, y2, cls, d=None):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"{st(d)}/>'
def RF(x, y, w, h, fill, cls="", d=None, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" class="{cls}" style="fill:{fill}{";--d:%ss" % d if d is not None else ""}"/>'
def bars_v(x0, base, w, counts, scale, cls, d0, dd, gap=1):
    out = []
    for i, c in enumerate(counts):
        if c: out.append(f'<rect x="{x0 + i * w:.1f}" y="{base - c * scale:.1f}" width="{w - gap:.1f}" height="{c * scale:.1f}" class="{cls} a-gy"{st(d0 + i * dd)}/>')
    return "".join(out)
def FILE(x, y, name, sub, d=None, w=150):
    b = (f'<path d="M{x},{y} h{w - 14} l14,14 v34 h-{w} z" class="ebox"/>' + T(x + 8, y + 20, name, "em eb") + T(x + 8, y + 38, sub, "es"))
    return G("a-pop", b, d=d) if d is not None else b

# ================================================================ 1 set up
def fig1():
    b = [T(10, 18, "import: open four toolboxes, each with a short nickname", "ettl")]
    for i, (lib, nick, role) in enumerate([("pandas", "as pd", "tables (DataFrames)"), ("numpy", "as np", "maths on whole columns"),
                                           ("matplotlib.pyplot", "as plt", "figures and axes"), ("seaborn", "as sns", "statistical charts")]):
        x = 10 + i * 147
        b.append(G("a-pop", R(x, 30, 139, 62, "estep", rx=8) + T(x + 8, 50, lib, "em eb") + T(x + 8, 67, nick, "em eacc eb") + T(x + 8, 84, role, "es"), d=0.4 + i * 0.3))
    b.append(T(10, 118, "Folders (paths), built with os.path.join", "et eb a-fi", d=2.0))
    for i, (nm, sub) in enumerate([("code/", "HERE: this file"), ("../data", "DATA: the CSV file"), ("../outputs", "OUT: charts saved here")]):
        x = 10 + i * 196
        b.append(G("a-pop", R(x, 126, 186, 40, "ebox", rx=6) + T(x + 10, 143, nm, "em eb") + T(x + 10, 159, sub, "es"), d=2.2 + i * 0.25))
    b.append(T(402 + 186, 182, "os.makedirs: created if missing", "es eacc a-fi", d=2.9, anchor="end"))
    b.append(T(10, 206, "Three colours, chosen once for every chart", "et eb a-fi", d=3.2))
    for i, (hexc, nm, role) in enumerate([("#2747a8", "BLUE", "what to look at"), ("#b8c2cc", "GREY", "context"), ("#b42318", "RED", "reference lines, warnings")]):
        x = 10 + i * 196
        b.append(G("a-pop", RF(x, 216, 26, 26, hexc, rx=5) + T(x + 34, 228, nm, "em eb") + T(x + 34, 242, role, "es"), d=3.4 + i * 0.25))
    b.append(G("a-fi", R(10, 258, 580, 26, "ecount", rx=6) + T(20, 276, "pandas 3.1.1 | seaborn 0.13.2 | matplotlib 3.11.2", "em eb"), d=4.3))
    return svg("l1f1", "0 0 600 290", "".join(b))

# ================================================================ 2 load and choose
def fig2():
    b = [FILE(10, 34, "nfhs5_…_long.csv", "4.1 MB of text", d=0.3, w=140)]
    b.append(ARROW(152, 58, 172, 58, "l1f2", d=0.7))
    rows = [("District", "Indicator (the full wording)", "NFHS-5"), ("Nicobar", "1. Female population … school (%)", "78.0"),
            ("Nicobar", "9. … improved sanitation (%)", "83.5"), ("Nicobar", "73. Children … stunted (%)", "21.6"),
            ("Nicobar", "74. Children … wasted (%)", "15.7")]
    b.append(G("a-fi", tbl(176, 34, [64, 214, 52], rows, h=23, cls="es") + T(176, 160, "… 35,460 more rows · 8 columns · DataFrame long", "es"), d=0.8))
    b.append(G("a-fi", R(506, 34, 44, 115, "ehla", rx=3) + T(512, 50, "num", "es eb"), d=1.6))
    for i, n in enumerate(["1", "9", "73", "74"]):
        b.append(G("a-mv", T(514, 73 + i * 23, n, "em eb eacc"), d=1.8 + i * 0.15, fx=-200))
    b.append(T(10, 112, "str.extract(r\"^(\\d+)\\.\")", "em a-fi", d=1.6))
    b.append(T(10, 128, "= the digits before", "es a-fi", d=1.6))
    b.append(T(10, 142, "the first full stop", "es a-fi", d=1.6))
    b.append(T(10, 188, "IND: keep six numbers, give each a short name", "et eb a-fi", d=2.5))
    for i, (n, nm) in enumerate([(73, "stunted_pct"), (15, "women_school10_pct"), (10, "clean_fuel_pct"),
                                 (9, "sanitation_pct"), (81, "child_anaemia_pct"), (39, "oop_delivery_rs")]):
        x, y = 10 + (i % 3) * 196, 198 + (i // 3) * 28
        b.append(G("a-pop", R(x, y, 188, 23, "echip cA", rx=5) + T(x + 8, y + 16, f"{n} → {nm}", "em"), d=2.6 + i * 0.12))
    b.append(G("a-fi", R(176, 80, 374, 23, "l1keep", rx=0), d=3.5))   # rows 9 and 73 are kept
    b.append(G("a-fi", R(176, 103, 374, 23, "l1keep", rx=0), d=3.5))
    b.append(G("a-dim", R(176, 57, 374, 23, "erowb", rx=0) + T(181, 73, "Nicobar", "es") + T(245, 73, "1. Female population … school (%)", "es"), d=3.5))
    b.append(G("a-dim", R(176, 126, 374, 23, "erowb", rx=0) + T(181, 142, "Nicobar", "es") + T(245, 142, "74. Children … wasted (%)", "es"), d=3.5))
    b.append(G("a-pop", R(10, 256, 580, 28, "ecount", rx=6) + T(300, 275, "isin(IND): 35,464 rows → 2,046 rows = 341 districts × 6 indicators", "et eb", anchor="middle"), d=4.0))
    return svg("l1f2", "0 0 600 290", "".join(b))

# ================================================================ 3 not shown → NaN, then pivot
def fig3():
    b = [T(10, 18, "long: 1 row per district × indicator", "es eb"), T(228, 18, "wide: 1 row per district", "es eb a-fi", d=1.9)]
    nic = dist("Nicobar"); pra = dist("Prakasam")
    left = [("9", "83.5"), ("10", "56.9"), ("15", "53.5"), ("39", "2278"), ("73", "21.6"), ("81", "37.7")]
    assert [float(v) for _, v in left] == [nic["sanitation_pct"], nic["clean_fuel_pct"], nic["women_school10_pct"], nic["oop_delivery_rs"], nic["stunted_pct"], nic["child_anaemia_pct"]]
    b.append(tbl(10, 26, [86, 36, 56], [("District", "num", "value")] + [("Nicobar", n, "") for n, _ in left] + [("Prakasam", "39", "")], h=22, cls="es"))
    # right table
    cols = [("District", 68), ("73", 50), ("15", 50), ("10", 46), ("9", 46), ("81", 50), ("39", 54)]
    names = ["", "stunt", "school", "fuel", "sanit", "anaem", "oop"]
    xs = [228]
    for _, w in cols[:-1]: xs.append(xs[-1] + w)
    b.append(G("a-fi", tbl(228, 26, [w for _, w in cols], [("District", "", "", "", "", "", ""), ("Nicobar", "", "", "", "", "", ""), ("Prakasam", "", "", "", "", "", "")], h=22, cls="es"), d=1.9))
    for i, (n, nm) in enumerate(zip([c for c, _ in cols][1:], names[1:])):
        b.append(G("a-fo", G("a-fi", T(xs[i + 1] + 5, 41, n, "em eb eacc"), d=1.9), d=4.3))
        b.append(G("a-fi", T(xs[i + 1] + 5, 41, nm, "es eb eacc"), d=4.6))
    order = {"73": 1, "15": 2, "10": 3, "9": 4, "81": 5, "39": 6}
    for i, (n, v) in enumerate(left):
        y0 = 48 + i * 22 + 15.4; x0 = 10 + 86 + 36 + 5
        tx = xs[order[n]] + 5 - x0; ty = 48 + 15.4 - y0
        b.append(G("a-go", T(x0, y0, v, "em eb"), d=2.2 + i * 0.25, tx=tx, ty=ty))
    # Prakasam: the note, then NaN
    py = 48 + 6 * 22
    b.append(G("a-fi", R(10, 208, 178, 36, "ewarn", rx=5) + T(16, 223, "note: Percentage not shown;", "es ebad") + T(16, 238, "fewer than 25 cases", "es ebad"), d=0.4))
    b.append(G("a-pop", T(137, py + 15.4, "NaN", "em eb ebad"), d=1.2))
    for i, k in enumerate(["stunted_pct", "women_school10_pct", "clean_fuel_pct", "sanitation_pct", "child_anaemia_pct"]):
        b.append(G("a-fi", T(xs[i + 1] + 5, 70 + 15.4, fmt(pra[k]), "em"), d=3.8))
    b.append(G("a-go", T(137, py + 15.4, "NaN", "em eb ebad"), d=3.8, tx=xs[6] - 132, ty=70 - py))
    b.append(T(228, 136, "pivot_table(index=[State, District], columns=num)", "em a-fi", d=1.9))
    b.append(T(228, 156, "then rename(columns=IND): numbers → short names", "es a-fi", d=4.6))
    b.append(G("a-pop", R(228, 186, 364, 50, "ecount", rx=6) + T(410, 206, "2,046 rows → 341 rows × 8 columns", "et eb", anchor="middle") +
               T(410, 226, "one NaN left: oop_delivery_rs of Prakasam", "es", anchor="middle"), d=5.3))
    b.append(T(10, 262, "mask(not_shown): a value the survey did not publish becomes NaN (missing), never a number.", "es a-fi", d=1.2))
    b.append(T(10, 278, "Why (State, District)? Aurangabad is a district in both Bihar and Maharashtra.", "es a-fi", d=5.3))
    return svg("l1f3", "0 0 600 286", "".join(b))

# ================================================================ 4 describe and skew
def fig4():
    b = []
    cs, lo, hi = hist(STUNT, 20)
    x0, x1, base = 20, 280, 150
    b.append(T(20, 18, "stunted_pct (%)", "et eb"))
    b.append(bars_v(x0, base, (x1 - x0) / 20, cs, 2.6, "l1bar", 0.2, 0.03))
    b.append(L(x0, base, x1, base, "l1ax"))
    for v in (20, 30, 40, 50): b.append(T(lin(v, lo, hi, x0, x1), base + 14, str(v), "es", anchor="middle"))
    xm, xa = lin(MED, lo, hi, x0, x1), lin(statistics.fmean(STUNT), lo, hi, x0, x1)
    b.append(L(xm, 40, xm, base, "l1med a-fi", d=1.4)); b.append(L(xa, 40, xa, base, "l1mean a-fi", d=1.4))
    b.append(T(xm - 4, 36, "median 33.8", "es ebad a-fi", d=1.4, anchor="end")); b.append(T(xa + 4, 36, "mean 34.15", "es eacc a-fi", d=1.4))
    co, lo2, hi2 = hist(OOP, 25)
    x2, x3 = 320, 580
    b.append(T(320, 18, "oop_delivery_rs (Rs)", "et eb"))
    b.append(bars_v(x2, base, (x3 - x2) / 25, co, 2.0, "l1bar", 0.2, 0.03))
    b.append(L(x2, base, x3, base, "l1ax"))
    for v, lab in ((1000, "1,000"), (5000, "5,000"), (10000, "10,000"), (15000, "15,000")): b.append(T(lin(v, lo2, hi2, x2, x3), base + 14, lab, "es", anchor="middle"))
    xm2, xa2 = lin(statistics.median(OOP), lo2, hi2, x2, x3), lin(statistics.fmean(OOP), lo2, hi2, x2, x3)
    b.append(L(xm2, 40, xm2, base, "l1med a-fi", d=2.4)); b.append(L(xa2, 40, xa2, base, "l1mean a-fi", d=2.4))
    b.append(T(xm2 - 3, 36, "median 3,671", "es ebad a-fi", d=2.4, anchor="end")); b.append(T(xa2 + 3, 36, "mean 4,214", "es eacc a-fi", d=2.4))
    b.append(G("a-fi", PATH(f"M{x3 - 50},{base - 34} C{x3 - 90},{base - 64} {xa2 + 60},{60} {xa2 + 8},{58}", "elnb") +
               T(x3, base - 20, "Manipur tail pulls", "es ebad", anchor="end") + T(x3, base - 7, "the mean up", "es ebad", anchor="end"), d=2.8))
    rows = [("describe().T + skew", "count", "mean", "median", "std", "skew"),
            ("stunted_pct", "341", "34.15", "33.8", "8.17", "0.21"),
            ("oop_delivery_rs", "340", "4213.95", "3671.0", "2590.24", "1.84")]
    b.append(G("a-mv", tbl(10, 178, [150, 52, 74, 70, 74, 52], rows, h=24, cls="em"), d=3.4, fy=12))
    b.append(G("a-pop", R(431, 227, 50, 22, "ewarn", rx=4), d=4.2))
    b.append(G("a-fi", T(10, 268, "skew ≈ 0: symmetric (mean ≈ median).  skew 1.84: long right tail (mean > median).", "et eb"), d=4.2))
    b.append(G("a-fi", T(10, 284, "count 340: describe() skips the one NaN.", "es"), d=4.6))
    return svg("l1f4", "0 0 600 290", "".join(b))

# ================================================================ 5 histogram, density, box plot
def fig5():
    b = []
    lo, hi = 12.0, 62.0
    cs, hlo, hhi = hist(STUNT, 20)
    panels = [(10, "histplot: 20 bins"), (210, "kdeplot: smoothed"), (410, "boxplot: quartiles")]
    for i, (px, t) in enumerate(panels):
        b.append(G("a-fi", R(px, 26, 180, 160, "ebox", rx=6) + T(px + 8, 44, t, "es eb"), d=[0.3, 1.5, 2.7][i]))
        b.append(G("a-fi", L(px + 10, 160, px + 170, 160, "l1ax") + "".join(T(lin(v, lo, hi, px + 10, px + 170), 176, str(v), "es", anchor="middle") for v in (20, 30, 40, 50)), d=[0.3, 1.5, 2.7][i]))
    # histogram
    px = 10; w = (lin(hhi, lo, hi, px + 10, px + 170) - lin(hlo, lo, hi, px + 10, px + 170)) / 20
    b.append(bars_v(lin(hlo, lo, hi, px + 10, px + 170), 160, w, cs, 2.6, "l1bar", 0.45, 0.04))
    # density (Gaussian KDE, Scott's bandwidth, as seaborn)
    h = statistics.stdev(STUNT) * N ** (-0.2)
    xsv = [lo + i * (hi - lo) / 80 for i in range(81)]
    dens = [sum(math.exp(-0.5 * ((x - v) / h) ** 2) for v in STUNT) / (N * h * math.sqrt(2 * math.pi)) for x in xsv]
    top = max(dens); px = 210
    pts = [(lin(x, lo, hi, px + 10, px + 170), 160 - 95 * dv / top) for x, dv in zip(xsv, dens)]
    dpath = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    b.append(G("a-fi", f'<path d="{dpath} L{pts[-1][0]:.1f},160 L{pts[0][0]:.1f},160 z" class="l1area"/>', d=2.1))
    b.append(PATH(dpath, "l1curve a-draw", d=1.6))
    # box plot
    px = 410; X = lambda v: lin(v, lo, hi, px + 10, px + 170)
    up = max(v for v in STUNT if v <= Q3 + 1.5 * (Q3 - Q1)); dn = min(v for v in STUNT if v >= Q1 - 1.5 * (Q3 - Q1))
    outl = sorted(v for v in STUNT if v > up or v < dn)
    assert (round(up, 1), round(dn, 1), outl) == (55.3, 15.5, [57.6, 59.0])
    yb = 88
    b.append(G("a-fi", L(X(dn), yb, X(Q1), yb, "l1ax") + L(X(Q3), yb, X(up), yb, "l1ax") + L(X(dn), yb - 8, X(dn), yb + 8, "l1ax") + L(X(up), yb - 8, X(up), yb + 8, "l1ax"), d=3.1))
    b.append(G("a-pop", f'<rect x="{X(Q1):.1f}" y="{yb - 18}" width="{X(Q3) - X(Q1):.1f}" height="36" class="l1box"/>' + L(X(MED), yb - 18, X(MED), yb + 18, "l1ax l1thick"), d=2.9))
    for v in outl: b.append(C(f"{X(v):.1f}", yb, 3, "l1out a-pop", d=3.4))
    b.append(G("a-fi", T(X(Q1) - 2, yb - 24, "Q1 28.3", "es", anchor="end") + T(X(Q3) + 2, yb - 24, "Q3 39.6", "es", anchor="start") +
               T(X(MED), yb + 32, "median 33.8", "es eb", anchor="middle") + T(X(up), yb + 47, "whisker ends 55.3", "l1sm", anchor="end") +
               T(588, yb + 32, "outliers", "es ebad", anchor="end"), d=3.5))
    # IQR bracket
    b.append(G("a-fi", PATH(f"M{X(Q1):.1f},{yb + 52} v6 H{X(Q3):.1f} v-6", "eln") + T((X(Q1) + X(Q3)) / 2, yb + 69, "IQR 11.3", "es eacc eb", anchor="middle"), d=4.7))
    # red median lines on panels 1 and 2
    for px in (10, 210):
        xm = lin(MED, lo, hi, px + 10, px + 170)
        b.append(L(xm, 52, xm, 160, "l1med a-fi", d=4.0))
    b.append(G("a-fi", T(105, 202, "axvline(med): red dashed line at the median, 33.8%", "es ebad", anchor="start"), d=4.0))
    b.append(G("a-pop", R(10, 214, 580, 28, "ecount", rx=6) + T(300, 233, "Q1 = 28.3, median = 33.8, Q3 = 39.6, IQR = 11.3, skew = 0.21", "em eb", anchor="middle"), d=4.7))
    b.append(T(10, 262, "One column, 341 numbers, three pictures: counts per bin, a smooth shape, and five numbers plus outliers.", "es a-fi", d=5.2))
    return svg("l1f5", "0 0 600 270", "".join(b))

# ================================================================ 6 normal vs log scale
def fig6():
    b = []
    co, lo, hi = hist(OOP, 25)
    x0, x1, base = 15, 285, 160
    b.append(G("a-fi", T(15, 20, "Normal scale: equal steps = equal rupees", "es eb"), d=0.2))
    b.append(bars_v(x0, base, (x1 - x0) / 25, co, 1.9, "l1bar", 0.3, 0.03))
    b.append(L(x0, base, x1, base, "l1ax"))
    for v, lab in ((1000, "1k"), (5000, "5k"), (10000, "10k"), (15000, "15k")): b.append(T(lin(v, lo, hi, x0, x1), base + 14, lab, "es", anchor="middle"))
    xm = lin(statistics.median(OOP), lo, hi, x0, x1); b.append(L(xm, 40, xm, base, "l1med a-fi", d=1.2))
    xa, xb = lin(13144, lo, hi, x0, x1), lin(18578, lo, hi, x0, x1)
    b.append(G("a-fi", PATH(f"M{xa:.1f},{base - 18} v-6 H{xb:.1f} v6", "elnb") + T(x1, base - 30, "5 Manipur districts", "es ebad", anchor="end") +
               T(x1, base - 44, "Rs 13,144–18,578", "es ebad", anchor="end"), d=1.2))
    b.append(G("a-fi", T(15, 196, "skew 1.84: most districts squeezed", "et eb") + T(15, 212, "into the left third of the axis", "es"), d=1.5))
    # log
    L10 = [math.log10(v) for v in OOP]; cl, llo, lhi = hist(L10, 25)
    x2, x3 = 315, 585
    b.append(G("a-fi", T(315, 20, "log_scale=True: equal steps = equal ratios", "es eb"), d=1.8))
    b.append(bars_v(x2, base, (x3 - x2) / 25, cl, 1.9, "l1bar", 1.9, 0.03))
    b.append(L(x2, base, x3, base, "l1ax"))
    LX = lambda v: lin(math.log10(v), llo, lhi, x2, x3)
    for v, lab in ((500, "500"), (1000, "1k"), (2000, "2k"), (5000, "5k"), (10000, "10k")): b.append(T(LX(v), base + 14, lab, "es", anchor="middle"))
    b.append(L(LX(statistics.median(OOP)), 40, LX(statistics.median(OOP)), base, "l1med a-fi", d=2.6))
    for a, c in ((1000, 2000), (5000, 10000)):
        b.append(G("a-fi", PATH(f"M{LX(a):.1f},{base + 22} v6 H{LX(c):.1f} v-6", "eln"), d=3.1))
    b.append(G("a-fi", T(LX(1414), base + 42, "×2", "es eacc eb", anchor="middle") + T(LX(7071), base + 42, "×2", "es eacc eb", anchor="middle") +
               T(315, 222, "1k→2k is as wide as 5k→10k", "es eacc"), d=3.1))
    b.append(G("a-fi", T(315, 244, "skew of log: −0.25, close to symmetric", "et eb"), d=3.6))
    b.append(G("a-pop", R(10, 254, 580, 28, "ecount", rx=6) + T(300, 273, "The log changes the axis, not the data: every district keeps its rupee value.", "et eb", anchor="middle"), d=4.2))
    b.append(T(xm + 3, 50, "median Rs 3,671", "es ebad a-fi", d=1.2))
    return svg("l1f6", "0 0 600 290", "".join(b))

# ================================================================ 7 scatter, r, line
def fig7():
    b = []
    X = lambda v: lin(v, 10, 90, 60, 420); Y = lambda v: lin(v, 10, 62, 268, 24)
    b.append(L(60, 268, 420, 268, "l1ax") + L(60, 24, 60, 268, "l1ax"))
    for v in (20, 40, 60, 80): b.append(T(X(v), 282, str(v), "es", anchor="middle"))
    for v in (20, 30, 40, 50, 60): b.append(T(54, Y(v) + 4, str(v), "es", anchor="end"))
    b.append(T(240, 298, "women with 10+ years of schooling (%)  →  x", "es", anchor="middle"))
    b.append(f'<text x="16" y="146" class="es" text-anchor="middle" transform="rotate(-90 16 146)">stunted (%)  →  y</text>')
    groups = [[], [], [], [], []]
    for d in D:
        k = min(int((d["women_school10_pct"] - 10) / 16), 4); groups[k].append(d)
    for k, g in enumerate(groups):
        b.append(G("a-fi", "".join(f'<circle cx="{X(d["women_school10_pct"]):.1f}" cy="{Y(d["stunted_pct"]):.1f}" r="2.4" class="l1dot"/>' for d in g), d=0.3 + k * 0.25))
    sit = dist("Sitamarhi"); nic = dist("Nicobar")
    b.append(G("a-pop", C(f"{X(sit['women_school10_pct']):.1f}", f"{Y(sit['stunted_pct']):.1f}", 5, "l1ring") + T(X(sit["women_school10_pct"]) + 8, Y(sit["stunted_pct"]) - 6, "Sitamarhi (19.2, 54.2)", "es eb"), d=1.7))
    b.append(G("a-pop", C(f"{X(nic['women_school10_pct']):.1f}", f"{Y(nic['stunted_pct']):.1f}", 5, "l1ring") + T(X(nic["women_school10_pct"]) + 8, Y(nic["stunted_pct"]) + 16, "Nicobar (53.5, 21.6)", "es eb"), d=1.7))
    xa, xb = 13.9, 85.8
    b.append(PATH(f"M{X(xa):.1f},{Y(INTER + SLOPE * xa):.1f} L{X(xb):.1f},{Y(INTER + SLOPE * xb):.1f}", "l1fit a-draw", d=3.0))
    xs, xe = 60, 70; ys, ye = INTER + SLOPE * xs, INTER + SLOPE * xe
    b.append(G("a-fi", PATH(f"M{X(xs):.1f},{Y(ys):.1f} H{X(xe):.1f} V{Y(ye):.1f}", "eln") + T((X(xs) + X(xe)) / 2, Y(ys) - 5, "+10", "es eacc eb", anchor="middle") +
               T(X(xe) + 4, (Y(ys) + Y(ye)) / 2 + 12, "−3.1", "es ebad eb"), d=4.0))
    side = 440
    b.append(G("a-fi", R(side, 30, 152, 66, "ebox", rx=6) + T(side + 8, 48, "x.corr(y)", "em eb") + T(side + 8, 70, "r = −0.554", "ettl") + T(side + 8, 88, "moderate, negative", "es"), d=2.2))
    b.append(G("a-fi", R(side, 104, 152, 80, "ebox", rx=6) + T(side + 8, 122, "np.polyfit(x, y, 1)", "em eb") + T(side + 8, 142, "stunted =", "es") +
               T(side + 8, 158, "46.70 − 0.307 × x", "em eb ebad") + T(side + 8, 176, "least-squares line", "es"), d=3.0))
    b.append(G("a-fi", R(side, 192, 152, 62, "ebox", rx=6) + T(side + 8, 210, "10 points more school", "es") + T(side + 8, 226, "→ 3.1 points less", "es eb") + T(side + 8, 244, "stunting, on average", "es"), d=4.0))
    b.append(G("a-pop", R(side, 262, 152, 40, "ewarn", rx=6) + T(side + 8, 278, "association across", "es eb ebad") + T(side + 8, 294, "districts, not cause", "es eb ebad"), d=4.8))
    return svg("l1f7", "0 0 600 306", "".join(b))

# ================================================================ 8 correlation heatmap
def rdbu(r):
    neg, mid, pos = (33, 102, 172), (247, 247, 247), (178, 24, 43)
    a, c = (mid, neg) if r < 0 else (mid, pos); t = min(abs(r), 1)
    return "#%02x%02x%02x" % tuple(round(a[i] + (c[i] - a[i]) * t) for i in range(3))
def fig8():
    b = []
    names = ["stunted", "school10", "clean fuel", "sanitation", "anaemia", "oop Rs"]
    M = [[float(v) for v in row[1:]] for row in CORR[1:]]
    x0, y0, cw, ch = 118, 40, 50, 34
    for j, nm in enumerate(["stunted", "school", "fuel", "sanit.", "anaem.", "oop"]): b.append(T(x0 + j * cw + cw / 2, y0 - 8, nm, "es eb", anchor="middle"))
    for i, nm in enumerate(names): b.append(T(x0 - 6, y0 + i * ch + 21, nm, "es eb", anchor="end"))
    for i in range(6):
        cells = []
        for j in range(6):
            r = M[i][j]
            cells.append(RF(x0 + j * cw, y0 + i * ch, cw - 2, ch - 2, rdbu(r), rx=3) +
                         T(x0 + j * cw + cw / 2 - 1, y0 + i * ch + 21, fmt(r, 2), "es " + ("l1wt" if abs(r) >= 0.5 else ""), anchor="middle"))
        b.append(G("a-fi", "".join(cells), d=0.3 + i * 0.25))
    b.append(G("a-fi", R(x0 - 2, y0 - 2, 6 * cw + 2, ch + 2, "eframe", rx=4), d=2.3))
    b.append(G("a-fi", R(x0 + 2 * cw - 2, y0 + ch - 2, cw + 2, ch + 2, "eframe", rx=4) + R(x0 + 3 * cw - 2, y0 + ch - 2, cw + 2, ch + 2, "eframe", rx=4), d=3.3))
    b.append(G("a-fi", R(x0 + 5 * cw - 2, y0 - 2, cw + 2, ch + 2, "ewarn", rx=4), d=4.2))
    # colour scale
    lx = 440
    b.append(T(lx, 40, "cmap=\"RdBu_r\", −1 … +1", "es eb"))
    for k in range(21):
        r = -1 + k * 0.1
        b.append(RF(lx + k * 7, 48, 7, 14, rdbu(r)))
    b.append(T(lx, 76, "−1", "es") + T(lx + 73, 76, "0", "es", anchor="middle") + T(lx + 147, 76, "+1", "es", anchor="end"))
    b.append(G("a-fi", T(lx, 110, "Row 1: stunting goes with", "es eb") + T(lx, 126, "less schooling −0.55,", "es") +
               T(lx, 142, "worse sanitation −0.49,", "es") + T(lx, 158, "more anaemia +0.35", "es"), d=2.3))
    b.append(G("a-fi", T(lx, 186, "The causes move together:", "es eb") + T(lx, 202, "school–fuel 0.58,", "es") + T(lx, 218, "school–sanitation 0.55", "es"), d=3.3))
    b.append(G("a-fi", T(lx, 246, "oop −0.39: richer districts", "es ebad eb") + T(lx, 262, "pay more and have less", "es ebad") + T(lx, 278, "stunting. Not an effect.", "es ebad"), d=4.2))
    b.append(T(118, 268, "corr(): r for all 15 pairs; diagonal = 1", "es a-fi", d=0.3))
    return svg("l1f8", "0 0 600 286", "".join(b))

# ================================================================ 9 groupby state → median → sorted bars
def fig9():
    b = [T(10, 18, "df: 341 districts, mixed", "es eb"),
         G("a-fi", R(130, 26, 116, 118, "egroup", rx=8) + T(138, 46, "Bihar · 38", "es eb"), d=0.2),
         G("a-fi", R(130, 152, 116, 118, "egroup", rx=8) + T(138, 172, "Kerala · 14", "es eb"), d=0.2)]
    picks = [("Sitamarhi", "B"), ("Alappuzha", "K"), ("Araria", "B"), ("Ernakulam", "K"), ("Patna", "B"), ("Kannur", "K")]
    slot = {"B": 0, "K": 0}
    for i, (nm, s) in enumerate(picks):
        d = dist(nm); y = 28 + i * 28
        gy = (58 if s == "B" else 184) + slot[s] * 24; slot[s] += 1
        chip = R(10, y, 104, 22, "echip " + ("cM" if s == "B" else "cA"), rx=5) + T(16, y + 15, f"{nm} {fmt(d['stunted_pct'])}", "es eb")
        b.append(G("a-go", chip, d=0.4 + i * 0.15, tx=126, ty=gy - y))
    b.append(T(138, 138, "+ 35 more", "es a-fi", d=1.3)); b.append(T(138, 264, "+ 11 more", "es a-fi", d=1.3))
    b.append(T(10, 200, "groupby(", "em eb eacc a-fi", d=0.4))
    b.append(T(10, 214, "\"state_short\")", "em eb eacc a-fi", d=0.4))
    b.append(T(10, 230, "split: 21 groups", "es a-fi", d=0.4))
    b.append(G("a-pop", R(10, 238, 112, 60, "ecount", rx=6) + T(16, 255, ".agg(median=…)", "em eb") + T(16, 272, "Bihar 42.7", "es eb") + T(16, 289, "Kerala 22.4", "es eb"), d=1.9))
    # sorted bars of all 21 medians
    bx, lw = 360, 210
    b.append(T(256, 18, "combine + sort_values(\"median\", ascending=False)", "es eb a-fi", d=2.6))
    BX = lambda v: bx + v / 45 * lw
    for i, (s, m, n) in enumerate(MEDS):
        y = 28 + i * 12.6
        cls = "l1barx" + (" l1hl" if s in ("Bihar", "Kerala") else "")
        b.append(G("a-fi", T(bx - 4, y + 9, f"{s} ({n})", "l1sm" + (" eb" if s in ("Bihar", "Kerala") else ""), anchor="end"), d=2.7 + i * 0.05))
        b.append(f'<rect x="{bx}" y="{y:.1f}" width="{BX(m) - bx:.1f}" height="10" class="{cls} a-gx"{st(2.7 + i * 0.05)}/>')
        b.append(T(BX(m) + 3, y + 9, fmt(m), "l1sm a-fi", d=2.9 + i * 0.05))
    xm = BX(MED)
    b.append(L(xm, 26, xm, 296, "l1med a-fi", d=4.1))
    b.append(T(xm + 3, 300, "all districts 33.8", "l1sm ebad a-fi", d=4.1))
    return svg("l1f9", "0 0 600 304", "".join(b))

# ================================================================ 10 within vs between
def fig10():
    b = [T(10, 18, "1 · r inside each big state", "es eb")]
    zx = 150
    for i, (s, n, r) in enumerate(WITHIN):
        r = float(r); y = 30 + i * 24
        b.append(T(zx - 50, y + 13, s.replace("Jammu & Kashmir", "J & K"), "es", anchor="end"))
        if r < 0: b.append(f'<rect x="{zx + r * 70:.1f}" y="{y}" width="{-r * 70:.1f}" height="16" class="l1bar l1gl a-gx"{st(0.3 + i * 0.12)}/>')
        else: b.append(f'<rect x="{zx}" y="{y}" width="{r * 70:.1f}" height="16" class="l1barr a-gx"{st(0.3 + i * 0.12)}/>')
        b.append(T(zx + 4 if r < 0 else zx + r * 70 + 4, y + 13, fmt(r, 2), "es eb a-fi" + (" ebad" if r > 0 else ""), d=0.4 + i * 0.12))
    b.append(L(zx, 26, zx, 226, "l1ax"))
    b.append(T(10, 246, "7 of 8 negative: no reversal", "es eb a-fi", d=1.4))
    def panel(px, pts, rr, title, d0, sub):
        xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
        ax, bx_ = min(xs_), max(xs_); ay, by = min(ys_), max(ys_)
        X = lambda v: lin(v, ax - 2, bx_ + 2, px + 8, px + 172); Y = lambda v: lin(v, ay - 2, by + 2, 226, 58)
        out = [R(px, 26, 180, 212, "ebox", rx=6), T(px + 8, 44, title, "es eb")]
        sl = rr * statistics.stdev(ys_) / statistics.stdev(xs_); ic = statistics.fmean(ys_) - sl * statistics.fmean(xs_)
        dots = "".join(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{3.2 if len(pts) < 30 else 1.9}" class="l1dot"/>' for x, y in pts)
        line = f'<path d="M{X(ax):.1f},{Y(ic + sl * ax):.1f} L{X(bx_):.1f},{Y(ic + sl * bx_):.1f}" class="l1fit"/>'
        return G("a-fi", "".join(out) + dots, d=d0) + G("a-fi", line + T(px + 172, 236 - 4, f"r = {fmt(rr, 2)}", "et eb ebad", anchor="end"), d=d0 + 0.6) + G("a-fi", T(px + 8, 254, sub, "l1sm"), d=d0)
    b.append(panel(212, list(SM.values()), R_BETWEEN, "2 · between: 21 state means", 1.9, "x school, y stunting: state means"))
    b.append(panel(408, DM, R_WITHIN, "3 · within: minus state mean", 3.1, "each district − its state mean"))
    b.append(G("a-pop", R(10, 264, 580, 30, "ecount", rx=6) + T(300, 284, "All districts −0.55  =  partly between states (−0.65), partly within (−0.42)", "et eb", anchor="middle"), d=4.3))
    return svg("l1f10", "0 0 600 300", "".join(b))

# ================================================================ 11 f-strings fill the findings
def fig11():
    CW = 7.0
    b = [T(10, 18, "Numbers computed in Steps 5–10", "es eb")]
    vals = [("len(df)", "341"), ("med", "33.8"), ("q1", "28.3"), ("q3", "39.6"), ("n40", "80"), ("by40", "27 Bihar")]
    chip_x = {}
    for i, (k, v) in enumerate(vals):
        x = 10 + i * 97
        chip_x[k] = x
        b.append(G("a-pop", R(x, 26, 90, 40, "echip cA", rx=6) + T(x + 6, 42, k, "em") + T(x + 6, 59, v, "em eb"), d=0.3 + i * 0.12))
    b.append(T(10, 92, "Template (an f-string): text with {slots}", "es eb a-fi", d=1.0))
    lines = [["1. Child stunting is high and varies widely: across ", ("len(df)", "341"), " Phase 1"],
             ["districts the median is ", ("med", "33.8"), "% (middle half ", ("q1", "28.3"), "% to ", ("q3", "39.6"), "%),"],
             ["and ", ("n40", "80"), " districts have 40% or more of children under five"],
             ["stunted; ", ("by40", "27"), " of them are in Bihar and 11 in Gujarat."]]
    k = 0
    for li, parts in enumerate(lines):
        x, y = 10, 116 + li * 26
        for p in parts:
            if isinstance(p, str):
                b.append(T(x, y, html.escape(p).replace(" ", "&#160;"), "em a-fi", d=1.0)); x += len(p) * CW
            else:
                name, v = p; slot = "{" + name + ("" if name in ("len(df)", "n40", "by40") else ":.1f") + "}"
                w = max(len(slot), len(v)) * CW + 6
                b.append(G("a-fi", R(x - 2, y - 14, w, 19, "ehla", rx=3), d=1.0))
                b.append(G("a-fo", G("a-fi", T(x + 1, y, slot, "em eacc"), d=1.0), d=2.0 + k * 0.3))
                tx = x + 1 - (chip_x[name] + 6); ty = y - 59
                b.append(G("a-go", G("a-fi", T(chip_x[name] + 6, 59, v, "em eb ebad"), d=1.9 + k * 0.3), d=2.0 + k * 0.3, tx=tx, ty=ty))
                x += w + 2; k += 1
    b.append(G("a-fi", T(10, 228, "2. … (r = −0.55; 10 points more schooling goes with 3.1 points less stunting) …", "em"), d=4.2))
    b.append(G("a-fi", T(10, 246, "3. … from 42.7% (Bihar) to 21.6% (Andaman & Nicobar) … inside states (r = −0.42) …", "em"), d=4.4))
    b.append(FILE(10, 258, "three_findings.txt", "", d=5.0, w=170).replace('h34', 'h22').replace('v34', 'v22'))
    b.append(T(190, 276, "\"\\n\".join(findings): one finding per line, saved with open(…, \"w\")", "es a-fi", d=5.0))
    return svg("l1f11", "0 0 600 290", "".join(b))

# ================================================================ 12 the dashboard grid
def fig12():
    b = []
    X0, Y0, W, H = 20, 10, 560, 315
    b.append(R(X0, Y0, W, H, "ebox", rx=4))
    b.append(T(X0 + W, Y0 + H + 14, "figsize=(16, 9): a 16:9 sheet", "es", anchor="end"))
    # gridspec geometry (same fractions as the code)
    gl, gr, gt, gb = 0.1, 0.985, 0.86, 0.1
    hr, wr = [0.55, 1.6, 1.6], [1, 1.1, 1.1, 1.45]
    hs, ws = 0.6, 0.3
    tot_h = (gt - gb); cell_h = tot_h / (sum(hr) + hs * (len(hr) - 1) * statistics.fmean(hr) / statistics.fmean(hr))
    # matplotlib: hspace is a fraction of the average row height
    avg_h = tot_h / (len(hr) + hs * (len(hr) - 1)); rh = [avg_h * len(hr) * r / sum(hr) for r in hr]; gap_h = hs * avg_h
    tot_w = gr - gl; avg_w = tot_w / (len(wr) + ws * (len(wr) - 1)); cw = [avg_w * len(wr) * r / sum(wr) for r in wr]; gap_w = ws * avg_w
    def cell(r0, r1, c0, c1):
        top = gt - sum(rh[:r0]) - gap_h * r0; bot = gt - sum(rh[:r1 + 1]) - gap_h * r1
        lft = gl + sum(cw[:c0]) + gap_w * c0; rgt = gl + sum(cw[:c1 + 1]) + gap_w * c1
        return X0 + lft * W, Y0 + (1 - top) * H, (rgt - lft) * W, (top - bot) * H
    for r in range(3):
        for c in range(4):
            x, y, w, h = cell(r, r, c, c)
            b.append(R(f"{x:.1f}", f"{y:.1f}", f"{w:.1f}", f"{h:.1f}", "l1gs a-fi", d=0.3, rx=2))
            b.append(G("a-fo", T(x + 3, y + 11, f"gs[{r},{c}]", "l1sm l1faint a-fi", d=0.3), d=2.7))
    b.append(G("a-fi", T(X0 + 0.02 * W, Y0 + (1 - 0.955) * H + 6, "Child stunting in NFHS-5 Phase 1 districts: where should a nutrition drive start?", "l1t12 eb") +
               T(X0 + 0.02 * W, Y0 + (1 - 0.915) * H + 4, "So what: 80 districts have 40% or more of children stunted; 27 of them are in Bihar and 11 in Gujarat …", "l1sm"), d=1.1))
    for i, (big, small) in enumerate([("341", "districts · 21 states"), ("33.8%", "median district"), ("80", "40% or more"), ("−0.55", "school vs stunting")]):
        x, y, w, h = cell(0, 0, i, i)
        b.append(G("a-pop", RF(x, y, w, h, "#eef2fc") + T(x + 5, y + h * 0.55, big, "l1kpi" + (" ebad" if i == 2 else " eacc")) + T(x + 5, y + h - 3, small, "l1xs"), d=1.8 + i * 0.2))
    # state bars
    x, y, w, h = cell(1, 2, 0, 0)
    g = [T(x, y - 3, "mean by state", "l1xs eb")]
    bh = h / len(MEANS)
    for i, (s, m) in enumerate(MEANS):
        yy = y + h - (i + 1) * bh
        g.append(f'<rect x="{x + 22:.1f}" y="{yy + 0.5:.1f}" width="{(w - 24) * m / 45:.1f}" height="{bh - 1.2:.1f}" class="{"l1barx" if m > MED else "l1barg"}"/>')
    g.append(L(x + 22 + (w - 24) * MED / 45, y, x + 22 + (w - 24) * MED / 45, y + h, "l1med"))
    b.append(G("a-fi", "".join(g), d=2.9))
    # scatter
    x, y, w, h = cell(1, 1, 1, 2)
    SX = lambda v: x + lin(v, 10, 90, 4, w - 4); SY = lambda v: y + lin(v, 12, 62, h - 4, 4)
    g = [T(x, y - 3, "scatter, r = −0.55", "l1xs eb")]
    g += [f'<circle cx="{SX(d["women_school10_pct"]):.1f}" cy="{SY(d["stunted_pct"]):.1f}" r="1.3" class="l1dot"/>' for d in D[::2]]
    g.append(f'<path d="M{SX(13.9):.1f},{SY(INTER + SLOPE * 13.9):.1f} L{SX(85.8):.1f},{SY(INTER + SLOPE * 85.8):.1f}" class="l1fit"/>')
    b.append(G("a-fi", "".join(g), d=3.5))
    # histogram
    x, y, w, h = cell(2, 2, 1, 2)
    cs, lo, hi = hist(STUNT, 20)
    g = [T(x, y - 3, "distribution", "l1xs eb")]
    for i, c in enumerate(cs): g.append(f'<rect x="{x + 4 + i * (w - 8) / 20:.1f}" y="{y + h - c * (h - 6) / 38:.1f}" width="{(w - 8) / 20 - 1:.1f}" height="{c * (h - 6) / 38:.1f}" class="l1barg"/>')
    x40 = x + 4 + (40 - lo) / (hi - lo) * (w - 8)
    g.append(L(x40, y, x40, y + h, "l1red") + T(x40 + 3, y + 12, "40%+: 80", "l1xs ebad"))
    b.append(G("a-fi", "".join(g), d=4.1))
    # table
    x, y, w, h = cell(1, 2, 3, 3)
    g = [T(x, y - 3, "top ten districts", "l1xs eb"), R(x, y + 0.03 * h, w, 0.75 * h, "etbl", rx=2)]
    rh_ = 0.75 * h / 11
    g.append(R(x, y + 0.03 * h, w, rh_, "ehdr", rx=0))
    for i, row in enumerate([["district", "", "stunted %"]] + [[r[0], r[1], r[2]] for r in TOP10]):
        yy = y + 0.03 * h + i * rh_ + rh_ * 0.75
        g.append(T(x + 3, yy, row[0][:18], "l1xs" + (" eb" if i == 0 else "")) + T(x + w - 3, yy, row[2], "l1xs", anchor="end"))
    b.append(G("a-fi", "".join(g), d=4.7))
    b.append(G("a-pop", R(X0 + W - 250, Y0 + H + 22, 120, 24, "eans", rx=5) + T(X0 + W - 190, Y0 + H + 38, "savefig → PNG", "es eb", anchor="middle") +
               R(X0 + W - 122, Y0 + H + 22, 122, 24, "eans", rx=5) + T(X0 + W - 61, Y0 + H + 38, "savefig → PDF", "es eb", anchor="middle"), d=5.4))
    b.append(T(X0, Y0 + H + 38, "fig.text: source line on the page", "es a-fi", d=5.4))
    return svg("l1f12", "0 0 600 376", "".join(b))

# ================================================================ 13 export for Calc
def fig13():
    b = [G("a-fi", R(10, 26, 150, 76, "estep", rx=8) + T(18, 46, "df", "em eb") + T(18, 64, "341 rows × 9 columns", "es") + T(18, 82, "(+ helper state_short)", "es"), d=0.2)]
    b.append(ARROW(162, 50, 206, 50, "l1f13", d=0.5))
    b.append(T(166, 40, "drop", "l1sm a-fi", d=0.5))
    b.append(G("a-pop", f'<path d="M210,24 h336 l14,14 v56 h-350 z" class="ebox"/>' + T(218, 44, "districts_wide_for_calc.csv", "em eb") +
               T(218, 62, "State,District,stunted_pct,women_school10_pct,…", "l1sm l1mono") +
               T(218, 78, "Andaman and Nicobar Island,Nicobar,21.6,53.5,…", "l1sm l1mono") + T(552, 90, "341 rows", "es eb eacc", anchor="end"), d=0.9))
    b.append(ARROW(85, 104, 85, 132, "l1f13", d=1.5))
    b.append(T(92, 124, "groupby(\"State\").agg(districts=…, mean_stunted=…, …)", "em a-fi", d=1.5))
    rows = [("State", "districts", "mean_stunted", "mean_women_school10", "mean_sanitation")] + [tuple(r) for r in CALC[:3]]
    b.append(G("a-mv", tbl(10, 136, [88, 56, 84, 124, 96], rows, h=21, cls="l1sm") + T(10, 238, "states_for_calc.csv · 21 rows, highest mean stunting first", "es eb eacc"), d=1.9, fy=10))
    b.append(G("a-pop", R(10, 250, 580, 46, "ecount", rx=6) + T(20, 268, "LibreOffice Calc gives the same KPIs:", "et eb") +
               T(20, 287, "COUNT 341 · MEDIAN 33.8 · COUNTIF(≥40) 80 · CORREL −0.55", "em eb"), d=3.0))
    b.append(G("a-fi", R(466, 136, 124, 86, "ebox", rx=6) + T(472, 154, "for f in sorted(", "l1sm l1mono") + T(472, 168, "  os.listdir(OUT)):", "l1sm l1mono") +
               T(472, 190, "16 files listed,", "l1sm") + T(472, 206, "name and size in KB", "l1sm"), d=3.8))
    return svg("l1f13", "0 0 600 300", "".join(b))

# ================================================================ captions, words, line-by-line, reading the output
# Each STEP: picture (fig, title, story, words, captions, marks), line groups [(n_lines, text)], output bullets.
# Markup in texts: `code`, **bold**.
S = {}
S[1] = dict(
 fig=fig1, title="Behind the scenes: the toolbox is opened",
 story="Nothing is computed yet. Python opens four libraries, gives each a nickname, works out where the data and the outputs folder are, and fixes three colours that every chart will use.",
 words=[("library", "ready-made code you import"), ("alias", "a short nickname: pd, np, plt, sns"), ("path", "the address of a file or folder")],
 caps=["import … as …: four toolboxes, each with a nickname.", "os.path.join builds the folder paths; makedirs creates outputs/.",
       "Three colours: blue to look at, grey for context, red for warnings.", "The versions are printed: the first thing to check when code breaks."],
 marks=[0.4, 2.0, 3.2, 4.3],
 read=["The lab ran with pandas 3.1.1, seaborn 0.13.2 and matplotlib 3.11.2. Colab may show pandas 2.x: the lab gives the same numbers.",
       "No error message means all four libraries are installed. A `ModuleNotFoundError` names the missing one: install it with `pip install …`.",
       "Nothing else is printed: this step prepares, it does not analyse."])
S[2] = dict(
 fig=fig2, title="Behind the scenes: 35,464 rows in, 2,046 rows kept",
 story="read_csv turns a text file into a DataFrame. Each row is one district and one indicator. The indicator's number is cut out of its wording, and only the rows of six indicators are kept.",
 words=[("CSV", "a table saved as plain text, values separated by commas"), ("DataFrame", "a pandas table"), ("regular expression", "a pattern for text"), ("filter", "keep only the rows where a condition is True")],
 caps=["read_csv: the file becomes the DataFrame long, 35,464 rows × 8 columns.", "str.extract cuts the number off the front of each indicator: 73, 9, 1, …",
       "IND: six indicator numbers, each with a short column name.", "isin(IND) keeps their rows: 2,046 rows = 341 districts × 6."],
 marks=[0.3, 1.6, 2.5, 3.5],
 read=["`(35464, 8)`: 341 districts × 104 indicators = 35,464 rows, and 8 columns.",
       "The six full wordings are the definitions: *stunted (height-for-age)* is low height for age, a sign of long-term under-nutrition; *anaemic (<11.0 g/dl)* is a haemoglobin cut-off.",
       "`oop_delivery_rs` is in **rupees per delivery**, not a percentage: never put it on the same axis as the others.",
       "Numbers glued to words (stunted …**18**, clean fuel …**3**) are footnote marks in the fact sheets, not data."])
S[3] = dict(
 fig=fig3, title="Behind the scenes: long table → wide table, 'not shown' → NaN",
 story="Six long rows of Nicobar become one wide row: each value moves into the column of its indicator. Prakasam's out-of-pocket value was 'not shown' (too few cases), so it becomes NaN, a missing value, not a number.",
 words=[("NaN", "Not a Number: a missing value"), ("mask", "set to NaN where a condition is True"), ("pivot", "long table → wide table"), ("index", "the row labels")],
 caps=["The note says 'Percentage not shown': mask() turns that value into NaN.", "pivot_table: each value moves into the column of its indicator number.",
       "Prakasam's row fills in; its out-of-pocket cell stays NaN.", "rename(columns=IND): the numbers become short names.", "Result: 341 rows × 8 columns, one missing value."],
 marks=[0.4, 2.2, 3.8, 4.6, 5.3],
 read=["Notes for these six indicators: 2,032 rows have none, **13** are 'based on 25–49 cases' (all out-of-pocket spending: use with caution) and **1** is 'not shown'.",
       "The check prints **0**: the not-shown value (Prakasam) was already blank, so mask() changes nothing here, but it protects you if a future file is different.",
       "`Wide table: (341, 8)`: one row per district. Only `oop_delivery_rs` has a missing value (1); the other five are complete.",
       "First row: Nicobar, 21.6% stunted, 53.5% of women with 10+ years of schooling, Rs 2,278 per delivery."])
S[4] = dict(
 fig=fig4, title="Behind the scenes: a column becomes mean, median and skew",
 story="describe() walks down each column and reduces 341 numbers to a few. Where the mean sits next to the median the shape is symmetric; where a long tail pulls the mean away, the skewness is large.",
 words=[("mean", "the average"), ("median", "the middle value"), ("std", "standard deviation: typical distance from the mean"), ("skewness", "lopsidedness; 0 = symmetric")],
 caps=["Stunting: 341 values. Most districts sit between 25% and 45%.", "Mean 34.15 and median 33.8 are almost the same: symmetric.",
       "Out-of-pocket spending: a long right tail; mean Rs 4,214 > median Rs 3,671.", "describe().T + skew: one row per variable. Skew 0.21 vs 1.84."],
 marks=[0.2, 1.4, 2.4, 3.4],
 read=["Stunting runs from **15.5% to 59.0%**; mean 34.15 ≈ median 33.8 and skew 0.21: nearly symmetric.",
       "Out-of-pocket spending: mean Rs 4,214 is well above the median Rs 3,671 and skew is **1.84**: a long right tail. Its count is 340 (one NaN skipped).",
       "Child anaemia: skew −0.73, most districts high (median 67.9%) with a tail of lower values.",
       "Rule of thumb: when the mean and median differ a lot, report the median."])
S[5] = dict(
 fig=fig5, title="Behind the scenes: one column, three pictures",
 story="The same 341 stunting values are drawn three ways. The histogram counts districts per bin, the density smooths the bars into a curve, and the box plot keeps only five numbers and the outliers.",
 words=[("histogram", "bars of counts per bin"), ("density (KDE)", "a smoothed histogram"), ("quartiles", "the values ¼ and ¾ of the way up"), ("IQR", "Q3 − Q1, the middle half"), ("outlier", "a value far beyond the box")],
 caps=["histplot: the range is cut into 20 bins; each bar counts its districts.", "kdeplot: the bars are smoothed into one curve.",
       "boxplot: box from Q1 28.3 to Q3 39.6, median line, whiskers, two outliers.", "axvline: a red dashed line at the median, 33.8%.", "quantile gives Q1 and Q3; IQR = 11.3."],
 marks=[0.3, 1.5, 2.9, 4.0, 4.7],
 read=["Q1 = **28.3**, median = **33.8**, Q3 = **39.6**: half of the districts have between 28.3% and 39.6% of children stunted (IQR 11.3 points).",
       "Skew 0.21: one hump, nearly symmetric, slightly longer to the right.",
       "The box plot's two dots are West Khasi Hills (59.0%) and Yadgir (57.6%), beyond the whisker at 55.3%.",
       "To answer 'is my district worse than most?', look at where it falls against the box."])
S[6] = dict(
 fig=fig6, title="Behind the scenes: the same rupees on two axes",
 story="On a normal axis five expensive Manipur districts stretch the axis and squeeze everyone else to the left. On a log axis each step multiplies, so the middle opens up. The data do not change, only the ruler.",
 words=[("right skew", "a long tail of large values"), ("log scale", "equal distances = equal ratios"), ("dropna", "drop the missing values")],
 caps=["Normal scale: most districts squeezed left; skew 1.84.", "Five Manipur districts at Rs 13,144–18,578 stretch the axis.",
       "log_scale=True: the bars spread out, close to symmetric.", "On a log axis ×2 is always the same width: 1k→2k = 5k→10k.", "The axis changed, not the data."],
 marks=[0.3, 1.2, 1.9, 3.1, 4.2],
 read=["340 districts have a value: mean **Rs 4,214**, median **Rs 3,671**, maximum **Rs 18,578**.",
       "The five most expensive districts are **all in Manipur** (Imphal East Rs 18,578, Bishnupur, Imphal West, Ukhrul, Thoubal).",
       "Skew falls from 1.84 to −0.25 on the log scale: money variables are often easier to read that way.",
       "The Manipur cluster is a finding to check (real prices? few public deliveries? few cases?), not an error to delete."])
S[7] = dict(
 fig=fig7, title="Behind the scenes: 341 dots, one number, one line",
 story="Each district becomes a dot: across by its women's schooling, up by its stunting. r measures how close the cloud is to a straight line; polyfit finds the line itself.",
 words=[("scatter plot", "one dot per row, two variables"), ("correlation r", "−1 … +1, straight-line closeness"), ("least squares", "the line with the smallest squared misses"), ("slope", "change in y per 1 unit of x")],
 caps=["Each of the 341 districts is a dot: x = schooling, y = stunting.", "x.corr(y): r = −0.55, a moderate negative link.",
       "polyfit draws the least-squares line: 46.70 − 0.307 × schooling.", "10 points more schooling → 3.1 points less stunting, on average.", "An association across districts, not proof of cause."],
 marks=[0.3, 2.2, 3.0, 4.0, 4.8],
 read=["r = **−0.554**: districts with more schooled women tend to have less stunting; moderate, not tight.",
       "Line: stunted = 46.70 − 0.307 × schooling, so **10 points** more schooling goes with **3.1 points** less stunting, on average.",
       "The cloud is wide: at 30% schooling, stunting runs from below 20% to above 50%.",
       "Districts with more schooled women are also richer and better served, so this is an **association**, not an effect of schooling."])
S[8] = dict(
 fig=fig8, title="Behind the scenes: r for every pair, coloured",
 story="corr() repeats Step 7's calculation for all 15 pairs of the six indicators and puts them in a 6 × 6 table. The heatmap colours each cell: blue for negative, red for positive, pale near zero.",
 words=[("correlation matrix", "r for every pair of columns"), ("heatmap", "a table drawn as coloured cells"), ("colour map", "the rule from number to colour")],
 caps=["corr(): a 6 × 6 table of r, filled row by row; the diagonal is 1.", "Row 1, stunting: −0.55 schooling, −0.49 sanitation, +0.35 anaemia.",
       "The possible causes move together: schooling–fuel 0.58, schooling–sanitation 0.55.", "oop −0.39 is not an effect: richer districts pay more and stunt less."],
 marks=[0.3, 2.3, 3.3, 4.2],
 read=["Stunting is most strongly linked to women's schooling (**−0.55**), then sanitation (−0.49), clean fuel (−0.43) and out-of-pocket spending (−0.39); with child anaemia **+0.35**.",
       "The predictors correlate with each other (schooling–clean fuel 0.58, schooling–sanitation 0.55): one scatter cannot say which matters.",
       "Clean fuel and child anaemia are almost unrelated (0.02).",
       "Out-of-pocket spending −0.39 is a warning: paying more does not reduce stunting; richer districts do both."])
S[9] = dict(
 fig=fig9, title="Behind the scenes: groupby splits, aggregates, combines",
 story="groupby sorts the 341 districts into 21 piles, one per state. agg computes the median (and the count, mean, min, max) of each pile. The 21 answers become one row each, sorted from highest to lowest.",
 words=[("groupby", "split rows into groups by a column"), ("aggregate", "reduce a group to one number"), ("split–apply–combine", "the three moves of groupby")],
 caps=["Split: each district goes to the pile of its state (21 piles).", "Apply: .agg computes each pile's median, size, mean, min, max.",
       "Combine and sort: one bar per state, highest median first.", "Red line: the median of all 341 districts, 33.8%. Note the (n)."],
 marks=[0.4, 1.9, 2.7, 4.1],
 read=["State medians run from **42.7% (Bihar)** to **21.6% (Andaman & Nicobar)**.",
       "Bihar's best district (34.2%) is still above the all-district median: the whole state is high.",
       "**Karnataka** has the widest range, 15.6% to 57.6%: a state average would hide its worst districts.",
       "Goa, Ladakh, Sikkim, Andaman & Nicobar and DNH & Daman Diu rest on only 2–4 districts: read their boxes with care."])
S[10] = dict(
 fig=fig10, title="Behind the scenes: between states and within states",
 story="Is the schooling–stunting link only a difference between states? r is computed inside each big state, between the 21 state averages, and within states after subtracting each state's mean.",
 words=[("Simpson's paradox", "a pattern that reverses inside groups"), ("transform", "a group result copied back to every row"), ("demean", "subtract the group's mean")],
 caps=["A loop computes r inside each state with 20+ districts: 7 of 8 negative.", "Between: one dot per state mean; r = −0.65.",
       "Within: each district minus its state's mean (transform); r = −0.42.", "No reversal, but part of the −0.55 is a difference between states."],
 marks=[0.3, 1.9, 3.1, 4.3],
 read=["Inside seven of the eight big states the link is negative (Karnataka −0.62, Maharashtra −0.53, Assam −0.50); in Jammu & Kashmir it is slightly positive (+0.13).",
       "No reversal, so **no Simpson's paradox**.",
       "But within states r = **−0.42**, weaker than between state means (**−0.65**): part of the overall −0.55 is a difference between states.",
       "A later model should include the state, or it will over-read the pattern."])
S[11] = dict(
 fig=fig11, title="Behind the scenes: the numbers write the sentences",
 story="Each finding is a template with slots. Python fills every slot with a number computed earlier, so the text always matches the charts. The three sentences are saved in a text file.",
 words=[("f-string", "text with {slots} filled by Python"), ("list", "an ordered collection in [ ]"), ("value_counts", "how many times each value appears")],
 caps=["The numbers already computed: 341, 33.8, 28.3, 39.6, 80, Bihar 27.", "The template: plain text with {slots}.",
       "Each value drops into its slot, with the format asked for (:.1f = one decimal).", "Findings 2 and 3 are filled the same way.", "join + write: three_findings.txt."],
 marks=[0.3, 1.0, 2.0, 4.2, 5.0],
 read=["80 districts have 40% or more children stunted: **27 in Bihar, 11 in Gujarat**, 9 in Assam, 7 in Karnataka.",
       "Each finding has a **number**, a **comparison** and a **limit**.",
       "Finding 2 says 'goes with' and 'association', and names income, sanitation and health services as reasons it is not causal.",
       "Because the code writes the numbers, rerunning on new data updates the text too."])
S[12] = dict(
 fig=fig12, title="Behind the scenes: the dashboard grid fills in",
 story="A 16:9 sheet is divided into a 3 × 4 grid. The title asks the decision question, the KPI tiles give four numbers, and the bars, scatter, histogram and ranked table each take their grid cells. Then the page is saved.",
 words=[("gridspec", "a grid that divides the figure"), ("KPI", "key performance indicator: a headline number"), ("add_subplot", "place one chart in grid cells")],
 caps=["add_gridspec(3, 4): a short KPI row and two tall rows; four columns.", "fig.text: the title asks the question, the subtitle answers it.",
       "Four KPI tiles in row 0; 80 is red, the call to action.", "Bars (gs[1:, 0]), scatter (gs[1, 1:3]) and histogram (gs[2, 1:3]).",
       "The ranked table of the ten highest districts (gs[1:, 3]).", "savefig: PNG for the screen, PDF for print."],
 marks=[0.3, 1.1, 1.8, 2.9, 4.7, 5.4],
 read=["The ranked table names the ten districts to visit first: **West Khasi Hills** (Meghalaya, 59.0%), **Yadgir** (Karnataka, 57.6%), **Dahod** (Gujarat, 55.3%), **Sitamarhi** (Bihar, 54.2%) …",
       "Three of the top ten are in Meghalaya and three in Bihar; all ten have women's schooling below 34%.",
       "The KPI tiles read: 341 districts · median 33.8% · **80** at 40% or more · r = −0.55.",
       "Open the PNG and check: no label is cut off, the source line is on the page."])
S[13] = dict(
 fig=fig13, title="Behind the scenes: two tidy files for Calc",
 story="The analysis table is written out twice: one row per district, and one row per state made with groupby. Calc reads both directly and its formulas give the same headline numbers as Python.",
 words=[("tidy table", "one row per case, one column per variable"), ("named aggregation", "new_name=(column, function)"), ("KB", "kilobyte, about 1,000 bytes")],
 caps=["drop(columns=\"state_short\") and save: one row per district, 341 rows.", "groupby(\"State\").agg(…): one row per state, 21 rows, worst first.",
       "In Calc: COUNT 341, MEDIAN 33.8, COUNTIF 80, CORREL −0.55, as in Python.", "A loop lists every file in outputs/ with its size."],
 marks=[0.2, 1.5, 3.0, 3.8],
 read=["16 files in `outputs/`: five charts, the dashboard as PNG and PDF, and nine tables and text files.",
       "`districts_wide_for_calc.csv` (17.8 KB): 341 rows. `states_for_calc.csv` (0.7 KB): 21 rows; Meghalaya first (mean 43.0%), then Bihar (42.6%).",
       "In Calc the same formulas give COUNT 341, MEDIAN 33.8, COUNTIF 80 and CORREL −0.55: one source of truth.",
       "If the data change, rerun the notebook and refresh Calc; never edit the numbers by hand."])

# ================================================================ line by line: one entry per code line
# (k, text): k > 1 only where ONE statement runs over k lines. Blank lines and comment-only lines are not explained.
SRC = "`fig.text(x, y, …)` writes the source line just under the figure (y below 0 is a little under the bottom edge), small and grey (`#4b5b66`)."
TIGHT = "`fig.tight_layout()` moves the charts inside the figure so titles and labels do not overlap."
SAVE = "`fig.savefig(...)` saves the figure as a PNG file in `outputs/` at 150 dots per inch; `bbox_inches=\"tight\"` trims white space but keeps the source line that sits outside the figure."
CLOSE = "`plt.close(fig)` closes the figure and frees memory. In Jupyter or Colab write `plt.show()` instead, to see the chart under the cell."
SAVED = "Print a message with the file name, so you know which file to open in `outputs/`."
LINES = {
 1: [(1, "**import** loads a **library** (a ready-made toolbox of Python code) so we can use it. `os` (operating system) works with folders and file paths."),
     (1, "**numpy** does fast maths on whole columns of numbers at once. `as np` gives it a short nickname (an **alias**), so we write `np.log(...)` instead of `numpy.log(...)`."),
     (1, "**pandas** is the table library. A pandas table is called a **DataFrame**: rows and named columns, like one sheet of a spreadsheet. One column of a DataFrame is a **Series**."),
     (1, "**matplotlib** is Python's drawing library. This line imports the library itself, so the next line can change one of its settings."),
     (1, "`matplotlib.use(\"Agg\")` tells matplotlib to draw into files only, without opening windows: right for a script. In Jupyter or Colab delete this line, so charts appear under the cell."),
     (1, "`matplotlib.pyplot`, nicknamed **plt**, makes a **figure** (the whole picture, like a sheet of paper) and its **axes** (one chart area on that sheet, with its own x and y axis)."),
     (1, "**seaborn** (`sns`) draws statistical charts (histogram, box plot, scatter with a fitted line, heatmap) in one line each, on top of matplotlib."),
     (1, "`warnings` is Python's module for warning messages (notices that are not errors)."),
     (1, "`filterwarnings(\"ignore\", ...)` hides one harmless notice that seaborn 0.13 triggers in matplotlib 3.11. It changes no result; it only keeps the output clean."),
     (1, "`HERE` is the folder this file sits in. `__file__` is the file's own path; in Jupyter there is no file, so the current working folder `os.getcwd()` is used. `A if condition else B` chooses between the two in one line."),
     (1, "`os.path.join` glues folder names into a **path** (the address of a file or folder) with the right slashes for Windows or Mac. `..` means *one folder up*: from `code/` to the lab folder, then into `data/`."),
     (1, "The same for the `outputs/` folder, where every chart and table will be saved."),
     (1, "`os.makedirs` creates the `outputs` folder. `exist_ok=True` means: no error if it is already there."),
     (1, "`pd.set_option` changes a pandas display setting: printed tables may be up to 120 characters wide."),
     (1, "Show up to 20 columns before pandas hides some behind `...`."),
     (1, "One look for every seaborn chart: white background with light grid lines (`whitegrid`), text at 95% of the default size."),
     (1, "Three colours, chosen once. Names in CAPITALS are a convention for *constants* (values set once, never changed). A code such as `#2747a8` is a colour written as red, green and blue amounts in hexadecimal."),
     (1, "The credit line the **CC BY 4.0** licence asks for (CC BY: anyone may reuse the data if they credit the source). It goes under every chart."),
     (1, "**print** shows values under the cell. Here: the library versions. When code works on one computer and fails on another, different versions are the first suspect.")],
 2: [(1, "`pd.read_csv` reads a **CSV** file (comma-separated values: a table saved as plain text, one row per line) into a **DataFrame** named `long`: a **long** table, with one row per district *and* indicator. A **function** such as `read_csv` is a named piece of code; what goes inside its brackets is its **argument**."),
     (1, "`.shape` is the pair (rows, columns). Printing it is the first check after every load: (35464, 8)."),
     (1, "Make a new column `num`. `.str.extract` cuts out the part of the text that matches a **regular expression** (a pattern for text): `^(\\d+)\\.` = at the start, one or more digits, then a full stop. So *73. Children under 5 …* gives \"73\"; `[0]` takes that piece and `.astype(int)` turns the text \"73\" into the number 73."),
     (2, "A **dictionary** `{key: value, …}` maps each chosen indicator number to a short column name: 73 stunting, 15 women's schooling, 10 clean fuel, 9 sanitation, 81 child anaemia, 39 out-of-pocket spending. One statement, written over two lines."),
     (1, "**Filter** the rows: `long[\"num\"].isin(IND)` is True where the number is one of the dictionary's keys; `long[...]` keeps only the True rows. 35,464 rows become 2,046 (341 districts × 6)."),
     (1, "A **for loop** repeats the indented line below it once for each (number, name) pair of the dictionary (`.items()` gives the pairs)."),
     (1, "`.loc[condition, \"Indicator\"]` picks the Indicator text of the rows with number `k`; `.iloc[0]` takes the first one. In the **f-string** (text with `{…}` slots) `{name:20s}` pads the name to 20 characters so the arrows line up.")],
 3: [(1, "Count how many rows carry each note. `value_counts` counts each different value; `dropna=False` also counts the empty ones (NaN = no note). `.to_string()` prints the whole result."),
     (1, "Build a True/False column, a **boolean mask**: True where the note starts with \"Percentage not shown\". `fillna(\"\")` first replaces empty notes with empty text, because text tools cannot work on NaN."),
     (1, "A check: how many 'not shown' rows still carry a number? `&` means *and*; `.notna()` is True where a value exists; `.sum()` counts the Trues (True counts as 1). Answer: 0."),
     (1, "`.assign` adds a column `value`: a copy of `NFHS-5` where `.mask(not_shown)` puts **NaN** (Not a Number: pandas' mark for a missing value) wherever the mask is True. A value the survey would not publish must never enter an average."),
     (1, "Keep the rows whose note says \"Based on 25-49\" (few cases: use with caution), then **groupby(\"num\").size()**: split them by indicator number and count each group."),
     (1, "Print those counts with short names. `{… for k, v in …}` is a **dictionary comprehension**: it builds a dictionary in one line. Result: 13, all in out-of-pocket spending."),
     (1, "The key move: **pivot_table** turns the long table into a **wide** one. `index=[\"State\", \"District\"]` gives one row per district, `columns=\"num\"` one column per indicator, `values=\"value\"` fills the cells. `.rename(columns=IND)` swaps numbers for short names; `[list(IND.values())]` sets the column order. (State, District), not District alone, because Aurangabad is in both Bihar and Maharashtra."),
     (1, "After the pivot, State and District sit in the **index** (the row labels on the left). `reset_index()` turns them back into ordinary columns."),
     (1, "The pivot leaves the word `num` as a label above the column names; setting it to `None` removes it."),
     (1, "Print the new shape: (341, 8)."),
     (1, "Print a heading for the next result."),
     (1, "`isna()` is True for every missing cell; `.sum()` counts them, column by column."),
     (1, "`head(5)` shows the first five rows. `df[[...]]` (double brackets: a list of column names) picks four columns so the print fits the screen.")],
 4: [(1, "`IND.values()` are the six short names; `list(...)` turns them into a **list** (an ordered collection in `[ ]`), used again and again to pick the six number columns."),
     (1, "`describe()` computes for each column: count, **mean** (average), **std** (standard deviation: the typical distance from the mean), min, the quartiles 25%, 50%, 75%, and max. `.T` (**transpose**) flips the table so each variable is a row."),
     (1, "Add a column `skew`. **Skewness** measures lopsidedness: about 0 = symmetric; above 0 = a long tail to the right; below 0 = a long tail to the left."),
     (1, "Keep seven columns in a useful order, rename `50%` to `median` (the **median** is the middle value: half the districts lie below it) and `round(2)` to two decimals."),
     (1, "Print the whole table."),
     (1, "`to_csv` saves it as a CSV file in `outputs/`, for the report and for Calc.")],
 5: [(1, "`plt.subplots(1, 3)` makes one **figure** with 1 row × 3 **axes** (a **subplot** grid), returned as `fig` and the list `ax`. `figsize=(12, 3.6)` is width × height in inches."),
     (1, "`sns.histplot` draws a **histogram** on the first axes, `ax[0]` (Python counts from 0). `bins=20` cuts the range 15.5–59.0 into 20 equal intervals; each bar's height is how many districts fall in it."),
     (1, "`set_title` writes a title above that chart."),
     (1, "`sns.kdeplot` draws a **density** curve (KDE, kernel density estimate) on `ax[1]`: a smoothed histogram; `fill=True` shades under it. The area under the curve is 1."),
     (1, "Title for the second chart."),
     (1, "`sns.boxplot` draws a **box plot** on `ax[2]`: a box from Q1 to Q3 with a line at the median; whiskers reach the last values within 1.5 × IQR; points beyond are drawn as dots, possible **outliers**."),
     (1, "Title for the third chart."),
     (1, "The median of stunting, 33.8, stored in `med` because it is used several times."),
     (1, "A loop over the first two charts (`ax[:2]` = items 0 and 1); `a` is the current one."),
     (1, "`axvline` draws a vertical line at the median: red, dashed (`ls=\"--\"`), line width 1.2."),
     (1, "`set_xlabel` labels the x axis with the variable and its unit."),
     (1, "The box plot's x label, written separately because the loop covered only the first two charts."),
     (1, "`fig.suptitle` writes one title for the whole figure, built with an **f-string**: `{med:.1f}` means one decimal. `x=0.01, ha=\"left\"` puts it at the left edge."),
     (1, SRC), (1, TIGHT), (1, SAVE), (1, CLOSE),
     (1, "`quantile([.25, .75])` gives **Q1** and **Q3**: a quarter and three quarters of the districts lie below them. The two results are unpacked into `q1, q3`."),
     (1, "Print the five numbers. **IQR** (inter-quartile range) = Q3 − Q1, the width of the middle half."),
     (1, SAVED)],
 6: [(1, "Take the out-of-pocket column and drop its one missing value with `dropna`: 340 districts remain."),
     (1, "One figure with two axes side by side (1 row × 2)."),
     (1, "Left chart: an ordinary histogram with 25 bins."),
     (1, "Its title prints the skewness `oop.skew()` with two decimals: 1.84."),
     (1, "The x label says the unit: rupees per delivery."),
     (1, "Right chart: the same data with `log_scale=True`: bins and axis on a **logarithmic scale**, where each step *multiplies* (500 → 1,000 → 2,000 are equal steps)."),
     (1, "`np.log(oop)` takes the natural logarithm of every value; the skewness of the logged values is −0.25, close to symmetric."),
     (1, "The x label: the same variable, log scale."),
     (1, "A loop over both charts."),
     (1, "On each, a red dashed line at the median, Rs 3,671."),
     (1, SRC), (1, TIGHT), (1, SAVE), (1, CLOSE),
     (1, "`{oop.mean():,.0f}`: the comma adds thousands separators, `.0f` means no decimals."),
     (1, "Print a heading."),
     (1, "`nlargest(5, \"oop_delivery_rs\")` returns the five rows with the largest values; `index=False` hides the row numbers."),
     (1, SAVED)],
 7: [(1, "Name the two columns `x` (women's schooling) and `y` (stunting). Each is a **Series**: one column of 341 numbers."),
     (1, "**Pearson correlation r** between x and y: −1 = a perfect falling straight line, 0 = no straight-line link, +1 = a perfect rising line."),
     (1, "`np.polyfit(x, y, 1)` fits a straight line (degree 1) by **least squares**: the slope and intercept that make the squared vertical distances from the dots to the line as small as possible."),
     (1, "One figure with one axes."),
     (1, "`sns.regplot` draws the **scatter plot** (one dot per district) and the fitted line with a shaded confidence band. `s` is the dot size and `alpha` the transparency, so overlapping dots look darker."),
     (1, "x-axis label."), (1, "y-axis label."),
     (1, "A title that states the finding *and* its limit. `\\n` starts a second line."),
     (1, SRC), (1, TIGHT), (1, SAVE), (1, CLOSE),
     (1, "Print r with three decimals and the line's equation."),
     (1, "`10 * slope` turns 'per point' into 'per 10 points' of schooling: −3.1."),
     (1, SAVED)],
 8: [(1, "`df[num_cols].corr()` computes r for **every pair** of the six columns: a 6 × 6 **correlation matrix**. The diagonal is 1 and the table is symmetric. Rounded to two decimals."),
     (1, "Print it."), (1, "Save it as a CSV file."),
     (1, "One figure, 7 × 5.6 inches."),
     (1, "`sns.heatmap` colours each cell by its value: `annot=True` writes the number, `fmt=\".2f\"` with two decimals; `cmap=\"RdBu_r\"` is the red–white–blue **colour map**; `vmin=-1, vmax=1` fixes the scale so 0 is white; `square=True` makes square cells; `cbar_kws` shrinks the colour bar."),
     (1, "A title, aligned left."),
     (1, SRC), (1, TIGHT), (1, SAVE), (1, CLOSE), (1, SAVED)],
 9: [(2, "A dictionary of three long state names and shorter versions, so the chart labels fit. One statement over two lines."),
     (1, "`.replace(SHORT)` swaps each long name for its short one; other names stay. The result is a new column, `state_short`."),
     (2, "**groupby**: *split* the 341 districts into 21 groups by state; *apply* five calculations to each group's stunting with `.agg(...)` (`districts=\"size\"` counts rows; names before `=` become column names); *combine* the answers into one row per state. The second line rounds and sorts with the highest median first. The round brackets let one statement run over two lines."),
     (1, "Print the state table."), (1, "Save it as a CSV file."),
     (1, "One tall figure, 8 × 6.4 inches."),
     (1, "One horizontal box per state (`y=\"state_short\"`), in the sorted order (`order=states.index`), grey; `fliersize=2` draws small outlier dots."),
     (1, "On top, every district as a small blue dot (`stripplot`), half-transparent, so you see how many districts each box rests on."),
     (1, "A red dashed line at the median of all 341 districts."),
     (1, "x-axis label, which also explains the red line."),
     (1, "An empty y label: the state names speak for themselves."),
     (1, "Title, aligned left."),
     (1, SRC), (1, TIGHT), (1, SAVE), (1, CLOSE), (1, SAVED)],
 10: [(1, "`states[\"districts\"] >= 20` is True for states with 20 or more districts; `.index` takes their names: 8 states."),
      (1, "An empty **list**; the loop adds one result to it per state."),
      (1, "A **for loop** over the big states; `s` is the current state name."),
      (1, "`g` keeps the districts of state `s` (a filter)."),
      (1, "`rows.append({...})` adds a small dictionary: the state, its number of districts and r between schooling and stunting **inside** that state."),
      (1, "`pd.DataFrame(rows)` turns the list of dictionaries into a table, sorted so the most negative r comes first."),
      (1, "Print it without row numbers."),
      (1, "**Within states:** `groupby(...).transform(\"mean\")` gives every district its own state's mean (341 rows, not 21). Subtracting it **demeans** the data: what is left is how far each district is from *its own state's* average."),
      (1, "r of the demeaned values: the within-state correlation, −0.42."),
      (1, "**Between states:** `.mean()` after groupby gives 21 rows, one mean per state."),
      (1, "r of those 21 points: the between-state correlation, −0.65."),
      (1, "Print the three r's side by side."),
      (1, "Save the per-state table.")],
 11: [(1, "`states` is sorted by median, so `.iloc[0]` (first row) is the highest state and `.iloc[-1]` (last row) the lowest. The `;` puts two statements on one line."),
      (1, "`df[\"stunted_pct\"] >= 40` gives True or False for each district; `.sum()` counts the Trues: 80. `int(...)` makes it a plain whole number."),
      (1, "`.loc[condition, \"state_short\"]` keeps the state names of those 80 districts; `value_counts()` counts them per state, largest first."),
      (1, "Print the top four states as a dictionary."),
      (1, "`[` opens a **list** that will hold the three sentences."),
      (3, "Finding 1, one **f-string** written in three pieces (Python glues neighbouring strings). Slots: `{len(df)}` → 341, `{med:.1f}` → 33.8, `{n40}` → 80, `{by40.index[0]}` → Bihar."),
      (3, "Finding 2: `{r:.2f}` → −0.55; `abs(10 * slope)` drops the minus sign so the text says '3.1 points less'. It names why the link is not causal."),
      (3, "Finding 3: the highest and lowest state medians, and `r_within` from Step 10."),
      (1, "`]` closes the list."),
      (1, "`\"\\n\".join(findings)` glues the three sentences with a line break between them; print them."),
      (1, "`with open(..., \"w\")` opens a text file for writing and closes it automatically at the end of the block; `encoding=\"utf-8\"` stores any character safely."),
      (1, "`fh.write` writes the three sentences into the file, plus a final line break.")],
 12: [(1, "An empty **figure** 16 × 9 inches: the 16:9 shape of a slide or a screen."),
      (2, "`add_gridspec(3, 4, …)` divides the sheet into a **grid** of 3 rows × 4 columns: `height_ratios` makes row 0 short (KPI tiles); `width_ratios` makes the last column widest (the table); `hspace`/`wspace` are the gaps; `left … bottom` are margins as fractions of the sheet. One statement over two lines."),
      (1, "`fig.text(x, y, …)` writes text anywhere on the sheet, in sheet fractions (0 = left/bottom, 1 = right/top). The title asks the decision question."),
      (3, "The subtitle answers it (the *so what*), with numbers filled in by an f-string. One statement over three lines."),
      (4, "A list of four (big number, small label) pairs for the **KPI tiles** (key performance indicators: the few numbers a manager reads first). One statement over four lines."),
      (1, "`enumerate` gives a counter `i` (0, 1, 2, 3) with each pair, so tile `i` goes in column `i`."),
      (1, "`fig.add_subplot(gs[0, i])` places an axes in grid row 0, column i; `a.axis(\"off\")` hides its axis lines: the tile is a box for text."),
      (1, "A light-blue rectangle covering the tile; `transform=a.transAxes` means (0, 0) to (1, 1) are the tile's own corners."),
      (1, "The big number: 26 pt, bold; red for tile 2 (the call to action), blue for the others."),
      (1, "The small label under it, in grey."),
      (1, "`gs[1:, 0]` = rows 1 to the end, column 0: one tall chart area for the state bars."),
      (1, "Mean stunting per state, sorted smallest first (so the largest bar is at the top)."),
      (1, "Horizontal bars (`barh`). The colours come from a **list comprehension**: blue if the state mean is above the median district, grey otherwise."),
      (1, "A red dashed line at the median district."),
      (1, "A two-line title for the bars."),
      (1, "Smaller state names (8.5 pt)."),
      (1, "`gs[1, 1:3]` = row 1, columns 1 and 2 (`1:3` means from 1 up to, not including, 3)."),
      (1, "The scatter and fitted line of Step 7, smaller."),
      (1, "Both axis labels; the `;` puts two short commands on one line."),
      (1, "The scatter's title with r."),
      (1, "`gs[2, 1:3]` = row 2, columns 1 and 2: the distribution."),
      (1, "The histogram of Step 5, in grey."),
      (1, "A red line at 40% and a label beside it; `a.get_ylim()[1]` is the top of the y axis, so the label sits at 85% of the height."),
      (1, "Axis labels for the histogram."),
      (1, "Its title."),
      (1, "`gs[1:, 3]` = rows 1–2 of the last column, with no axis lines: room for the table."),
      (1, "The ten districts with the highest stunting (`nlargest`), four columns."),
      (1, "Turn each row into four pieces of text. `itertuples` walks through the rows; `f\"{v:.1f}\"` writes a number with one decimal."),
      (2, "`a.table` draws a table: `colLabels` are the headers (`\\n` breaks a header into two lines), `colWidths` the column shares, `bbox` its place inside the axes: left, bottom, width, height. One statement over two lines."),
      (1, "Switch off automatic font sizing and use 8.5 pt."),
      (1, "A loop over every cell: `get_celld()` gives (row, column) → cell."),
      (1, "Light-grey cell borders."),
      (1, "The header row (`i == 0`) is shaded and bold."),
      (1, "The table's title."),
      (1, "The source line at the bottom of the page, plus a reminder that survey estimates have sampling error."),
      (1, "`savefig` as PNG at 110 dpi (16 × 110 = 1,760 pixels wide) for the screen."),
      (1, "`savefig` again as PDF for printing: vector, sharp at any size."),
      (1, CLOSE),
      (1, "Save the ranked table as a CSV file."),
      (1, "Print it."), (1, SAVED)],
 13: [(1, "Drop the helper column `state_short`, round to two decimals and save one row per district (341 rows). `index=False`: do not write the row numbers."),
      (2, "**Named aggregation** after groupby: `new_name=(column, function)`. For each State: number of districts, mean stunting, mean women's schooling, mean sanitation; rounded to one decimal. One statement over two lines."),
      (1, "Sort the 21 states with the highest mean stunting first, and save."),
      (1, "A loop over every file name in `outputs/` (`os.listdir`, sorted by name)."),
      (1, "Print each name padded to 40 characters and its size: bytes ÷ 1024 = kilobytes (KB).")],
}

# ================================================================ the whole lab as one flow (top of the Tuesday tab)
FLOW = [(2, "raw long CSV", "35,464 rows × 8"), (2, "choose 6 indicators", "2,046 rows"), (3, "'not shown' → NaN", "1 NaN (Prakasam)"),
        (3, "pivot to districts", "341 rows × 8"), (4, "summary statistics", "median 33.8%"), (5, "5 EDA charts", "Steps 5–9"),
        (11, "3 findings", "80 districts ≥ 40%"), (12, "16:9 dashboard", "PNG + PDF"), (13, "CSV export", "for Calc")]
def fig_flow():
    b = []
    W_, P_ = 106, 121
    pos = [(5 + i * P_, 24) for i in range(5)] + [(5 + (9 - i) * P_, 150) for i in range(5, 9)]
    labels = ["Steps 1–2", "Step 2", "Step 3", "Step 3", "Step 4", "Steps 5–9", "Steps 10–11", "Step 12", "Step 13"]
    for i, ((n, t, sub), (x, y)) in enumerate(zip(FLOW, pos)):
        d = 0.3 + i * 0.5
        last = i == len(FLOW) - 1
        b.append(f'<g class="l1go" data-goto="l1-step-{n}" tabindex="0" role="link" aria-label="Go to Step {n}: {html.escape(t)}">'
                 + G("a-pop", R(x, y, W_, 74, "estep" if not last else "eans", rx=8) + T(x + W_ / 2, y + 20, labels[i], "l1sm eacc eb", anchor="middle") +
                     T(x + W_ / 2, y + 41, t, "l1fb eb", anchor="middle") + T(x + W_ / 2, y + 61, sub, "l1sm", anchor="middle"), d=d) + "</g>")
        if i < len(FLOW) - 1:
            nx, ny = pos[i + 1]
            if i == 4: b.append(PATH(f"M{x + W_ / 2},{y + 76} L{x + W_ / 2},{ny - 4}", "eln a-draw", d=d + 0.3, marker="ah-l1fl"))
            elif nx > x: b.append(ARROW(x + W_ + 1, y + 37, nx - 3, y + 37, "l1fl", d=d + 0.3))
            else: b.append(ARROW(x - 1, y + 37, nx + W_ + 3, y + 37, "l1fl", d=d + 0.3))
    b.append(G("a-fi", T(5, 252, "Click any box to jump to its step card.", "es eb eacc") +
               T(595, 252, "Real counts from the lab run.", "es", anchor="end"), d=4.8))
    return svg("l1fl", "0 0 600 262", "".join(b)).replace('role="img" aria-hidden="true"', 'role="group" aria-label="The lab as a flow of steps"')
FLOW_SPEC = dict(fig=fig_flow, title="The whole lab in one picture: from a raw file to a dashboard",
                 story="Thirteen steps, one pipeline. A long file with one row per district and indicator is cut to six indicators, cleaned, and reshaped into one row per district. Everything after that (statistics, charts, findings, the dashboard and the Calc export) works on that one wide table.",
                 words=[("pipeline", "steps where each output is the next input"), ("long → wide", "one row per district and indicator → one row per district")],
                 caps=["Steps 1–2: load 35,464 rows and keep six indicators (2,046 rows).", "Step 3: 'not shown' becomes NaN; the pivot gives 341 rows × 8 columns.",
                       "Steps 4–9: summary statistics and five EDA charts on the wide table.", "Steps 10–12: the within-state check, three findings, the dashboard.",
                       "Step 13: two tidy CSV files for LibreOffice Calc."],
                 marks=[0.3, 1.3, 2.3, 3.3, 4.3])

# ================================================================ code words in pictures (each word explained once)
def cw_svg(body): return f'<svg viewBox="0 0 160 80" role="img" aria-hidden="true">{body}</svg>'
def ct(x, y, t, cls="c-t", anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{a}>{t}</text>'
def cr(x, y, w, h, cls, rx=3, d=None, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"{st(d)}{extra}/>'
def cg(cls, inner, d=None, **v): return f'<g class="{cls}"{st(d, **v)}>{inner}</g>'
def grid(x, y, cols, rows, w=22, h=12, cls="c-cell"):
    return "".join(cr(x + c * w, y + r * h, w, h, cls, rx=0) for r in range(rows) for c in range(cols))
def cw_pics():
    P = {}
    P["import"] = cw_svg(cr(92, 12, 60, 54, "c-box", 6) + ct(122, 26, "your code", "c-s", "middle") +
                         cg("k-mv", cr(98, 36, 48, 20, "c-acc", 4) + ct(122, 50, "pd", "c-w", "middle"), fx=-86, fy=0) +
                         ct(10, 72, "import pandas as pd", "c-m"))
    P["library"] = cw_svg("".join(cr(12 + i * 36, 18, 30, 40, "c-soft k-in", 3, d=i * 0.3) + ct(27 + i * 36, 42, l, "c-s", "middle") for i, l in enumerate(["pd", "np", "plt", "sns"])) + ct(80, 72, "ready-made toolboxes", "c-s", "middle"))
    P["function"] = cw_svg(cr(54, 18, 52, 36, "c-acc", 6) + ct(80, 41, "f( )", "c-w", "middle") + cg("k-mv", f'<circle cx="112" cy="36" r="6" class="c-bad"/>', fx=-100) +
                           f'<path d="M14,36 H50 M110,36 H146" class="c-ln"/>' + ct(14, 70, "input", "c-s") + ct(146, 70, "result", "c-s", "end"))
    P["argument"] = cw_svg(ct(10, 40, "read_csv(", "c-m") + cg("k-mv", cr(70, 28, 56, 18, "c-hl", 3) + ct(98, 41, "\"file\"", "c-m", "middle"), fy=-22) + ct(128, 40, ")", "c-m") + ct(80, 70, "the value you pass in", "c-s", "middle"))
    P["CSV"] = cw_svg(cg("k-out", ct(14, 24, "State,District,…", "c-m") + ct(14, 40, "Bihar,Araria,49.9", "c-m") + ct(14, 56, "Kerala,Kannur,19.4", "c-m")) +
                      cg("k-in", grid(14, 14, 3, 3, w=42, h=14) + ct(18, 25, "State", "c-s") + ct(60, 25, "District", "c-s") + ct(102, 25, "%", "c-s") +
                         ct(18, 39, "Bihar", "c-s") + ct(60, 39, "Araria", "c-s") + ct(102, 39, "49.9", "c-s") + ct(18, 53, "Kerala", "c-s") + ct(60, 53, "Kannur", "c-s") + ct(102, 53, "19.4", "c-s")))
    P["DataFrame"] = cw_svg(grid(20, 8, 5, 5) + cr(20, 8, 110, 12, "c-acc k-pulse", 0) + ct(80, 74, "rows × named columns", "c-s", "middle"))
    P["Series"] = cw_svg(grid(20, 8, 5, 5) + cr(64, 8, 22, 60, "c-hlr k-pulse", 0) + ct(75, 6 + 70, "one column", "c-s", "middle"))
    P["row"] = cw_svg(grid(20, 8, 5, 5) + cr(20, 32, 110, 12, "c-hlr k-pulse", 0) + ct(134, 42, "1 district", "c-s"))
    P["column"] = cw_svg(grid(20, 8, 5, 5) + cr(108, 8, 22, 60, "c-hlr k-pulse", 0) + ct(20, 76, "1 variable, all rows", "c-s"))
    P["index"] = cw_svg(grid(34, 8, 4, 5) + "".join(ct(30, 18 + i * 12, str(i), "c-m c-accf", "end") for i in range(5)) + cr(14, 8, 20, 60, "c-hlr k-pulse", 0) + ct(130, 40, "row labels", "c-s"))
    P["NaN"] = cw_svg(grid(30, 26, 4, 1, w=26, h=18) + ct(36, 39, "21.6", "c-s") + ct(62, 39, "53.5", "c-s") + ct(88, 39, "56.9", "c-s") +
                      cg("k-out", ct(114, 39, "—", "c-s")) + cg("k-in", ct(114, 39, "NaN", "c-s c-badf")) + ct(80, 70, "a missing value", "c-s", "middle"))
    P["mask"] = cw_svg("".join(ct(20, 20 + i * 16, v, "c-m") + ct(70, 20 + i * 16, tf, "c-m " + ("c-goodf" if tf == "True" else "c-badf")) +
                               (cr(14, 9 + i * 16, 100, 15, "c-dim k-in", 2) if tf == "False" else "") for i, (v, tf) in enumerate([("54.2", "True"), ("19.4", "False"), ("49.9", "True"), ("22.0", "False")])) +
                       ct(122, 40, "keep", "c-s c-goodf"))
    P["pivot"] = cw_svg(cg("k-out", grid(10, 10, 2, 4, w=30, h=12) + ct(14, 20, "73", "c-s") + ct(14, 32, "15", "c-s") + ct(14, 44, "10", "c-s") + ct(14, 56, "9", "c-s")) +
                        f'<path d="M76,36 H92" class="c-ln"/>' + cg("k-in", grid(98, 26, 4, 2, w=15, h=12) + ct(100, 23, "73 15 10 9", "c-xs")) + ct(80, 74, "long → wide", "c-s", "middle"))
    P["groupby"] = cw_svg("".join(cg("k-mv", f'<circle cx="{x}" cy="{y}" r="5" class="{c}"/>', fx=fx, fy=fy)
                                  for x, y, c, fx, fy in [(30, 30, "c-accc", 40, 20), (30, 46, "c-accc", 70, -10), (30, 62, "c-accc", 50, -30),
                                                          (120, 30, "c-pkc", -60, 25), (120, 46, "c-pkc", -40, -5), (120, 62, "c-pkc", -80, -20)]) +
                       cr(16, 18, 30, 56, "c-group", 6) + cr(106, 18, 30, 56, "c-group", 6) + ct(31, 12, "Bihar", "c-s", "middle") + ct(121, 12, "Kerala", "c-s", "middle"))
    P["median"] = cw_svg("".join(f'<circle cx="{14 + i * 22}" cy="40" r="5" class="c-accc"/>' for i in range(7)) + cr(76, 26, 16, 28, "c-hlbox k-pulse", 4) + ct(84, 70, "the middle one", "c-s", "middle") + ct(14, 20, "sorted:", "c-s"))
    P["mean"] = cw_svg(f'<path d="M10,50 H150" class="c-ln"/>' + "".join(f'<circle cx="{x}" cy="50" r="4" class="c-accc"/>' for x in (20, 34, 42, 50, 140)) +
                       cg("k-mv", f'<path d="M58,24 v32" class="c-red"/>', fx=-14) + ct(58, 18, "mean", "c-s c-badf", "middle") + ct(80, 72, "one big value pulls it", "c-s", "middle"))
    P["quartiles"] = cw_svg(f'<path d="M14,40 H146" class="c-ln"/>' + cr(50, 26, 50, 28, "c-soft", 2) + f'<path d="M70,26 v28" class="c-thick"/>' + ct(50, 70, "Q1", "c-s", "middle") + ct(70, 20, "median", "c-s", "middle") + ct(100, 70, "Q3", "c-s", "middle") + cg("k-in", ct(140, 20, "IQR", "c-s c-accf", "end") + f'<path d="M50,62 H100" class="c-acc2"/>'))
    P["skew"] = cw_svg("".join(cr(14 + i * 13, 60 - h, 11, h, "c-acc k-gy", 0, d=i * 0.1) for i, h in enumerate([14, 36, 44, 30, 20, 12, 8, 5, 4, 3, 2])) + ct(150, 30, "long", "c-s", "end") + ct(150, 42, "right tail", "c-s", "end") + ct(14, 74, "skew > 0", "c-m"))
    P["correlation"] = cw_svg("".join(f'<circle cx="{20 + i * 12}" cy="{14 + i * 4.2 + (j % 3 - 1) * 5}" r="3" class="c-accc"/>' for i, j in zip(range(11), [0, 2, 1, 0, 2, 1, 2, 0, 1, 2, 0])) +
                              f'<path d="M16,12 L150,62" class="c-red k-draw"/>' + ct(150, 20, "r = −0.55", "c-m c-badf", "end"))
    P["figure"] = cw_svg(cr(30, 8, 100, 58, "c-sheet k-pulse", 2) + ct(80, 40, "the whole sheet", "c-s", "middle") + ct(80, 75, "fig", "c-m", "middle"))
    P["axes"] = cw_svg(cr(30, 8, 100, 58, "c-sheet", 2) + cg("k-in", f'<path d="M44,16 V54 H120" class="c-ln"/>' + f'<path d="M48,50 L70,34 L90,40 L116,20" class="c-acc2"/>') + ct(80, 75, "ax: one chart on it", "c-s", "middle"))
    P["subplots"] = cw_svg(cr(10, 10, 140, 50, "c-sheet", 2) + "".join(cg("k-in", cr(16 + i * 45, 16, 40, 38, "c-soft", 2) + ct(36 + i * 45, 40, f"ax[{i}]", "c-xs", "middle"), d=i * 0.3) for i in range(3)) + ct(80, 74, "plt.subplots(1, 3)", "c-m", "middle"))
    P["seaborn"] = cw_svg(ct(10, 20, "sns.histplot(df[…])", "c-m") + "".join(cr(40 + i * 12, 66 - h, 10, h, "c-acc k-gy", 0, d=0.5 + i * 0.08) for i, h in enumerate([8, 18, 30, 34, 24, 12, 6])) + ct(150, 60, "1 line", "c-s", "end"))
    P["histplot"] = cw_svg("".join(cr(20 + i * 12, 62 - h, 11, h, "c-acc k-gy", 0, d=i * 0.08) for i, h in enumerate([4, 8, 9, 12, 25, 34, 32, 37, 25, 38, 30])) + f'<path d="M14,62 H156" class="c-ln"/>' + ct(150, 14, "count per bin", "c-s", "end"))
    P["kdeplot"] = cw_svg(f'<path d="M14,62 C40,62 50,18 76,18 C102,18 110,58 150,62" class="c-curve k-draw"/>' + f'<path d="M14,62 H156" class="c-ln"/>' + ct(150, 14, "smoothed", "c-s", "end"))
    P["boxplot"] = cw_svg(f'<path d="M20,36 H54 M100,36 H134 M20,28 v16 M134,28 v16" class="c-ln"/>' + cr(54, 22, 46, 28, "c-soft k-pulse", 2) + f'<path d="M74,22 v28" class="c-thick"/>' + f'<circle cx="146" cy="36" r="3" class="c-badc"/>' + ct(146, 64, "outlier", "c-s", "end"))
    P["regplot"] = cw_svg("".join(f'<circle cx="{x}" cy="{y}" r="3" class="c-accc k-in"{st(i * 0.12)}/>' for i, (x, y) in enumerate([(20, 20), (36, 30), (50, 22), (64, 38), (80, 34), (96, 46), (112, 42), (130, 56), (144, 52)])) + f'<path d="M14,18 L150,60" class="c-red k-draw"/>' + ct(150, 14, "dots + fitted line", "c-s", "end"))
    P["heatmap"] = cw_svg("".join(cr(30 + c * 18, 6 + r * 18, 17, 17, "k-in", 2, d=(r * 3 + c) * 0.12, extra=f' style="fill:{rdbu(v)};--d:{(r * 3 + c) * 0.12}s"') for r, row in enumerate([[1, -.55, -.49], [-.55, 1, .55], [-.49, .55, 1]]) for c, v in enumerate(row)) + ct(92, 34, "colour", "c-s") + ct(92, 46, "= number", "c-s"))
    P["savefig"] = cw_svg(cr(10, 14, 56, 44, "c-sheet", 2) + f'<path d="M18,50 L32,34 L44,40 L58,22" class="c-acc2"/>' + cg("k-mv", f'<path d="M104,12 h36 l10,10 v42 h-46 z" class="c-box"/>' + ct(127, 44, "PNG", "c-t c-accf", "middle"), fx=-60) + f'<path d="M70,36 H96" class="c-ln"/>')
    P["f-string"] = cw_svg(ct(10, 30, "f\"{n40} districts\"", "c-m") + cg("k-out", ct(10, 56, "{n40} districts", "c-m c-accf")) + cg("k-in", ct(10, 56, "80 districts", "c-m c-badf")) + ct(150, 74, "slots filled", "c-s", "end"))
    P["dictionary"] = cw_svg("".join(cg("k-in", cr(10, 8 + i * 20, 30, 16, "c-soft", 3) + ct(25, 20 + i * 20, k, "c-m", "middle") + f'<path d="M42,{16 + i * 20} H56" class="c-ln"/>' + ct(60, 20 + i * 20, v, "c-m"), d=i * 0.3) for i, (k, v) in enumerate([("73", "stunted_pct"), ("15", "women_school…"), ("39", "oop_delivery_rs")])))
    P["list"] = cw_svg(ct(10, 42, "[", "c-big") + "".join(cg("k-in", cr(22 + i * 42, 26, 36, 22, "c-soft", 3) + ct(40 + i * 42, 41, v, "c-m", "middle"), d=i * 0.3) for i, v in enumerate(["0", "1", "2"])) + ct(150, 42, "]", "c-big", "end") + ct(80, 70, "in order, counted from 0", "c-s", "middle"))
    P["for loop"] = cw_svg("".join(cr(14 + i * 48, 34, 40, 22, "c-soft", 3) + ct(34 + i * 48, 49, s, "c-s", "middle") for i, s in enumerate(["Bihar", "Assam", "Kerala"])) +
                           cg("k-step", f'<path d="M34,14 v14" class="c-red"/><path d="M28,22 l6,8 l6,-8" class="c-redf"/>') + ct(80, 72, "repeat for each item", "c-s", "middle"))
    P["log scale"] = cw_svg(f'<path d="M10,40 H150" class="c-ln"/>' + "".join(f'<path d="M{20 + i * 40},34 v12" class="c-ln"/>' + ct(20 + i * 40, 60, v, "c-s", "middle") for i, v in enumerate(["500", "5k", "50k", "500k"])) + cg("k-in", ct(80, 22, "each step × 10", "c-s c-accf", "middle")))
    return P
CW = [("import", "import pandas as pd", "load a library into your code, with a short nickname"),
      ("library", "pandas, numpy, matplotlib, seaborn", "ready-made code that someone else wrote and shared"),
      ("function", "pd.read_csv(...)", "a named piece of code: give it inputs, it gives back a result"),
      ("argument", "bins=20", "a value you pass into a function's brackets"),
      ("CSV", ".csv", "a table saved as plain text, values separated by commas"),
      ("DataFrame", "df", "a pandas table: rows and named columns"),
      ("Series", "df[\"stunted_pct\"]", "one column of a DataFrame, with its row labels"),
      ("row", "df.head(5)", "one record: here one district"),
      ("column", "df.columns", "one variable, measured for every row"),
      ("index", "reset_index()", "the row labels on the left of a DataFrame"),
      ("NaN", "isna()", "'Not a Number': pandas' mark for a missing value"),
      ("mask", "df[cond]", "a True/False column that picks rows (True = keep)"),
      ("pivot", "pivot_table(...)", "turn a long table into a wide one"),
      ("groupby", "groupby(\"state\")", "split rows into groups, compute per group, combine"),
      ("median", ".median()", "the middle value once sorted; half below, half above"),
      ("mean", ".mean()", "the average; one big value can pull it"),
      ("quartiles", "quantile([.25,.75])", "Q1, Q3: a quarter and three quarters of the way up; IQR = Q3 − Q1"),
      ("skew", ".skew()", "lopsidedness: above 0 = a long tail to the right"),
      ("correlation", ".corr()", "r from −1 to +1: how close the dots are to a straight line"),
      ("figure", "fig", "the whole picture, like a sheet of paper"),
      ("axes", "ax", "one chart area on the figure, with its own x and y axis"),
      ("subplots", "plt.subplots(1, 3)", "make a figure and several axes in a grid"),
      ("seaborn", "sns", "draws statistical charts in one line, on top of matplotlib"),
      ("histplot", "sns.histplot", "a histogram: bars counting values per bin"),
      ("kdeplot", "sns.kdeplot", "a density curve: a smoothed histogram"),
      ("boxplot", "sns.boxplot", "a box from Q1 to Q3, median line, whiskers, outlier dots"),
      ("regplot", "sns.regplot", "a scatter of dots plus a fitted straight line"),
      ("heatmap", "sns.heatmap", "a table drawn as coloured cells"),
      ("savefig", "fig.savefig(...)", "save the figure as a PNG or PDF file"),
      ("f-string", "f\"{n40}\"", "text with {slots} that Python fills with values"),
      ("dictionary", "{73: \"stunted_pct\"}", "pairs of key → value"),
      ("list", "[a, b, c]", "an ordered collection, counted from 0"),
      ("for loop", "for s in big:", "repeat the indented lines once for each item"),
      ("log scale", "log_scale=True", "an axis where each equal step multiplies the value")]
def cw_html():
    P = cw_pics()
    assert len({w for w, _, _ in CW}) == len(CW) and set(P) == {w for w, _, _ in CW}, set(P) ^ {w for w, _, _ in CW}
    cards = "".join(f'<div class="cw-card">{P[w]}<div class="cw-txt"><b>{html.escape(w)}</b> <code>{html.escape(ex)}</code><span>{html.escape(m)}</span></div></div>' for w, ex, m in CW)
    return (f'<details class="cw-d" open><summary>Code words in pictures ({len(CW)} words used in today\'s code)</summary>'
            f'<p class="note">Each word once, with a tiny moving picture. Keep this open while you read the code below.</p><div class="cwgrid">{cards}</div></details>')

# ================================================================ HTML builders
def md(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t).replace("*", "")

def pic_block(n, spec, tag="Behind the scenes", bid=None, cls="l1pic"):
    words = "".join(f'<span class="eword"><b>{w}</b> = {m}</span>' for w, m in spec["words"])
    assert len(spec["caps"]) == len(spec["marks"]), n
    steps = "".join(f'<li class="a-fi" data-t="{m}" style="--d:{m}s" tabindex="0" title="Jump to this step">{html.escape(t, quote=False)}</li>'
                    for t, m in zip(spec["caps"], spec["marks"]))
    title = spec["title"].split(": ", 1)[-1] if tag == "Behind the scenes" else spec["title"]
    return (f'<div class="easy {cls}" id="{bid or f"pic-l1-{n}"}"><div class="easy-head"><span class="easy-tag">{tag}</span>'
            f'<b class="l1pic-t">{html.escape(title)}</b><button class="btn small replay" type="button">Replay animation</button></div>'
            f'<div class="easy-grid"><div class="easy-text"><p class="story">{html.escape(spec["story"], quote=False)}</p>'
            f'<div class="ewords"><span class="lab-title">Words to know</span>{words}</div></div>'
            f'<figure class="fig" data-marks="{",".join(str(m) for m in spec["marks"])}"><div class="anim">{spec["fig"]()}'
            f'<div class="eplay" hidden><button type="button" class="ep-play" aria-label="Pause">❚❚</button>'
            f'<button type="button" class="ep-step" title="Play the next step, then stop">Step ›</button>'
            f'<input type="range" class="ep-bar" min="0" max="1000" value="0" aria-label="Animation position">'
            f'<button type="button" class="ep-speed" title="Slow motion for class">0.5×</button></div>'
            f'<ol class="esteps">{steps}</ol></div></figure></div></div>')

def lx_block(n, spec, hl_lines):
    raw = STEPS[n]["code"].split("\n")
    assert len(raw) == len(hl_lines), (n, len(raw), len(hl_lines))
    for r, h in zip(raw, hl_lines):
        assert html.unescape(re.sub(r"<[^>]+>", "", h)) == r, (n, r)
    spec = dict(spec, lines=LINES[n])
    real = [i for i, l in enumerate(raw) if l.strip() and not l.strip().startswith("#")]
    assert sum(k for k, _ in spec["lines"]) == len(real), (n, sum(k for k, _ in spec["lines"]), len(real))
    group = {}
    pos = 0
    for g, (k, _) in enumerate(spec["lines"]):
        for i in real[pos:pos + k]: group[i] = g
        pos += k
    spans = []
    for i, h in enumerate(hl_lines):
        if i not in group: spans.append(f'<span class="lx-l lx-blank">{h}</span>'); continue
        g = group[i]; first = i == min(j for j in group if group[j] == g)
        spans.append(f'<span class="lx-l" data-g="{g}"' + (' tabindex="0" role="button"' if first else "") + f'>{h or " "}</span>')
    notes = []
    for g, (k, text) in enumerate(spec["lines"]):
        src = [raw[i].strip() for i in sorted(j for j in group if group[j] == g)]
        snippet = src[0] if len(src) == 1 else src[0] + "  …"
        notes.append(f'<div class="lx-note" data-g="{g}" hidden><div class="lx-line"><span class="lx-num">{g + 1}</span><code>{html.escape(snippet[:90] + ("…" if len(snippet) > 90 else ""), quote=False)}</code></div>'
                     f'<p>{md(text)}</p></div>')
    G_ = len(spec["lines"])
    return (f'<details class="lx-d" open><summary>Line by line: what each line does <span class="lx-sum-n">({len(real)} code lines, {G_} explanations: click a line)</span></summary>'
            f'<div class="lx"><div class="lx-code"><pre class="lx-pre">{"".join(spans)}</pre></div>'
            f'<aside class="lx-ex" aria-live="polite"><div class="lx-head"><span class="lx-badge">Line by line</span><span class="lx-count">{G_} lines</span></div>'
            f'<div class="lx-intro"><p>{md(STEP_SUM[n])}</p><p class="lx-hint">Click any line of the code, or press <b>Next</b>, to see what it does. <b>All</b> shows every explanation at once.</p></div>'
            + "".join(notes) +
            '<div class="lx-nav"><button type="button" class="lx-prev">&larr; Prev</button><button type="button" class="lx-next">Next &rarr;</button>'
            '<button type="button" class="lx-ov">Overview</button><button type="button" class="lx-all" aria-pressed="false">All</button></div></aside></div></details>')

def read_block(spec):
    return ('<div class="l1read"><div class="lab-title">What the output tells us</div><ul>'
            + "".join(f"<li>{md(t)}</li>" for t in spec["read"]) + "</ul></div>")

STEP_SUM = {
 1: "Load the four libraries, set the folders, choose three colours. Nothing is analysed yet.",
 2: "Read the long CSV file into a DataFrame and keep the rows of six indicators.",
 3: "Make 'not shown' values missing (NaN), then pivot the long table into one row per district.",
 4: "Summarise each indicator in one row: count, mean, median, spread, range and skewness.",
 5: "Draw stunting three ways (histogram, density, box plot) and print the quartiles.",
 6: "Draw out-of-pocket spending on a normal and a log axis, and list the five most expensive districts.",
 7: "Measure the link between women's schooling and stunting (r and a fitted line) and draw it.",
 8: "Compute r for every pair of the six indicators and draw them as a coloured table.",
 9: "Group the districts by state, compute each state's median, and draw one box per state.",
 10: "Check whether the schooling–stunting link holds inside states, between states, and within states.",
 11: "Count the high-stunting districts and write three findings whose numbers come from the code.",
 12: "Build the 16:9 dashboard on a 3 × 4 grid: title, KPI tiles, four charts and a ranked table.",
 13: "Save two tidy tables for LibreOffice Calc and list every output file.",
}

COLAB_HTML = (
    '<section class="wrap l1colab" id="tue-colab"><div class="lab"><div class="lab-title">Run the whole lab in Google Colab (nothing to install)</div>'
    '<p>The notebook has the same 13 steps, a plain-English explanation before every step, a comment on every code line, a <b>dataset check</b> '
    '(341 districts, 21 states and UTs, 104 indicators) and a note after every step on how to read the output. It loads the data from GitHub by itself.</p>'
    f'<div class="row"><a class="btn primary l1colab-btn" href="{COLAB}" target="_blank" rel="noopener">'
    '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M7.5 7a5 5 0 1 0 0 10l1.6-2.1A2.4 2.4 0 1 1 9 9.1z" fill="#f9ab00"/>'
    '<path d="M16.5 7a5 5 0 1 1 0 10l-1.6-2.1A2.4 2.4 0 1 0 15 9.1z" fill="#ffd54f"/></svg>Open in Google Colab</a>'
    f'<a class="btn" href="{RAW}" download="nfhs5_districts_long.csv" target="_blank" rel="noopener">Download the dataset (CSV, 4.1 MB)</a>'
    f'<a class="btn" href="{COLAB_SOLVED}" target="_blank" rel="noopener">Solved copy with outputs (Colab)</a>'
    '<a class="btn" id="driveTue" href="" target="_blank" rel="noopener">Open the notebooks on Google Drive</a></div>'
    f'<p class="note">Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0; Phase 1 districts only. '
    f'If the download link does not start, use the <a href="{RAW}" target="_blank" rel="noopener">raw file on GitHub</a> (right-click, Save as). '
    'In Colab: <b>Runtime → Run all</b>, or Shift+Enter cell by cell; <b>File → Save a copy in Drive</b> to keep your work.</p></div></section>')

CSS = """/*l1x-css-start*/
.l1x{display:grid;gap:10px;margin-top:2px}
.easy.l1pic{margin:0}
.easy.l1pic .l1pic-t{font-family:var(--f-display);font-size:1rem}
.easy svg .l1bar{fill:var(--accent)} .easy svg .l1barx{fill:var(--accent)} .easy svg .l1barg{fill:#b8c2cc} .easy svg .l1barr{fill:var(--bad)}
.easy svg .l1hl{fill:var(--pk)} .easy svg .l1gl{opacity:.9}
.easy svg .l1ax{stroke:var(--ink-2);stroke-width:1;fill:none} .easy svg .l1thick{stroke:var(--ink);stroke-width:2.4}
.easy svg .l1med{stroke:var(--bad);stroke-width:1.6;stroke-dasharray:5 4;fill:none}
.easy svg .l1red{stroke:var(--bad);stroke-width:1.4}
.easy svg .l1mean{stroke:var(--accent);stroke-width:1.8;fill:none}
.easy svg .l1curve{fill:none;stroke:var(--accent);stroke-width:2.2}
.easy svg .l1fit{fill:none;stroke:var(--bad);stroke-width:2.2}
.easy svg .l1area{fill:var(--accent-soft)}
.easy svg .l1box{fill:#e9edf1;stroke:var(--ink-2);stroke-width:1.3}
.easy svg .l1out{fill:var(--bad)}
.easy svg .l1dot{fill:var(--accent);fill-opacity:.5}
.easy svg .l1ring{fill:none;stroke:var(--pk);stroke-width:2}
.easy svg .l1wt{fill:#fff;font-weight:600}
.easy svg .l1sm{font-size:10px;fill:var(--ink-2)} .easy svg .l1xs{font-size:8px;fill:var(--ink-2)} .easy svg .l1mono{font-family:var(--f-mono)}
.easy svg .l1faint{fill:#9aa7b1} .easy svg .l1t12{font-size:9.5px;fill:var(--ink)}
.easy svg .l1fb{font-size:10.5px;fill:var(--ink)}
.easy svg .l1keep{fill:var(--mark);fill-opacity:.4}
.easy svg .l1kpi{font-family:var(--f-display);font-weight:700;font-size:15px}
.easy svg .l1gs{fill:none;stroke:#9aa7b1;stroke-width:1;stroke-dasharray:4 3}
@keyframes l1-gy{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes l1-gx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.easy .a-gy{animation:l1-gy .5s ease var(--d,0s) both;transform-box:fill-box;transform-origin:50% 100%}
.easy .a-gx{animation:l1-gx .5s ease var(--d,0s) both;transform-box:fill-box;transform-origin:0 50%}
.easy .l1gl.a-gx{transform-origin:100% 50%}
details.lx-d{border:1px solid var(--line);border-radius:8px;padding:8px 12px;background:var(--surface)}
details.lx-d>summary{cursor:pointer;font-weight:600;color:var(--accent)}
details.lx-d[open]>summary{margin-bottom:8px}
.lx-sum-n{font-weight:400;color:var(--ink-2);font-size:.88rem}
.lx{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:12px;align-items:start}
@media (max-width:860px){.lx{grid-template-columns:1fr}}
.lx-pre{margin:0;white-space:pre;overflow-x:auto;background:#f7f9fd;border:1px solid var(--line);border-radius:6px;padding:6px 0;font-family:var(--f-mono);font-size:.78rem;line-height:1.5;font-variant-ligatures:none}
.lx-pre .kw{color:var(--accent);font-weight:600} .lx-pre .str{color:var(--pk)} .lx-pre .com{color:#6b7a86;font-style:italic} .lx-pre .num{color:var(--fk)}
.lx-l{display:block;padding:0 10px;border-left:3px solid transparent;cursor:pointer;min-height:1.5em}
.lx-l:hover{background:var(--accent-soft)}
.lx-l:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.lx-l.on{background:var(--hl);border-left-color:var(--accent)}
.lx-blank{cursor:default}.lx-blank:hover{background:none}
.lx-ex{border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:var(--r);background:var(--surface);padding:10px 14px;font-size:.93rem;line-height:1.55;position:sticky;top:70px;max-height:calc(100vh - 90px);overflow:auto}
.lx.lx-showall .lx-ex{position:static;max-height:none}
.lx-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px}
.lx-badge{font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.lx-count{font-size:.8rem;color:var(--ink-2)}
.lx-ex p{margin:6px 0;max-width:none}
.lx-line{display:flex;gap:6px;align-items:baseline}
.lx-num{flex:none;font-size:.72rem;font-weight:700;color:var(--accent);background:var(--accent-soft);border-radius:999px;padding:0 7px}
.lx-line code{background:var(--sunk);padding:1px 6px;border-radius:4px;font-size:.8rem;white-space:pre-wrap;word-break:break-word}
.lx-hint{color:var(--ink-2);font-size:.85rem}
.lx-ex b{background:var(--hl);padding:0 2px;border-radius:2px}
.lx.lx-showall .lx-note{border-top:1px dashed var(--line);padding-top:6px;margin-top:6px;cursor:pointer}
.lx-nav{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.lx-nav button{font:inherit;font-size:.82rem;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:6px;padding:3px 10px;cursor:pointer}
.lx-nav button:hover{border-color:var(--accent);color:var(--accent)}
.lx-nav button:disabled{opacity:.4;cursor:default}
.lx-nav button[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent)}
.lx-note.pop{animation:lx-in .25s ease}
@keyframes lx-in{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.lx-note.pop{animation:none}}
.l1read{border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:8px 14px;background:var(--surface)}
.l1read .lab-title{color:var(--good)}
.l1read ul{margin:4px 0 0;padding-left:1.2em;display:grid;gap:3px}
.l1read b{background:var(--hl);padding:0 2px;border-radius:2px}
.l1colab{margin-top:12px}
.l1colab .lab{max-width:980px}
.l1colab a.btn{text-decoration:none;display:inline-flex;align-items:center;gap:6px;color:var(--ink)}
.l1colab a.btn.primary{color:var(--surface)}
.l1colab .note{margin-top:8px}
body.teaching .lx-ex{font-size:1.08rem} body.teaching .lx-pre{font-size:.95rem} body.teaching .l1read{font-size:1.08rem}
@media print{.lx{grid-template-columns:1fr}.lx-nav,.lx-hint{display:none}.lx-ex{position:static;max-height:none}.lx-note{display:block!important}}
.l1flow{margin-top:12px;display:grid;gap:12px}
.easy svg .l1go{cursor:pointer}
.easy svg .l1go:hover rect,.easy svg .l1go:focus rect{stroke-width:2.6;fill:var(--accent-soft)}
.easy svg .l1go:focus{outline:none}
.step-card.l1flash{animation:l1flash 1.6s ease}
@keyframes l1flash{0%,40%{box-shadow:0 0 0 4px var(--hl);border-color:var(--pk)}100%{box-shadow:none}}
details.cw-d{border:1px solid var(--line);border-left:5px solid var(--pk);border-radius:var(--r);padding:10px 14px;background:var(--surface)}
details.cw-d>summary{cursor:pointer;font-family:var(--f-display);font-weight:700;color:var(--pk)}
details.cw-d .note{margin:6px 0 10px}
.cwgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:10px}
.cw-card{border:1px solid var(--line);border-radius:8px;padding:6px 8px;background:var(--surface);display:grid;gap:4px;align-content:start}
.cw-card svg{width:100%;height:auto;max-height:86px;display:block;background:#f7f9fd;border-radius:6px;font-family:var(--f-body)}
.cw-txt{font-size:.86rem;line-height:1.35}
.cw-txt b{font-family:var(--f-display)}
.cw-txt code{font-size:.74rem;background:var(--sunk);padding:0 4px;border-radius:3px;word-break:break-word}
.cw-txt span{display:block;color:var(--ink-2)}
.cwgrid svg .c-t{font-size:11px;fill:var(--ink)} .cwgrid svg .c-s{font-size:9.5px;fill:var(--ink-2)} .cwgrid svg .c-xs{font-size:7.5px;fill:var(--ink-2)}
.cwgrid svg .c-m{font-family:var(--f-mono);font-size:9.5px;fill:var(--ink)} .cwgrid svg .c-w{font-size:10px;fill:#fff;font-weight:700}
.cwgrid svg .c-big{font-size:26px;fill:var(--ink-2)}
.cwgrid svg .c-accf{fill:var(--accent)} .cwgrid svg .c-badf{fill:var(--bad)} .cwgrid svg .c-goodf{fill:var(--good)}
.cwgrid svg .c-box{fill:#fff;stroke:var(--line);stroke-width:1.2} .cwgrid svg .c-sheet{fill:#fff;stroke:var(--ink-2);stroke-width:1.2}
.cwgrid svg .c-acc{fill:var(--accent)} .cwgrid svg .c-soft{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1}
.cwgrid svg .c-cell{fill:#fff;stroke:var(--line);stroke-width:1}
.cwgrid svg .c-hl{fill:var(--hl);stroke:var(--pk)} .cwgrid svg .c-hlr{fill:var(--mark);fill-opacity:.55;stroke:var(--pk);stroke-width:1.4}
.cwgrid svg .c-hlbox{fill:none;stroke:var(--pk);stroke-width:2}
.cwgrid svg .c-dim{fill:#fff;fill-opacity:.75}
.cwgrid svg .c-group{fill:none;stroke:var(--ink-2);stroke-dasharray:4 3}
.cwgrid svg .c-accc{fill:var(--accent);fill-opacity:.7} .cwgrid svg .c-pkc{fill:var(--pk);fill-opacity:.8} .cwgrid svg .c-badc{fill:var(--bad)}
.cwgrid svg .c-bad{fill:var(--bad)}
.cwgrid svg .c-ln{fill:none;stroke:var(--ink-2);stroke-width:1.3} .cwgrid svg .c-thick{stroke:var(--ink);stroke-width:2.4}
.cwgrid svg .c-red{fill:none;stroke:var(--bad);stroke-width:2} .cwgrid svg .c-redf{fill:none;stroke:var(--bad);stroke-width:2}
.cwgrid svg .c-acc2{fill:none;stroke:var(--accent);stroke-width:2} .cwgrid svg .c-curve{fill:var(--accent-soft);stroke:var(--accent);stroke-width:2}
@keyframes cw-in{0%,25%{opacity:0}40%,88%{opacity:1}100%{opacity:0}}
@keyframes cw-out{0%,25%{opacity:1}40%,88%{opacity:0}100%{opacity:1}}
@keyframes cw-mv{0%,15%{transform:translate(var(--fx,0px),var(--fy,0px))}45%,88%{transform:translate(0,0)}100%{transform:translate(var(--fx,0px),var(--fy,0px))}}
@keyframes cw-gy{0%,10%{transform:scaleY(0)}40%,90%{transform:scaleY(1)}100%{transform:scaleY(0)}}
@keyframes cw-draw{0%,15%{stroke-dashoffset:300}55%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:300}}
@keyframes cw-pulse{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes cw-step{0%,30%{transform:translateX(0)}36%,63%{transform:translateX(48px)}69%,96%{transform:translateX(96px)}100%{transform:translateX(0)}}
.cwgrid .k-in{animation:cw-in 4s ease var(--d,0s) infinite}
.cwgrid .k-out{animation:cw-out 4s ease var(--d,0s) infinite}
.cwgrid .k-mv{animation:cw-mv 4s ease var(--d,0s) infinite}
.cwgrid .k-gy{animation:cw-gy 4s ease var(--d,0s) infinite;transform-box:fill-box;transform-origin:50% 100%}
.cwgrid .k-draw{stroke-dasharray:300;animation:cw-draw 4s ease var(--d,0s) infinite}
.cwgrid .k-pulse{animation:cw-pulse 2.4s ease-in-out var(--d,0s) infinite}
.cwgrid .k-step{animation:cw-step 4.5s ease var(--d,0s) infinite}
@media (prefers-reduced-motion:reduce){.cwgrid *{animation:none!important}.cwgrid .k-out{display:none}}
@media print{.cwgrid *{animation:none!important}.cwgrid .k-out{display:none}}
body.teaching .cw-txt{font-size:1rem}
/*l1x-css-end*/"""

JS = r"""<script>/*l1x-js-start*/
(function(){
  document.querySelectorAll(".lx").forEach(function(box){
    var lines = Array.prototype.slice.call(box.querySelectorAll(".lx-l[data-g]"));
    var notes = Array.prototype.slice.call(box.querySelectorAll(".lx-note"));
    var intro = box.querySelector(".lx-intro"), cnt = box.querySelector(".lx-count");
    var prev = box.querySelector(".lx-prev"), next = box.querySelector(".lx-next"), ov = box.querySelector(".lx-ov"), all = box.querySelector(".lx-all");
    var cur = -1, n = notes.length;
    function mark(g){ lines.forEach(function(l){ l.classList.toggle("on", +l.dataset.g === g); }); }
    function show(g){
      cur = g; box.classList.remove("lx-showall"); all.setAttribute("aria-pressed", "false"); mark(g);
      intro.hidden = g >= 0;
      notes.forEach(function(x, i){ x.hidden = i !== g; x.classList.remove("pop"); });
      if (g >= 0){ void notes[g].offsetWidth; notes[g].classList.add("pop"); }
      cnt.textContent = g >= 0 ? "Line " + (g + 1) + " of " + n : n + " lines";
      prev.disabled = g <= 0; next.disabled = g >= n - 1; ov.disabled = g < 0;
    }
    function showAll(){
      cur = -1; box.classList.add("lx-showall"); all.setAttribute("aria-pressed", "true"); mark(-1); intro.hidden = true;
      notes.forEach(function(x){ x.hidden = false; x.classList.remove("pop"); });
      cnt.textContent = "All " + n + " lines"; prev.disabled = true; next.disabled = false; ov.disabled = false;
    }
    lines.forEach(function(l){
      var g = +l.dataset.g;
      l.addEventListener("click", function(){ show(cur === g ? -1 : g); });
      l.addEventListener("keydown", function(e){
        if (e.key === "Enter" || e.key === " "){ e.preventDefault(); show(cur === g ? -1 : g); }
        else if (e.key === "ArrowDown" && g < n - 1){ e.preventDefault(); show(g + 1); }
        else if (e.key === "ArrowUp" && g > 0){ e.preventDefault(); show(g - 1); }
      });
    });
    notes.forEach(function(x, i){ x.addEventListener("click", function(){ if (box.classList.contains("lx-showall")) mark(i); }); });
    prev.addEventListener("click", function(){ if (cur > 0) show(cur - 1); });
    next.addEventListener("click", function(){ if (cur < n - 1) show(cur + 1); });
    ov.addEventListener("click", function(){ show(-1); });
    all.addEventListener("click", function(){ if (box.classList.contains("lx-showall")) show(-1); else showAll(); });
    show(-1);
  });
  // the flow picture: click (or Enter on) a box to jump to its step card
  document.querySelectorAll("#pic-l1-flow .l1go").forEach(function(g){
    function go(){
      var card = document.getElementById(g.getAttribute("data-goto")); if (!card) return;
      card.scrollIntoView({behavior: "smooth", block: "start"});
      card.classList.remove("l1flash"); void card.offsetWidth; card.classList.add("l1flash");
    }
    g.addEventListener("click", go);
    g.addEventListener("keydown", function(e){ if (e.key === "Enter" || e.key === " "){ e.preventDefault(); go(); } });
  });
})();
/*l1x-js-end*/</script>"""

# ================================================================ patch the page
if __name__ == "__main__":
    s = open(PAGE, encoding="utf-8").read()
    # 1 remove an earlier run
    s = re.sub(r"<!--l1x-start \d+-->.*?<!--l1x-end \d+-->", "", s, flags=re.S)
    s = re.sub(r"\n?<!--l1colab-start-->.*?<!--l1colab-end-->", "", s, flags=re.S)
    s = re.sub(r"/\*l1x-css-start\*/.*?/\*l1x-css-end\*/", "", s, flags=re.S)
    s = re.sub(r"\n?<script>/\*l1x-js-start\*/.*?/\*l1x-js-end\*/</script>", "", s, flags=re.S)
    # 2 the player (Week 1 copy) if nobody has added it yet
    added_player = False
    if "/*easy-css-start*/" not in s:
        w1 = open(W1, encoding="utf-8").read()
        css = re.search(r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", w1, re.S).group(0)
        js = re.search(r"<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", w1, re.S).group(0)
        k = s.index("</style>"); s = s[:k] + css + s[k:]
        k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + js + s[k:]
        added_player = True
    assert "/*easy-js-start*/" in s, "the player JS is missing"
    # 3 every step card
    tue = s.index('<div class="day" data-day="tue"')
    for n in range(1, 14):
        start = s.index(f'<div class="step-card" id="l1-step-{n}">')
        assert start > tue
        m = re.compile(r'<pre class="code">(.*?)</pre>', re.S).search(s, start)
        hl = m.group(1).split("\n")
        end = s.index("</details></div>", m.end()) + len("</details>")
        spec = S[n]
        block = (f'<!--l1x-start {n}--><div class="l1x">' + pic_block(n, spec) + lx_block(n, spec, hl) + read_block(spec)
                 + f'</div><!--l1x-end {n}-->')
        s = s[:end] + block + s[end:]
    # 4 Colab button and dataset link, after the Tuesday documents box
    a = s.index('id="tue-docs"'); a = s.index("</section>", a) + len("</section>")
    top = ('<section class="wrap l1flow">' + pic_block(0, FLOW_SPEC, tag="The whole lab", bid="pic-l1-flow", cls="l1pic l1flowpic") + cw_html() + '</section>')
    s = s[:a] + "\n<!--l1colab-start-->" + COLAB_HTML + top + "<!--l1colab-end-->" + s[a:]
    # 5 CSS and JS
    k = s.index("</style>"); s = s[:k] + CSS + s[k:]
    k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
    open(PAGE, "w", encoding="utf-8").write(s)
    n_lines = sum(len(LINES[n]) for n in LINES)
    print(f"step cards patched: {s.count('<!--l1x-start')} | pictures: {s.count('class=\"easy l1pic\"')} | "
          f"line-by-line explanations: {n_lines} | output bullets: {sum(len(S[n]['read']) for n in S)} | "
          f"player css/js added here: {added_player} | bytes: {len(s.encode())}")
