"""Week 4 Wednesday (Project Studio P2, data preparation): explain every code step on the page.

For each code step (Track B worked example B1-B11 in Station 3; Tracks A, C, D starter code A1-A2, C1-C2, D1-D2
in Station 4) this script adds, inside the existing step card:
  a. "What happens behind the scenes": an animated SVG picture with the Week 1 player (Play/Pause, Step ›,
     slider, 0.5x) and 3-6 numbered captions in sync. Every number is a real count from
     labs/week04/p2_data_preparation/outputs/ (cleaning log, profile, before/after) or the step's printed output.
  b. "Line by line": the code becomes clickable, one plain-words explanation per line (terms explained at
     first use), with Prev / Next / Overview buttons and arrow keys.
  c. "What the output tells us": 3-5 bullets under the expected output.
It also adds "Open in Google Colab" buttons (one per track) in Stations 3 and 4.

Usage:  python web/content/patch_wed_week04.py [page.html]     (default: web/week04_eda_dashboards.html)
Safe to re-run: every block sits between markers; the original <pre class="code"> is stored (base64) in the
marker and restored before the new run. The picture player CSS/JS (/*easy-css-start*/ ... /*easy-js-end*/) is
reused when the page already has it (the Monday script adds it); otherwise the Week 1 copy is inserted."""
import base64, html as H, os, re, sys

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WEB, "week04_eda_dashboards.html")
W1 = os.path.join(WEB, "week01_databases_sql.html")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from easy_svg import st, T, R, C, G, PATH, ARROW, svg

REPO = "slxnjdhv/data-mining-bsc-economics"
NB_DIR = "labs/week04/p2_data_preparation/code"
def colab(name): return f"https://colab.research.google.com/github/{REPO}/blob/main/{NB_DIR}/{name}.ipynb"

# ======================================================================= small SVG helpers
def t(x, y, txt, cls="et", d=None, anchor=None):
    """Text, escaped (so < and & are safe)."""
    return T(x, y, H.escape(txt, quote=False), cls, d, anchor)

def swap(x, y, a, b, when, cls="et eb", anchor=None):
    """Text a until `when`, then text b in the same place."""
    return G("a-fo", t(x, y, a, cls, anchor=anchor), d=when) + t(x, y, b, cls + " a-fi", d=when + 0.15, anchor=anchor)

def table(x, y, widths, header, rows, h=22, hh=22, cls_rows=None, mono=()):
    """Header + rows. cls_rows: optional list of row-rect classes. mono: column indexes in monospace."""
    W = sum(widths)
    out = [R(x, y, W, hh, "ehdr", rx=0)]
    cx = x
    for w, hd in zip(widths, header):
        out.append(t(cx + 5, y + hh - 7, hd, "es eb")); cx += w
    for i, row in enumerate(rows):
        yy = y + hh + i * h
        out.append(R(x, yy, W, h, (cls_rows[i] if cls_rows else "erowb"), rx=0))
        cx = x
        for j, (w, v) in enumerate(zip(widths, row)):
            out.append(t(cx + 5, yy + h - 7, v, "es em" if j in mono else "es")); cx += w
    out.append(R(x, y, W, hh + h * len(rows), "etbl", rx=0))
    return "".join(out)

def rowg(x, y, widths, vals, cls="erowb", h=22, mono=(0,)):
    """One table row as a group (so it can move or fade)."""
    out = [R(x, y, sum(widths), h, cls, rx=0)]
    cx = x
    for j, (w, v) in enumerate(zip(widths, vals)):
        out.append(t(cx + 5, y + h - 7, v, "es em" if j in mono else "es")); cx += w
    return "".join(out)

def chipw(txt, mono=True): return len(txt) * (6.9 if mono else 6.3) + 14

def counter(x, y, w, label, before, after, when, sub=None, d0=None):
    """A count box whose number changes from before to after at `when`."""
    inner = R(x, y, w, 50 if sub else 32, "ecount", rx=6) + t(x + 10, y + 21, label, "es eb")
    inner += swap(x + w - 10, y + 21, before, after, when, "et eb", anchor="end")
    if sub: inner += t(x + 10, y + 41, sub, "es a-fi", d=when + 0.3)
    return G("a-fi", inner, d=d0 if d0 is not None else when - 0.4)

# ======================================================================= TRACK B pictures
def fig_b1():
    b = [t(10, 18, "Read both sheets, label each row, stack them", "ettl")]
    def sheet(x, y, label, rows, hls, chip, chipcls, d):
        g = t(x, y - 7, label, "es eb")
        g += R(x, y, 200, 20, "ehdr", rx=0) + t(x + 6, y + 14, "Invoice", "es eb") + t(x + 64, y + 14, "date", "es eb")
        for i, (inv, dt) in enumerate(rows):
            yy = y + 20 + i * 18
            g += R(x, yy, 200, 18, "ehlb" if i in hls else "erowb", rx=0) + t(x + 6, yy + 13, inv, "es em") + t(x + 64, yy + 13, dt, "es")
        g += R(x, y, 200, 20 + 18 * len(rows), "etbl", rx=0)
        out = G("a-fi", g, d=d)
        # step 3: the new 'sheet' column
        c = t(x + 140, y + 14, "sheet", "es eb")
        for i in range(len(rows)):
            c += R(x + 134, y + 22 + i * 18, 62, 14, f"echip {chipcls}", rx=3) + t(x + 140, y + 33 + i * 18, chip, "es")
        return out + G("a-fi", c, d=2.3)
    A = [("489434", "1 Dec 2009"), ("…", "…"), ("536365", "1 Dec 2010"), ("538171", "9 Dec 2010")]
    Bs = [("536365", "1 Dec 2010"), ("538171", "9 Dec 2010"), ("…", "…"), ("581587", "9 Dec 2011")]
    b.append(sheet(10, 48, "Sheet 'Year 2009-2010': 525,461 rows", A, {2, 3}, "2009-10", "cA", 0.3))
    b.append(sheet(10, 168, "Sheet 'Year 2010-2011': 541,910 rows", Bs, {0, 1}, "2010-11", "cM", 0.5))
    b.append(ARROW(212, 96, 226, 128, "p2b1", d=1.2)); b.append(ARROW(212, 212, 226, 176, "p2b1", d=1.2))
    b.append(G("a-pop", R(228, 120, 150, 64, "estep") + t(303, 140, "pd.read_excel(", "es em", anchor="middle")
               + t(303, 156, "sheet_name=None)", "es em", anchor="middle") + t(303, 174, "= both sheets", "es eb", anchor="middle"), d=1.3))
    b.append(t(303, 206, ".assign(sheet=name)", "es em a-fi", d=2.3, anchor="middle"))
    b.append(t(303, 222, "adds the label column", "es a-fi", d=2.3, anchor="middle"))
    b.append(ARROW(380, 152, 396, 152, "p2b1", d=3.2))
    # step 4: the stacked table
    b.append(t(398, 40, "r = pd.concat([...])", "es em a-fi", d=3.3))
    b.append(G("a-fi", R(398, 48, 192, 20, "ehdr", rx=0) + t(404, 62, "Invoice", "es eb") + t(458, 62, "date", "es eb") + t(532, 62, "sheet", "es eb"), d=3.3))
    rows = [(r, "2009-10", "cA") for r in A] + [(r, "2010-11", "cM") for r in Bs]
    for i, ((inv, dt), ch, cc) in enumerate(rows):
        yy = 68 + i * 18
        hl = i in (2, 3, 4, 5)
        g = R(398, yy, 192, 18, "ehlb" if hl else "erowb", rx=0) + t(404, yy + 13, inv, "es em") + t(458, yy + 13, dt, "es")
        g += R(528, yy + 2, 58, 14, f"echip {cc}", rx=3) + t(533, yy + 13, ch, "es")
        b.append(G("a-mv", g, d=3.3 + i * 0.07, fx=-150))
    b.append(G("a-pop", R(398, 222, 192, 30, "ecount", rx=6) + t(494, 242, "1,067,371 rows × 9 columns", "es eb", anchor="middle"), d=4.3))
    b.append(t(398, 268, "red: 1-9 Dec 2010 is now in twice", "es ebad a-fi", d=4.5))
    b.append(t(398, 284, "(Step 4 removes the copies)", "es a-fi", d=4.5))
    b.append(G("a-mv", R(10, 266, 370, 40, "eslip", rx=6) + t(20, 282, "First run: saves a cache, a compressed copy (15.7 MB)", "es")
               + t(20, 298, "Next runs read the cache in seconds, not 1.5 minutes", "es eb"), d=5.2, fy=14))
    return svg("p2b1", "0 0 600 312", "".join(b))

def fig_b2():
    b = [t(10, 18, "Count every problem first (nothing is removed yet)", "ettl")]
    stack = R(10, 40, 140, 150, "ebox") + "".join(f'<line x1="10" x2="150" y1="{40 + k * 15}" y2="{40 + k * 15}" class="egl"/>' for k in range(1, 10))
    b.append(G("a-fi", stack + t(80, 208, "r: 1,067,371 lines", "es eb", anchor="middle"), d=0.3))
    b.append(G("a-fi", G("a-go", R(6, 40, 148, 15, "ehl", rx=3), d=1.0, ty=135), d=0.9))
    items = [("exact duplicate lines", 34335), ("cancellation lines (C…)", 19494), ("quantity < 0", 22950), ("price = 0", 6202),
             ("price < 0", 5), ("no Customer ID", 243007), ("no Description", 4382), ("invoices starting with A", 6)]
    for i, (lab, v) in enumerate(items):
        y = 52 + i * 19
        d = 1.7 + i * 0.16 if i < 4 else 2.7 + (i - 4) * 0.16
        w = max(2, 130 * v / 243007)
        b.append(G("a-fi", t(172, y, lab, "es") + t(430, y, f"{v:,}", "es eb", anchor="end") + R(440, y - 10, w, 12, "p2bar", rx=2), d=d))
    b.append(G("a-pop", R(10, 222, 580, 30, "eans", rx=6) + t(300, 242, "Raw: 53,628 invoices · 5,942 customer IDs · net value GBP 19.29 million", "es eb", anchor="middle"), d=3.7))
    b.append(t(10, 272, "The counts overlap (most C lines also have quantity < 0), so they do not add up.", "es ebad a-fi", d=4.5))
    return svg("p2b2", "0 0 600 282", "".join(b))

def fig_b3():
    b = [t(10, 18, "The two sheets overlap: 1-9 December 2010", "ettl")]
    X = lambda m: 50 + m * 21.4
    b.append(G("a-fi", f'<line x1="50" x2="570" y1="160" y2="160" class="egl" style="stroke:var(--ink-2)"/>'
               + "".join(f'<line x1="{X(m)}" x2="{X(m)}" y1="156" y2="164" class="egl" style="stroke:var(--ink-2)"/>' + t(X(m), 178, lab, "es", anchor="middle")
                         for m, lab in [(0, "Dec 2009"), (6, "Jun 2010"), (12, "Dec 2010"), (18, "Jun 2011"), (24, "Dec 2011")]), d=0.3))
    b.append(t(50, 54, "Sheet 1 'Year 2009-2010': from 1 Dec 2009", "es eb a-fi", d=0.9))
    b.append(R(X(0), 62, X(12.29) - X(0), 18, "p2bar a-p2gx", d=0.9, rx=2))
    b.append(R(X(12), 100, X(24.29) - X(12), 18, "p2barM a-p2gx", d=1.8, rx=2))
    b.append(t(322, 134, "Sheet 2 'Year 2010-2011': to 9 Dec 2011", "es eb a-fi", d=1.8))
    b.append(G("a-fi", R(X(12) - 4, 56, X(12.29) - X(12) + 8, 68, "ewarn", rx=3) + PATH(f"M{X(12.15)},126 L{X(12.15)},194", "elnb"), d=2.7))
    b.append(G("a-pop", R(40, 196, 520, 70, "ecount", rx=8) + t(300, 216, "Overlap: 1,088 invoices · 22,523 lines in EACH sheet", "et eb", anchor="middle"), d=2.7))
    b.append(t(300, 236, "found with set(a) & set(b): the invoice numbers both sheets share", "es a-fi", d=3.5, anchor="middle"))
    b.append(t(300, 255, "Stacked as they are, the busy days 1-9 Dec 2010 would count twice", "es eb ebad a-fi", d=4.3, anchor="middle"))
    return svg("p2b3", "0 0 600 274", "".join(b))

def fig_b4():
    b = [t(10, 18, "drop_duplicates: compare the 8 real columns, ignore 'sheet'", "ettl")]
    W = [62, 68, 34, 44, 84, 66]
    hdr = ["Invoice", "StockCode", "Qty", "Price", "date", "sheet"]
    rows = [("489434", "85048", "12", "6.95", "1 Dec 2009", "2009-10"), ("489517", "21491", "1", "1.95", "1 Dec 2009", "2009-10"),
            ("489517", "21491", "1", "1.95", "1 Dec 2009", "2009-10"), ("536365", "85123A", "6", "2.55", "1 Dec 2010", "2009-10"),
            ("536365", "85123A", "6", "2.55", "1 Dec 2010", "2010-11")]
    x0, y0, h = 10, 34, 24
    b.append(G("a-fi", R(x0, y0, sum(W), 22, "ehdr", rx=0) + "".join(t(x0 + sum(W[:j]) + 5, y0 + 15, hd, "es eb") for j, hd in enumerate(hdr)), d=0.3))
    for i, r in enumerate(rows):
        g = rowg(x0, y0 + 22 + i * h, W, r, h=h, mono=(0, 1))
        if i in (2, 4):
            b.append(G("a-dim", G("a-fi", g, d=0.3 + i * 0.1), d=3.0))
            b.append(PATH(f"M{x0 + 4},{y0 + 22 + i * h + h / 2} h{sum(W) - 8}", "elnb a-draw", d=3.0))
        else:
            b.append(G("a-fi", g, d=0.3 + i * 0.1))
    xs = x0 + sum(W[:5])
    b.append(G("a-fi", R(xs, y0, W[5], 22 + 5 * h, "p2veil", rx=0) + t(xs + 33, y0 + 22 + 5 * h + 15, "not compared", "es eb", anchor="middle"), d=1.2))
    xb = x0 + sum(W) + 8
    for (i, j, lab), d in [((1, 2, "entered twice in one sheet"), 2.1), ((3, 4, "in both sheets (the overlap)"), 2.3)]:
        ya, yb = y0 + 22 + i * h + 6, y0 + 22 + j * h + h - 6
        b.append(PATH(f"M{xb},{ya} h8 V{yb} h-8", "eln a-draw", d=d))
        b.append(t(xb + 14, (ya + yb) / 2 + 4, lab, "es eb a-fi", d=d))
    b.append(counter(10, 206, 370, "invoice lines", "1,067,371", "1,033,036", 3.9, sub="−34,335 lines removed, worth GBP 431,717"))
    b.append(G("a-pop", R(392, 206, 198, 50, "eans", rx=6) + t(491, 225, "invoices in both sheets", "es eb", anchor="middle")
               + t(491, 245, "1,088 → 0 ✓", "et eb egood", anchor="middle"), d=4.7))
    return svg("p2b4", "0 0 600 264", "".join(b))

def fig_b5():
    b = [t(10, 18, "Cancellations (invoice starts with C) are set aside, not deleted", "ettl")]
    W = [70, 62, 40, 44]
    rows = [("489434", "85048", "12", "6.95"), ("C489449", "22087", "-12", "2.95"), ("489434", "79323P", "12", "6.75"),
            ("C489449", "85206A", "-6", "1.65"), ("489434", "79323W", "12", "6.75")]
    x0, y0, h = 10, 34, 24
    b.append(G("a-fi", R(x0, y0, sum(W), 22, "ehdr", rx=0) + "".join(t(x0 + sum(W[:j]) + 5, y0 + 15, hd, "es eb") for j, hd in enumerate(["Invoice", "StockCode", "Qty", "Price"])), d=0.3))
    b.append(G("a-fi", t(240, y0 + 15, "is_c", "es eb em"), d=1.2))
    box_x, box_y = 330, 40
    b.append(G("a-fi", R(box_x, box_y, 260, 132, "p2aside", rx=8) + t(box_x + 12, box_y + 20, "Set aside", "et eb")
               + t(box_x + 12, box_y + 36, "trackB_cancellations.csv.gz", "es em"), d=2.2))
    slot = 0
    for i, r in enumerate(rows):
        y = y0 + 22 + i * h
        isc = r[0].startswith("C")
        b.append(G("a-fi", R(234, y + 4, 52, 16, "echip " + ("cM" if isc else "cE"), rx=3) + t(240, y + 16, "True" if isc else "False", "es"), d=1.2 + i * 0.08))
        g = rowg(x0, y, W, r, h=h, mono=(0, 1))
        if isc:
            g += G("a-fi", R(x0, y, sum(W), h, "p2hlb", rx=0), d=1.3)
            dx, dy = box_x + 12 - x0, box_y + 46 + slot * 28 - y
            slot += 1
            b.append(G("a-fi", G("a-go", g, d=2.4 + slot * 0.15, tx=dx, ty=dy), d=0.3 + i * 0.1))
        else:
            b.append(G("a-fi", g, d=0.3 + i * 0.1))
    b.append(t(box_x + 12, box_y + 122, "19,104 lines · worth GBP −1,462,051", "es eb ebad a-fi", d=3.0))
    b.append(counter(10, 194, 580, "sales lines left:  r = r[~is_c]", "1,033,036", "1,013,932", 3.6))
    b.append(t(10, 252, "Kept in their own file: each customer's return rate may matter later (retention).", "es a-fi", d=4.4))
    return svg("p2b5", "0 0 600 262", "".join(b))

def fig_b6():
    b = [t(10, 18, "Quantity ≤ 0 but not a cancellation: stock write-offs", "ettl")]
    W = [58, 44, 44, 64, 116]
    rows = [("489434", "12", "6.95", "13085", "15CM CHRISTMAS…"), ("489464", "-96", "0.00", "(none)", "85123a mixed"),
            ("489463", "-240", "0.00", "(none)", "short"), ("489467", "-192", "0.00", "(none)", "21733 mixed")]
    x0, y0, h = 10, 34, 26
    b.append(G("a-fi", R(x0, y0, sum(W), 22, "ehdr", rx=0) + "".join(t(x0 + sum(W[:j]) + 5, y0 + 15, hd, "es eb") for j, hd in enumerate(["Invoice", "Qty", "Price", "Customer", "Description"])), d=0.3))
    for i, r in enumerate(rows):
        y = y0 + 22 + i * h
        g = rowg(x0, y, W, r, h=h, mono=(0,))
        if i:
            g += G("a-fi", R(x0, y, sum(W), h, "p2hlb", rx=0), d=1.2)
            b.append(G("a-dim", G("a-fi", g, d=0.3 + i * 0.1), d=3.2))
            b.append(PATH(f"M{x0 + 4},{y + h / 2} h{sum(W) - 8}", "elnb a-draw", d=3.2))
        else:
            b.append(G("a-fi", g, d=0.3))
    b.append(t(x0, 178, "neg = r[r[\"Quantity\"] <= 0]: 3,393 lines", "es em a-fi", d=1.2))
    bx = 352
    b.append(G("a-pop", R(bx, 34, 238, 150, "ebox", rx=8) + t(bx + 12, 54, "Their descriptions (value_counts)", "es eb"), d=2.1))
    for i, (w, n) in enumerate([("(blank)", "2,633"), ("check", "124"), ("damaged", "96"), ("damages", "88"), ("?", "81"), ("missing", "30")]):
        y = 76 + i * 16
        b.append(G("a-fi", t(bx + 14, y, w, "es em") + t(bx + 150, y, n, "es eb", anchor="end"), d=2.2 + i * 0.1))
    b.append(t(bx + 12, 176, "all price 0 · none has a customer", "es ebad a-fi", d=2.8))
    b.append(counter(10, 192, 580, "lines left:  r = r[r[\"Quantity\"] > 0]", "1,013,932", "1,010,539", 4.0, sub="−3,393 lines, worth GBP 0: the warehouse correcting its stock, not sales"))
    return svg("p2b6", "0 0 600 256", "".join(b))

def fig_b7():
    b = [t(10, 18, "Keep only lines with a price above 0", "ettl")]
    rows = [(46, "489434 · 85048 · £6.95", "erowb"), (90, "price £0.00 · free or unknown item", "erowb"), (134, "A506401 · Adjust bad debt · −£53,594.36", "erowb")]
    for i, (y, txt, c) in enumerate(rows):
        g = R(14, y, 280, 28, c, rx=4) + t(24, y + 19, txt, "es em" if i != 1 else "es")
        if i == 0:
            b.append(G("a-fi", G("a-go", g + G("a-fi", t(270, y + 19, "✓", "et eb egood"), d=2.4), d=1.8, tx=300), d=0.3))
        else:
            b.append(G("a-fi", G("a-dim", G("a-shake", g, d=2.8), d=3.3), d=0.3 + i * 0.15))
            b.append(t(300, y + 19, "✗", "et eb ebad a-fi", d=2.9))
    b.append(G("a-fi", PATH("M316,36 V176", "egate") + t(316, 30, "Price > 0 ?", "et eb", anchor="middle"), d=1.0))
    b.append(G("a-pop", R(14, 182, 280, 46, "p2aside", rx=6) + t(24, 200, "dropped: 2,626 lines", "es eb ebad")
               + t(24, 218, "2,621 at £0 + 5 'Adjust bad debt'", "es"), d=3.3))
    b.append(counter(310, 182, 280, "lines left", "1,010,539", "1,007,913", 3.8, d0=3.4))
    b.append(t(10, 250, "Value removed: GBP −158,676 (negative!), so revenue goes UP after this step.", "es eb a-fi", d=4.4))
    return svg("p2b7", "0 0 600 260", "".join(b))

def fig_b8():
    b = [t(10, 18, "Stock codes: a written list decides what is not a product", "ettl")]
    chips = [("85048", 0), ("79323P", 0), ("POST", 1), ("DOT", 1), ("M", 1), ("DCGS0058", 0), ("gift_0001_20", 1), ("PADS", 0), ("BANK CHARGES", 1)]
    nodigit = {"POST", "DOT", "M", "DCGS0058", "gift_0001_20", "PADS", "BANK CHARGES"}
    boxes = {1: (10, 160, 280, 84), 0: (310, 160, 280, 84)}
    fill = {1: [boxes[1][0] + 10, boxes[1][1] + 28], 0: [boxes[0][0] + 10, boxes[0][1] + 28]}
    x = 10
    for k, (c, svc) in enumerate(chips):
        w = chipw(c)
        bx, by, bw, bh = boxes[svc]
        if fill[svc][0] + w > bx + bw - 8: fill[svc] = [bx + 10, fill[svc][1] + 28]
        dx, dy = fill[svc][0] - x, fill[svc][1] - 34
        fill[svc][0] += w + 6
        g = R(x, 34, w, 22, "echip " + ("cM" if svc else "cA"), rx=4) + t(x + 7, 49, c, "es em")
        if c in nodigit: g += G("a-fi", R(x - 3, 31, w + 6, 28, "ewarn", rx=6), d=1.1)
        b.append(G("a-fi", G("a-go", g, d=3.0 + k * 0.08, tx=dx, ty=dy), d=0.3 + k * 0.06))
        x += w + 8
    b.append(t(10, 76, "Dashed: first character is not a digit, so it is a suspect.", "es a-fi", d=1.1))
    b.append(G("a-dim", G("a-pop", R(10, 86, 580, 48, "eslip", rx=6) + t(20, 104, "SERVICE list: POST, DOT, M, m, C2, D, S, BANK CHARGES,", "es em")
                          + t(20, 124, "ADJUST, ADJUST2, AMAZONFEE, B, CRUK, TEST001, TEST002 + gift_0001…", "es em"), d=2.0), d=3.0))
    b.append(G("a-fi", R(*boxes[1], "p2aside", rx=8) + t(20, 176, "dropped: 4,556 lines · GBP 832,399", "es eb ebad"), d=2.9))
    b.append(G("a-fi", R(*boxes[0], "eans", rx=8) + t(320, 176, "kept: products", "es eb egood"), d=2.9))
    b.append(t(10, 266, "lines left: 1,007,913 → 1,003,357", "et eb a-fi", d=4.0))
    b.append(t(10, 284, "DCGS0058 and PADS have no digit but are real products: the rule is a list, not 'no digit'.", "es a-fi", d=4.0))
    return svg("p2b8", "0 0 600 292", "".join(b))

def fig_b9():
    b = [t(10, 18, "No Customer ID: keep for sales, leave out for customers", "ettl")]
    b.append(G("a-fi", R(10, 40, 150, 170, "ebox") + t(85, 100, "r", "et eb", anchor="middle") + t(85, 118, "1,003,357 clean lines", "es", anchor="middle"), d=0.3))
    band_h = 170 * 0.226
    b.append(G("a-fi", R(10, 210 - band_h, 150, band_h, "p2hlb", rx=0) + t(85, 210 - band_h / 2 + 4, "no ID: 226,761", "es eb ebad", anchor="middle"), d=1.2))
    b.append(t(10, 232, "22.6% of lines but 13.1% of revenue", "es a-fi", d=1.6))
    b.append(t(10, 250, "223,959 of them in the UK: guest checkouts?", "es a-fi", d=1.6))
    b.append(ARROW(162, 70, 326, 70, "p2b9", d=2.1))
    b.append(G("a-pop", R(330, 36, 260, 76, "estep") + t(342, 56, "File 1 · sales = r.copy()", "es em eb")
               + t(342, 76, "1,003,357 lines: all clean lines", "es") + t(342, 94, "→ revenue and stock questions", "es"), d=2.2))
    b.append(ARROW(162, 130, 326, 160, "p2b9", d=3.1))
    b.append(PATH("M162,192 C230,200 280,200 326,186", "elnb a-draw", d=3.1))
    b.append(t(250, 214, "✗", "et eb ebad a-fi", d=3.3))
    b.append(G("a-pop", R(330, 130, 260, 76, "estep") + t(342, 150, "File 2 · cust_lines = r[~miss]", "es em eb")
               + t(342, 170, "776,596 lines: only rows with an ID", "es") + t(342, 188, "→ customer questions (retention)", "es"), d=3.2))
    b.append(G("a-mv", R(330, 224, 260, 30, "eslip", rx=6) + t(342, 244, "log, step 9: 1,003,357 → 776,596", "es eb"), d=4.2, fy=12))
    return svg("p2b9", "0 0 600 264", "".join(b))

def fig_b10():
    b = [t(10, 18, "New columns, IDs as text, then one row per customer", "ettl")]
    W = [62, 50, 124, 90]
    x0, y0 = 10, 34
    b.append(G("a-fi", table(x0, y0, W, ["Quantity", "Price", "InvoiceDate", "Customer ID"], [("12", "6.95", "2009-12-01 07:45", "")], h=26, mono=(3,)), d=0.3))
    idx = x0 + sum(W[:3])
    b.append(G("a-fo", G("a-fi", t(idx + 5, y0 + 41, "13085.0", "es em"), d=0.3), d=2.7))
    b.append(t(idx + 5, y0 + 41, "'13085'", "es em eb eacc a-fi", d=2.85))
    b.append(t(idx + 5, y0 + 82, ".astype(int).astype(str)", "es em a-fi", d=2.7))
    nx = x0 + sum(W) + 14
    b.append(G("a-pop", R(nx, y0, 96, 22, "ehdr", rx=0) + t(nx + 5, y0 + 15, "revenue_gbp", "es eb") + R(nx, y0 + 22, 96, 26, "p2hl", rx=0)
               + t(nx + 5, y0 + 41, "83.40", "es eb") + R(nx, y0, 96, 48, "etbl", rx=0), d=1.1))
    b.append(t(nx, y0 + 66, "12 × 6.95", "es em a-fi", d=1.1))
    mx = nx + 104
    b.append(G("a-pop", R(mx, y0, 72, 22, "ehdr", rx=0) + t(mx + 5, y0 + 15, "month", "es eb") + R(mx, y0 + 22, 72, 26, "p2hl", rx=0)
               + t(mx + 5, y0 + 41, "2009-12", "es eb") + R(mx, y0, 72, 48, "etbl", rx=0), d=1.9))
    b.append(t(mx, y0 + 82, "to_period(\"M\")", "es em a-fi", d=1.9))
    # groupby
    for i in range(3):
        b.append(G("a-fi", R(10, 140 + i * 22, 118, 20, "erowb", rx=0) + t(16, 154 + i * 22, f"13085 · line {i + 1}", "es em"), d=3.5 + i * 0.05))
    b.append(ARROW(132, 162, 156, 162, "p2b10", d=3.7))
    b.append(G("a-pop", R(160, 150, 130, 26, "p2hl", rx=0) + t(166, 167, "13085 · one row", "es em eb"), d=3.9))
    b.append(t(10, 222, "groupby(\"Customer ID\").agg(...)", "es em a-fi", d=3.6))
    b.append(t(10, 244, "5,852 customers", "et eb a-fi", d=4.0))
    # histogram of customer spending (real counts, GBP 1,000 bins; last bin = 9,000 and above)
    hist = [3184, 1055, 487, 303, 198, 115, 95, 51, 63, 301]
    hx, hb, bw = 330, 240, 25
    g = "".join(R(hx + i * bw, hb - v / 3184 * 90, bw - 2, v / 3184 * 90, "p2bar a-p2g", d=4.6 + i * 0.04, rx=1) for i, v in enumerate(hist))
    b.append(t(330, 136, "Spending per customer (GBP, 2 years)", "es eb a-fi", d=4.6))
    b.append(g)
    b.append(t(hx, 256, "0", "es a-fi", d=4.6)); b.append(t(hx + 9 * bw, 256, "9k+", "es a-fi", d=4.6))
    xm, xmean = hx + 856 / 1000 * bw, hx + 2917 / 1000 * bw
    b.append(G("a-fi", PATH(f"M{xm},146 V{hb}", "elnf") + t(xm + 4, 158, "median 856", "es eb efk"), d=5.0))
    b.append(G("a-fi", PATH(f"M{xmean},176 V{hb}", "elnb") + t(xmean + 4, 188, "mean 2,917", "es eb ebad"), d=5.2))
    return svg("p2b10", "0 0 600 264", "".join(b))

def fig_b11():
    b = [t(10, 18, "The cleaning log reconciles: rows and money", "ettl"), t(590, 18, "y-axis starts at 700,000", "es", anchor="end")]
    Y = lambda v: 210 - (v - 700000) / 380000 * 170
    X = lambda i: 40 + i * 61
    cols = [("raw", None), ("dups", 34335), ("C", 19104), ("qty≤0", 3393), ("price≤0", 2626), ("service", 4556), ("sales", None), ("no ID", 226761), ("customers", None)]
    b.append(f'<line x1="30" x2="590" y1="210" y2="210" class="egl" style="stroke:var(--ink-2)"/>')
    for i, (lab, _) in enumerate(cols):
        b.append(t(X(i) + 20, 226, lab, "es", anchor="middle"))
    cur = 1067371
    b.append(R(X(0), Y(cur), 40, 210 - Y(cur), "p2barE a-p2g", d=0.3, rx=1)); b.append(t(X(0) + 20, Y(cur) - 5, "1,067,371", "es eb a-fi", d=0.5, anchor="middle"))
    for i in range(1, 6):
        dec = cols[i][1]; top = Y(cur); cur -= dec
        d = 1.0 + (i - 1) * 0.35
        b.append(R(X(i), top, 40, max(1.5, Y(cur) - top), "p2barB a-fi", d=d, rx=0))
        b.append(t(X(i) + 20, top - 5, f"−{dec:,}", "es a-fi", d=d, anchor="middle"))
        b.append(PATH(f"M{X(i - 1) + 40},{top} H{X(i)}", "elnb a-fi", d=d))
    assert cur == 1003357
    b.append(R(X(6), Y(cur), 40, 210 - Y(cur), "p2bar a-p2g", d=3.0, rx=1)); b.append(t(X(6) + 20, Y(cur) - 5, "1,003,357", "es eb a-fi", d=3.1, anchor="middle"))
    top = Y(cur); cur -= 226761
    b.append(R(X(7), top, 40, Y(cur) - top, "p2barB a-fi", d=3.7, rx=0)); b.append(t(X(7) + 20, top - 5, "−226,761", "es a-fi", d=3.7, anchor="middle"))
    b.append(R(X(8), Y(cur), 40, 210 - Y(cur), "p2barG a-p2g", d=3.9, rx=1)); b.append(t(X(8) + 20, Y(cur) - 5, "776,596", "es eb a-fi", d=4.0, anchor="middle"))
    assert cur == 776596
    b.append(G("a-pop", R(10, 236, 580, 28, "eans", rx=6) + t(300, 255, "GBP 19,287,251 raw − (−356,611 removed) = 19,643,862 = clean sales ✓", "es eb", anchor="middle"), d=4.6))
    b.append(t(10, 284, "Saved: cleaning log, before/after table, 2 charts, sales file (16.9 MB), customers", "es a-fi", d=5.4))
    return svg("p2b11", "0 0 600 292", "".join(b))

# ======================================================================= TRACK A
def fig_a1():
    b = [t(10, 18, "german.data: no header, no blanks, but codes that mean 'none'", "ettl")]
    b.append(G("a-fi", R(10, 28, 580, 44, "eslip", rx=6) + t(18, 45, "A11 6 A34 A43 1169 A65 A75 4 A93 A101 4 A121 67 A143 A152 2 A173 1 A192 A201 1", "es em")
               + t(18, 63, "A12 48 A32 A43 5951 A61 A73 2 A92 A101 2 A121 22 A143 A152 1 A173 1 A191 A201 2", "es em"), d=0.3))
    W = [104, 108, 62, 70, 26, 46]
    rows = [("A11", "6", "A65", "A121", "…", "1"), ("A12", "48", "A61", "A121", "…", "2"), ("A14", "12", "A61", "A121", "…", "1")]
    b.append(G("a-fi", table(10, 88, W, ["checking_status", "duration_months", "savings", "property", "…", "class"], rows, mono=(0, 2, 3)), d=1.2))
    b.append(t(10, 196, "g: 1,000 rows × 21 columns (names from german.doc)", "es eb a-fi", d=1.3))
    b.append(G("a-pop", R(440, 88, 150, 46, "eans", rx=6) + t(452, 106, "NaN cells: 0 ✓", "es eb") + t(452, 124, "duplicate rows: 0 ✓", "es eb"), d=2.1))
    # hidden codes
    b.append(G("a-fi", R(10 + 104 + 108, 110, 62, 22, "p2hl", rx=0) + t(10 + 104 + 108 + 5, 125, "A65", "es em eb")
               + R(10, 154, 104, 22, "p2hl", rx=0) + t(15, 169, "A14", "es em eb"), d=3.0))
    b.append(G("a-pop", R(440, 142, 150, 78, "ebox", rx=6) + t(450, 158, "'none' or 'unknown':", "es eb")
               + t(450, 176, "A14 no account: 394", "es") + t(450, 194, "A65 no savings: 183", "es") + t(450, 212, "A124 no property: 154", "es"), d=3.1))
    b.append(t(10, 226, "personal_status_sex:", "es eb a-fi", d=4.0))
    for i, (c, v) in enumerate([("A91", 50), ("A92", 310), ("A93", 548), ("A94", 92), ("A95", 0)]):
        x = 140 + i * 90
        g = t(x, 226, c, "es em") + R(x + 30, 216, max(1, v / 548 * 44), 12, "p2bar" if v else "p2barB", rx=1)
        g += t(x + 30, 244, f"{v}" if v else "0: never", "es" if v else "es eb ebad")
        b.append(G("a-fi", g, d=4.0 + i * 0.08))
    return svg("p2a1", "0 0 600 252", "".join(b))

def fig_a2():
    b = [t(10, 18, "Target, log of a skewed amount, one-hot codes", "ettl")]
    b.append(t(10, 42, "1 · target", "et eb eacc a-fi", d=0.3))
    b.append(G("a-fi", R(10, 52, 176, 22, "ebox") + t(18, 67, "class 1 → bad = 0 (good)", "es em"), d=0.3))
    b.append(G("a-fi", R(10, 78, 176, 22, "ebox") + t(18, 93, "class 2 → bad = 1 (bad)", "es em"), d=0.5))
    b.append(G("a-fi", R(10, 116, 176 * .7, 18, "p2barG", rx=0) + R(10 + 176 * .7, 116, 176 * .3, 18, "p2barB", rx=0)
               + t(14, 129, "700", "es eb") + t(14 + 176 * .7, 129, "300", "es eb") + t(10, 154, "bad share = 300 / 1,000 = 0.30", "es eb"), d=1.2))
    b.append(t(210, 42, "2 · log of credit amount", "et eb eacc a-fi", d=2.1))
    h1 = [445, 293, 97, 80, 38, 19, 14, 8, 5, 1]
    h2 = [7, 16, 69, 175, 198, 194, 155, 109, 55, 22]
    b.append("".join(R(210 + i * 18, 130 - v / 445 * 70, 16, v / 445 * 70, "p2barB a-p2g", d=2.1 + i * 0.03, rx=1) for i, v in enumerate(h1)))
    b.append(t(210, 146, "DM 250 to 18,424 · skew 1.95", "es a-fi", d=2.2))
    b.append(t(300, 162, "np.log ↓", "es em eb a-fi", d=3.0, anchor="middle"))
    b.append("".join(R(210 + i * 18, 232 - v / 198 * 58, 16, v / 198 * 58, "p2barG a-p2g", d=3.0 + i * 0.03, rx=1) for i, v in enumerate(h2)))
    b.append(t(210, 248, "log(amount) · skew 0.13", "es a-fi", d=3.1))
    b.append(t(410, 42, "3 · one-hot (purpose)", "et eb eacc a-fi", d=4.0))
    vals = ["A43", "A43", "A46", "A42", "A40"]
    cols = ["A41", "A42", "A43", "A46"]
    g = t(410, 66, "purpose", "es eb") + t(466, 66, "purpose_…", "es em")
    for i, v in enumerate(vals):
        y = 72 + i * 18
        g += R(410, y, 46, 18, "p2hl" if v == "A40" else "erowb", rx=0) + t(416, y + 13, v, "es em")
        for j, c in enumerate(cols):
            on = (c == v)
            g += R(466 + j * 30, y, 30, 18, "p2hl" if (on or v == "A40") else "erowb", rx=0) + t(466 + j * 30 + 11, y + 13, "1" if on else "0", "es eb" if on else "es")
    g += "".join(t(466 + j * 30 + 3, 175, c, "es em") for j, c in enumerate(cols))
    b.append(G("a-fi", g, d=4.0))
    b.append(t(410, 196, "A40 row is all zeros: drop_first", "es a-fi", d=4.5))
    b.append(t(410, 210, "means A40 needs no column", "es a-fi", d=4.5))
    b.append(G("a-pop", R(410, 220, 180, 28, "eans", rx=6) + t(500, 239, "X: 1,000 rows × 47 columns", "es eb", anchor="middle"), d=5.0))
    return svg("p2a2", "0 0 600 256", "".join(b))

# ======================================================================= TRACK C
def fig_c1():
    b = [t(10, 18, "Long format: one row per district × indicator", "ettl")]
    W = [116, 190, 54, 210]
    rows = [("Nicobar", "15. Women with 10+ yrs school", "53.5", ""), ("Nicobar", "49. Fully vaccinated", "64.2", "Based on 25-49 cases"),
            ("Nicobar", "73. Stunted", "21.6", ""), ("N. & M. Andaman", "49. Fully vaccinated", "(blank)", "Percentage not shown (n < 25)")]
    b.append(G("a-fi", table(10, 30, W, ["District", "Indicator", "NFHS-5", "NFHS-5-note"], rows), d=0.3))
    b.append(t(10, 162, "35,464 rows = 341 districts × 104 indicators", "es eb a-fi", d=0.6))
    b.append(G("a-fi", R(10 + 116, 52, 22, 88, "p2hl", rx=0) + "".join(t(10 + 116 + 5, 52 + i * 22 + 15, n, "es eb") for i, n in enumerate(["15.", "49.", "73.", "49."])), d=1.2))
    b.append(G("a-mv", R(10, 172, 280, 26, "eslip", rx=6) + t(20, 189, "str.extract → num = 15, 49, 73", "es em"), d=1.3, fy=10))
    b.append(G("a-fi", R(10, 74, 570, 22, "p2hl2", rx=0) + R(10, 118, 570, 22, "p2hlb", rx=0), d=2.1))
    b.append(G("a-pop", R(300, 150, 290, 48, "ebox", rx=6) + t(310, 168, "'not shown' (n < 25): 2,016 → already blank", "es")
               + t(310, 188, "'Based on 25-49': 2,720 → use with caution", "es"), d=2.2))
    b.append(G("a-fi", R(10, 208, 580, 26, "ecount", rx=6) + t(20, 225, "NFHS-4 blank: 16,427 rows (46%) · 79 districts have none · 26 indicators never reported", "es"), d=3.1))
    b.append(G("a-fi", R(10, 244, 150, 24, "echip cA", rx=4) + t(18, 260, "Aurangabad · Bihar", "es"), d=4.0))
    b.append(G("a-fi", R(168, 244, 190, 24, "echip cM", rx=4) + t(176, 260, "Aurangabad · Maharashtra", "es"), d=4.1))
    b.append(ARROW(362, 256, 380, 256, "p2c1", d=4.3))
    b.append(G("a-pop", R(384, 244, 206, 24, "eans", rx=4) + t(487, 260, "key = State + District → 341", "es eb", anchor="middle"), d=4.4))
    b.append(t(10, 286, "340 district names but 341 districts: never join on the name alone.", "es a-fi", d=4.6))
    return svg("p2c1", "0 0 600 294", "".join(b))

def fig_c2():
    b = [t(10, 18, "pivot_table: long rows → one row per district", "ettl")]
    L = [("Nicobar", "73", "21.6"), ("Nicobar", "74", "15.7"), ("Nicobar", "15", "53.5"), ("Nicobar", "49", "64.2"),
         ("N&M Andaman", "73", "27.0"), ("N&M Andaman", "74", "27.0"), ("N&M Andaman", "15", "41.0"), ("N&M Andaman", "49", "")]
    W = [92, 34, 48]
    b.append(G("a-fi", R(10, 30, sum(W), 20, "ehdr", rx=0) + t(15, 44, "District", "es eb") + t(107, 44, "num", "es eb") + t(141, 44, "value", "es eb"), d=0.3))
    for i, (dname, n, v) in enumerate(L):
        y = 50 + i * 20
        cls = "p2hl2" if (dname == "Nicobar" and n == "49") else "erowb"
        b.append(G("a-fi", R(10, y, sum(W), 20, cls, rx=0) + t(15, y + 14, dname, "es") + t(107, y + 14, n, "es em"), d=0.3 + i * 0.04))
        if v: b.append(t(141, y + 14, v, "es eb a-fi", d=0.3 + i * 0.04))
    b.append(G("a-fi", R(136, 50 + 7 * 20, 48, 20, "p2hlb", rx=0) + t(141, 50 + 7 * 20 + 14, "NaN", "es eb ebad"), d=1.2))
    b.append(t(10, 226, "mask(): 'not shown' → NaN", "es em a-fi", d=1.2))
    b.append(t(10, 242, "2,728 long rows = 341 districts × 8 indicators", "es a-fi", d=0.6))
    # wide table
    WX = [86, 52, 52, 56, 52, 56]
    xw, yw = 230, 60
    numhdr = ["", "73", "74", "15", "49", ""]
    namehdr = ["District", "stunted", "wasted", "school10", "vacc", "vacc ⚑"]
    g = R(xw, yw, sum(WX[:5]), 22, "ehdr", rx=0)
    for j in range(5):
        x = xw + sum(WX[:j]) + 5
        if j == 0: g += t(x, yw + 15, "District", "es eb")
        else: g += swap(x, yw + 15, numhdr[j], namehdr[j], 3.4, cls="es eb")
    for r, dn in enumerate(["Nicobar", "N&M Andaman"]):
        g += R(xw, yw + 22 + r * 24, sum(WX[:5]), 24, "erowb", rx=0) + t(xw + 5, yw + 22 + r * 24 + 16, dn, "es")
    g += R(xw, yw, sum(WX[:5]), 70, "etbl", rx=0)
    b.append(G("a-fi", g, d=2.0))
    colof = {"73": 1, "74": 2, "15": 3, "49": 4}
    for i, (dname, n, v) in enumerate(L):
        r = 0 if dname == "Nicobar" else 1
        x0, y0 = 141, 50 + i * 20 + 14
        x1, y1 = xw + sum(WX[:colof[n]]) + 5, yw + 22 + r * 24 + 16
        txt = v if v else "NaN"
        b.append(G("a-fi", G("a-go", t(x0, y0, txt, "es eb" + (" ebad" if not v else "")), d=2.3 + i * 0.1, tx=x1 - x0, ty=y1 - y0), d=2.2))
    fx = xw + sum(WX[:5])
    b.append(G("a-pop", R(fx, yw, WX[5], 22, "ehdr", rx=0) + t(fx + 5, yw + 15, "vacc ⚑", "es eb") + R(fx, yw + 22, WX[5], 24, "p2hl2", rx=0) + t(fx + 24, yw + 38, "1", "es eb")
               + R(fx, yw + 46, WX[5], 24, "erowb", rx=0) + t(fx + 24, yw + 62, "0", "es") + R(fx, yw, WX[5], 70, "etbl", rx=0), d=4.2))
    b.append(t(xw, yw + 88, "⚑ = full_vaccination_pct_caution (1 = based on 25-49 cases)", "es a-fi", d=4.3))
    b.append(G("a-pop", R(xw, 176, 360, 50, "eans", rx=6) + t(xw + 12, 196, "wide: 341 rows × 12 columns → trackC_prepared.csv", "es eb")
               + t(xw + 12, 215, "missing: vacc 8, oop 1 · caution flags: vacc 140, oop 13", "es"), d=5.0))
    return svg("p2c2", "0 0 600 252", "".join(b))

# ======================================================================= TRACK D
def fig_d1():
    b = [t(10, 18, "Five files → one table; then count gaps, copies and the rare class", "ettl")]
    files = [("1year", 7027, "3.9%"), ("2year", 10173, "3.9%"), ("3year", 10503, "4.7%"), ("4year", 9792, "5.3%"), ("5year", 5910, "6.9%")]
    for i, (f, n, r) in enumerate(files):
        y = 32 + i * 34
        b.append(G("a-fi", R(10, y, 172, 28, "ebox") + t(18, y + 18, f"{f}.arff · {n:,} rows · {r}", "es"), d=0.3 + i * 0.12))
        b.append(ARROW(184, y + 14, 206, 116, "p2d1", d=1.3))
    b.append(t(10, 236, "class b'1' (bytes) → .str.decode → bankrupt = 1", "es em a-fi", d=1.4))
    b.append(G("a-pop", R(210, 46, 152, 140, "ebox ebig", rx=8) + t(286, 90, "p", "et eb", anchor="middle") + t(286, 112, "43,405 firm-years", "es eb", anchor="middle")
               + t(286, 132, "64 ratios + bankrupt", "es", anchor="middle") + t(286, 150, "+ file", "es", anchor="middle"), d=1.5))
    b.append(t(214, 206, "401 exact duplicate rows", "es eb ebad a-fi", d=4.1))
    b.append(G("a-fi", t(380, 40, "bankrupt: 2,091 of 43,405 = 4.8%", "es eb") + R(380, 48, 210 * .952, 16, "p2barG", rx=0) + R(380 + 210 * .952, 48, 210 * .048, 16, "p2barB", rx=0)
               + t(380, 82, "'never bankrupt' is 95% right,", "es") + t(380, 96, "so accuracy will mislead", "es"), d=2.3))
    b.append(G("a-fi", t(380, 120, "rows with at least one gap", "es eb") + R(380, 128, 210 * .54, 16, "p2barB", rx=0) + R(380 + 210 * .54, 128, 210 * .46, 16, "p2bar", rx=0)
               + t(380 + 4, 140, "23,438 (54%)", "es eb") + t(380, 162, "41,322 empty cells in all", "es"), d=3.2))
    for i, (a, v) in enumerate([("Attr37", 43.7), ("Attr21", 13.5), ("Attr27", 6.4), ("Attr60", 5.0)]):
        y = 184 + i * 18
        b.append(G("a-fi", t(380, y + 10, a, "es em") + R(430, y, v / 43.7 * 120, 12, "p2barB", rx=1) + t(436 + v / 43.7 * 120, y + 10, f"{v}%", "es"), d=4.1 + i * 0.08))
    return svg("p2d1", "0 0 600 262", "".join(b))

def fig_d2():
    b = [t(10, 18, "Winsorising Attr27: pull the extremes in to the 1% and 99% fences", "ettl"), t(590, 40, "not to scale", "es", anchor="end")]
    b.append(f'<line x1="20" x2="580" y1="120" y2="120" class="egl" style="stroke:var(--ink-2)"/>')
    import math
    dots = []
    for k in range(44):          # a dense middle, drawn deterministically
        u = (k + 0.5) / 44
        z = math.copysign(math.sqrt(-2 * math.log(1 - abs(2 * u - 1) + 1e-9)) * 0.55, 2 * u - 1)
        x = 260 + z * 60
        x = max(186, min(374, x))
        y = 120 + ((k * 37) % 13 - 6) * 3
        dots.append((x, y))
    b.append(G("a-fi", "".join(C(x, y, 3.2, "p2dot") for x, y in dots), d=0.3))
    low = [(30, 112), (52, 128), (70, 116)]
    high = [(470, 126), (500, 112), (530, 124), (570, 116)]
    for (x, y), d in [(p, 3.0) for p in low]:
        b.append(G("a-fi", G("a-go", C(x, y, 4, "p2dotB"), d=d, tx=180 - x), d=0.3))
    for (x, y), d in [(p, 3.0) for p in high]:
        b.append(G("a-fi", G("a-go", C(x, y, 4, "p2dotB"), d=d, tx=380 - x), d=0.3))
    b.append(G("a-fi", t(20, 152, "min −259,010", "es eb ebad") + t(580, 152, "max 4,208,800", "es eb ebad", anchor="end")
               + t(260, 152, "median 1.08", "es eb", anchor="middle"), d=1.2))
    b.append(PATH("M180,74 V166", "elnb a-draw", d=2.1)); b.append(PATH("M380,74 V166", "elnb a-draw", d=2.1))
    b.append(G("a-fi", t(180, 66, "1% = −189.38", "es eb", anchor="middle") + t(380, 66, "99% = 6,961.32", "es eb", anchor="middle"), d=2.2))
    b.append(t(300, 188, "clip(): 407 low values pulled up, 407 high values pulled down · no firm deleted", "es eb a-fi", d=3.6, anchor="middle"))
    b.append(G("a-fi", t(20, 216, "SD before", "es eb") + R(100, 206, 480, 14, "p2barB a-p2gx", rx=1) + t(574, 217, "35,012", "es eb", anchor="end"), d=4.2))
    b.append(G("a-fi", t(20, 238, "SD after", "es eb") + R(100, 228, max(2, 480 * 764 / 35012), 14, "p2barG", rx=1) + t(118, 239, "764", "es eb"), d=4.5))
    b.append(t(20, 264, "33 of 64 ratios have a max above 1,000 × their 99th percentile.", "es a-fi", d=5.0))
    b.append(t(20, 280, "Later in the course: compute the fences on the training data only.", "es a-fi", d=5.0))
    return svg("p2d2", "0 0 600 290", "".join(b))

# ======================================================================= texts
# PIC[step] = picture title, figure, marks (seconds), story, words to know, numbered captions (one per mark)
PIC = {
 "B1": dict(title="Two sheets become one table", fig=fig_b1, marks=[0.3, 1.3, 2.3, 3.3, 4.3, 5.2],
   story="Think of two registers from the same shop, one for each year. We photocopy both, write the year on every page, and put them in one pile. The pile has every sale, but the first week of December 2010 is in both registers.",
   words=[("sheet", "one tab of an Excel workbook"), ("stack", "put one table under the other")],
   steps=["The workbook has two sheets: 525,461 and 541,910 invoice lines.", "<code>read_excel(sheet_name=None)</code> reads <b>both</b> sheets, not only the first.",
          "<code>assign(sheet=name)</code> writes the sheet name on every row.", "<code>pd.concat</code> stacks the two tables into one table <code>r</code>.",
          "Result: 1,067,371 rows × 9 columns. The red rows (1–9 Dec 2010) are now in twice.", "The first run saves a cache, so later runs take seconds."]),
 "B2": dict(title="Count the problems before fixing them", fig=fig_b2, marks=[0.3, 0.9, 1.7, 2.7, 3.7, 4.5],
   story="A doctor writes down every symptom before giving any medicine. Here we count every problem in the raw table first, so that every later step can be checked against these numbers.",
   words=[("profile", "a list of counts that describes the data"), ("net value", "quantity × price added over all lines, returns included")],
   steps=["Start from the raw table: 1,067,371 lines.", "Scan every line with a yes/no test for each problem.", "Duplicates, cancellations, negative quantities, zero prices…",
          "…missing Customer IDs (243,007), missing descriptions, A invoices.", "Raw totals for the before/after table: 53,628 invoices, GBP 19.29 million.", "The problems overlap, so the counts do not add up."]),
 "B3": dict(title="Where the two sheets overlap", fig=fig_b3, marks=[0.3, 0.9, 1.8, 2.7, 3.5, 4.3],
   story="Two diaries kept by two people: one ends on 9 December, the other starts on 1 December. Put them together and the first nine days of December appear twice.",
   words=[("date range", "the first and the last date in a column")],
   steps=["A time line from December 2009 to December 2011.", "Sheet 1 runs from 1 Dec 2009 to 9 Dec 2010.", "Sheet 2 starts on 1 Dec 2010, before sheet 1 ends.",
          "The overlap: 1,088 invoices, 22,523 lines in each sheet.", "Found by taking the invoice numbers both sheets share.", "Left alone, December 2010 sales would be counted twice."]),
 "B4": dict(title="Exact copies leave", fig=fig_b4, marks=[0.3, 1.2, 2.1, 3.0, 3.9, 4.7],
   story="If the same bill is filed twice, the accountant keeps one. A row is a copy only if <b>every</b> real column is the same, so the label we added (sheet) must not take part in the comparison.",
   words=[("subset", "the columns used for the comparison")],
   steps=["Five lines from the stacked table.", "The <code>sheet</code> column is left out of the comparison.", "Two pairs match on all 8 real columns.",
          "The later copy of each pair is removed; the first stays.", "1,067,371 → 1,033,036 lines (−34,335, worth GBP 431,717).", "Check: no invoice is in both sheets any more."]),
 "B5": dict(title="Cancellations go to their own file", fig=fig_b5, marks=[0.3, 1.2, 2.3, 3.6, 4.4],
   story="Returned goods are not sales, but a shop still wants to know who returns what. So the C invoices are moved to a separate box, not thrown in the bin.",
   words=[("cancellation", "an invoice starting with C: goods returned"), ("set aside", "move rows to their own file instead of deleting them")],
   steps=["Lines from the de-duplicated table.", "A True/False test per row: does the invoice start with C?", "The True rows move to trackB_cancellations.csv.gz.",
          "<code>r[~is_c]</code> keeps the rest: 1,013,932 sales lines.", "The returns are kept for the retention question."]),
 "B6": dict(title="Stock write-offs leave", fig=fig_b6, marks=[0.3, 1.2, 2.1, 3.2, 4.0],
   story="Some lines are the warehouse correcting its own count ('damaged', 'missing'). They have no customer and no price, so they are not sales.",
   words=[("write-off", "stock removed from the books because it is lost or damaged")],
   steps=["Some lines have a negative quantity but no C invoice.", "Select them: quantity ≤ 0 (3,393 lines).", "Read their descriptions: blank, check, damaged, missing…",
          "They are not sales, so they leave.", "1,013,932 → 1,010,539 lines; GBP 0 removed."]),
 "B7": dict(title="Price must be above zero", fig=fig_b7, marks=[0.3, 1.0, 1.8, 2.8, 3.8],
   story="A gate lets through only lines that cost something. Free samples and bookkeeping entries ('Adjust bad debt') stop at the gate.",
   words=[("bad debt", "money a customer owes that will never be paid")],
   steps=["Three kinds of line arrive.", "The test: <code>Price &gt; 0</code>.", "A normal sale passes.",
          "Price 0 (2,621 lines) and negative 'Adjust bad debt' (5 lines) are dropped.", "1,010,539 → 1,007,913 lines; revenue goes up by GBP 158,676."]),
 "B8": dict(title="Service codes are not products", fig=fig_b8, marks=[0.3, 1.1, 2.0, 3.0, 4.0],
   story="Postage, bank charges and gift vouchers are real money for the shop, but they say nothing about which products a customer likes. We write down exactly which codes are services.",
   words=[("stock code", "the shop's product number"), ("service line", "a charge that is not a product: postage, fees, tests")],
   steps=["Stock codes as they appear.", "Codes not starting with a digit are suspects.", "We write the list of service codes ourselves.",
          "Services leave (4,556 lines); real products stay, even without a digit.", "1,007,913 → 1,003,357 lines."]),
 "B9": dict(title="One table, two clean files", fig=fig_b9, marks=[0.3, 1.2, 2.2, 3.2, 4.2],
   story="A guest checkout is a real sale, but we cannot say who bought it. Keep it when you add up sales; leave it out when you study customers.",
   words=[("guest checkout", "buying without an account, so no customer ID")],
   steps=["1,003,357 clean lines.", "226,761 have no Customer ID: 22.6% of lines, 13.1% of revenue.",
          "File 1, sales: every line.", "File 2, customers: only lines with an ID (776,596).", "The log records the split as step 9."]),
 "B10": dict(title="New columns and one row per customer", fig=fig_b10, marks=[0.3, 1.1, 1.9, 2.7, 3.6, 4.6],
   story="Every later question needs money per line and a month to group by. Customer IDs are names, not amounts, so they become text. Then all the lines of one customer are squeezed into one row.",
   words=[("feature", "a column we build from other columns")],
   steps=["One clean line.", "revenue_gbp = 12 × 6.95 = 83.40.", "month = 2009-12, from the date.",
          "Customer ID 13085.0 becomes the text '13085'.", "All lines of a customer become one row: 5,852 customers.", "Median GBP 856, mean GBP 2,917: a few big buyers."]),
 "B11": dict(title="The log adds up", fig=fig_b11, marks=[0.3, 1.0, 3.0, 3.7, 4.6, 5.4],
   story="A bank statement must balance: opening balance minus payments equals closing balance. The cleaning log must balance too, in rows and in pounds.",
   words=[("waterfall", "a chart that shows a total shrinking step by step")],
   steps=["Raw: 1,067,371 lines.", "Steps 4–8 remove 34,335 + 19,104 + 3,393 + 2,626 + 4,556 lines.", "Clean sales file: 1,003,357 lines.",
          "Customer file: 226,761 fewer lines, 776,596.", "Money check: raw value − removed value = clean sales value.", "The files are saved."]),
 "A1": dict(title="Loading German Credit and finding hidden 'missing' codes", fig=fig_a1, marks=[0.3, 1.2, 2.1, 3.0, 4.0],
   story="A form where 'not applicable' is ticked is not empty, but it is not an amount either. German Credit has no blank cells, yet some codes mean 'none' or 'unknown'.",
   words=[("code", "a short label such as A14 that stands for a category"), ("german.doc", "the file that explains every code")],
   steps=["The raw file: values separated by spaces, no header row.", "We give the 21 columns names: 1,000 rows × 21 columns.", "No empty cells and no duplicate rows.",
          "But A14, A65 and A124 mean 'none' or 'unknown'.", "Code A95 (female, single) never occurs."]),
 "A2": dict(title="Target, log and one-hot", fig=fig_a2, marks=[0.3, 1.2, 2.1, 3.0, 4.0, 5.0],
   story="Three preparations a model needs: a clear 0/1 outcome, amounts on a scale where a few big loans do not dominate, and categories turned into numbers.",
   words=[("target", "the column a model will predict"), ("bad share", "the fraction of loans that went bad")],
   steps=["class 1/2 becomes bad 0/1.", "700 good, 300 bad: bad share 0.30.", "Credit amounts have a long right tail (skew 1.95).",
          "After the log the shape is nearly symmetric (skew 0.13).", "Each purpose code becomes a 0/1 column; the first code is dropped.", "Model-ready: 1,000 rows × 47 columns."]),
 "C1": dict(title="Notes, gaps and the key in the long file", fig=fig_c1, marks=[0.3, 1.2, 2.1, 3.1, 4.0],
   story="The NFHS-5 file is a long list: one line for every district and every indicator. Before reshaping it, read the notes beside the numbers and find a key that names each district exactly once.",
   words=[("long format", "one row per district × indicator"), ("key", "the column(s) that identify one row")],
   steps=["35,464 rows = 341 districts × 104 indicators.", "The indicator number is pulled out of the text.", "Notes: 2,016 values not shown, 2,720 to use with caution.",
          "NFHS-4 is blank in 46% of rows.", "Aurangabad is in two states, so the key is State + District."]),
 "C2": dict(title="From long to wide, with flags", fig=fig_c2, marks=[0.3, 1.2, 2.2, 3.4, 4.2, 5.0],
   story="Turning a long list into a table with one row per district and one column per indicator is like copying a register into a grid. Doubts go into their own column, so they travel with the number.",
   words=[("wide format", "one row per district, one column per indicator")],
   steps=["Keep the 8 indicators: 2,728 rows.", "Values 'not shown' become NaN.", "Each value moves to its district's row and its indicator's column.",
          "Indicator numbers become names.", "A caution flag column records small samples.", "Result: 341 rows × 12 columns."]),
 "D1": dict(title="Five files, one table, three warnings", fig=fig_d1, marks=[0.3, 1.4, 2.3, 3.2, 4.1],
   story="Five yearly files of company accounts are stacked into one table. Then we count three dangers: the rare outcome, the gaps, and repeated rows.",
   words=[("firm-year", "one company in one year: one row"), ("ARFF", "the text file format of the Weka software")],
   steps=["Five files, 5,910 to 10,503 rows each.", "The label arrives as bytes and is decoded to 0/1.", "Only 4.8% of firm-years went bankrupt.",
          "54% of rows have at least one gap.", "Attr37 is missing in 43.7% of rows; 401 rows are exact copies."]),
 "D2": dict(title="Winsorising: clipping the extremes", fig=fig_d2, marks=[0.3, 1.2, 2.1, 3.0, 4.2, 5.0],
   story="A ratio explodes when its denominator is almost zero. Instead of deleting those firms, we pull their values in to a sensible fence.",
   words=[("extreme value", "a value far away from almost all the others"), ("fence", "the limit values are clipped to")],
   steps=["Attr27 for 40,641 firm-years: most values sit close together.", "The minimum and maximum are enormous.", "Fences at the 1st and 99th percentiles.",
          "Values beyond a fence are pulled back to it.", "The standard deviation falls from 35,012 to 764.", "Fences will later be computed on training data only."]),
}

# LINES[step] = one explanation per non-blank code line: "text" or ("text", "watch out")
LINES = {
 "B1": [
  "**if** asks a yes/no question. `os.path.exists(CACHE)` is True when the **cache** file is already on the disk. A cache is a copy we saved on an earlier run, so the slow Excel file need not be read again.",
  ("Yes: read the cached copy with `pd.read_csv`. `pd` is **pandas**, the Python library for tables; the table it returns is a **DataFrame** (rows and columns, like a spreadsheet), here called `r` (raw). `dtype={...}` fixes the **data type** of some columns: `str` means text, because invoice numbers like C489449 and stock codes like 79323P are labels, not numbers.",
   "Without `dtype=str`, pandas may read a code as a number and mix numbers and text in one column."),
  "This line continues the same command (Python allows this inside brackets). `parse_dates` turns the InvoiceDate text into real dates, so we can ask for months, the first day and the last day.",
  "`print` shows a message under the code. `os.path.basename` keeps only the file name, not the whole folder path.",
  "**else** = the cache is not there yet: this is the very first run.",
  ("Read the Excel workbook. `sheet_name=None` means **every sheet**; the result `sheets` is a **dictionary**, a set of pairs name → table, here two: 'Year 2009-2010' and 'Year 2010-2011'. The text after `#` is a **comment**: Python ignores it; it is a note for people.",
   "The default reads only the first sheet, and you silently lose half the data."),
  "Read it from the inside. `for name, s in sheets.items()` visits each (name, table) pair. `s.assign(sheet=name)` adds a column `sheet` with the sheet name, so every row remembers where it came from. The square brackets make a **list** of the two labelled tables; `pd.concat` **stacks** them, one under the other. `ignore_index=True` numbers the rows 0, 1, 2, ... again from the top.",
  "Save the stacked table as the cache: a CSV text file squeezed with **gzip** compression (45 MB of Excel becomes about 15.7 MB). `index=False` leaves out the row numbers.",
  "An **f-string** (text with an f in front) fills in the value written inside `{ }`. `getsize` gives the size in bytes; `/ 1e6` turns bytes into megabytes (1e6 = 1,000,000); `:.1f` shows one decimal.",
  "`groupby(\"sheet\")` splits the rows into one group per sheet, and `.size()` counts the rows in each group: 525,461 and 541,910. `rename` calls the count 'rows'; `to_string()` prints the whole small table.",
  "`r.shape` is (rows, columns): (1067371, 9). Nine columns = the eight columns of the workbook plus our `sheet` label.",
  "Double square brackets pick a list of columns; `.head(3)` keeps the first three rows. Always look at a few real rows after loading.",
 ],
 "B2": [
  "`r[\"Invoice\"]` takes one column, a **Series** (one column with its row numbers). `.astype(str)` makes every value text, so we can test how it starts. We keep it under the short name `inv`.",
  "Start building `profile`: a Series with a label and a count for each problem. The curly brackets hold a dictionary, label → count, one pair per line below.",
  "`len(r)` = the number of rows: 1,067,371 invoice lines.",
  "`drop(columns=\"sheet\")` hides our label column for this test. `.duplicated()` gives **True** for every row that is an exact copy of an earlier row. `.sum()` counts the Trues (True counts as 1, False as 0). `int(...)` makes it a plain whole number: 34,335.",
  "`.str.startswith(\"C\")` is True when the invoice text begins with C, the shop's mark for a cancellation: 19,494 lines.",
  "A comparison like `r[\"Quantity\"] < 0` gives True or False for every row; the sum counts the rows with a negative quantity: 22,950.",
  ("`==` means 'is equal to'. Lines with a price of exactly 0: 6,202.", "One `=` stores a value; two `==` compare. Mixing them up is the most common beginner error."),
  "Lines with a negative price: only 5.",
  "`.isna()` is True where the cell is empty. pandas marks an empty cell as **NaN** ('not a number'). 243,007 lines have no customer.",
  "The same test on Description: 4,382 lines have no product name.",
  "Invoices starting with A are bad-debt adjustments, accounting entries: 6 lines.",
  "Close the dictionary and call the column of numbers 'count'.",
  "Print all nine counts.",
  "Save the counts as a CSV file. `os.path.join` glues the folder `OUT` and the file name with the right slash for Windows, Mac or Linux.",
  "Keep raw totals in a dictionary called `RAW` for the before/after table in Step 11. `nunique()` counts **distinct** values: 53,628 different invoices, 5,942 different customer IDs. `(r[\"Quantity\"] * r[\"Price\"]).sum()` multiplies row by row and adds everything up: the net value in GBP.",
  "The first and last invoice dates. The comment after `#` says why we keep these numbers.",
  "Print the raw totals. `{RAW['invoices']:,}` writes the number with thousands commas; `/ 1e6` with `:.2f` shows GBP in millions with 2 decimals: 19.29.",
 ],
 "B3": [
  "For each sheet, take the InvoiceDate column and **aggregate** it (reduce many values to one) with `min` and `max`: the first and last date of each sheet.",
  "Print the two date ranges. Sheet 1 ends on 9 Dec 2010, but sheet 2 starts on 1 Dec 2010.",
  "`r.loc[rows, column]` picks rows and a column: here the rows of one sheet and the Invoice column. `span.index` holds the two sheet names, so `a` gets the invoices of sheet 1 and `b` those of sheet 2.",
  "A **set** keeps each value only once. `&` between two sets gives the values in **both**: the invoice numbers that appear in both sheets.",
  "`len(both)` = 1,088 invoices. `a.isin(both)` is True for each sheet-1 line whose invoice is in `both`; summing gives 22,523 lines.",
  "The earliest and latest dates of those shared invoices: 1 to 9 December 2010. That is the overlap.",
 ],
 "B4": [
  "Keep a second name, `r0`, for the table as it is now, so the log can compare before and after.",
  "A **list comprehension**: go through the column names and keep every one except `sheet` (`!=` means 'is not equal to'). Result: the 8 real columns.",
  ("`drop_duplicates` keeps the first copy of each row and removes later exact copies. `subset=cols` compares only the 8 real columns. `reset_index(drop=True)` renumbers the rows 0, 1, 2, ...",
   "Without `subset`, the two copies differ in the `sheet` column, so none of the 22,523 overlap lines would be removed."),
  "Call our own `record` function (written at the top of the script). It writes one line of the **cleaning log**: step, problem, action, rows before, rows removed, rows after and GBP removed, and prints it: 1,067,371 → 1,033,036.",
  "Check the fix: repeat the Step 3 test on the new table. Now 0 invoices are in both sheets.",
 ],
 "B5": [
  "A **mask**: one True/False per row, True for the cancellation invoices.",
  "`r[mask]` keeps only the rows where the mask is True: the cancellation lines. `.copy()` makes an independent table, so later changes to `r` do not touch it.",
  "19,104 cancellation lines; 19,103 of them have a negative quantity (goods coming back).",
  "Their value: GBP −1,462,051 (negative, because the quantities are negative). `:,.0f` = commas and no decimals.",
  "Save them to their own file. They are **set aside**, not destroyed: return rates may matter for the retention question.",
  "Two commands on one line, separated by `;`. First keep the old table as `r0`. Then `~` flips the mask (True ↔ False), so `r[~is_c]` keeps every row that is **not** a cancellation.",
  "Log it: 1,033,036 → 1,013,932 rows.",
 ],
 "B6": [
  "Rows that still have a zero or negative quantity (`<=` means 'less than or equal to'). These are not cancellations; we look at them before deciding.",
  "3,393 lines. `neg['Price'].unique()` lists the different prices: only 0. `.notna()` is the opposite of `isna()`: none has a Customer ID.",
  "Read the descriptions: `fillna(\"(blank)\")` writes '(blank)' into empty cells, `.str.lower()` makes all text lower case (so 'Damaged' and 'damaged' count together), and `value_counts()` counts each different text, most common first. `.head(8)` keeps the top 8.",
  "Keep only rows with a positive quantity: the stock write-offs leave.",
  "Log it: 3,393 rows removed, worth GBP 0 (they all had price 0).",
 ],
 "B7": [
  "Rows with a price of zero or below.",
  "2,621 lines at price 0 and 5 below 0.",
  "Show the 5 negative-price lines in full: all are 'Adjust bad debt' accounting entries whose invoices start with A. `index=False` hides the row numbers.",
  "Keep only rows with a positive price.",
  "Log it: 2,626 rows removed. The value removed is negative (GBP −158,676), so revenue goes **up** after this step.",
 ],
 "B8": [
  "`.str[0]` takes the first character of each stock code; `.str.isdigit()` is True if it is a digit 0–9. With `~` we keep the codes that do **not** start with a digit: the suspects.",
  "Build a summary of the suspects. First add a `revenue` column = quantity × price. The round bracket lets one command run over three lines.",
  "One row per stock code. `agg` makes three columns: `lines` = how many rows (`size`), `revenue_gbp` = their summed revenue, `description` = the first description seen.",
  "Sort with the most frequent code on top (`ascending=False` = largest first).",
  "Show the top 15, rounded to whole pounds. Read it: POST, DOT, M and C2 are services; DCGS… and PADS are real products.",
  "Our decision, written as a list: the codes that are services, fees, manual entries or tests. A written list makes the rule visible and easy to check.",
  "`isin(SERVICE)` is True when the code is in our list. `|` means **or**: also True for gift vouchers, whose codes start with gift_0001.",
  "4,556 such lines, worth GBP 832,399.",
  "Keep the old table, then keep everything that is not a service line.",
  "Log it: 1,007,913 → 1,003,357.",
 ],
 "B9": [
  "Mask: True where the Customer ID is empty.",
  "`miss.sum()` counts them: 226,761. `miss.mean()` is the share of Trues (True = 1, False = 0), so × 100 gives 22.6%.",
  "Revenue of the no-ID lines divided by all revenue, × 100: 13.1%. Many lines, but smaller orders.",
  "Where are they? `value_counts().head(3).to_dict()` gives the top 3 countries as a dictionary: almost all in the UK.",
  "File 1: every clean line, with or without a customer. Right for revenue and stock questions.",
  "File 2: only lines with a Customer ID. Right for questions about customers.",
  "Log the split: 1,003,357 → 776,596 rows, for the customer file only. The sales file keeps all 1,003,357.",
 ],
 "B10": [
  "A **for loop** repeats the indented lines for each table: first `sales`, then `cust_lines`, calling each one `d` in turn.",
  "A new column: quantity × price, row by row. First row: 12 × 6.95 = 83.40 GBP.",
  "`.dt` opens the date tools; `to_period(\"M\")` turns 2009-12-01 07:45 into the month 2009-12; `astype(str)` stores it as text.",
  "Customer IDs were read as decimals (13085.0) because the column had empty cells. In the customer file none is empty, so we turn them into whole numbers and then text: '13085'. An ID is a label; you never add IDs.",
  "`dtypes` lists the type of each column: str (text), int64 (whole number), float64 (decimal number), datetime64 (date and time).",
  "A **dictionary comprehension**: for each of four odd country labels, count its rows. EIRE = Ireland, RSA = South Africa; 'Unspecified' and 'European Community' are not single countries.",
  "One row per customer. `country` = the first country seen; `invoices` = the number of distinct invoices (`nunique`).",
  "`revenue_gbp` = total spending; `first` and `last` = the first and last purchase dates.",
  "5,852 customers. The median is GBP 856 but the mean is GBP 2,917: a few big buyers pull the mean up.",
 ],
 "B11": [
  "`log` is the list of dictionaries that `record` filled, one per step. `pd.DataFrame(log)` turns it into a table: one row per step.",
  "Print the log columns that matter for the check.",
  "Add up the GBP removed in steps 4–8 (step 9 only split the files, so it is left out): −356,611.",
  "The money check: raw value − removed value should equal the clean sales value. 19,287,251 − (−356,611) = 19,643,862: it matches.",
  "Save the cleaning log as a CSV file: the evidence of what you did.",
  "Start the before/after table `ba`: one column per version of the data, one row per measure.",
  "The six row labels.",
  "Raw values written as text with thousands commas: lines, invoices, customers, revenue in millions…",
  "…and the first and last date. `.date()` drops the time of day.",
  "The same six measures for the sales file: lines, invoices, customers…",
  "…revenue in millions and the date range of the sales file.",
  "The same measures for the customer file. `len(customers)` = the number of customers.",
  "Revenue and dates of the customer file.",
  "Close the dictionary and the DataFrame.",
  "Print the before/after table.",
  "Save it.",
  "A comment: the next lines draw chart 1.",
  "`plt` is **matplotlib**, the plotting library. `subplots` makes a figure (`fig`, the whole picture) and one plotting area (`ax`), 9 × 3.8 inches.",
  "Bar labels: 'raw', then 'step 4' … 'step 9'.",
  "Bar heights: the raw row count, then the rows left after each step.",
  "Draw the bars: the first grey, the rest blue. `* len(logdf)` repeats the blue once per step.",
  "`enumerate` gives each bar's position `i` and its value `v`.",
  "Write the value in thousands (e.g. 1,067k) on top of each bar.",
  "Label the y-axis and start it at 0 (an honest bar chart starts at zero), with 12% room above for the labels.",
  "Title, on the left.",
  "The data source line under the chart.",
  "Fix the spacing, save as a PNG at 150 dots per inch, and close the figure to free memory.",
  "A comment: chart 2 follows.",
  "Monthly revenue in GBP thousand: group the sales lines by month and add up revenue.",
  "A new, wider figure.",
  "A line with a dot for each month.",
  "y-axis from 0, with 10% room above.",
  "Label every third month so the labels do not overlap.",
  "The title warns that December 2011 has only 9 days of data.",
  "The data source line.",
  "Fix spacing, save the PNG and close the figure.",
  "A table per month: revenue and the number of distinct customers.",
  "Save it.",
  "Revenue per country, largest first, rounded to whole pounds, saved.",
  "Save the customer table with revenue rounded to pence.",
  "Save the clean sales file without our helper column `sheet`, compressed: 16.9 MB.",
  "List the files in the output folder in alphabetical order…",
  "…keep only Track B's files…",
  "…and print each name with its size in MB. `{f:36s}` pads the name to 36 characters so the sizes line up.",
 ],
 "A1": [
  "The data file has no header row, so we write the 21 column names ourselves, in the order given in `german.doc`. A **list** in square brackets holds them.",
  "The list continues on the next line (allowed inside brackets).",
  "The last name, `class`, is the outcome: 1 = good loan, 2 = bad loan.",
  "Read the text file into a DataFrame `g`. `sep=\" \"` = values are separated by spaces; `header=None` = the first line is data, not names; `names=COLS` = use our list of names.",
  "`g.shape` = (1000, 21). `g.isna().sum().sum()` counts empty cells per column, then adds the columns up: 0. `duplicated().sum()` = 0 repeated applicants.",
  "Count three codes that mean 'none' or 'unknown'. `== \"A14\"` gives True/False per row and `.sum()` counts the Trues: 394 applicants with no checking account; A65 (no or unknown savings): 183.",
  "A124 = no known property: 154.",
  "Print a heading for the list.",
  "A loop over the dictionary: `k` is each label and `v` its count.",
  "Print each label padded to 32 characters (`:32s`), then the count.",
  "`value_counts().sort_index()` counts each code, in code order. A95 (female, single) has no rows at all.",
 ],
 "A2": [
  "The **target**, what a model will predict. `g[\"class\"] == 2` gives True/False; `astype(int)` turns it into 1/0: bad = 1.",
  "`np` is **NumPy**, the number library. `np.log` takes the natural logarithm, which squeezes big values more than small ones, so a long right tail becomes more symmetric.",
  "`map` translates each code with the dictionary: A91, A93, A94 → male; A92, A95 → female.",
  "A small table of checks for four number columns. `skew()` measures lopsidedness: 0 = symmetric, above 1 = a long right tail.",
  "The smallest value of each column.",
  "The largest value of each column.",
  "Print the checks: credit amount skew 1.95; its log 0.13.",
  "`g[\"bad\"].mean()` = the share of bad loans: 0.3. `groupby(\"savings\")[\"bad\"].mean()` = the bad share for each savings code.",
  ("**One-hot encoding**: `get_dummies` turns each text column into several 0/1 columns, one per code. First we drop the outcome and the mixed sex/status column. `drop_first=True` drops one code per column, because it is known when all the others are 0.",
   "Keeping all codes makes columns that always add up to 1, which breaks a regression with a constant."),
  "(1000, 47): 1,000 applicants × 47 model-ready columns.",
  "Save the prepared table (codes, bad, log amount and sex).",
  "Confirm the file was saved.",
 ],
 "C1": [
  "Read the NFHS-5 file. It is in **long format**: one row per district × indicator.",
  "Each indicator text starts with its number, e.g. '73. Children under 5 years who are stunted'. `str.extract` with the **regular expression** `^(\\d+)\\.` (a text pattern: at the start `^`, one or more digits `\\d+`, then a dot) copies out the digits; `[0]` takes that first group; `astype(int)` makes it a number.",
  "The note column is mostly empty; `fillna(\"\")` puts empty text there so the text tests work on every row.",
  "35,464 rows. `drop_duplicates()` on State + District counts the district pairs: 341…",
  "…but `nunique()` finds only 340 different district names: one name is used twice.",
  "Group by district name, count the distinct states, keep names with more than 1. `lambda s: s > 1` is a tiny one-line function used as a filter. Answer: Aurangabad (Bihar and Maharashtra).",
  "Values marked 'Percentage not shown' rest on fewer than 25 cases: 2,016…",
  "…and none still carries a number (`&` = and, for masks): the survey already blanked them.",
  "Values 'Based on 25-49' cases: 2,720. Usable, but with **caution**: a small sample, so a wide margin of error.",
  "Empty cells: 2,018 in NFHS-5, 16,427 in NFHS-4.",
  "For each district, `apply` runs a small function on its NFHS-4 values: `.all()` is True if **every** value is empty. Summing counts those districts: 79, mostly districts created after 2015–16.",
  "The same test per indicator: 26 indicators have no NFHS-4 value anywhere.",
  "Print both counts.",
  "Add two True/False columns (caution note; missing value), then count them per indicator.",
  "Print a heading.",
  "Add a total, sort largest first and show the 5 worst indicators: 69, 71, 68, 63, 62 (child feeding and diarrhoea treatment).",
 ],
 "C2": [
  "A dictionary: indicator number → short column name, for the 8 indicators we keep…",
  "…the dictionary continues on this line.",
  "Keep only rows whose number is one of the 8 (`isin` on a dictionary checks its keys): 2,728 rows.",
  "`mask(condition)` blanks the value (NaN) wherever the condition is True. These values are already blank, but the line makes the rule explicit and safe.",
  "**Pivot**: long to wide. `index` = one row per State + District; `columns` = one column per indicator number; `values` = what fills the cells. `rename` swaps numbers for names, and `[list(IND.values())]` puts the columns in our order.",
  "The same pivot for the caution notes: 1 if the value rests on 25–49 cases. `aggfunc=\"max\"` takes the largest value in each cell (there is only one).",
  "For the two indicators with many caution notes, full vaccination (49) and out-of-pocket delivery cost (39)…",
  "…add a 0/1 **flag column** next to the value, e.g. `full_vaccination_pct_caution`.",
  "Turn State and District from the row labels (the index) back into normal columns.",
  "(341, 12): 341 districts × (2 key columns + 8 values + 2 flags).",
  "Count missing cells per column, show only columns with any: full vaccination 8, out-of-pocket 1.",
  "Sum of each flag: 140 and 13 districts carry a caution.",
  "Save the wide table.",
  "Confirm the file was saved.",
 ],
 "D1": [
  "An empty list that will collect five tables, one per file.",
  "`range(1, 6)` gives 1, 2, 3, 4, 5 (it stops before 6): one round per file.",
  "**ARFF** is the text format of the Weka software. `arff.loadarff` from **SciPy** reads it and returns the data and a description of the columns (`meta`).",
  "Turn the data into a DataFrame.",
  "The label arrives as **bytes** (b'0', b'1'), raw computer text. `.str.decode(\"utf-8\")` turns bytes into normal text; `astype(int)` into 0/1.",
  "Remember which file (forecast horizon) each row came from.",
  "Add the table, without the old `class` column, to the list.",
  "Stack the five tables: 43,405 firm-years.",
  "The 64 ratio column names, Attr1 to Attr64.",
  "Rows, number of ratios and the bankrupt share: 4.8%. `{:.1%}` shows a share as a percentage with 1 decimal.",
  "41,322 empty cells. `any(axis=1)` asks, for each **row**, whether any ratio is empty: 23,438 rows.",
  "The missing share per ratio in percent, largest first.",
  "The top 4: Attr37 43.7%, Attr21 13.5%, Attr27 6.4%, Attr60 5.0%.",
  "401 exact duplicate rows…",
  "…and 401 again when only the 64 ratios are compared: the copies are identical in every column.",
 ],
 "D2": [
  "`describe` gives count, mean, std, min, max and the percentiles we ask for: 1%, 50% (the median) and 99%. A **percentile**: 99% of the values lie below the 99th percentile. `.T` **transposes** (flips) the table so each ratio is a row.",
  "Compare each maximum with 1,000 × its 99th percentile (`abs` ignores the sign): 33 of the 64 ratios have such extreme values.",
  "Show min, 1%, median, 99% and max for three ratios. Attr27 runs from −259,010 to 4,208,800, but 98% of firms lie between −189 and 6,961.",
  "**Winsorising**: `clip` pulls every value below the 1st percentile up to it, and every value above the 99th percentile down to it, column by column (`axis=1` matches each limit to its column). No row is deleted.",
  "The standard deviation (SD, the typical distance from the mean) of Attr27: 35,012 before, 764 after.",
  "One row per ratio: missing %, 1st percentile, median, 99th percentile, max.",
  "Save the summary.",
  "Confirm the file was saved.",
 ],
}

TELLS = {
 "B1": ["Both sheets were read: 525,461 + 541,910 = 1,067,371 lines.", "9 columns: the 8 workbook columns plus our <code>sheet</code> label.",
        "Customer ID shows as 13085.0, a decimal, because the column has empty cells (fixed in Step 10).", "'Read the cached copy' means this run used the fast saved copy."],
 "B2": ["Nothing has been removed yet: these are the problems to fix.", "23% of lines have no Customer ID, the largest problem by far.",
        "The categories overlap (most cancellations also have negative quantities), so the counts cannot be added.", "Raw net value GBP 19.29 million is the starting point for the money check."],
 "B3": ["Sheet 1 ends on 9 Dec 2010; sheet 2 starts on 1 Dec 2010.", "1,088 invoices (22,523 lines) are in both sheets.",
        "Without a fix, December 2010 revenue would be inflated."],
 "B4": ["34,335 lines were exact copies: the overlap (22,523) plus double entries inside a sheet.", "They were worth GBP 431,717 of double-counted sales.",
        "'Invoices still in both sheets: 0' proves the overlap is gone."],
 "B5": ["19,104 cancellation lines; all but one have a negative quantity.", "They are worth GBP −1.46 million and are kept in their own file.",
        "The sales table now has 1,013,932 lines."],
 "B6": ["All 3,393 lines have price 0 and no customer.", "Descriptions such as 'damaged' and 'missing' show stock corrections, not sales.",
        "Removing them changes revenue by GBP 0."],
 "B7": ["2,621 lines at price 0 and 5 'Adjust bad debt' lines with large negative prices.", "None is a purchase by a customer.",
        "Because the removed value is negative, clean revenue rises by GBP 158,676."],
 "B8": ["POST, DOT, M and C2 are the biggest non-product codes.", "DCGS codes and PADS are real products, so they stay.",
        "4,556 service lines worth GBP 832,399 leave the product sales."],
 "B9": ["226,761 lines (22.6%) have no customer, but only 13.1% of revenue.", "Almost all are in the UK: likely guest checkouts.",
        "Two files: sales keeps them, customers drops them."],
 "B10": ["revenue_gbp and month are new columns; Customer ID becomes text in the customer file.", "EIRE (Ireland) and RSA (South Africa) are labels to remember.",
         "5,852 customers; mean (GBP 2,917) far above median (GBP 856): spending is right-skewed."],
 "B11": ["The log reconciles: 1,067,371 − 64,014 = 1,003,357; − 226,761 = 776,596.", "The money reconciles too: GBP 19,643,862 both ways.",
         "Clean revenue (19.64 m) is above raw (19.29 m) because negative cancellations and bad-debt lines left.", "The clean sales file is 16.9 MB, under the 20 MB limit."],
 "A1": ["1,000 rows, 21 columns, no empty cells, no duplicate rows.", "Missing information hides in codes: 394 A14, 183 A65, 154 A124.",
        "A95 never occurs, so single women cannot be told apart from other women."],
 "A2": ["Bad share 0.30: 300 of 1,000 loans went bad.", "Credit amount skew 1.95 falls to 0.13 after the log.",
        "Savers with code A65 (unknown) have a bad rate of 0.17, like rich savers: keep it as a category, do not impute it.", "One-hot encoding gives 1,000 × 47."],
 "C1": ["35,464 rows = 341 districts × 104 indicators.", "2,016 values are 'not shown' (already blank); 2,720 rest on 25–49 cases.",
        "NFHS-4 is blank in 46% of rows (79 districts, 26 indicators).", "Aurangabad appears in two states: the key is State + District."],
 "C2": ["Wide table: 341 rows × 12 columns.", "Full vaccination is missing in 8 districts and needs caution in 140.",
        "The one missing out-of-pocket value stays missing."],
 "D1": ["43,405 firm-years; only 4.8% bankrupt, so accuracy will mislead.", "54% of rows have a gap: dropping incomplete rows would lose half the data.",
        "Attr37 is missing in 43.7% of rows; 401 rows are exact duplicates."],
 "D2": ["33 of 64 ratios have extreme maxima.", "Attr27: 98% of values lie between −189 and 6,961, yet the maximum is 4,208,800.",
        "Winsorising cuts its SD from 35,012 to 764 without deleting a firm."],
}

# ======================================================================= flow pictures (click a box to jump to its step)
def jbox(x, y, w, h, lines, target, d):
    inner = R(x, y, w, h, "estep p2fbox", rx=8)
    for k, (txt, cls) in enumerate(lines):
        inner += t(x + w / 2, y + 18 + k * 17, txt, cls, anchor="middle")
    return (f'<g class="p2jump" data-jump="{target}" tabindex="0" role="link" aria-label="Go to {H.escape(lines[0][0])}">'
            + G("a-pop", inner, d=d) + "</g>")

def fig_flow_b():
    B = [("Two Excel sheets", "read both", "525,461 + 541,910", 1), ("Stack + label", "pd.concat", "1,067,371 lines", 1),
         ("Profile + overlap", "count, fix nothing", "1,088 invoices twice", 2), ("Drop duplicates", "8 real columns", "1,033,036 (−34,335)", 4),
         ("Cancellations", "set aside (C…)", "1,013,932 (−19,104)", 5), ("Write-offs", "quantity ≤ 0", "1,010,539 (−3,393)", 6),
         ("Zero prices", "price ≤ 0", "1,007,913 (−2,626)", 7), ("Non-product codes", "POST, DOT, M…", "1,003,357 (−4,556)", 8),
         ("No Customer ID", "split, not delete", "226,761 lines", 9), ("Types + features", "revenue, month", "ID as text", 10),
         ("Two clean files", "sales 1,003,357", "customers 776,596", 11), ("Cleaning log", "rows and GBP", "reconciles ✓", 11)]
    b = [t(10, 20, "Track B: the whole cleaning, with the real row counts", "ettl"), t(590, 20, "click a box to open its step", "es", anchor="end")]
    W, Hh, XS, YS = 134, 66, [8, 156, 304, 452], [36, 140, 244]
    pos = []
    for i in range(12):
        r, c = divmod(i, 4)
        col = c if r != 1 else 3 - c
        pos.append((XS[col], YS[r]))
    for i, ((a, s1, s2, n), (x, y)) in enumerate(zip(B, pos)):
        d = 0.3 + i * 0.42
        cls = "es em" if i in (1,) else "es"
        b.append(jbox(x, y, W, Hh, [(a, "es eb"), (s1, cls), (s2, "es eb eacc")], f"b-step-{n}", d))
        if i < 11:
            nx, ny = pos[i + 1]
            if ny == y:
                x1, x2 = (x + W + 1, nx - 2) if nx > x else (x - 1, nx + W + 2)
                b.append(ARROW(x1, y + 33, x2, y + 33, "p2fb", d=d + 0.25))
            else:
                b.append(ARROW(x + W / 2, y + Hh + 1, x + W / 2, ny - 2, "p2fb", d=d + 0.25))
    return svg("p2fb", "0 0 600 318", "".join(b)).replace('aria-hidden="true"', 'aria-label="Track B cleaning flow"')

def small_flow(sid, title, boxes):
    b = [t(10, 18, title, "ettl"), t(590, 18, "click a box to open its step", "es", anchor="end")]
    for i, (a, s1, s2, target) in enumerate(boxes):
        x = 6 + i * 98; d = 0.3 + i * 0.5
        b.append(jbox(x, 30, 90, 64, [(a, "es eb"), (s1, "es"), (s2, "es eacc eb")], target, d))
        if i < len(boxes) - 1: b.append(ARROW(x + 91, 62, x + 97, 62, sid, d=d + 0.3))
    return svg(sid, "0 0 600 104", "".join(b)).replace('aria-hidden="true"', 'aria-label="Cleaning flow"')

def fig_flow_a():
    return small_flow("p2fa", "Track A: from german.data to a model-ready table", [
        ("german.data", "no header", "1,000 rows", "p2-A1"), ("Name columns", "21 names", "from .doc", "p2-A1"), ("Check", "NaN cells: 0", "duplicates: 0", "p2-A1"),
        ("Hidden codes", "A14: 394", "A65: 183", "p2-A1"), ("Target + log", "bad share .30", "skew → 0.13", "p2-A2"), ("One-hot", "1,000 × 47", "save CSV", "p2-A2")])
def fig_flow_c():
    return small_flow("p2fc", "Track C: from the long NFHS-5 file to one row per district", [
        ("Long CSV", "35,464 rows", "341 × 104", "p2-C1"), ("Notes", "2,016 hidden", "2,720 caution", "p2-C1"), ("Key", "State +", "District", "p2-C1"),
        ("Keep 8", "2,728 rows", "mask → NaN", "p2-C2"), ("Pivot", "long → wide", "341 rows", "p2-C2"), ("Flags + save", "341 × 12", "2 flag cols", "p2-C2")])
def fig_flow_d():
    return small_flow("p2fd", "Track D: five ARFF files to a checked ratio table", [
        ("5 ARFF files", "5,910 to", "10,503 rows", "p2-D1"), ("Stack", "43,405 rows", "64 ratios", "p2-D1"), ("Label", "bytes → 0/1", "4.8% bankrupt", "p2-D1"),
        ("Gaps, copies", "41,322 cells", "401 dups", "p2-D1"), ("Extremes", "33 of 64", "ratios", "p2-D2"), ("Winsorise", "1% / 99%", "SD 35,012→764", "p2-D2")])

FLOWS = {
 "B": dict(title="The whole Track B cleaning in one picture", fig=fig_flow_b, marks=[0.3, 1.56, 1.98, 3.66, 4.08, 4.5],
   story="Twelve boxes, one route: raw Excel in, two clean files and a log out. Every number is a real row count from this week's run. Click any box to open the code of that step.",
   words=[("pipeline", "a fixed order of cleaning steps that can be run again")],
   steps=["Load: two sheets stacked into one table, then profiled (Steps 1–3).", "Remove exact copies (Step 4).", "Set aside or drop what is not a sale (Steps 5–8).",
          "Split: a sales file and a customer file (Step 9).", "Add features (Step 10).", "Save two clean files and a log that reconciles (Step 11)."]),
 "A": dict(title="Track A flow", fig=fig_flow_a, marks=[0.3, 1.3, 2.3], story="Six boxes from the raw German Credit file to a model-ready table. Click a box to open its step.", words=[],
   steps=["Load the file and name the 21 columns.", "Check for blanks and copies; find the codes that mean 'none'.", "Build the target and features, one-hot encode, save."]),
 "C": dict(title="Track C flow", fig=fig_flow_c, marks=[0.3, 1.3, 2.3], story="Six boxes from the long NFHS-5 file to one row per district. Click a box to open its step.", words=[],
   steps=["Read the long file: 341 districts × 104 indicators.", "Read the notes and fix the key (State + District).", "Keep 8 indicators, pivot to wide, add flags, save."]),
 "D": dict(title="Track D flow", fig=fig_flow_d, marks=[0.3, 1.3, 2.3], story="Six boxes from five ARFF files to a checked table of ratios. Click a box to open its step.", words=[],
   steps=["Stack the five yearly files and decode the label.", "Count the rare class, the gaps and the copies.", "Find extreme ratios and winsorise them."]),
}

# ======================================================================= Code words: one small animated picture per technical word
def wsvg(sid, body): return f'<svg viewBox="0 0 180 92" role="img" aria-hidden="true"><defs><marker id="ah-{sid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="eah"/></marker></defs>{body}</svg>'

def cw_dup():
    r = lambda y: R(10, y, 160, 20, "erowb", rx=0) + t(16, y + 14, "489517  21491  1  1.95", "es em")
    return wsvg("cw1", r(14) + G("a-dim", r(38), d=1.2) + PATH("M14,48 h152", "elnb a-draw", d=1.2) + t(90, 80, "2nd copy removed", "es eb ebad a-fi", d=1.6, anchor="middle"))
def cw_mask():
    b = ""
    for i, (v, ok) in enumerate([("12", 1), ("-12", 0), ("6", 1), ("-6", 0)]):
        y = 4 + i * 19
        row = R(10, y, 90, 18, "erowb", rx=0) + t(16, y + 13, f"qty {v}", "es em")
        b += (G("a-dim", row, d=1.6) if not ok else row) + G("a-pop", R(110, y + 1, 50, 16, "echip " + ("cA" if ok else "cM"), rx=3) + t(116, y + 13, "True" if ok else "False", "es"), d=0.4 + i * 0.15)
    return wsvg("cw2", b + t(90, 90, "r[mask] keeps the True rows", "es eb a-fi", d=1.8, anchor="middle"))
def cw_not():
    b = ""
    for i, ok in enumerate([1, 0, 1]):
        y = 10 + i * 24
        b += G("a-fo", R(30, y, 50, 18, "echip " + ("cA" if ok else "cM"), rx=3) + t(36, y + 13, "True" if ok else "False", "es"), d=1.2)
        b += G("a-fi", R(100, y, 50, 18, "echip " + ("cM" if ok else "cA"), rx=3) + t(106, y + 13, "False" if ok else "True", "es"), d=1.3)
    return wsvg("cw3", b + t(90, 54 + 32, "~mask flips every value", "es eb a-fi", d=1.4, anchor="middle"))
def cw_starts():
    return wsvg("cw4", R(30, 16, 120, 28, "ebox") + G("a-fi", R(34, 20, 12, 20, "p2hl", rx=2), d=0.8) + t(38, 35, "C489449", "et em")
                + ARROW(90, 48, 90, 62, "cw4", d=1.2) + G("a-pop", R(62, 64, 56, 20, "echip cA", rx=4) + t(90, 78, "True", "es eb", anchor="middle"), d=1.4))
def cw_concat():
    return wsvg("cw5", G("a-go", R(14, 10, 60, 30, "p2bar", rx=2) + t(44, 30, "A", "et eb", anchor="middle"), d=0.8, tx=46, ty=8)
                + G("a-go", R(106, 50, 60, 30, "p2barM", rx=2) + t(136, 70, "B", "et eb", anchor="middle"), d=0.8, tx=-46, ty=-2)
                + t(90, 90, "A on top of B", "es eb a-fi", d=1.6, anchor="middle"))
def cw_dtype():
    b = ""
    for i, (c, ty) in enumerate([("Invoice", "str"), ("Quantity", "int64"), ("Price", "float64")]):
        x = 6 + i * 58
        b += R(x, 10, 54, 20, "ehdr", rx=0) + t(x + 4, 24, c, "es eb") + G("a-pop", R(x + 2, 40, 50, 18, "echip cH", rx=3) + t(x + 27, 53, ty, "es em", anchor="middle"), d=0.5 + i * 0.3)
    return wsvg("cw6", b + t(90, 82, "each column has one type", "es a-fi", d=1.6, anchor="middle"))
def cw_astype():
    return wsvg("cw7", G("a-fo", t(90, 40, "13085.0", "et em", anchor="middle"), d=1.2) + t(90, 40, "'13085'", "et em eb eacc a-fi", d=1.3, anchor="middle")
                + t(90, 72, ".astype(int).astype(str)", "es em a-fi", d=0.4, anchor="middle"))
def cw_isna():
    b = "".join(R(8 + i * 34, 20, 32, 24, "erowb", rx=0) + t(14 + i * 34, 36, v, "es") for i, v in enumerate(["5.2", "", "3.1", "", "7.0"]))
    b += G("a-fi", C(58, 32, 15, "eringB") + C(126, 32, 15, "eringB"), d=0.8)
    return wsvg("cw8", b + t(90, 70, "isna(): True where empty", "es eb a-fi", d=1.2, anchor="middle") + t(90, 86, "2 empty cells", "es a-fi", d=1.5, anchor="middle"))
def cw_fillna():
    return wsvg("cw9", R(30, 20, 120, 26, "erowb", rx=0) + G("a-pop", R(32, 22, 116, 22, "p2hl", rx=0) + t(90, 37, "(blank)", "es em eb", anchor="middle"), d=1.0)
                + t(90, 70, "fillna(\"(blank)\") fills the gap", "es eb a-fi", d=1.3, anchor="middle"))
def cw_median():
    b = "".join(R(10 + i * 32, 14, 28, 22, "erowb", rx=0) + t(24 + i * 32, 29, v, "es", anchor="middle") for i, v in enumerate(["2", "4", "5", "7", "9"]))
    b += G("a-fi", R(74, 14, 28, 22, "p2hl", rx=0) + t(88, 29, "5", "es eb", anchor="middle"), d=0.6)
    b += R(70, 56, 40, 22, "erowd", rx=0) + G("a-go", t(88, 29, "5", "es eb eacc", anchor="middle"), d=1.2, ty=42)
    return wsvg("cw10", b + t(90, 90, "the gap gets the median, 5", "es eb a-fi", d=1.8, anchor="middle"))
def cw_quant():
    b = PATH("M10,40 H170", "egl") + "".join(C(14 + i * 15.5, 40, 3, "p2dot") for i in range(11))
    b += G("a-fi", PATH("M153,24 V56", "elnb") + t(153, 18, "90%", "es eb", anchor="middle"), d=0.9)
    return wsvg("cw11", b + t(90, 76, "90% of the values lie below", "es a-fi", d=1.2, anchor="middle") + t(90, 90, "the 90th percentile", "es a-fi", d=1.2, anchor="middle"))
def cw_clip():
    b = PATH("M10,40 H170", "egl") + PATH("M50,22 V58", "elnb") + PATH("M130,22 V58", "elnb")
    b += "".join(C(x, 40, 3, "p2dot") for x in (70, 85, 95, 110))
    b += G("a-go", C(16, 40, 4, "p2dotB"), d=0.8, tx=34) + G("a-go", C(170, 40, 4, "p2dotB"), d=0.8, tx=-40)
    return wsvg("cw12", b + t(90, 80, "clip(): pull in to the limits", "es eb a-fi", d=1.4, anchor="middle"))
def cw_wins():
    hs = [10, 30, 46, 30, 12, 4, 3, 2, 2]
    b = "".join(R(14 + i * 17, 60 - h, 15, h, "p2bar", rx=1) for i, h in enumerate(hs[:5]))
    b += G("a-fo", "".join(R(14 + i * 17, 60 - h, 15, h, "p2barB", rx=1) for i, h in list(enumerate(hs))[5:]), d=1.0)
    b += G("a-fi", R(14 + 4 * 17, 60 - 23, 15, 23, "p2barB", rx=1), d=1.2)
    return wsvg("cw13", b + PATH("M10,60 H170", "egl") + t(90, 80, "long tail piled at the 99% fence", "es eb a-fi", d=1.4, anchor="middle"))
def cw_log():
    h1 = [40, 26, 12, 7, 4, 2, 1]
    h2 = [4, 12, 24, 30, 22, 11, 4]
    b = G("a-fo", "".join(R(30 + i * 17, 60 - h, 15, h, "p2barB", rx=1) for i, h in enumerate(h1)), d=1.1)
    b += "".join(R(30 + i * 17, 60 - h, 15, h, "p2barG a-p2g", d=1.2, rx=1) for i, h in enumerate(h2))
    return wsvg("cw14", b + PATH("M24,60 H156", "egl") + t(90, 80, "np.log: long tail → symmetric", "es eb a-fi", d=1.3, anchor="middle"))
def cw_skew():
    h = [40, 26, 12, 7, 4, 2, 1]
    b = "".join(R(20 + i * 20, 60 - v, 18, v, "p2bar", rx=1) for i, v in enumerate(h)) + PATH("M14,60 H160", "egl")
    b += G("a-fi", PATH("M44,24 V60", "elnf") + t(44, 20, "median", "es efk", anchor="middle"), d=0.8) + G("a-fi", PATH("M70,30 V60", "elnb") + t(74, 34, "mean", "es ebad"), d=1.2)
    return wsvg("cw15", b + t(90, 80, "skew > 1: mean pulled right", "es eb a-fi", d=1.5, anchor="middle"))
def cw_onehot():
    b = "".join(R(8, 18 + i * 20, 40, 20, "erowb", rx=0) + t(14, 32 + i * 20, v, "es em") for i, v in enumerate(["A40", "A41", "A43"]))
    g = "".join(t(64 + j * 34, 14, c, "es em") for j, c in enumerate(["A41", "A43"]))
    for i, v in enumerate(["A40", "A41", "A43"]):
        for j, c in enumerate(["A41", "A43"]):
            on = v == c
            g += R(60 + j * 34, 18 + i * 20, 34, 20, "p2hl" if on else "erowb", rx=0) + t(74 + j * 34, 32 + i * 20, "1" if on else "0", "es eb" if on else "es")
    return wsvg("cw16", b + ARROW(50, 48, 58, 48, "cw16", d=0.6) + G("a-fi", g, d=0.8) + t(90, 89, "codes → 0/1 columns", "es eb a-fi", d=1.4, anchor="middle"))
def cw_flag():
    return wsvg("cw17", R(20, 20, 70, 24, "erowb", rx=0) + t(28, 36, "vacc 64.2", "es") + G("a-pop", R(94, 20, 66, 24, "p2hl2", rx=0) + t(102, 36, "caution 1", "es eb"), d=0.9)
                + t(90, 72, "the doubt travels with the value", "es a-fi", d=1.3, anchor="middle"))
def cw_merge():
    b = R(4, 10, 78, 20, "echip cA", rx=0) + t(10, 24, "13085 · UK", "es") + R(98, 10, 78, 20, "echip cM", rx=0) + t(104, 24, "13085 · 83.4", "es")
    b += G("a-pop", R(30, 50, 120, 22, "eans", rx=0) + t(90, 65, "13085 · UK · 83.4", "es eb", anchor="middle"), d=1.0)
    b += ARROW(43, 32, 70, 48, "cw18", d=0.6) + ARROW(137, 32, 110, 48, "cw18", d=0.6)
    return wsvg("cw18", b + t(90, 88, "rows matched on a key", "es a-fi", d=1.3, anchor="middle"))
def cw_tocsv():
    b = "".join(R(14, 14 + i * 14, 60, 14, "erowb", rx=0) for i in range(4)) + ARROW(80, 42, 108, 42, "cw19", d=0.6)
    b += G("a-pop", f'<path d="M116,16 h36 l12,12 v40 h-48 z" class="ebox"/>' + t(140, 54, ".csv", "es em eb", anchor="middle"), d=0.9)
    return wsvg("cw19", b + t(90, 86, "table → text file on disk", "es a-fi", d=1.2, anchor="middle"))
def cw_recon():
    return wsvg("cw20", t(90, 28, "1,067,371 − 64,014", "et em", anchor="middle") + t(90, 50, "= 1,003,357", "et em eb a-fi", d=0.8, anchor="middle")
                + t(90, 76, "✓ matches the file", "es eb egood a-fi", d=1.3, anchor="middle"))
def cw_cache():
    return wsvg("cw21", R(10, 14, 64, 40, "ebox") + t(42, 32, ".xlsx", "es em eb", anchor="middle") + t(42, 47, "1.5 min", "es ebad", anchor="middle")
                + ARROW(78, 34, 102, 34, "cw21", d=0.5) + G("a-pop", R(106, 14, 64, 40, "eans") + t(138, 32, ".csv.gz", "es em eb", anchor="middle") + t(138, 47, "seconds", "es egood", anchor="middle"), d=0.8)
                + t(90, 80, "a saved copy, quicker to read", "es a-fi", d=1.2, anchor="middle"))
def cw_set():
    return wsvg("cw22", G("a-go", C(60, 40, 30, "p2ring"), d=0.4, tx=10) + G("a-go", C(120, 40, 30, "p2ring2"), d=0.4, tx=-10)
                + t(90, 45, "1,088", "es eb a-fi", d=1.1, anchor="middle") + t(90, 88, "a & b: in both sets", "es eb a-fi", d=1.2, anchor="middle"))
def cw_isin():
    b = R(20, 12, 50, 20, "echip cM", rx=3) + t(45, 26, "POST", "es em", anchor="middle")
    b += "".join(R(96 + i * 0, 6 + i * 18, 60, 16, "erowb", rx=0) + t(102, 18 + i * 18, v, "es em") for i, v in enumerate(["POST", "DOT", "M"]))
    b += G("a-fi", R(96, 6, 60, 16, "p2hl", rx=0) + t(102, 18, "POST", "es em eb"), d=0.9)
    return wsvg("cw23", b + t(90, 80, "isin(list): is it in the list?", "es eb a-fi", d=1.2, anchor="middle"))
def cw_vc():
    b = "".join(t(10, 18 + i * 14, w, "es em a-fi", d=0.2 + i * 0.1) for i, w in enumerate(["check", "damaged", "check", "check"]))
    b += G("a-fi", R(90, 18, 60, 12, "p2bar", rx=1) + t(154, 28, "3", "es eb") + t(90, 14, "check", "es"), d=1.0)
    b += G("a-fi", R(90, 48, 20, 12, "p2bar", rx=1) + t(114, 58, "1", "es eb") + t(90, 44, "damaged", "es"), d=1.2)
    return wsvg("cw24", b + t(90, 84, "how often each value occurs", "es a-fi", d=1.4, anchor="middle"))
def cw_extract():
    return wsvg("cw25", R(10, 12, 160, 24, "ebox") + G("a-fi", R(14, 16, 22, 16, "p2hl", rx=2), d=0.6) + t(16, 29, "73. Stunted (%)", "es")
                + ARROW(90, 40, 90, 54, "cw25", d=0.9) + G("a-pop", t(90, 72, "num = 73", "et em eb", anchor="middle"), d=1.1)
                + t(90, 88, "a pattern picks out the digits", "es a-fi", d=1.3, anchor="middle"))
def cw_decode():
    return wsvg("cw26", G("a-fo", t(90, 40, "b'1'", "et em", anchor="middle"), d=1.0) + t(90, 40, "1", "et em eb eacc a-fi", d=1.1, anchor="middle")
                + t(90, 72, "bytes → text → number", "es a-fi", d=0.4, anchor="middle"))
def cw_reset():
    b = "".join(G("a-fo", t(30, 22 + i * 18, v, "es em ebad"), d=1.0) + t(30, 22 + i * 18, str(i), "es em eb a-fi", d=1.1) + R(46, 10 + i * 18, 110, 16, "erowb", rx=0) for i, v in enumerate(["0", "3", "7"]))
    return wsvg("cw27", b + t(90, 82, "rows numbered 0, 1, 2 again", "es a-fi", d=1.3, anchor="middle"))
def cw_agg():
    b = "".join(R(10, 8 + i * 18, 50, 16, "erowb", rx=0) + t(16, 20 + i * 18, v, "es") for i, v in enumerate(["83.40", "81.00", "12.50"]))
    b += ARROW(64, 34, 92, 34, "cw28", d=0.6) + G("a-pop", R(96, 24, 74, 20, "p2hl", rx=0) + t(102, 38, "sum 176.90", "es eb"), d=0.9)
    return wsvg("cw28", b + t(90, 82, "many values → one", "es a-fi", d=1.2, anchor="middle"))

CODEWORDS = [
 ("duplicate · drop_duplicates", "a row equal to an earlier one in every compared column; drop_duplicates keeps the first copy", cw_dup),
 ("~ (not)", "flips a True/False mask: True becomes False and False becomes True; <code>r[~mask]</code> keeps the other rows", cw_not),
 ("str.startswith", "True when a text begins with the given letters, e.g. C for a cancellation", cw_starts),
 ("concat", "stacks tables one under the other", cw_concat),
 ("dtype", "the data type of a column: str (text), int64 (whole number), float64 (decimal)", cw_dtype),
 ("astype", "changes a column's type, e.g. 13085.0 to the text '13085'", cw_astype),
 ("isna · notna", "isna is True where a cell is empty; notna is the opposite", cw_isna),
 ("fillna", "writes a value into the empty cells", cw_fillna),
 ("median imputation", "filling a gap with the middle value of the column (plus a flag that it was filled)", cw_median),
 ("quantile · percentile", "the value below which a given share of the data lies (99th percentile: 99% below)", cw_quant),
 ("clip", "pulls values outside a lower and an upper limit back to the limit", cw_clip),
 ("winsorise", "clip at the 1st and 99th percentiles: extremes are tamed, no row is deleted", cw_wins),
 ("log transform", "replace x by log(x): big values shrink most, so a long right tail evens out", cw_log),
 ("one-hot encoding · get_dummies", "turns a column of codes into 0/1 columns, one per code", cw_onehot),
 ("flag column", "a 0/1 column that records a doubt (caution, imputed) next to the value", cw_flag),
 ("merge", "joins two tables by matching a key column, like a SQL JOIN", cw_merge),
 ("to_csv", "saves a table as a text file (with <code>compression=\"gzip\"</code>: a smaller .gz file)", cw_tocsv),
 ("reconcile", "check that rows before − rows removed = rows after, for every step", cw_recon),
 ("cache", "a saved copy of slow-to-read data, so later runs are quick", cw_cache),
 ("set · & (intersection)", "a set holds each value once; a & b = the values in both", cw_set),
 ("isin", "True when a value is in a given list", cw_isin),
 ("value_counts", "counts how often each different value occurs, most common first", cw_vc),
 ("str.extract · regular expression", "a text pattern that picks a piece out of a text, e.g. the digits at the start", cw_extract),
 ("bytes · decode", "bytes are raw computer text such as b'1'; decode turns them into normal text", cw_decode),
 ("reset_index", "numbers the rows 0, 1, 2, … again after rows were removed", cw_reset),
 ("aggregate · agg", "reduce many values to one: sum, mean, min, max, count", cw_agg),
]
TUESDAY_WORDS = ["DataFrame", "Series", "NaN", "mask", "pivot", "groupby", "CSV", "import", "function", "median", "skew", "list", "dictionary", "for loop", "f-string"]

# each word is explained once on the page: picture 'Words to know' must not repeat a code word
_cw = {w.lower() for name, _, _ in CODEWORDS for w in re.split(r" · ", name)}
_pw = [w.lower() for e in list(PIC.values()) + list(FLOWS.values()) for w, _ in e["words"]]
assert not (_cw & set(_pw)), _cw & set(_pw)
assert len(_pw) == len(set(_pw)), [w for w in _pw if _pw.count(w) > 1]

# ======================================================================= HTML builders
def md(x):
    x = H.escape(x, quote=False)
    x = re.sub(r"`([^`]+)`", r"<code>\1</code>", x)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", x)

PY_KW = r"\b(import|from|as|def|return|for|in|if|else|elif|and|or|not|True|False|None|lambda|with|print)\b"
def hl_py(code):          # same colouring as build_week04.py
    out = []
    for mm in re.finditer(r"(#[^\n]*)|(\"[^\"\n]*\"|'[^'\n]*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+)|(.)", code):
        com, s_, num, word, ws, other = mm.groups()
        if com: out.append(f'<span class="com">{H.escape(com)}</span>')
        elif s_: out.append(f'<span class="str">{H.escape(s_)}</span>')
        elif num: out.append(f'<span class="num">{num}</span>')
        elif word: out.append(f'<span class="kw">{word}</span>' if re.fullmatch(PY_KW, word) else word)
        else: out.append(H.escape(ws or other))
    return "".join(out)

PLAYER = ('<div class="eplay" hidden><button type="button" class="ep-play" aria-label="Pause">❚❚</button>'
          '<button type="button" class="ep-step" title="Play the next step, then stop">Step ›</button>'
          '<input type="range" class="ep-bar" min="0" max="1000" value="0" aria-label="Animation position">'
          '<button type="button" class="ep-speed" title="Slow motion for class">0.5×</button></div>')

def pic_block(bid, tag, e, extra_cls=""):
    assert len(e["steps"]) == len(e["marks"]), bid
    words = "".join(f'<span class="eword"><b>{w}</b> = {m}</span>' for w, m in e["words"])
    words = f'<div class="ewords"><span class="lab-title">Words to know</span>{words}</div>' if words else ""
    steps = "".join(f'<li class="a-fi" data-t="{m}" style="--d:{m}s" tabindex="0" title="Jump to this step">{s_}</li>' for s_, m in zip(e["steps"], e["marks"]))
    return (f'<div class="easy ewed p2pic{extra_cls}" id="pic-p2-{bid}"><div class="easy-head"><span class="easy-tag">{tag}</span>'
            f'<b class="ewed-t">{e["title"]}</b><button class="btn small replay" type="button">Replay animation</button></div>'
            f'<div class="easy-grid"><div class="easy-text"><p class="story">{e["story"]}</p>{words}</div>'
            f'<figure class="fig" data-marks="{",".join(str(m) for m in e["marks"])}"><div class="anim">{e["fig"]()}'
            f'{PLAYER}<ol class="esteps">{steps}</ol></div></figure></div></div>')

def pad_comment(h):
    """Long runs of spaces before an end-of-line comment shrink on screen (the copied text keeps them)."""
    return re.sub(r'(\S) {3,}(<span class="com">)', lambda m: m.group(1) + '<span class="wx-pad">' + m.group(0)[1:-len(m.group(2))] + '</span>' + m.group(2), h)

def cx_block(sid, code):
    raw = code.rstrip("\n").split("\n")
    expl = LINES[sid]
    real = [l for l in raw if l.strip()]
    assert len(real) == len(expl), (sid, len(real), len(expl))
    spans, notes, k = [], [], 0
    for l in raw:
        if not l.strip():
            spans.append('<span class="wx-l wx-blank">\n</span>'); continue
        e = expl[k]
        txt, tip = (e, None) if isinstance(e, str) else e
        spans.append(f'<span class="wx-l" data-k="{k}" tabindex="0" role="button">{pad_comment(hl_py(l))}\n</span>')
        notes.append(f'<div class="wx-note" data-k="{k}" hidden><div class="wx-line"><span class="wx-n">Line {k + 1}</span><code>{H.escape(l.strip(), quote=False)}</code></div>'
                     f'<p>{md(txt)}</p>' + (f'<p class="wx-tip"><b>Watch out:</b> {md(tip)}</p>' if tip else "") + "</div>")
        k += 1
    return (f'<div class="wx"><div class="wx-code"><div class="wx-bar"><span class="wx-badge">Line by line</span><span class="note">Click a line, or use ↑ ↓</span></div>'
            f'<pre class="code wx-src">{"".join(spans)}</pre></div>'
            f'<aside class="wx-ex" aria-live="polite"><div class="wx-head"><span class="wx-badge">What this line does</span><span class="wx-count">{k} lines</span></div>'
            f'<div class="wx-intro"><p>Every line of this step is explained in plain words. <b>Click any line</b> of the code on the left, or press <b>Next</b> to go through them in order.</p></div>'
            + "".join(notes) +
            '<div class="wx-nav"><button type="button" class="wx-prev">← Prev</button><button type="button" class="wx-all">Overview</button>'
            '<button type="button" class="wx-next">Next →</button></div></aside></div>')

def tells_block(sid):
    return ('<div class="wx-tells"><span class="lab-title">What the output tells us</span><ul>'
            + "".join(f"<li>{x}</li>" for x in TELLS[sid]) + "</ul></div>")

def words_strip():
    cards = "".join(f'<figure class="p2wc" tabindex="0" title="Click to replay"><div class="p2wc-pic">{fn()}</div>'
                    f'<figcaption><code>{H.escape(name)}</code><span>{mean}</span></figcaption></figure>' for name, mean, fn in CODEWORDS)
    tue = ", ".join(f"<b>{w}</b>" for w in TUESDAY_WORDS)
    return (f'<details class="p2words" open><summary>Code words in pictures ({len(CODEWORDS)}): every technical word in today\'s code, once '
            f'<span class="note">click a picture to replay it</span></summary>'
            f'<p class="note">Already explained on Tuesday, so not repeated here: {tue}. <a href="#tue">Open Tuesday\'s code words</a>.</p>'
            f'<div class="p2wgrid">{cards}</div></details>')

TRACKS = {"A": "German Credit", "B": "Online Retail II", "C": "NFHS-5 districts", "D": "Polish bankruptcy"}
def colab_row(where, tracks, drive_ids):
    btns = ""
    for k in tracks:
        nb = f"p2_track_{k.lower()}_colab"
        drive = (f'<a class="p2drive" id="driveWed{k}" href="" target="_blank" rel="noopener" title="Copy in Google Drive (link added later)">Drive copy</a>'
                 if k in drive_ids else "")
        btns += (f'<span class="p2cb"><a class="btn p2colab" href="{colab(nb)}" target="_blank" rel="noopener">'
                 f'<span class="p2co" aria-hidden="true">CO</span> Open in Google Colab · Track {k} · {TRACKS[k]}</a>'
                 f'<a class="p2solved" href="{colab(nb + "_solved")}" target="_blank" rel="noopener">copy with all outputs</a>{drive}</span>')
    return (f'<!--p2colab-start {where}--><div class="p2colabs"><span class="lab-title">Run it yourself in Google Colab: no installation; '
            f'the notebook downloads the data from UCI (or GitHub for NFHS-5), checks it, explains every step and saves the clean file</span>'
            f'<div class="p2colab-row">{btns}</div></div><!--p2colab-end {where}-->')

# ======================================================================= CSS and JS
CSS = r"""/*p2w-css-start*/
.easy.ewed .ewed-t{font-family:var(--f-display);font-size:1rem}
.p2pic{margin:4px 0 2px}
.p2pic .easy-tag{background:var(--hl);color:var(--ink)}
.easy svg .p2bar{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1}
.easy svg .p2barM{fill:var(--pk-soft);stroke:var(--pk);stroke-width:1}
.easy svg .p2barB{fill:var(--bad-soft);stroke:var(--bad);stroke-width:1}
.easy svg .p2barG{fill:var(--good-soft);stroke:var(--good);stroke-width:1}
.easy svg .p2barE{fill:#e7ebef;stroke:var(--ink-2);stroke-width:1}
.easy svg .p2hl,.p2wc svg .p2hl{fill:var(--mark)} .easy svg .p2hl2,.p2wc svg .p2hl2{fill:var(--hl);stroke:var(--pk);stroke-width:1}
.easy svg .p2hlb{fill:var(--bad-soft);opacity:.85}
.easy svg .p2veil{fill:#ffffff;opacity:.72}
.easy svg .p2aside{fill:var(--sunk);stroke:var(--ink-2);stroke-width:1.3;stroke-dasharray:6 4}
.easy svg .p2dot,.p2wc svg .p2dot{fill:var(--accent);opacity:.75} .easy svg .p2dotB,.p2wc svg .p2dotB{fill:var(--bad)}
.easy svg .cE,.p2wc svg .cE{fill:var(--sunk);stroke:var(--ink-2)}
.easy svg .eringB,.p2wc svg .eringB{fill:none;stroke:var(--bad);stroke-width:2}
.p2wc svg .p2ring{fill:var(--accent-soft);fill-opacity:.6;stroke:var(--accent);stroke-width:1.5}
.p2wc svg .p2ring2{fill:var(--pk-soft);fill-opacity:.6;stroke:var(--pk);stroke-width:1.5}
.p2wc svg .p2bar{fill:var(--accent-soft);stroke:var(--accent)} .p2wc svg .p2barM{fill:var(--pk-soft);stroke:var(--pk)}
.p2wc svg .p2barB{fill:var(--bad-soft);stroke:var(--bad)} .p2wc svg .p2barG{fill:var(--good-soft);stroke:var(--good)}
@keyframes p2-g{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes p2-gx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.easy .a-p2g,.p2wc .a-p2g{animation:p2-g .6s ease var(--d,0s) both;transform-box:fill-box;transform-origin:bottom}
.easy .a-p2gx{animation:p2-gx .8s ease var(--d,0s) both;transform-box:fill-box;transform-origin:left}
/* flow pictures: boxes are links to the step cards */
.p2flow{margin:0 0 14px}
.easy svg .p2jump{cursor:pointer;outline:none}
.easy svg .p2jump:hover .p2fbox,.easy svg .p2jump:focus .p2fbox{fill:var(--hl);stroke:var(--pk);stroke-width:2}
.p2flow-sm .easy-grid{grid-template-columns:minmax(0,.6fr) minmax(0,2fr)}
@media (max-width:820px){.p2flow-sm .easy-grid{grid-template-columns:1fr}}
.flash-card{box-shadow:0 0 0 4px var(--mark)!important;transition:box-shadow .3s}
/* code words strip */
details.p2words{margin:12px 0;border:1px solid var(--line);border-left:5px solid var(--pk);border-radius:var(--r);padding:10px 14px;background:var(--surface)}
details.p2words>summary{cursor:pointer;font-family:var(--f-display);font-weight:700;color:var(--ink)}
details.p2words>summary .note{font-weight:400;margin-left:8px}
.p2wgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;margin-top:8px}
.p2wc{margin:0;border:1px solid var(--line);border-radius:8px;padding:6px 8px 8px;background:var(--paper);cursor:pointer;display:flex;flex-direction:column;gap:4px}
.p2wc:hover,.p2wc:focus{border-color:var(--accent);outline:none}
.p2wc svg{width:100%;height:auto;display:block;font-family:var(--f-body);overflow:visible}
.p2wc figcaption{font-size:.86rem;line-height:1.35}
.p2wc figcaption code{display:block;font-weight:700;color:var(--accent);background:none;padding:0;margin-bottom:2px}
.p2wc:not(.play) *{animation-play-state:paused!important}
@media (prefers-reduced-motion:reduce){.p2wc *{animation-duration:1ms!important;animation-delay:0s!important}}
/* line by line */
.wx{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:12px;align-items:start}
@media (max-width:900px){.wx{grid-template-columns:1fr}}
.wx-bar{display:flex;gap:10px;align-items:baseline;margin-bottom:4px}
.wx-badge{font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
pre.code.wx-src{white-space:pre-wrap;overflow-wrap:anywhere;max-height:none;padding:6px 0;counter-reset:wx}
.wx-l{display:block;position:relative;padding:1px 10px 1px 4.1em;text-indent:-1.2em;border-left:3px solid transparent;cursor:pointer;min-height:1.4em}
.wx-l[data-k]::before{counter-increment:wx;content:counter(wx);position:absolute;left:0;width:2.2em;text-align:right;text-indent:0;color:#8a98a3;font-size:.72rem;top:2px}
.wx-l:hover{background:var(--accent-soft)}
.wx-l:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.wx-l.on{background:var(--hl);border-left-color:var(--accent)}
.wx-pad{font-size:0}.wx-pad::after{content:"   ";font-size:.8rem}
.wx-blank{cursor:default}.wx-blank:hover{background:none}
.wx-ex{border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:var(--r);background:var(--surface);padding:10px 14px;font-size:.95rem;line-height:1.55;position:sticky;top:64px}
.wx-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px}
.wx-count{font-size:.8rem;color:var(--ink-2)}
.wx-ex p{margin:6px 0}
.wx-line{display:flex;flex-direction:column;gap:4px}
.wx-n{font-size:.75rem;font-weight:700;color:var(--accent)}
.wx-line code{background:var(--sunk);padding:4px 6px;border-radius:4px;font-size:.8rem;white-space:pre-wrap;overflow-wrap:anywhere}
.wx-tip{background:var(--bad-soft);border-radius:6px;padding:6px 8px}
.wx-nav{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.wx-nav button{font:inherit;font-size:.82rem;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:6px;padding:3px 10px;cursor:pointer}
.wx-nav button:hover{border-color:var(--accent);color:var(--accent)}
.wx-nav button:disabled{opacity:.4;cursor:default}
.wx-note.pop{animation:wx-in .25s ease}
@keyframes wx-in{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.wx-tells{border:1px solid var(--line);border-left:5px solid var(--good);border-radius:var(--r);background:var(--good-soft);padding:8px 14px}
.wx-tells ul{margin:4px 0 0;padding-left:1.2em}
.wx-tells li{margin:2px 0}
.p2h{margin:14px 0 2px;font-family:var(--f-display);font-size:1.02rem}
.p2h .n{font-family:var(--f-mono);font-size:.78rem;color:var(--ink-2);margin-right:8px}
.tcode{border-top:1px dashed var(--line);padding-top:6px}
body.teaching .wx-ex{font-size:1.1rem}
body.teaching pre.code.wx-src{font-size:.95rem}
/* Colab buttons */
.p2colabs{margin:12px 0;padding:10px 12px;border:1px solid var(--line);border-radius:var(--r);background:var(--paper)}
.p2colab-row{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:6px}
.p2cb{display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px}
a.btn.p2colab{display:inline-flex;align-items:center;gap:8px;text-decoration:none}
.p2co{display:inline-block;font:700 .72rem/1 var(--f-display);color:#fff;background:#e8710a;border-radius:4px;padding:3px 4px;letter-spacing:.02em}
.p2solved,.p2drive{font-size:.85rem}
a.p2drive[href=""]{opacity:.45;pointer-events:none;text-decoration:none}
/* the page switches all animation off for reduced motion: show the END state of every picture */
@media (prefers-reduced-motion:reduce){.p2pic .a-fo,.p2wc .a-fo{opacity:0}.p2pic .a-dim,.p2wc .a-dim{opacity:.2}
.p2pic .a-go,.p2wc .a-go{transform:translate(var(--tx,0px),var(--ty,0px))}}
@media print{.wx{grid-template-columns:1fr}.wx-nav{display:none}.wx-ex{position:static}.p2wc *{animation:none!important}}
/*p2w-css-end*/"""

JS = r"""<script>/*p2w-js-start*/
(function(){
  // line-by-line panes
  document.querySelectorAll(".wx").forEach(function(box){
    var lines = Array.prototype.slice.call(box.querySelectorAll(".wx-l[data-k]"));
    var notes = box.querySelectorAll(".wx-note"), intro = box.querySelector(".wx-intro");
    var prev = box.querySelector(".wx-prev"), next = box.querySelector(".wx-next"), all = box.querySelector(".wx-all");
    var count = box.querySelector(".wx-count"), cur = -1;
    function show(k){
      cur = k;
      lines.forEach(function(l, i){ l.classList.toggle("on", i === k); l.setAttribute("aria-pressed", i === k ? "true" : "false"); });
      intro.hidden = k >= 0;
      notes.forEach(function(n, i){ n.hidden = i !== k; n.classList.remove("pop"); });
      if (k >= 0){ void notes[k].offsetWidth; notes[k].classList.add("pop"); }
      count.textContent = k >= 0 ? "Line " + (k + 1) + " of " + lines.length : lines.length + " lines";
      prev.disabled = k <= 0; next.disabled = k >= lines.length - 1; all.disabled = k < 0;
    }
    lines.forEach(function(l, i){
      l.addEventListener("click", function(){ show(cur === i ? -1 : i); });
      l.addEventListener("keydown", function(e){
        if (e.key === "Enter" || e.key === " "){ e.preventDefault(); show(cur === i ? -1 : i); }
        else if (e.key === "ArrowDown" && i < lines.length - 1){ e.preventDefault(); lines[i + 1].focus(); show(i + 1); }
        else if (e.key === "ArrowUp" && i > 0){ e.preventDefault(); lines[i - 1].focus(); show(i - 1); }
      });
    });
    prev.addEventListener("click", function(){ if (cur > 0) show(cur - 1); });
    next.addEventListener("click", function(){ if (cur < lines.length - 1){ show(cur + 1); lines[cur].scrollIntoView({block:"nearest"}); } });
    all.addEventListener("click", function(){ show(-1); });
    show(-1);
  });
  // flow pictures: a box opens its step card
  function jump(id){
    var el = document.getElementById(id); if (!el) return;
    for (var p = el.parentElement; p; p = p.parentElement){ if (p.tagName === "DETAILS") p.open = true; }
    el.scrollIntoView({behavior:"smooth", block:"start"});
    el.classList.add("flash-card"); setTimeout(function(){ el.classList.remove("flash-card"); }, 1600);
  }
  document.querySelectorAll("[data-jump]").forEach(function(g){
    g.addEventListener("click", function(){ jump(g.getAttribute("data-jump")); });
    g.addEventListener("keydown", function(e){ if (e.key === "Enter" || e.key === " "){ e.preventDefault(); jump(g.getAttribute("data-jump")); } });
  });
  // code-word pictures: play when seen, replay on click
  var cards = document.querySelectorAll(".p2wc");
  function replay(c){ c.classList.add("play"); if (c.getAnimations) c.getAnimations({subtree:true}).forEach(function(a){ a.cancel(); a.play(); }); }
  cards.forEach(function(c){
    c.addEventListener("click", function(){ replay(c); });
    c.addEventListener("keydown", function(e){ if (e.key === "Enter" || e.key === " "){ e.preventDefault(); replay(c); } });
  });
  if ("IntersectionObserver" in window){
    var io = new IntersectionObserver(function(es){ es.forEach(function(en){ if (en.isIntersecting){ en.target.classList.add("play"); io.unobserve(en.target); } }); }, {threshold:.5});
    cards.forEach(function(c){ io.observe(c); });
  } else cards.forEach(function(c){ c.classList.add("play"); });
})();
/*p2w-js-end*/</script>"""

def words_css(css1):
    """The picture classes and animation classes of the Week 1 player, re-scoped to the code-word cards."""
    out = []
    for line in css1.splitlines():
        if line.startswith(".easy svg .") or line.startswith(".easy .a-"):
            out.append(line.replace(".easy", ".p2wc"))
    return "\n".join(out)

# ======================================================================= apply
def main():
    import json
    s = open(P, encoding="utf-8").read()
    steps = json.load(open(os.path.join(os.path.dirname(WEB), "labs", "week04", "web_steps.json"), encoding="utf-8"))["steps"]
    # ---- undo an earlier run
    s = re.sub(r"<!--p2cx-start (\w+) ([A-Za-z0-9+/=]+)-->.*?<!--p2cx-end \1-->", lambda m: base64.b64decode(m.group(2)).decode("utf-8"), s, flags=re.S)
    s = re.sub(r"<!--p2(pic|tell|h|colab|flow|words)-start ([\w-]+)-->.*?<!--p2\1-end \2-->", "", s, flags=re.S)
    s = re.sub(r'<div class="tcode" id="p2-\w+">', '<div class="tcode">', s)
    s = re.sub(r"/\*p2w-css-start\*/.*?/\*p2w-css-end\*/", "", s, flags=re.S)
    s = re.sub(r"\n?<script>/\*p2w-js-start\*/.*?/\*p2w-js-end\*/</script>", "", s, flags=re.S)
    i_wed = s.index('<div class="day" data-day="wed"')
    n_pic = n_lines = 0

    def wrap_step(s, card_start, sid, card_end_hint):
        """In the card starting at card_start: picture before the code, code → line by line, bullets after the output."""
        nonlocal n_pic, n_lines
        a = s.index('<pre class="code">', card_start)
        b = s.index("</pre>", a) + len("</pre>")
        orig = s[a:b]
        lab, n = sid[0], int(sid[1:])
        code = next(x for x in steps[lab] if x["n"] == n)["code"]
        assert H.unescape(re.sub(r"<[^>]+>", "", orig[len('<pre class="code">'):-6])) == code, sid
        enc = base64.b64encode(orig.encode("utf-8")).decode("ascii")
        new = (f"<!--p2pic-start {sid}-->" + pic_block(sid, "What happens behind the scenes", PIC[sid]) + f"<!--p2pic-end {sid}-->"
               + f"<!--p2cx-start {sid} {enc}-->" + cx_block(sid, code) + f"<!--p2cx-end {sid}-->")
        s = s[:a] + new + s[b:]
        n_pic += 1; n_lines += len(LINES[sid])
        k = s.index(card_end_hint, a + len(new)) + len(card_end_hint)
        return s[:k] + f"<!--p2tell-start {sid}-->" + tells_block(sid) + f"<!--p2tell-end {sid}-->" + s[k:]

    # ---- Track B, Station 3 step cards
    for n in range(1, 12):
        c = s.index(f'<div class="step-card" id="b-step-{n}">', i_wed)
        s = wrap_step(s, c, f"B{n}", "</details>")
    # ---- Tracks A, C, D, Station 4
    for lab, summ in [("A", "Track A · German Credit"), ("C", "Track C · NFHS-5 districts"), ("D", "Track D · Polish bankruptcy")]:
        d0 = s.index(f"<summary>{summ}", i_wed)
        body = s.index('<div class="expl-body">', d0) + len('<div class="expl-body">')
        s = s[:body] + f"<!--p2flow-start {lab}-->" + pic_block(f"flow{lab}", "The flow", FLOWS[lab], " p2flow p2flow-sm") + f"<!--p2flow-end {lab}-->" + s[body:]
        pos = body
        for st_ in steps[lab]:
            sid = f"{lab}{st_['n']}"
            j = s.index('<div class="tcode">', pos)
            head = (f'<div class="tcode" id="p2-{sid}"><!--p2h-start {sid}--><h3 class="p2h"><span class="n">Track {lab} · Step {st_["n"]}</span>'
                    f'{H.escape(st_["title"].split(": ", 1)[-1])}</h3><!--p2h-end {sid}-->')
            s = s[:j] + head + s[j + len('<div class="tcode">'):]
            s = wrap_step(s, j, sid, '</pre>')        # the first </pre> after the line-by-line block closes the output
            pos = s.index(f"<!--p2tell-end {sid}-->")
    # ---- Station 3: flow, code words and the Track B Colab button
    w3 = s.index('<section class="station wrap" id="w3"')
    k = s.index('<div class="lab">', w3) + len('<div class="lab">')
    s = s[:k] + ("<!--p2flow-start B-->" + pic_block("flowB", "The flow", FLOWS["B"], " p2flow") + "<!--p2flow-end B-->"
                 + "<!--p2words-start w3-->" + words_strip() + "<!--p2words-end w3-->") + s[k:]
    anchor = '<div id="bSteps" style="display:grid;gap:8px">'
    assert s.count(anchor) == 1
    k = s.index(anchor); s = s[:k] + colab_row("w3", ["B"], ["B"]) + s[k:]
    anchor = '<div id="trackCode" style="display:grid;gap:8px">'
    assert s.count(anchor) == 1
    k = s.index(anchor); s = s[:k] + colab_row("w4", ["A", "C", "D", "B"], ["A", "C", "D"]) + s[k:]
    # ---- CSS and JS: the Week 1 player only if the page does not have it yet
    w1 = open(W1, encoding="utf-8").read()
    css1 = re.search(r"/\*easy-css-start\*/.*?/\*easy-css-end\*/", w1, re.S).group(0)
    js1 = re.search(r"<script>/\*easy-js-start\*/.*?/\*easy-js-end\*/</script>", w1, re.S).group(0)
    added_player = False
    if "/*easy-css-start*/" not in s:
        k = s.index("</style>"); s = s[:k] + css1 + s[k:]; added_player = True
    if "/*easy-js-start*/" not in s:
        k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + js1 + s[k:]; added_player = True
    css = CSS.replace("/*p2w-css-end*/", words_css(css1) + "\n/*p2w-css-end*/")
    k = s.index("</style>"); s = s[:k] + css + s[k:]
    k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
    open(P, "w", encoding="utf-8").write(s)
    print(f"step pictures: {n_pic} | flow pictures: {len(FLOWS)} | code words: {len(CODEWORDS)} | lines explained: {n_lines}"
          f" | player {'inserted' if added_player else 'reused'} | KB: {len(s.encode()) // 1024}")

if __name__ == "__main__":
    main()
