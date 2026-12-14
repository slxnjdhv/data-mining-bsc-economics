"""Build web/walkthroughs/week04_eda_nfhs_walkthrough.html.

Re-runs the Week 4 Tuesday lab script step by step in a scratch folder (the lab's own outputs/ are not touched),
captures each step's real printed output, real error messages for the "common mistake" boxes, the chart PNGs and
the numbers the animations need, then fills week04_template.html.

Usage:  python build_week04_walkthrough.py [scratch_folder]
"""
import base64, contextlib, html, io, json, os, re, shutil, sys, tempfile, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from week04_lines import LINES

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[2]                       # BSc_Hands_on_Plan
LAB = ROOT / "labs" / "week04" / "l1_eda_nfhs_dashboard"
OUT_HTML = ROOT / "web" / "walkthroughs" / "week04_eda_nfhs_walkthrough.html"
RUN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="w4walk_"))

# ---------------------------------------------------------------- 1. run the lab step by step
if RUN.exists():
    shutil.rmtree(RUN)
(RUN / "code").mkdir(parents=True)
(RUN / "data").mkdir()
shutil.copy(LAB / "code" / "lab_l1_eda_dashboard.py", RUN / "code")
shutil.copy(LAB / "data" / "nfhs5_districts_long.csv", RUN / "data")
src = (LAB / "code" / "lab_l1_eda_dashboard.py").read_text(encoding="utf-8")
chunks = re.split(r"(?m)^(?=# %% Step )", src)
steps = {}
for ch in chunks[1:]:
    n = int(re.match(r"# %% Step (\d+)", ch).group(1))
    steps[n] = ch.rstrip("\n")
assert sorted(steps) == list(range(1, 14)), steps.keys()

os.chdir(RUN / "code")
ns = {"__file__": str(RUN / "code" / "lab_l1_eda_dashboard.py"), "__name__": "__main__"}
outs, snaps = {}, {}
for n in range(1, 14):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(steps[n], f"step{n}", "exec"), ns)
    outs[n] = buf.getvalue().rstrip("\n")
    df = ns.get("df")
    if n == 3:
        snaps["notes"] = ns["chosen"]["NFHS-5-note"].value_counts(dropna=False).rename_axis("NFHS-5-note").reset_index()
        snaps["missing"] = df.isna().sum().rename("missing values").rename_axis("column").reset_index()
        snaps["head5"] = df[["District", "stunted_pct", "women_school10_pct", "oop_delivery_rs"]].head(5)
        snaps["missing_district"] = df.loc[df["oop_delivery_rs"].isna(), ["State", "District"]].iloc[0].tolist()
    if n == 4:
        snaps["summary"] = ns["summary"].copy()
    if n == 6:
        snaps["top5oop"] = df.nlargest(5, "oop_delivery_rs")[["State", "District", "oop_delivery_rs"]]
    if n == 8:
        snaps["corr"] = ns["corr"].copy()
    if n == 9:
        snaps["states"] = ns["states"].copy()
    if n == 10:
        snaps["within"] = ns["within"].copy()
    if n == 12:
        snaps["t10"] = ns["t10"].copy()
plt.close("all")

full_out = "\n".join(outs[n] for n in range(1, 14))
print("Captured", len(full_out.splitlines()), "output lines")

# ---------------------------------------------------------------- 2. real error messages for "Common mistake"
def err(fn):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            res = fn()
        if w:
            return f"{w[0].category.__name__}: {w[0].message}" + (f"\nresult: {res}" if res is not None else "")
        return f"(no error) result: {res}"
    except Exception as e:  # noqa
        return f"{type(e).__name__}: {e}"

df, long, chosen = ns["df"], ns["long"], ns["chosen"]
ERR = {}
ERR["e1"] = err(lambda: __import__("seaborne"))
ERR["e2a"] = err(lambda: pd.read_csv("nfhs5_districts_long.csv"))
ERR["e2b"] = err(lambda: long["indicator"])
ERR["e3a"] = err(lambda: chosen.pivot(index="District", columns="num", values="value"))
ERR["e3b"] = "shape: " + str(chosen.pivot_table(index="District", columns="num", values="value").shape)
ERR["e4"] = err(lambda: ns["summary"]["50%"])
def _e5():
    f, a = plt.subplots(1, 3)
    try:
        return a[3]
    finally:
        plt.close(f)
ERR["e5"] = err(_e5)
ERR["e6"] = err(lambda: np.log(pd.Series([0.0, 2500.0])).tolist())
ERR["e7"] = err(lambda: np.polyfit(df["oop_delivery_rs"], df["stunted_pct"], 1))
ERR["e8"] = err(lambda: df[["State", "stunted_pct"]].corr())
ERR["e9"] = err(lambda: df.groupby("state")["stunted_pct"].median())
_bad = df[["women_school10_pct", "stunted_pct"]] - df.groupby("state_short")[["women_school10_pct", "stunted_pct"]].mean()
ERR["e10"] = f"shape of the result: {_bad.shape}, non-missing cells: {int(_bad.notna().sum().sum())}, r = {_bad['women_school10_pct'].corr(_bad['stunted_pct'])}"
_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    med = ns["med"]
    print("the median is {med:.1f}%")
ERR["e11"] = _buf.getvalue().strip()
def _e12():
    f = plt.figure(figsize=(16, 9)); g = f.add_gridspec(3, 4)
    try:
        return f.add_subplot(g[0, 4])
    finally:
        plt.close(f)
ERR["e12"] = err(_e12)
_tmp = RUN / "tmp_noindex.csv"
ns["calc_states"].to_csv(_tmp)          # index kept: fine, State becomes the first column
df.drop(columns="state_short").round(2).head(3).to_csv(_tmp)        # index=False forgotten
ERR["e13"] = "columns read back: " + str(list(pd.read_csv(_tmp).columns[:3]))
for k, v in ERR.items():
    print(k, "|", v.replace("\n", " / ")[:160])

# ---------------------------------------------------------------- 3. data for the animations (all from the run)
x, y = df["women_school10_pct"], df["stunted_pct"]
order = list(snaps["states"].index)                         # states sorted by median, worst first
stidx = df["state_short"].map({s: i for i, s in enumerate(order)})
edges = np.histogram_bin_edges(y, bins=20)
counts, _ = np.histogram(y, bins=edges)
q1, med, q3 = y.quantile([.25, .5, .75]).tolist()
iqr = q3 - q1
lo_w = y[y >= q1 - 1.5 * iqr].min(); hi_w = y[y <= q3 + 1.5 * iqr].max()
fliers = sorted(y[(y < q1 - 1.5 * iqr) | (y > q3 + 1.5 * iqr)].tolist())
oop = df["oop_delivery_rs"].dropna()
oopst = df.loc[oop.index, "state_short"]
big = list(snaps["within"]["state"])
within = []
for s in big:
    g = df[df["state_short"] == s]
    b, a = np.polyfit(g["women_school10_pct"], g["stunted_pct"], 1)
    within.append({"s": s, "b": round(b, 4), "a": round(a, 3), "x0": float(g["women_school10_pct"].min()),
                   "x1": float(g["women_school10_pct"].max()),
                   "r": float(snaps["within"].set_index("state").loc[s, "r_school_stunting"])})
smeans = df.groupby("state_short")[["women_school10_pct", "stunted_pct"]].mean()
bb, ba = np.polyfit(smeans["women_school10_pct"], smeans["stunted_pct"], 1)
sm = df.groupby("state_short")["stunted_pct"].mean().sort_values()

def long_val(dist, num):
    row = long[(long["District"] == dist) & (long["num"] == num)].iloc[0]
    return row
sample_nums = [1, 9, 10, 15, 22, 39, 73, 81]
nic = [{"n": int(k), "t": long_val("Nicobar", k)["Indicator"], "v": None if pd.isna(long_val("Nicobar", k)["NFHS-5"]) else float(long_val("Nicobar", k)["NFHS-5"])} for k in sample_nums]
pv_d = ["Nicobar", "North & Middle Andaman", "South Andaman"]
pv = [{"d": d, "n": k, "v": float(long_val(d, k)["NFHS-5"])} for d in pv_d for k in (73, 15, 39)]
small = df[df["state_short"].isin(["Goa", "Ladakh", "Sikkim"])][["state_short", "District", "stunted_pct"]]
by40 = df.loc[df["stunted_pct"] >= 40, "state_short"].value_counts()

D = {
    "stunt": y.round(1).tolist(), "school": x.round(1).tolist(), "st": stidx.astype(int).tolist(),
    "states": order, "stMed": snaps["states"]["median"].tolist(), "stN": snaps["states"]["districts"].astype(int).tolist(),
    "oop": oop.astype(int).tolist(), "oopManipur": (oopst == "Manipur").astype(int).tolist(),
    "edges": [round(e, 3) for e in edges], "counts": counts.tolist(),
    "q1": round(q1, 1), "med": round(med, 1), "q3": round(q3, 1), "loW": float(lo_w), "hiW": float(hi_w), "fliers": fliers,
    "min": float(y.min()), "max": float(y.max()),
    "r": round(float(ns["r"]), 2), "slope": round(float(ns["slope"]), 3), "intercept": round(float(ns["intercept"]), 2),
    "rWithin": round(float(ns["r_within"]), 2), "rBetween": round(float(ns["r_between"]), 2),
    "within": within, "smx": smeans["women_school10_pct"].round(2).tolist(), "smy": smeans["stunted_pct"].round(2).tolist(),
    "bSlope": round(bb, 4), "bInt": round(ba, 3),
    "corrNames": list(snaps["corr"].columns), "corr": snaps["corr"].values.tolist(),
    "smNames": list(sm.index), "smVals": sm.round(1).tolist(),
    "t10": [[d, s, v, w] for d, s, v, w in snaps["t10"].itertuples(index=False)],
    "n": int(len(df)), "nStates": int(df["State"].nunique()), "n40": int(ns["n40"]),
    "by40": {k: int(v) for k, v in by40.head(4).items()},
    "summary": {c: snaps["summary"].loc["stunted_pct", c] for c in ["count", "mean", "median", "std", "min", "max", "skew"]},
    "oopMean": float(snaps["summary"].loc["oop_delivery_rs", "mean"]), "oopMed": float(snaps["summary"].loc["oop_delivery_rs", "median"]),
    "oopSkew": float(snaps["summary"].loc["oop_delivery_rs", "skew"]), "logSkew": round(float(np.log(oop).skew()), 2),
    "stuntMean": float(snaps["summary"].loc["stunted_pct", "mean"]),
    "nic": nic, "pv": pv, "missingDistrict": snaps["missing_district"],
    "small": [[s, d, v] for s, d, v in small.itertuples(index=False)],
    "smallMeans": snaps["states"].loc[["Goa", "Ladakh", "Sikkim"], "mean"].to_dict(),
    "head4": snaps["head5"].head(4).values.tolist(),
}

# dashboard panel positions (figure fractions -> % from top-left), recomputed from the same gridspec
f = plt.figure(figsize=(16, 9))
gs = f.add_gridspec(3, 4, height_ratios=[0.55, 1.6, 1.6], width_ratios=[1, 1.1, 1.1, 1.45], hspace=0.6, wspace=0.3,
                    left=0.1, right=0.985, top=0.86, bottom=0.1)
def pos(ss):
    b = ss.get_position(f)
    return {"l": round(b.x0 * 100, 1), "t": round((1 - b.y1) * 100, 1), "w": round(b.width * 100, 1), "h": round(b.height * 100, 1)}
D["dash"] = {"kpi": [pos(gs[0, i]) for i in range(4)], "bars": pos(gs[1:, 0]), "scatter": pos(gs[1, 1:3]),
             "hist": pos(gs[2, 1:3]), "table": pos(gs[1:, 3])}
plt.close(f)

# ---------------------------------------------------------------- 4. images
def img_uri(name, maxw):
    im = Image.open(RUN / "outputs" / name).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b1 = io.BytesIO(); im.quantize(colors=96, method=Image.MEDIANCUT, dither=Image.NONE).save(b1, "PNG", optimize=True)
    b2 = io.BytesIO(); im.save(b2, "JPEG", quality=84, optimize=True, progressive=True)
    data, mime = (b1.getvalue(), "png") if len(b1.getvalue()) < len(b2.getvalue()) * 1.15 else (b2.getvalue(), "jpeg")
    print(f"  {name}: {im.width}x{im.height} {mime} {len(data)/1024:.0f} KB")
    return f"data:image/{mime};base64," + base64.b64encode(data).decode(), im.width, im.height
IMGS = {}
for key, fn, w in [("chart1", "chart1_stunting_distribution.png", 1300), ("chart2", "chart2_oop_log_scale.png", 1200),
                   ("chart3", "chart3_scatter_school_stunting.png", 900), ("chart4", "chart4_correlation_heatmap.png", 900),
                   ("chart5", "chart5_stunting_by_state.png", 1000), ("dash", "dashboard_nfhs5_stunting.png", 1760)]:
    IMGS[key] = img_uri(fn, w)

# ---------------------------------------------------------------- 5. HTML pieces
def esc(s):
    return html.escape(s, quote=False)

def hl_line(line):
    """Very small Python highlighter: strings and comments."""
    out, i, n = [], 0, len(line)
    while i < n:
        c = line[i]
        if c == "#":
            out.append(f'<span class="cm">{esc(line[i:])}</span>'); break
        m = re.match(r'(?:[rf]{0,2})("[^"\\]*(?:\\.[^"\\]*)*"|\'[^\'\\]*(?:\\.[^\'\\]*)*\')', line[i:])
        if m and (i == 0 or not (line[i - 1].isalnum() or line[i - 1] == "_")):
            out.append(f'<span class="st">{esc(m.group(0))}</span>'); i += len(m.group(0)); continue
        out.append(esc(c)); i += 1
    return "".join(out)

def code_block(n):
    lines = steps[n].split("\n")
    rows = "".join(f'<span class="ln" data-l="{i}">{hl_line(l) if l else " "}</span>' for i, l in enumerate(lines, 1))
    return (f'<div class="code" data-step="{n}"><div class="codehead"><span>Step {n} code · exactly as in '
            f'<code>lab_l1_eda_dashboard.py</code></span><button class="copy" type="button">Copy</button></div>'
            f'<div class="codewrap"><pre><code>{rows}</code></pre></div>'
            f'<textarea class="raw" hidden>{esc(steps[n])}</textarea></div>')

def lines_block(n):
    lines = steps[n].split("\n")
    entries = LINES[n]
    out, k = [], 0
    covered = set()
    for prefix, text, span in entries:
        while k < len(lines) and not lines[k].strip().startswith(prefix):
            if lines[k].strip():
                raise SystemExit(f"Step {n}: line {k+1} not explained: {lines[k]!r} (next prefix {prefix!r})")
            k += 1
        if k >= len(lines):
            raise SystemExit(f"Step {n}: prefix not found {prefix!r}")
        a, b = k + 1, k + span
        covered.update(range(a, b + 1))
        lab = f"line {a}" if a == b else f"lines {a}–{b}"
        out.append(f'<li data-l="{a}" data-n="{span}" tabindex="0"><span class="lref">{lab}</span>{text}</li>')
        k += span
    missing = [i + 1 for i, l in enumerate(lines) if l.strip() and (i + 1) not in covered]
    if missing:
        raise SystemExit(f"Step {n}: lines not explained {missing}")
    return f'<ol class="lbl" data-step="{n}">' + "".join(out) + "</ol>"

def out_block(n):
    return (f'<details class="rawout"><summary>Exactly what Python printed in Step {n}</summary>'
            f'<div class="codewrap"><pre class="out">{esc(outs[n])}</pre></div></details>')

def table(df_, index=True, cls=""):
    h = df_.to_html(index=index, border=0, classes=f"dt {cls}".strip(), na_rep="NaN", justify="left")
    h = re.sub(r' style="[^"]*"', "", h)
    return f'<div class="tw">{h}</div>'

TABLES = {
    "notes": table(snaps["notes"], index=False),
    "missing": table(snaps["missing"], index=False),
    "head5": table(snaps["head5"]),
    "summary": table(snaps["summary"]),
    "top5oop": table(snaps["top5oop"], index=False),
    "corr": table(snaps["corr"], cls="corr"),
    "states": table(snaps["states"]),
    "within": table(snaps["within"], index=False),
    "t10": table(snaps["t10"], index=False),
}

tpl = (TOOLS / "week04_template.html").read_text(encoding="utf-8")
tpl = tpl.replace("{{SCRIPT}}", (TOOLS / "week04_page.js").read_text(encoding="utf-8").rstrip())
CTRL = ('<div class="ctrl"><button class="b-play" type="button">▶ Play</button><button class="b-step" type="button">Step ›</button>'
        '<button class="b-replay" type="button">↺ Replay</button><button class="b-speed" type="button" aria-pressed="false">0.5× speed</button></div>')
def fill(m):
    kind, arg = m.group(1), m.group(2)
    if kind == "CTRL": return CTRL
    if kind == "CODE": return code_block(int(arg))
    if kind == "LINES": return lines_block(int(arg))
    if kind == "OUT": return out_block(int(arg))
    if kind == "OUTLINE":                     # one printed line, by step and line number "n.k"
        a, b = arg.split("."); return esc(outs[int(a)].split("\n")[int(b) - 1])
    if kind == "TABLE": return TABLES[arg]
    if kind == "ERR": return esc(ERR[arg])
    if kind == "IMG":
        uri, w, h = IMGS[arg]; return f'src="{uri}" width="{w}" height="{h}"'
    if kind == "DATA": return json.dumps(D, separators=(",", ":"))
    raise KeyError(kind)
page = re.sub(r"\{\{([A-Z]+):?([^}]*)\}\}", fill, tpl)
OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
OUT_HTML.write_text(page, encoding="utf-8")
print("Wrote", OUT_HTML, f"{OUT_HTML.stat().st_size/1024/1024:.2f} MB")

# ---------------------------------------------------------------- 6. checks
js = re.findall(r"<script>(.*?)</script>", page, flags=re.S)
(RUN / "page.js").write_text(js[-1], encoding="utf-8")
(RUN / "full_output.txt").write_text(full_out, encoding="utf-8")
(RUN / "errors.json").write_text(json.dumps(ERR, indent=1), encoding="utf-8")
print("JS for esprima:", RUN / "page.js")
