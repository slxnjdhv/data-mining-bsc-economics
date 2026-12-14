# Build helper for web/walkthroughs/week03_clean_survey_walkthrough.html
#
# What it does
#   1. Copies the Week 3 Lab L1 code and data to a temporary folder (so the lab's own
#      outputs/ folder is never touched) and runs the lab script cell by cell ("# %%").
#   2. Captures every printed output of every step (DataFrames as HTML tables) and the
#      small real data slices used by the animations, plus real error messages for the
#      "Common mistake" boxes.
#   3. Checks the captured output against a normal run of the whole script.
#   4. Writes all of this as JSON into the page between /*D>*/ and /*<D*/, and puts the
#      chart PNGs into <img data-img="..."> tags as data: URIs. Safe to rerun.
#
# Run with the Book venv (needs pandas, numpy, matplotlib):
#   d:\LEctures\Book\.venv\Scripts\python.exe web\walkthroughs\tools\build_week03_walkthrough.py

import base64, builtins, contextlib, io, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
LAB = REPO / "labs" / "week03" / "l1_cleaning_household_survey"
HTML = REPO / "web" / "walkthroughs" / "week03_clean_survey_walkthrough.html"

# number of code lines in each step cell (line-by-line notes in the page refer to these)
EXPECTED_LINES = {1: 22, 2: 4, 3: 8, 4: 5, 5: 28, 6: 13, 7: 4, 8: 5, 9: 5, 10: 26, 11: 31, 12: 10, 13: 18, 14: 21}


def fmt(v):
    if v is None:
        return "NaN"
    if isinstance(v, float) and math.isnan(v):
        return "NaN"
    try:
        if pd.isna(v):
            return "NaT" if isinstance(v, type(pd.NaT)) else "NaN"
    except (TypeError, ValueError):
        pass
    if isinstance(v, pd.Timestamp):
        return str(v.date())
    if isinstance(v, (np.integer,)):
        return str(int(v))
    if isinstance(v, (np.floating,)):
        return str(float(v))
    return str(v)


def rows_of(df, idx, cols):
    return [{"i": int(i), "v": [fmt(df.at[i, c]) for c in cols]} for i in idx]


# ---------------------------------------------------------------- output capture
class Cap:
    def __init__(self):
        self.blocks, self.cur, self.raw = [], [], []

    def write(self, s):
        self.cur.append(s)
        self.raw.append(s)
        return len(s)

    def flush(self):
        pass

    def flush_text(self):
        t = "".join(self.cur)
        self.cur = []
        t = t.strip("\n")
        if t:
            self.blocks.append({"t": "text", "v": t})

    def table(self, html, text):
        self.flush_text()
        self.blocks.append({"t": "table", "v": html})
        self.raw.append(text + "\n")

    def take(self):
        self.flush_text()
        b, self.blocks = self.blocks, []
        return b


CAP = Cap()
REC = {}
_df_ts, _s_ts = pd.DataFrame.to_string, pd.Series.to_string


def _clean_html(h):
    h = re.sub(r'\s*class="[^"]*"', "", h)
    h = re.sub(r'\s*style="[^"]*"', "", h)
    h = h.replace(' border="0"', "").replace(' border="1"', "")
    return h


def df_ts(self, *a, **k):
    s = _df_ts(self, *a, **k)
    REC[s] = _clean_html(self.to_html(index=k.get("index", True), border=0, na_rep="NaN"))
    return s


def s_ts(self, *a, **k):
    s = _s_ts(self, *a, **k)
    fr = self.to_frame(name=self.name if self.name is not None else "")
    REC[s] = _clean_html(fr.to_html(border=0, na_rep="NaN"))
    return s


pd.DataFrame.to_string = df_ts
pd.Series.to_string = s_ts


def myprint(*args, sep=" ", end="\n", file=None, flush=False):
    if file is not None and file is not CAP:
        return builtins.print(*args, sep=sep, end=end, file=file)
    if len(args) == 1 and isinstance(args[0], str) and args[0] in REC:
        CAP.table(REC.pop(args[0]), args[0])
        return
    builtins.print(*args, sep=sep, end=end, file=CAP)


def err(fn):
    try:
        r = fn()
        return {"ok": True, "v": fmt(r) if not isinstance(r, (list, dict)) else r}
    except Exception as e:  # noqa: BLE001 - we want the message
        msg = str(e)
        return {"ok": False, "v": f"{type(e).__name__}: {msg}"}


def main():
    tmp = Path(tempfile.mkdtemp(prefix="w03walk_"))
    for sub in ("code", "data"):
        shutil.copytree(LAB / sub, tmp / sub)
    script = tmp / "code" / "lab_l1_clean_survey.py"
    src = script.read_text(encoding="utf-8")

    # split into cells
    parts = re.split(r"^# %% ", src, flags=re.M)
    cells = {}
    for p in parts[1:]:
        head, _, body = p.partition("\n")
        k = int(re.match(r"Step (\d+)", head).group(1))
        lines = body.split("\n")
        while lines and not lines[-1].strip():
            lines.pop()
        cells[k] = {"title": head.strip(), "lines": lines}
    for k, n in EXPECTED_LINES.items():
        assert len(cells[k]["lines"]) == n, (k, len(cells[k]["lines"]), n)

    ns = {"__file__": str(script), "__name__": "__lab__", "print": myprint}
    D = {"code": {}, "out": {}, "anim": {}, "err": {}}
    snap = {}
    os.chdir(tmp / "code")
    for k in sorted(cells):
        code = "\n".join(cells[k]["lines"]) + "\n"
        D["code"][k] = cells[k]["lines"]
        if "df" in ns:
            snap[k] = ns["df"].copy()           # df as it was before step k
        with contextlib.redirect_stdout(CAP):
            exec(compile(code, f"step{k}", "exec"), ns)
        D["out"][k] = CAP.take()
        if k == 2:
            snap["raw"] = ns["raw"].copy()

    full = "".join(CAP.raw)
    # compare with a normal run of the whole script (different temp copy)
    tmp2 = Path(tempfile.mkdtemp(prefix="w03walk2_"))
    for sub in ("code", "data"):
        shutil.copytree(LAB / sub, tmp2 / sub)
    res = subprocess.run([sys.executable, str(tmp2 / "code" / "lab_l1_clean_survey.py")],
                         capture_output=True, text=True, cwd=str(tmp2 / "code"))
    assert res.returncode == 0, res.stderr
    a = [l.rstrip() for l in full.strip().split("\n") if not l.startswith("Saved:")]
    b = [l.rstrip() for l in res.stdout.strip().split("\n") if not l.startswith("Saved:")]
    assert a == b, "captured output differs from a normal run"
    print("Captured output matches a normal run:", len(b), "lines")

    raw, df = snap["raw"], ns["df"]
    log = ns["log"]
    D["log"] = log
    D["version"] = D["out"][1][0]["v"]

    # ------------------------------------------------ hero: messy -> clean
    rawdup = raw.duplicated()
    j = int(np.flatnonzero(rawdup.values)[0])
    dup_id = raw.at[j, "hh_id"]
    i0 = int(raw.index[(raw["hh_id"] == dup_id)][0])
    blank_rows = raw.index[raw["monthly_cons_rs"].isna() & ~raw.duplicated("hh_id", keep=False)]
    nb = int(blank_rows[0])
    pick = [0, 1, 3, nb, i0, j]
    hcols = ["hh_id", "state", "monthly_cons_rs", "land_acres"]
    clean_by_id = df.set_index("hh_id")
    hero = []
    for r in pick:
        before = [fmt(raw.at[r, c]) for c in hcols]
        hid = raw.at[r, "hh_id"]
        after = [hid] + [fmt(clean_by_id.at[hid, c]) for c in hcols[1:]]
        hero.append({"i": r, "b": before, "a": after, "dup": bool(rawdup.iloc[r]),
                     "imp": int(clean_by_id.at[hid, "cons_imputed"])})
    D["anim"]["hero"] = {"cols": hcols, "rows": hero}

    # ------------------------------------------------ step 2: csv text -> table
    lines = (LAB / "data" / "household_survey_messy.csv").read_text(encoding="utf-8").split("\n")[:6]
    D["anim"][2] = {"csv": lines, "cols": list(raw.columns), "rows": rows_of(raw, range(5), list(raw.columns)),
                    "shape": list(raw.shape)}

    # ------------------------------------------------ step 3: problems in the first rows
    c3 = ["hh_id", "state", "hh_size", "monthly_cons_rs", "head_age", "land_acres"]
    D["anim"][3] = {"cols": c3, "types": [str(raw[c].dtype) for c in c3], "rows": rows_of(raw, range(6), c3),
                    "nstates": int(raw["state"].nunique())}

    # ------------------------------------------------ step 4: exact duplicates
    s4 = snap[4]
    d4 = s4.duplicated()
    jj = int(np.flatnonzero(d4.values)[0])
    first = int(s4.index[(s4["hh_id"] == s4.at[jj, "hh_id"])][0])
    idx4 = sorted({first, first + 1, first + 2, jj, jj + 1})
    dd = s4.drop_duplicates()
    newpos = {int(old): k for k, old in enumerate(dd.index)}
    c4 = ["hh_id", "state", "sector", "hh_size", "monthly_cons_rs"]
    D["anim"][4] = {"cols": c4, "rows": rows_of(s4, idx4, c4), "dup": [bool(d4.at[i]) for i in idx4],
                    "new": [newpos.get(i) for i in idx4], "n": int(d4.sum()), "before": len(s4), "after": len(dd)}

    # ------------------------------------------------ step 5: labels
    s5 = snap[5]
    want = ["Bihar ", "bihar", "MAHARASHTRA", "Maharastra", "UP", "Kerela"]
    idx5 = [int(s5.index[s5["state"] == w][0]) for w in want]
    st = s5.loc[idx5, "state"]
    t1 = st.str.strip()
    t2 = t1.str.title()
    t3 = t2.replace(ns["STATE_FIX"])
    pair = s5[s5["hh_id"] == "HH1008"]
    D["anim"][5] = {"rows": [{"i": i, "id": s5.at[i, "hh_id"], "s": [st[i], t1[i], t2[i], t3[i]]} for i in idx5],
                    "pair": [{"i": int(i), "id": "HH1008", "s": pair.at[i, "state"],
                              "t": fmt(pd.Series([pair.at[i, "state"]]).str.strip().str.title().replace(ns["STATE_FIX"])[0])}
                             for i in pair.index],
                    "pair_rest": [fmt(pair.iloc[0][c]) for c in ["district", "sector", "hh_size", "monthly_cons_rs"]],
                    "sector_raw": sorted(s5["sector"].unique().tolist()),
                    "edu_raw": sorted(s5["head_education"].dropna().unique().tolist()),
                    "nstate_raw": int(raw["state"].nunique())}

    # ------------------------------------------------ step 6: numbers stored as text
    s6 = snap[6]
    cons = s6["monthly_cons_rs"]
    num = pd.to_numeric(cons, errors="coerce")
    txt = cons[num.isna() & cons.notna()]
    comma = [int(i) for i in txt.index if "," in txt[i]][:2]
    rs = [int(i) for i in txt.index if "Rs" in txt[i]][:2]
    idx6 = sorted(comma + rs)
    a = cons.loc[idx6].astype("string")
    b1 = a.str.replace("Rs", "", regex=False)
    b2 = b1.str.replace(",", "", regex=False)
    b3 = b2.str.strip()
    after6 = snap[7]
    D["anim"][6] = {"rows": [{"i": i, "id": s6.at[i, "hh_id"], "s": [a[i], b1[i], b2[i], b3[i], fmt(after6.at[i, "monthly_cons_rs"])]} for i in idx6],
                    "words": [{"i": int(i), "id": s6.at[i, "hh_id"], "s": s6.at[i, "hh_size"], "t": fmt(after6.at[i, "hh_size"])}
                              for i in s6.index[s6["hh_size"].astype("string").str.lower().isin(["five", "six"])]],
                    "ntext": int(len(txt)), "ncomma": int(sum("," in v for v in txt)), "nrs": int(sum("Rs" in v for v in txt))}

    # ------------------------------------------------ step 7: codes
    s7, a7 = snap[7], snap[8]
    c7 = ["hh_id", "monthly_cons_rs", "head_age", "land_acres"]
    idx7 = []
    for col, code in [("monthly_cons_rs", -99), ("monthly_cons_rs", 9999), ("head_age", -99), ("head_age", 9999), ("land_acres", 9999), ("land_acres", -99)]:
        hit = s7.index[s7[col] == code]
        if len(hit) and int(hit[0]) not in idx7:
            idx7.append(int(hit[0]))
    idx7 = sorted(idx7[:5] + [0])
    D["anim"][7] = {"cols": c7, "rows": rows_of(s7, idx7, c7), "after": [[fmt(a7.at[i, c]) for c in c7] for i in idx7]}

    # ------------------------------------------------ step 8: units
    s8, a8 = snap[8], snap[9]
    th = s8.index[s8["monthly_cons_rs"] < 500]
    idx8 = sorted([int(i) for i in th[:4]] + [0])
    c8 = ["hh_id", "sector", "hh_size", "monthly_cons_rs"]
    D["anim"][8] = {"cols": c8, "rows": rows_of(s8, idx8, c8), "after": [fmt(a8.at[i, "monthly_cons_rs"]) for i in idx8],
                    "flag": [bool(s8.at[i, "monthly_cons_rs"] < 500) for i in idx8],
                    "min_genuine": fmt(s8.loc[s8["monthly_cons_rs"] >= 500, "monthly_cons_rs"].min()),
                    "max_thousand": fmt(s8.loc[s8["monthly_cons_rs"] < 500, "monthly_cons_rs"].max())}

    # ------------------------------------------------ step 9: impossible ages
    s9, a9 = snap[9], snap[10]
    bad = s9.index[(s9["head_age"] < 15) | (s9["head_age"] > 100)]
    idx9 = sorted([int(i) for i in bad] + [0, 1])
    c9 = ["hh_id", "hh_size", "head_age"]
    D["anim"][9] = {"cols": c9, "rows": rows_of(s9, idx9, c9), "after": [fmt(a9.at[i, "head_age"]) for i in idx9],
                    "bad": [bool(i in set(bad)) for i in idx9]}

    # ------------------------------------------------ step 10: outliers (all MPCE values)
    mpce, z = ns["mpce"], ns["z"]
    s10 = snap[10]
    upper = float(ns["upper"]); log_upper = float(ns["log_upper"])
    pts = []
    for i in mpce.index:
        if pd.isna(mpce[i]):
            continue
        pts.append([round(float(mpce[i]), 1), int(mpce[i] > upper) + int(abs(z[i]) > 3), s10.at[i, "hh_id"]])
    zids = s10.loc[z.abs() > 3, "hh_id"].tolist()
    typo_ids = s10.loc[ns["typo"], "hh_id"].tolist()
    D["anim"][10] = {"pts": pts, "upper": round(upper, 1), "q1": round(float(ns["q1"]), 1), "q3": round(float(ns["q3"]), 1),
                     "log_fence_rs": round(float(np.exp(log_upper)), 1), "zids": zids, "typo": typo_ids,
                     "n_iqr": int((mpce > upper).sum()), "n_z": int((z.abs() > 3).sum()),
                     "n_log": int((ns["log_m"] > log_upper).sum()), "nmissing_mpce": int(mpce.isna().sum()),
                     "hh1048_in_iqr": bool("HH1048" in s10.loc[mpce > upper, "hh_id"].tolist())}

    # ------------------------------------------------ step 11: group-median imputation
    s11, a11 = snap[11], snap[12]
    m = s11["monthly_cons_rs"].isna()
    g = s11[m].groupby(["state", "sector"]).size().sort_values(ascending=False)
    gs, gsec = g.index[0]
    grp = s11[(s11["state"] == gs) & (s11["sector"] == gsec)]
    miss_i = [int(i) for i in grp.index[grp["monthly_cons_rs"].isna()]][:3]
    have_i = [int(i) for i in grp.index[grp["monthly_cons_rs"].notna()]][: 6 - len(miss_i)]
    idx11 = sorted(miss_i + have_i)
    c11 = ["hh_id", "state", "sector", "monthly_cons_rs"]
    gm = float(grp["monthly_cons_rs"].median())
    D["anim"][11] = {"cols": c11, "rows": rows_of(s11, idx11, c11), "after": [fmt(a11.at[i, "monthly_cons_rs"]) for i in idx11],
                     "flag": [int(a11.at[i, "cons_imputed"]) for i in idx11], "median": fmt(gm),
                     "group": [gs, gsec], "group_n": int(grp["monthly_cons_rs"].notna().sum()),
                     "group_missing": int(grp["monthly_cons_rs"].isna().sum())}

    # ------------------------------------------------ step 12: dates
    s12 = snap[12]
    iso, dmy, dmon = ns["iso"], ns["dmy"], ns["dmon"]
    k_iso = [int(i) for i in iso.index[iso.notna()]][:2]
    k_dmy = [int(i) for i in dmy.index[dmy.notna()]][:2]
    k_dmon = [int(i) for i in dmon.index[dmon.notna()]][:2]
    idx12 = sorted(k_iso + k_dmy + k_dmon)
    D["anim"][12] = {"rows": [{"i": i, "id": s12.at[i, "hh_id"], "s": s12.at[i, "survey_date"], "iso": fmt(iso[i]), "dmy": fmt(dmy[i]),
                                "dmon": fmt(dmon[i]), "t": fmt(snap[13].at[i, "survey_date"]), "m": snap[13].at[i, "survey_month"],
                                "q": int(snap[13].at[i, "survey_quarter"])} for i in idx12]}

    # ------------------------------------------------ step 13: features
    edus = ["Graduate+", "Illiterate", "Primary", "Secondary", "Not reported"]
    idx13 = [int(df.index[df["head_education"] == e][0]) for e in edus]
    dcols = [c for c in df.columns if c.startswith("edu_")]
    c13 = ["hh_id", "monthly_cons_rs", "hh_size", "mpce", "log_mpce", "mpce_quintile", "land_acres", "land_class",
           "sector", "urban", "head_education"] + dcols
    D["anim"][13] = {"cols": c13, "rows": rows_of(df, idx13, c13), "dcols": dcols}

    # ------------------------------------------------ step 14 / summary
    naive = pd.to_numeric(raw["monthly_cons_rs"], errors="coerce")
    orig = list(raw.columns)
    codes_before = int(sum(pd.to_numeric(raw[c], errors="coerce").isin([-99, 9999]).sum() for c in ["monthly_cons_rs", "head_age", "land_acres"]))
    codes_after = int(sum(df[c].isin([-99, 9999]).sum() for c in ["monthly_cons_rs", "head_age", "land_acres"]))
    D["summary"] = {
        "rows": [len(raw), len(df)],
        "blank": [int(raw.isna().sum().sum()), int(df[orig].isna().sum().sum())],
        "blank_after_cols": {c: int(v) for c, v in df[orig].isna().sum().items() if v},
        "usable_cons": [int(naive.count()), int(df["monthly_cons_rs"].count())],
        "codes": [codes_before, codes_after],
        "states": [int(raw["state"].nunique()), int(df["state"].nunique())],
        "sd": [round(float(naive.std())), round(float(df["monthly_cons_rs"].std()))],
        "mean": [round(float(naive.mean())), round(float(df["monthly_cons_rs"].mean()))],
        "max": [round(float(naive.max())), round(float(df["monthly_cons_rs"].max()))],
        "ncols": [raw.shape[1], df.shape[1]],
        "imputed": int(df["cons_imputed"].sum()),
        "iqr": D["anim"][10]["n_iqr"], "z": D["anim"][10]["n_z"], "fixed": len(D["anim"][10]["typo"]),
        "loglen": len(log),
    }

    # ------------------------------------------------ real error messages / mistakes
    E = D["err"]
    E[1] = err(lambda: exec("df = pd.read_csv('household_survey_messy.csv')", {}))
    E[2] = err(lambda: pd.read_csv("household_survey_messy.csv"))          # run from the code folder, not data
    E[3] = err(lambda: raw["State"])
    t = raw.copy(); t.drop_duplicates()
    E[4] = {"ok": True, "v": len(t)}
    E[5] = err(lambda: snap[5]["head_age"].str.strip())
    E[6] = err(lambda: pd.to_numeric(snap[6]["monthly_cons_rs"]))
    t = snap[7].copy(); t["monthly_cons_rs"].replace([-99, 9999], np.nan)
    E[7] = {"ok": True, "v": int(t["monthly_cons_rs"].isin([-99, 9999]).sum())}
    t = snap[7]
    E[8] = {"ok": True, "v": int((t["monthly_cons_rs"] < 500).sum()), "codes_below": int((t["monthly_cons_rs"] == -99).sum()),
            "times": fmt(-99 * 1000)}
    E[9] = err(lambda: (snap[9]["head_age"] < 15) or (snap[9]["head_age"] > 100))
    E[10] = {"ok": True, "v": D["anim"][10]["n_iqr"], "has1048": D["anim"][10]["hh1048_in_iqr"]}
    t = snap[11].copy(); c2 = t["monthly_cons_rs"].fillna(0); flag2 = c2.isna().astype(int)
    E[11] = {"ok": True, "v": int(flag2.sum())}
    E[12] = err(lambda: pd.to_datetime(snap[12]["survey_date"]))
    t = df.copy()
    t = pd.concat([t, pd.get_dummies(t["head_education"], prefix="edu", drop_first=True, dtype=int)], axis=1)
    E[13] = {"ok": True, "v": int(t.columns.duplicated().sum()), "ncols": t.shape[1]}
    p = tmp / "noindex.csv"; df.head(3).to_csv(p); back = pd.read_csv(p)
    E[14] = {"ok": True, "v": back.columns[0]}

    # ------------------------------------------------ images
    imgs = {}
    for name in ["outliers_box", "imputation_compare", "before_after_hist"]:
        imgs[name] = "data:image/png;base64," + base64.b64encode((tmp / "outputs" / f"{name}.png").read_bytes()).decode()

    # ------------------------------------------------ write into the page
    html = HTML.read_text(encoding="utf-8")
    js = json.dumps(D, ensure_ascii=True, default=fmt).replace("</", "<\\/")
    html, n = re.subn(r"/\*D>\*/.*?/\*<D\*/", lambda _m: "/*D>*/" + js + "/*<D*/", html, flags=re.S)
    assert n == 1, "data marker not found"
    for name, uri in imgs.items():
        html, n = re.subn(r'(<img data-img="' + name + r'"[^>]*?src=")[^"]*(")', lambda m_: m_.group(1) + uri + m_.group(2), html)
        assert n >= 1, name
    HTML.write_text(html, encoding="utf-8", newline="\n")
    (tmp / "run_stdout.txt").write_text(full, encoding="utf-8")
    print("Wrote", HTML, f"{HTML.stat().st_size:,} bytes")
    print("Full captured output:", tmp / "run_stdout.txt")
    print(json.dumps({k: D["err"][k] for k in D["err"]}, indent=1, default=str)[:4000])
    print(json.dumps(D["summary"], default=str))
    for k in [4, 5, 6, 7, 8, 9, 11, 12]:
        print(k, json.dumps(D["anim"][k], default=str)[:900])
    print("hero", json.dumps(D["anim"]["hero"], default=str))
    print(13, json.dumps(D["anim"][13], default=str)[:1500])
    print(10, {k: v for k, v in D["anim"][10].items() if k != "pts"}, len(D["anim"][10]["pts"]))


if __name__ == "__main__":
    main()
