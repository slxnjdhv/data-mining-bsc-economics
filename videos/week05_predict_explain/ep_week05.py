"""Week 5 explainer: "Predict or Explain?" (Signal theme, shared toolkit in d:/LEctures/Videos/common).

Build from this folder:
    d:/LEctures/Videos/.venv/Scripts/python d:/LEctures/Videos/common/build.py --preview
Numbers: notes/week05_notes.md and labs/week05/web_sims.json (real lab runs and seeded simulations).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "d:/LEctures/Videos/common")
from signal_theme import *  # noqa: E402,F403

REPO = Path(__file__).resolve().parents[2]
POLY = json.loads((REPO / "labs" / "week05" / "web_sims.json").read_text(encoding="utf-8"))["poly"]


def heading(text, color=KEY):
    h = T(text, 40, color, True).to_edge(UP, buff=0.5)
    line = Line(h.get_corner(DL), h.get_corner(DR), color=color, stroke_width=4).shift(DOWN * 0.15)
    return VGroup(h, line)


def card(lines, color=DATA, width=None, size=30, title=None):
    rows = VGroup(*[T(s, size, TEXT) if isinstance(s, str) else s for s in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    if title:
        rows = VGroup(T(title, size + 4, color, True), rows).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
    w = width or rows.width + 0.8
    box = RoundedRectangle(corner_radius=0.18, width=w, height=rows.height + 0.7, stroke_color=color, stroke_width=3,
                           fill_color=PANEL, fill_opacity=1)
    rows.move_to(box)
    return VGroup(box, rows)


def table(rows, widths, size=28, header_color=DATA, row_h=0.62):
    """rows[0] is the header. Returns VGroup of row VGroups; each row VGroup holds cell VGroups (rect, text)."""
    out = VGroup()
    for r, row in enumerate(rows):
        cells = VGroup()
        x = 0
        for c, (val, w) in enumerate(zip(row, widths)):
            rect = Rectangle(width=w, height=row_h, stroke_color=INACTIVE, stroke_width=1.5,
                             fill_color=PANEL if r else BG, fill_opacity=1)
            rect.move_to([x + w / 2, -r * row_h, 0])
            txt = T(str(val), size, header_color if r == 0 else TEXT, bold=(r == 0))
            if txt.width > w - 0.2:
                txt.scale_to_fit_width(w - 0.2)
            txt.move_to(rect)
            cells.add(VGroup(rect, txt))
            x += w
        out.add(cells)
    return out.move_to(ORIGIN)


def bhat(size, color):
    """β with a drawn hat (the combining circumflex renders badly in Segoe UI)."""
    b = T("β", size, color, True)
    w = b.width * 0.6
    top = b.get_top() + UP * (0.04 + size * 0.0008)
    hat = VMobject(stroke_color=color, stroke_width=max(3, size * 0.06)).set_points_as_corners(
        [top + LEFT * w / 2, top + UP * w * 0.32, top + RIGHT * w / 2])
    return VGroup(b, hat)


class Week05(TimedScene):
    TIMINGS = load_timings(__file__)

    def hold_until(self, target, seg=""):
        # Measure from the frames actually rendered (renderer.time), not a running sum of requested
        # durations: whole-frame rounding otherwise lets the picture drift ~2 s ahead of the voice.
        now = self.renderer.time
        gap = target - now
        if gap > 0.5 / self.FPS:
            self.wait(gap)
        elif gap < -0.35:
            self.overruns.append((seg, round(-gap, 2)))
        self.clock = self.renderer.time

    def construct(self):
        self.intro()
        self.vocab()
        self.two_jobs()
        self.coefficients()
        self.errors()
        self.overfitting()
        self.tree()
        self.ending()
        self.wait(0.6)  # short end hold

    # ------------------------------------------------------------------ hook
    def intro(self):
        eq = T("y = β₀ + β₁x + ε", 64, TEXT, True).shift(UP * 1.2)
        tag = T("Week 5 · Data Mining for B.Sc. Economics", 28, MUTED).to_edge(UP, buff=0.5)
        left = card(["Explain:", "does x change y?"], ECON, width=5.2, size=32).shift(LEFT * 3.2 + DOWN * 1.4)
        right = card(["Predict:", "what is y for a new case?"], MODEL, width=5.2, size=32).shift(RIGHT * 3.2 + DOWN * 1.4)
        a1 = Arrow(eq.get_bottom(), left.get_top(), color=ECON, buff=0.2)
        a2 = Arrow(eq.get_bottom(), right.get_top(), color=MODEL, buff=0.2)
        self.beat("s01_hook", [
            ("play", [FadeIn(tag), FadeIn(eq, shift=UP * 0.2)], 0.4),
            ("frac", 0.35), ("play", [GrowArrow(a1), FadeIn(left)], 0.5),
            ("frac", 0.55), ("play", [GrowArrow(a2), FadeIn(right)], 0.5),
            ("frac", 0.85), ("play", [Indicate(eq[0:], color=WARN)], 0.8),
        ])
        items = ["1  The words of prediction", "2  Predicting versus explaining", "3  Measuring error honestly",
                 "4  Overfitting", "5  How a decision tree chooses"]
        lst = VGroup(*[T(s, 34, TEXT) for s in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.32).shift(DOWN * 0.4)
        h = heading("In this video")
        steps = [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h)], 0.3)]
        for i, it in enumerate(lst):
            steps += [("frac", 0.2 + 0.15 * i), ("play", [FadeIn(it, shift=RIGHT * 0.2)], 0.3)]
        self.beat("s02_promise", steps)

    # ------------------------------------------------------------------ vocabulary
    def vocab(self):
        h = heading("The words of prediction", DATA)
        bank = card(["A bank: will this new", "applicant default?"], ECON, size=34)
        self.beat("s03_vocab_intro", [("play", [FadeOut(*self.mobjects)], 0.3),
                                      ("play", [FadeIn(h), FadeIn(bank, shift=UP * 0.2)], 0.4)])
        rows = [["income", "EMIs %", "age", "loan", "defaulted?"],
                ["32,000", "48", "29", "2.0 L", "1"],
                ["58,000", "22", "41", "5.0 L", "0"],
                ["21,000", "61", "25", "1.5 L", "1"],
                ["75,000", "30", "36", "8.0 L", "0"]]
        tb = table(rows, [2.1, 1.7, 1.3, 1.6, 2.3], size=28).shift(UP * 0.1)
        ycol = VGroup(*[r[4] for r in tb])
        xcols = VGroup(*[VGroup(*r[0:4]) for r in tb])
        ybox = SurroundingRectangle(ycol, color=KEY, buff=0.06, stroke_width=5)
        xbox = SurroundingRectangle(xcols, color=DATA, buff=0.06, stroke_width=5)
        ylbl = T("Target  y", 32, KEY, True).next_to(ybox, DOWN, buff=0.3)
        yeco = T("(dependent variable)", 26, MUTED).next_to(ylbl, DOWN, buff=0.1)
        xlbl = T("Features  X", 32, DATA, True).next_to(xbox, DOWN, buff=0.3)
        xeco = T("(explanatory variables)", 26, MUTED).next_to(xlbl, DOWN, buff=0.1)
        note = T("illustrative rows", 26, MUTED).next_to(tb, UP, buff=0.25).align_to(tb, RIGHT)
        self.beat("s04_target", [("play", [FadeOut(bank)], 0.2), ("play", [FadeIn(tb), FadeIn(note)], 0.4),
                                 ("frac", 0.2), ("play", [Create(ybox), FadeIn(ylbl)], 0.5),
                                 ("frac", 0.65), ("play", [FadeIn(yeco)], 0.3)])
        self.beat("s05_features", [("frac", 0.15), ("play", [Create(xbox), FadeIn(xlbl)], 0.5),
                                   ("frac", 0.7), ("play", [FadeIn(xeco)], 0.3)])

        # train / test split
        dots = VGroup(*[Square(0.32, stroke_width=0, fill_opacity=1, fill_color=DATA) for _ in range(40)]
                      ).arrange_in_grid(rows=4, cols=10, buff=0.12).shift(UP * 0.2)
        test_idx = [3, 8, 14, 17, 22, 27, 31, 36, 39, 10]
        tr_lbl = T("Training data: the model learns here", 30, DATA, True).next_to(dots, DOWN, buff=0.5)
        te_lbl = T("Test data: kept aside, used once to check", 30, KEY, True).next_to(tr_lbl, DOWN, buff=0.25)
        self.beat("s06_train_test", [
            ("play", [FadeOut(tb, ybox, xbox, ylbl, xlbl, yeco, xeco, note)], 0.3),
            ("play", [FadeIn(dots, lag_ratio=0.02)], 0.8), ("play", [FadeIn(tr_lbl)], 0.3),
            ("frac", 0.5), ("play", [*[dots[i].animate.set_fill(KEY) for i in test_idx], FadeIn(te_lbl)], 0.6),
        ])
        reg = card(["Number  →  regression", "% of children stunted", "yield in t/ha"], MODEL, width=5.6, size=30,
                   title=None).shift(LEFT * 3.2 + DOWN * 0.3)
        cls = card(["Category  →  classification", "default / no default", "bankrupt / not"], ECON, width=5.6, size=30
                   ).shift(RIGHT * 3.2 + DOWN * 0.3)
        q = T("The type of target decides the task", 34, KEY, True).shift(UP * 2.0)
        self.beat("s07_task_type", [("play", [FadeOut(dots, tr_lbl, te_lbl)], 0.3), ("play", [FadeIn(q)], 0.3),
                                    ("frac", 0.3), ("play", [FadeIn(reg, shift=UP * 0.2)], 0.4),
                                    ("frac", 0.65), ("play", [FadeIn(cls, shift=UP * 0.2)], 0.4)])
        # leakage timeline
        line = Line(LEFT * 5.5, RIGHT * 5.5, color=MUTED, stroke_width=4).shift(DOWN * 0.2)
        app = Dot(LEFT * 1.5 + DOWN * 0.2, radius=0.14, color=KEY)
        app_l = T("applicant walks in", 28, KEY).next_to(app, UP, buff=0.3)
        now = T("moment of prediction", 26, MUTED).next_to(app, DOWN, buff=0.3)
        ok = T("known: income, EMIs, age", 28, MODEL).move_to(LEFT * 4.0 + DOWN * 1.6)
        bad = T("missed EMIs after the loan", 28, WARN).move_to(UP * 1.0).to_edge(RIGHT, buff=0.7)
        cross = Cross(bad, stroke_color=WARN, stroke_width=5)
        leak = T("Using future information = leakage", 36, WARN, True).shift(DOWN * 2.8)
        self.beat("s08_leakage", [
            ("play", [FadeOut(reg, cls, q)], 0.3),
            ("play", [Create(line), FadeIn(app), FadeIn(app_l), FadeIn(now)], 0.5),
            ("frac", 0.12), ("play", [FadeIn(ok)], 0.3),
            ("frac", 0.3), ("play", [FadeIn(bad)], 0.3),
            ("frac", 0.55), ("play", [Create(cross)], 0.4),
            ("frac", 0.8), ("play", [FadeIn(leak, shift=UP * 0.2)], 0.35),
        ])

    # ------------------------------------------------------------------ y-hat vs beta-hat
    def two_jobs(self):
        h = heading("Two jobs for the same regression")
        yh = T("ŷ", 120, MODEL, True).shift(LEFT * 3.2 + UP * 0.3)
        bh = bhat(120, ECON).shift(RIGHT * 3.2 + UP * 0.3)
        yl = T("machine learning is good at", 28, MUTED).next_to(yh, DOWN, buff=0.4)
        bl = T("applied econometrics is about", 28, MUTED).next_to(bh, DOWN, buff=0.4)
        cite = T("Mullainathan and Spiess (2017)", 26, MUTED).to_edge(DOWN, buff=0.6)
        self.beat("s09_two_jobs", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h), FadeIn(cite)], 0.3),
                                   ("frac", 0.45), ("play", [FadeIn(yh), FadeIn(yl)], 0.4),
                                   ("frac", 0.72), ("play", [FadeIn(bh), FadeIn(bl)], 0.4)])
        ycard = card(["What will y be for a new case?", "• Which applicants will default?",
                      "• Wheat yield in each district?", "Judged by: error on new data"],
                     MODEL, width=6.2, size=28, title="ŷ: prediction").shift(LEFT * 3.3 + DOWN * 0.4)
        bcard = card(["What if we changed x?", "• Does microcredit raise profits?",
                      "• Does a subsidy raise yields?", "Judged by: is it the causal effect?"],
                     ECON, width=6.2, size=28, title="β-hat: causal effect").shift(RIGHT * 3.3 + DOWN * 0.4)
        self.beat("s10_yhat", [("play", [FadeOut(yh, bh, yl, bl, cite)], 0.3),
                               ("play", [FadeIn(ycard[0]), FadeIn(ycard[1][0]), FadeIn(ycard[1][1][0])], 0.4),
                               ("frac", 0.35), ("play", [FadeIn(ycard[1][1][1])], 0.3),
                               ("frac", 0.6), ("play", [FadeIn(ycard[1][1][2])], 0.3),
                               ("frac", 0.82), ("play", [FadeIn(ycard[1][1][3])], 0.3)])
        design = T("needs a research design: randomisation, a natural experiment", 28, KEY).to_edge(DOWN, buff=0.45)
        self.beat("s11_betahat", [("play", [FadeIn(bcard[0]), FadeIn(bcard[1][0]), FadeIn(bcard[1][1][0])], 0.4),
                                  ("frac", 0.3), ("play", [FadeIn(bcard[1][1][1])], 0.3),
                                  ("frac", 0.45), ("play", [FadeIn(bcard[1][1][2])], 0.3),
                                  ("frac", 0.65), ("play", [FadeIn(bcard[1][1][3])], 0.3),
                                  ("frac", 0.82), ("play", [FadeIn(design)], 0.3)])
        q1 = T("Which unsurveyed districts probably have", 36, TEXT).shift(UP * 1.2)
        q2 = T("the most stunted children?", 36, TEXT).next_to(q1, DOWN, buff=0.2)
        opts = VGroup(T("ŷ ?", 70, MODEL, True), VGroup(bhat(70, ECON), T("?", 70, ECON, True)).arrange(RIGHT, buff=0.15)).arrange(RIGHT, buff=2.5).shift(DOWN * 1.2)
        pause = T("Pause and decide", 30, KEY).to_edge(DOWN, buff=0.6)
        self.beat("s12_quiz", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(q1), FadeIn(q2)], 0.4),
                               ("frac", 0.6), ("play", [FadeIn(opts)], 0.4), ("frac", 0.9), ("play", [FadeIn(pause)], 0.3)])
        tick = SurroundingRectangle(opts[0], color=MODEL, buff=0.25, stroke_width=6)
        q3 = T("Would more schooling for women reduce stunting?", 32, TEXT).shift(DOWN * 2.5)
        tick2 = T("→ β-hat", 32, ECON, True).next_to(q3, RIGHT, buff=0.3)
        self.beat("s13_quiz_answer", [("play", [FadeOut(pause), Create(tick), opts[1].animate.set_color(INACTIVE)], 0.5),
                                      ("frac", 0.5), ("play", [FadeIn(q3)], 0.35),
                                      ("frac", 0.75), ("play", [FadeIn(tick2)], 0.3)])

    # ------------------------------------------------------------------ coefficients
    def coefficients(self):
        h = heading("Good predictions, meaningless coefficients", WARN)
        sub = T("Tuesday lab: same OLS refitted on 20 random samples of 341 districts", 28, MUTED).next_to(h, DOWN, buff=0.35)
        rows = [["feature", "smallest β", "largest β", "sign flips?"],
                ["women's schooling", "-0.108", "-0.037", "no"],
                ["sanitation", "-0.080", "-0.003", "no"],
                ["clean fuel", "-0.023", "+0.016", "YES"],
                ["electricity", "-0.262", "+0.198", "YES"],
                ["low BMI (women)", "0.356", "0.501", "no"]]
        tb = table(rows, [3.8, 2.3, 2.3, 2.3], size=28).shift(DOWN * 0.6)
        self.beat("s14_coef_intro", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h)], 0.3),
                                     ("frac", 0.55), ("play", [FadeIn(sub)], 0.3),
                                     ("frac", 0.7), ("play", [FadeIn(tb, lag_ratio=0.05)], 0.8)])
        el, cf = tb[4], tb[3]
        self.beat("s15_coef_flip", [("frac", 0.1), ("play", [el[0][0].animate.set_stroke(KEY, 4)], 0.3),
                                    ("frac", 0.25), ("play", [el[1][1].animate.set_color(WARN)], 0.3),
                                    ("frac", 0.5), ("play", [el[2][1].animate.set_color(MODEL)], 0.3),
                                    ("frac", 0.7), ("play", [el[3][1].animate.set_color(WARN)], 0.3),
                                    ("frac", 0.88), ("play", [cf[3][1].animate.set_color(WARN)], 0.3)])
        why = card(["Richer districts have more of everything.", "The data cannot say which gets the credit.",
                    "Test RMSE stayed between 4.94 and 7.23 pp."], KEY, size=28).shift(DOWN * 1.2)
        rule = T("Never read prediction coefficients as effects", 34, WARN, True).to_edge(DOWN, buff=0.4)
        self.beat("s16_coef_why", [("play", [FadeOut(tb, sub)], 0.3),
                                   ("play", [FadeIn(why[0]), FadeIn(why[1][0])], 0.4),
                                   ("frac", 0.25), ("play", [FadeIn(why[1][1])], 0.3),
                                   ("frac", 0.5), ("play", [FadeIn(why[1][2])], 0.3),
                                   ("frac", 0.8), ("play", [FadeIn(rule, shift=UP * 0.2)], 0.35)])

        # RCT
        h2 = heading("Good causal estimate, poor predictor", ECON)
        hh = VGroup(*[Dot(radius=0.07, color=INACTIVE) for _ in range(200)]).arrange_in_grid(rows=10, cols=20, buff=0.13)
        hh.shift(UP * 0.4 + LEFT * 2.6)
        for i, d in enumerate(hh):
            if (i * 7919) % 2 == 0:
                d.set_color(MODEL)
        lab = VGroup(T("2,000 households (1 dot = 10)", 28, TEXT), T("green: offered microcredit at random", 28, MODEL),
                     T("true effect set at Rs 450 / month", 28, KEY)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        lab.next_to(hh, DOWN, buff=0.45).align_to(hh, LEFT)
        sim = T("simulated trial, not real data", 26, MUTED).to_corner(DR, buff=0.5)
        self.beat("s17_rct", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h2), FadeIn(sim)], 0.3),
                              ("frac", 0.25), ("play", [FadeIn(hh, lag_ratio=0.003), FadeIn(lab[0])], 0.7),
                              ("frac", 0.5), ("play", [FadeIn(lab[1])], 0.3),
                              ("frac", 0.75), ("play", [FadeIn(lab[2])], 0.3)])
        res = card(["β-hat = Rs 382.2", "standard error = Rs 135.2", "more than 2 × s.e.  ✓"], MODEL, size=30, width=5.8,
                   title="As a causal estimate").shift(LEFT * 3.1 + DOWN * 0.2)
        r2 = card(["R² = 0.004", "explains almost none of", "the variation in profits"], WARN, size=30, width=5.8,
                  title="As a predictor").shift(RIGHT * 3.1 + DOWN * 0.2)
        moral = T("R² is not a test of a causal estimate", 34, KEY, True).to_edge(DOWN, buff=1.1)
        self.beat("s18_rct_result", [("play", [FadeOut(lab, hh)], 0.4),
                                     ("play", [FadeIn(res)], 0.4),
                                     ("frac", 0.45), ("play", [FadeIn(r2)], 0.4),
                                     ("frac", 0.82), ("play", [FadeIn(moral)], 0.35)])

    # ------------------------------------------------------------------ errors
    def errors(self):
        h = heading("Judging a prediction model", MODEL)
        names = [["1  Split", "at random"], ["2  Fit", "on training"], ["3  Predict", "the test set"], ["4  Measure,", "beat a baseline"]]
        boxes = VGroup(*[card(n, MODEL, width=2.9, size=28) for n in names]).arrange(RIGHT, buff=0.35)
        arrows = VGroup(*[Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.05, color=MUTED,
                                stroke_width=4, max_tip_length_to_length_ratio=0.4) for i in range(3)])
        steps = [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h)], 0.3)]
        for i, f in enumerate([0.25, 0.45, 0.62, 0.78]):
            steps += [("frac", f), ("play", [FadeIn(boxes[i])] + ([GrowArrow(arrows[i - 1])] if i else []), 0.35)]
        self.beat("s19_recipe", steps)

        rows = [["district", "actual", "predicted", "error"], ["1", "30", "33", "-3"], ["2", "40", "36", "4"],
                ["3", "25", "27", "-2"], ["4", "45", "40", "5"]]
        tb = table(rows, [1.8, 1.6, 2.0, 1.6], size=30).to_edge(LEFT, buff=0.7).shift(DOWN * 0.3)
        formula = T("error = actual − predicted", 32, KEY, True).next_to(tb, UP, buff=0.4).align_to(tb, LEFT)
        errs = VGroup(*[tb[r][3][1] for r in range(1, 5)])
        for e in errs:
            e.set_opacity(0)
        self.beat("s20_error_example", [("play", [FadeOut(boxes, arrows)], 0.3),
                                        ("play", [FadeIn(formula), FadeIn(tb)], 0.4),
                                        ("frac", 0.25), ("play", [*[tb[r][1][1].animate.set_color(DATA) for r in range(1, 5)]], 0.3),
                                        ("frac", 0.5), ("play", [*[tb[r][2][1].animate.set_color(MODEL) for r in range(1, 5)]], 0.3),
                                        ("frac", 0.72), ("play", [errs.animate.set_opacity(1).set_color(WARN)], 0.4)])
        mae = VGroup(T("MAE", 36, KEY, True), T("(3 + 4 + 2 + 5) / 4", 32, TEXT), T("= 3.5 pp", 40, KEY, True)
                     ).arrange(DOWN, buff=0.25).shift(RIGHT * 3.9 + UP * 1.0)
        meaning = T("off by 3.5 points on average", 28, MUTED).next_to(mae, DOWN, buff=0.25)
        self.beat("s21_mae", [("frac", 0.05), ("play", [FadeIn(mae[0])], 0.3),
                              ("frac", 0.35), ("play", [FadeIn(mae[1])], 0.35),
                              ("frac", 0.6), ("play", [FadeIn(mae[2])], 0.35),
                              ("frac", 0.8), ("play", [FadeIn(meaning)], 0.3)])
        rmse = VGroup(T("RMSE", 36, ECON, True), T("√((9 + 16 + 4 + 25) / 4)", 30, TEXT),
                      T("= √13.5 = 3.67 pp", 36, ECON, True)).arrange(DOWN, buff=0.22)
        rmse.next_to(meaning, DOWN, buff=0.45)
        why = T("big misses count more", 28, MUTED).next_to(rmse, DOWN, buff=0.2)
        self.beat("s22_rmse", [("play", [FadeIn(rmse[0])], 0.3), ("frac", 0.2), ("play", [FadeIn(rmse[1])], 0.35),
                               ("frac", 0.5), ("play", [FadeIn(rmse[2])], 0.35),
                               ("frac", 0.8), ("play", [FadeIn(why), Indicate(tb[4][3][1], color=WARN)], 0.6)])

        # lab table with bars
        h2 = heading("The lab: 341 NFHS-5 districts, target = % stunted", DATA)
        split = T("255 training · 86 test districts", 28, MUTED).next_to(h2, DOWN, buff=0.3)
        models = [("Baseline: training mean", 8.01, 8.61, INACTIVE), ("Linear regression", 5.71, 5.97, MODEL),
                  ("Decision tree, depth 3", 5.60, 7.20, WARN)]
        scale = 0.62
        groups = VGroup()
        for i, (name, tr, te, col) in enumerate(models):
            y = 1.2 - i * 1.4
            nm = T(name, 30, TEXT).move_to([-4.0, y, 0])
            b1 = Rectangle(width=tr * scale, height=0.42, fill_color=DATA, fill_opacity=0.55, stroke_width=0)
            b1.move_to([-1.5 + tr * scale / 2, y + 0.26, 0])
            b2 = Rectangle(width=te * scale, height=0.42, fill_color=col if col != INACTIVE else MUTED, fill_opacity=1,
                           stroke_width=0)
            b2.move_to([-1.5 + te * scale / 2, y - 0.26, 0])
            t1 = T(f"train {tr:.2f}", 26, DATA).next_to(b1, RIGHT, buff=0.15)
            t2 = T(f"test {te:.2f}", 26, TEXT, True).next_to(b2, RIGHT, buff=0.15)
            groups.add(VGroup(nm, b1, t1, b2, t2))
        unit = T("RMSE in percentage points (lower is better)", 26, MUTED).to_edge(DOWN, buff=0.4)
        self.beat("s23_lab_table", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h2)], 0.3),
                                    ("frac", 0.3), ("play", [FadeIn(split), FadeIn(unit)], 0.3),
                                    ("frac", 0.55), ("play", [FadeIn(groups[0][0]), GrowFromEdge(groups[0][1], LEFT), FadeIn(groups[0][2])], 0.5),
                                    ("frac", 0.8), ("play", [GrowFromEdge(groups[0][3], LEFT), FadeIn(groups[0][4])], 0.5)])
        g = groups[1]
        self.beat("s24_lab_lr", [("play", [FadeIn(g[0]), GrowFromEdge(g[1], LEFT), FadeIn(g[2])], 0.5),
                                 ("frac", 0.3), ("play", [GrowFromEdge(g[3], LEFT), FadeIn(g[4])], 0.5)])
        g = groups[2]
        gap = T("better on seen data, worse on new data", 30, WARN, True).next_to(groups, DOWN, buff=0.35)
        self.beat("s25_lab_tree", [("play", [FadeIn(g[0]), GrowFromEdge(g[1], LEFT), FadeIn(g[2])], 0.5),
                                   ("frac", 0.4), ("play", [GrowFromEdge(g[3], LEFT), FadeIn(g[4])], 0.5),
                                   ("frac", 0.7), ("play", [FadeIn(gap)], 0.35)])

    # ------------------------------------------------------------------ overfitting
    def overfitting(self):
        h = heading("Overfitting", WARN)
        ax = Axes(x_range=[0, 10, 1], y_range=[0, 10, 2], x_length=7.5, y_length=4.2, tips=False,
                  axis_config={"color": MUTED, "include_ticks": False}).shift(DOWN * 0.5)
        xl = T("flexibility →", 28, MUTED).next_to(ax.x_axis, DOWN, buff=0.25)
        yl = T("error", 28, MUTED).next_to(ax.y_axis, LEFT, buff=0.2).rotate(PI / 2)
        train = ax.plot(lambda x: 8.5 * np.exp(-0.32 * x) + 0.4, x_range=[0.3, 9.7], color=DATA, stroke_width=6)
        test = ax.plot(lambda x: 0.11 * (x - 4.2) ** 2 + 2.7, x_range=[0.3, 9.7], color=WARN, stroke_width=6)
        tl = T("training error", 28, DATA).next_to(ax.c2p(9.7, 0.8), UP, buff=0.1).shift(LEFT * 0.8)
        el = T("test error", 28, WARN).next_to(ax.c2p(9.4, 6.0), LEFT, buff=0.15)
        best = DashedLine(ax.c2p(4.2, 0), ax.c2p(4.2, 9), color=KEY)
        bl = T("just right", 28, KEY).next_to(best, UP, buff=0.1)
        under = T("underfit", 28, MUTED).move_to(ax.c2p(1.3, 9.3))
        over = T("overfit", 28, MUTED).move_to(ax.c2p(8.6, 9.3))
        self.beat("s26_overfit_def", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h), Create(ax), FadeIn(xl), FadeIn(yl)], 0.5),
                                      ("frac", 0.45), ("play", [Create(train), FadeIn(tl)], 0.8),
                                      ("frac", 0.7), ("play", [Create(test), FadeIn(el)], 0.8),
                                      ("play", [Create(best), FadeIn(bl), FadeIn(under), FadeIn(over)], 0.5)])

        # polynomial with real simulated data
        h2 = heading("Simulated crop yields: rainfall and yield", DATA)
        pax = Axes(x_range=[440, 1600, 200], y_range=[0, 3.6, 1], x_length=8.2, y_length=4.6, tips=False,
                   axis_config={"color": MUTED, "include_ticks": False}).shift(LEFT * 2.2 + DOWN * 0.55)
        pxl = T("monsoon rainfall (mm)", 26, MUTED).next_to(pax.x_axis, DOWN, buff=0.2)
        pyl = T("yield (t/ha)", 26, MUTED).next_to(pax.y_axis, UP, buff=0.15).align_to(pax, LEFT)
        tr_pts = VGroup(*[Dot(pax.c2p(x, y), radius=0.09, color=DATA) for x, y in zip(POLY["x_tr"], POLY["y_tr"])])
        te_pts = VGroup(*[Dot(pax.c2p(x, y), radius=0.05, color=INACTIVE) for x, y in zip(POLY["x_te"], POLY["y_te"])])
        legend = VGroup(VGroup(Dot(radius=0.09, color=DATA), T("14 training farms", 26, DATA)).arrange(RIGHT, buff=0.15),
                        VGroup(Dot(radius=0.06, color=INACTIVE), T("60 test farms", 26, MUTED)).arrange(RIGHT, buff=0.15)
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 4.4 + UP * 1.7)
        simn = T("simulated, seed 5", 26, MUTED).next_to(legend, DOWN, buff=0.2).align_to(legend, LEFT)
        self.beat("s27_poly_setup", [("play", [FadeOut(*self.mobjects)], 0.3),
                                     ("play", [FadeIn(h2), Create(pax), FadeIn(pxl), FadeIn(pyl)], 0.5),
                                     ("frac", 0.5), ("play", [FadeIn(tr_pts, lag_ratio=0.05), FadeIn(legend[0])], 0.6),
                                     ("frac", 0.78), ("play", [FadeIn(te_pts), FadeIn(legend[1]), FadeIn(simn)], 0.5)])

        def curve(deg, color):
            fit = next(f for f in POLY["fits"] if f["deg"] == deg)
            pts = [pax.c2p(x, min(max(y, -0.05), 3.65)) for x, y in zip(POLY["grid"], fit["curve"]) if 440 <= x <= 1600]
            return VMobject(color=color, stroke_width=5).set_points_smoothly(pts) if deg < 12 else \
                VMobject(color=color, stroke_width=5).set_points_as_corners(pts), fit

        def info(deg, fit, color, verdict):
            return VGroup(T(f"degree {deg}", 30, color, True), T(f"train RMSE {fit['rmse_tr']:.2f}", 28, TEXT),
                          T(f"test RMSE {fit['rmse_te']:.2f}", 28, TEXT, True), T(verdict, 28, color, True)
                          ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to(RIGHT * 4.4 + DOWN * 1.0)

        c1, f1 = curve(1, MUTED)
        i1 = info(1, f1, MUTED, "underfit")
        self.beat("s28_poly_line", [("play", [Create(c1)], 0.6), ("frac", 0.3), ("play", [FadeIn(i1)], 0.35)])
        c2, f2 = curve(2, MODEL)
        i2 = info(2, f2, MODEL, "just right")
        self.beat("s29_poly_good", [("play", [FadeOut(i1), c1.animate.set_stroke(opacity=0.3)], 0.3),
                                    ("play", [Create(c2)], 0.6), ("frac", 0.45), ("play", [FadeIn(i2)], 0.35)])
        c12, f12 = curve(12, WARN)
        i12 = info(12, f12, WARN, "overfit")
        clip_note = T("curve cut at chart edges", 26, MUTED).next_to(i12, DOWN, buff=0.3).align_to(i12, LEFT)
        self.beat("s30_poly_wild", [("play", [FadeOut(i2), c2.animate.set_stroke(opacity=0.3), FadeOut(c1)], 0.3),
                                    ("frac", 0.2), ("play", [Create(c12)], 1.0),
                                    ("frac", 0.45), ("play", [FadeIn(i12[0]), FadeIn(i12[1])], 0.35),
                                    ("frac", 0.75), ("play", [FadeIn(i12[2]), FadeIn(i12[3]), FadeIn(clip_note)], 0.35)])

        # tree depth from the lab
        h3 = heading("Same story with tree depth (lab)", DATA)
        depth = list(range(1, 11))
        rtr = [6.97, 6.22, 5.60, 5.11, 4.47, 3.86, 3.20, 2.65, 2.14, 1.59]
        rte = [7.53, 6.92, 7.20, 7.08, 7.10, 7.46, 7.59, 7.76, 8.57, 8.04]
        dax = Axes(x_range=[0.5, 10.5, 1], y_range=[0, 9.5, 2], x_length=9.0, y_length=4.4, tips=False,
                   axis_config={"color": MUTED}, x_axis_config={"numbers_to_include": depth, "font_size": 28},
                   y_axis_config={"numbers_to_include": [0, 2, 4, 6, 8], "font_size": 28}).shift(DOWN * 0.6 + LEFT * 0.6)
        for lbls in (dax.x_axis.numbers, dax.y_axis.numbers):
            lbls.set_color(MUTED)
        dxl = T("tree depth", 26, MUTED).next_to(dax.x_axis, DOWN, buff=0.45)
        dyl = T("RMSE (pp)", 26, MUTED).next_to(dax.y_axis, UP, buff=0.15)
        ltr = dax.plot_line_graph(depth, rtr, line_color=DATA, vertex_dot_style={"fill_color": DATA}, stroke_width=5)
        lte = dax.plot_line_graph(depth, rte, line_color=WARN, vertex_dot_style={"fill_color": WARN}, stroke_width=5)
        k1 = T("training", 28, DATA).next_to(dax.c2p(10, 1.59), RIGHT, buff=0.2)
        k2 = T("test", 28, WARN).next_to(dax.c2p(10, 8.04), RIGHT, buff=0.2)
        bestd = Circle(radius=0.25, color=KEY, stroke_width=5).move_to(dax.c2p(2, 6.92))
        bl = T("lowest test error: depth 2", 28, KEY, True).move_to(dax.c2p(4.6, 1.6))
        bla = Arrow(bl.get_top(), bestd.get_bottom(), color=KEY, buff=0.1, stroke_width=4)
        self.beat("s31_depth", [("play", [FadeOut(*self.mobjects)], 0.3),
                                ("play", [FadeIn(h3), Create(dax), FadeIn(dxl), FadeIn(dyl)], 0.5),
                                ("frac", 0.25), ("play", [Create(ltr), FadeIn(k1)], 0.8),
                                ("frac", 0.5), ("play", [Create(lte), FadeIn(k2)], 0.8),
                                ("frac", 0.7), ("play", [Create(bestd), FadeIn(bl), GrowArrow(bla)], 0.5)])

    # ------------------------------------------------------------------ test once
        h4 = heading("Golden rule: touch the test set once", KEY)
        papers = VGroup(*[card([f"attempt {i + 1}"], MUTED, width=2.0, size=26) for i in range(10)]
                        ).arrange_in_grid(rows=2, cols=5, buff=0.25).shift(UP * 0.2)
        best = papers[6]
        say = T("Picking the best of 10 test scores = reporting your best exam mark", 28, WARN, True).to_edge(DOWN, buff=0.7)
        self.beat("s32_test_once", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h4)], 0.3),
                                    ("frac", 0.3), ("play", [FadeIn(papers, lag_ratio=0.1)], 0.8),
                                    ("frac", 0.55), ("play", [best[0].animate.set_stroke(WARN, 6)], 0.3),
                                    ("frac", 0.75), ("play", [FadeIn(say)], 0.35)])
        bar = VGroup(
            Rectangle(width=6.6, height=1.0, fill_color=DATA, fill_opacity=0.8, stroke_width=0),
            Rectangle(width=2.0, height=1.0, fill_color=ECON, fill_opacity=0.8, stroke_width=0),
            Rectangle(width=2.6, height=1.0, fill_color=KEY, fill_opacity=0.9, stroke_width=0)).arrange(RIGHT, buff=0.05)
        lbls = VGroup(T("training: fit", 28, BG, True).move_to(bar[0]), T("validate", 26, BG, True).move_to(bar[1]),
                      T("test: once", 28, BG, True).move_to(bar[2]))
        c1 = T("choose depth, features, model here", 28, TEXT).next_to(VGroup(bar[0], bar[1]), DOWN, buff=0.4)
        c2 = T("cross-validation: Week 8", 26, MUTED).next_to(c1, DOWN, buff=0.15)
        c3 = T("report this number", 28, KEY, True).next_to(bar[2], UP, buff=0.35)
        self.beat("s33_test_how", [("play", [FadeOut(papers, say)], 0.3), ("play", [FadeIn(bar), FadeIn(lbls)], 0.4),
                                   ("frac", 0.1), ("play", [FadeIn(c1)], 0.3), ("frac", 0.45), ("play", [FadeIn(c2)], 0.3),
                                   ("frac", 0.7), ("play", [FadeIn(c3)], 0.3)])

    # ------------------------------------------------------------------ tree
    def tree(self):
        apps = [("A01", 18, 55, 1), ("A02", 22, 30, 0), ("A03", 25, 62, 1), ("A04", 30, 48, 1), ("A05", 34, 20, 0),
                ("A06", 38, 58, 1), ("A07", 42, 35, 0), ("A08", 45, 66, 1), ("A09", 52, 28, 0), ("A10", 58, 52, 0),
                ("A11", 64, 15, 0), ("A12", 70, 45, 0), ("A13", 76, 60, 1), ("A14", 85, 25, 0), ("A15", 95, 38, 0),
                ("A16", 110, 22, 0)]
        h = heading("A first decision tree: 16 loan applicants", MODEL)
        ax = Axes(x_range=[0, 120, 20], y_range=[0, 75, 15], x_length=6.0, y_length=4.4, tips=False,
                  axis_config={"color": MUTED}, x_axis_config={"numbers_to_include": [20, 40, 60, 80, 100], "font_size": 26},
                  y_axis_config={"numbers_to_include": [15, 30, 45, 60], "font_size": 26}).to_edge(LEFT, buff=0.8).shift(DOWN * 0.3)
        for lbls in (ax.x_axis.numbers, ax.y_axis.numbers):
            lbls.set_color(MUTED)
        xl = T("income (Rs '000 / month)", 26, MUTED).next_to(ax.x_axis, DOWN, buff=0.4)
        yl = T("EMIs (% of income)", 26, MUTED).next_to(ax.y_axis, UP, buff=0.15).align_to(ax, LEFT)
        pts = VGroup()
        for _, inc, emi, d in apps:
            m = Cross(stroke_color=WARN, stroke_width=5, scale_factor=0.13) if d else Dot(radius=0.11, color=MODEL)
            pts.add(m.move_to(ax.c2p(inc, emi)))
        key = VGroup(VGroup(Cross(stroke_color=WARN, stroke_width=5, scale_factor=0.13), T("defaulted (6)", 28, WARN)).arrange(RIGHT, buff=0.2),
                     VGroup(Dot(radius=0.11, color=MODEL), T("repaid (10)", 28, MODEL)).arrange(RIGHT, buff=0.2)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 4.7 + UP * 1.8).align_to(np.array([1.3, 0, 0]), LEFT)
        fict = T("fictional applicants", 26, MUTED).next_to(key, DOWN, buff=0.2).align_to(key, LEFT)
        self.beat("s34_tree_intro", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h)], 0.3),
                                     ("frac", 0.35), ("play", [Create(ax), FadeIn(xl), FadeIn(yl)], 0.5),
                                     ("play", [FadeIn(pts, lag_ratio=0.05)], 0.7),
                                     ("frac", 0.8), ("play", [FadeIn(key), FadeIn(fict)], 0.35)])
        g = VGroup(T("Gini = 1 − Σ (share)²", 32, KEY, True), T("pure group  →  0", 28, TEXT),
                   T("50 – 50 group  →  0.5", 28, TEXT)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 4.7 + DOWN * 0.6).align_to(np.array([1.3, 0, 0]), LEFT)
        self.beat("s35_gini", [("frac", 0.35), ("play", [FadeIn(g[0])], 0.35),
                               ("frac", 0.7), ("play", [FadeIn(g[1])], 0.3), ("frac", 0.85), ("play", [FadeIn(g[2])], 0.3)])
        root = VGroup(T("Start: 6 of 16 defaulted", 28, TEXT), T("1 − (6/16)² − (10/16)²", 28, TEXT),
                      T("= 0.469", 32, KEY, True)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 4.7 + DOWN * 2.3).align_to(np.array([1.3, 0, 0]), LEFT)
        self.beat("s36_root", [("play", [FadeOut(g[1], g[2])], 0.3), ("play", [FadeIn(root[0])], 0.3),
                               ("frac", 0.3), ("play", [FadeIn(root[1])], 0.35), ("frac", 0.8), ("play", [FadeIn(root[2])], 0.3)])
        cut = DashedLine(ax.c2p(0, 46.5), ax.c2p(120, 46.5), color=KEY, stroke_width=4)
        cl = T("EMI ≤ 46.5 ?", 28, KEY, True).move_to(ax.c2p(101, 51))
        below = Rectangle(width=ax.c2p(120, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 46.5)[1] - ax.c2p(0, 0)[1],
                          fill_color=MODEL, fill_opacity=0.12, stroke_width=0)
        below.move_to((ax.c2p(0, 0) + ax.c2p(120, 46.5)) / 2)
        s1 = VGroup(T("yes: 9 applicants, 0 default", 28, MODEL, True), T("no: 7 applicants, 6 default", 28, WARN, True)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(RIGHT * 4.7 + DOWN * 0.3).align_to(np.array([1.3, 0, 0]), LEFT)
        self.beat("s37_split1", [("play", [FadeOut(g[0], root)], 0.3),
                                 ("frac", 0.2), ("play", [Create(cut), FadeIn(cl)], 0.5),
                                 ("frac", 0.55), ("play", [FadeIn(below), FadeIn(s1[0])], 0.4),
                                 ("frac", 0.8), ("play", [FadeIn(s1[1])], 0.3)])
        w = VGroup(T("left Gini 0  ·  right Gini 0.245", 28, TEXT),
                   T("9/16 × 0 + 7/16 × 0.245", 28, TEXT), T("= 0.107  (was 0.469)", 32, KEY, True)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(s1, DOWN, buff=0.45).align_to(s1, LEFT)
        self.beat("s38_weighted", [("frac", 0.05), ("play", [FadeIn(w[0])], 0.3), ("frac", 0.4), ("play", [FadeIn(w[1])], 0.35),
                                   ("frac", 0.72), ("play", [FadeIn(w[2])], 0.35)])
        cut2 = DashedLine(ax.c2p(51.5, 46.5), ax.c2p(51.5, 75), color=ECON, stroke_width=4)
        c2l = T("income ≤ 51.5 ?", 28, ECON, True).next_to(ax.c2p(51.5, 72), RIGHT, buff=0.12)
        s2 = VGroup(T("yes: 5 of 5 defaulted", 28, WARN, True), T("no: 2 applicants, 1 each (tie)", 28, MUTED),
                    T("tie → predict no default", 26, MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(s1).align_to(s1, LEFT)
        self.beat("s39_split2", [("play", [FadeOut(w, s1)], 0.3), ("frac", 0.15), ("play", [Create(cut2), FadeIn(c2l)], 0.5),
                                 ("frac", 0.5), ("play", [FadeIn(s2[0])], 0.3), ("frac", 0.72), ("play", [FadeIn(s2[1])], 0.3),
                                 ("frac", 0.88), ("play", [FadeIn(s2[2])], 0.3)])
        # the tree diagram + new applicant
        new = Star(n=5, outer_radius=0.2, color=KEY, fill_opacity=1).move_to(ax.c2p(40, 55))
        nl = VGroup(Star(n=5, outer_radius=0.16, color=KEY, fill_opacity=1), T("new applicant: Rs 40k, EMI 55%", 26, KEY, True)).arrange(RIGHT, buff=0.2).move_to(RIGHT * 3.6 + DOWN * 3.35)
        n0 = card(["EMI ≤ 46.5 ?"], KEY, size=28, width=3.2)
        n1 = card(["no default", "9 of 9 repaid"], MODEL, size=26, width=2.7)
        n2 = card(["income ≤ 51.5 ?"], ECON, size=28, width=3.4)
        n3 = card(["DEFAULT", "5 of 5"], WARN, size=26, width=2.4)
        n4 = card(["no default", "tie 1–1"], MUTED, size=26, width=2.1)
        n3 = card(["DEFAULT", "5 of 5"], WARN, size=26, width=2.1)
        n0.move_to(RIGHT * 3.3 + UP * 1.5)
        n1.move_to(RIGHT * 1.75 + DOWN * 0.3)
        n2.move_to(RIGHT * 4.6 + DOWN * 0.3)
        n3.move_to(RIGHT * 3.5 + DOWN * 2.1)
        n4.move_to(RIGHT * 5.6 + DOWN * 2.1)
        e = VGroup(Line(n0.get_bottom(), n1.get_top(), color=MUTED), Line(n0.get_bottom(), n2.get_top(), color=MUTED),
                   Line(n2.get_bottom(), n3.get_top(), color=MUTED), Line(n2.get_bottom(), n4.get_top(), color=MUTED))
        tree = VGroup(e, n0, n1, n2, n3, n4)
        path1 = Line(n0.get_bottom(), n2.get_top(), color=KEY, stroke_width=8)
        path2 = Line(n2.get_bottom(), n3.get_top(), color=KEY, stroke_width=8)
        self.beat("s40_new_app", [("play", [FadeOut(s2, key, fict, cl, c2l)], 0.3), ("play", [FadeIn(tree)], 0.5),
                                  ("frac", 0.08), ("play", [FadeIn(new), FadeIn(nl)], 0.35),
                                  ("frac", 0.35), ("play", [Create(path1)], 0.4),
                                  ("frac", 0.58), ("play", [Create(path2)], 0.4),
                                  ("frac", 0.85), ("play", [n3[0].animate.set_fill(WARN, 0.35)], 0.4)])
        h2 = heading("A split is a prediction rule, not an effect", WARN)
        q = card(["Lab tree, first question:", "child_marriage_pct ≤ 21.1 ?"], DATA, size=32).shift(UP * 0.6)
        m1 = T("✓ most useful single question for sorting districts", 30, MODEL).shift(DOWN * 1.2)
        m2 = T("✗ does not show child marriage causes stunting", 30, WARN).next_to(m1, DOWN, buff=0.3)
        self.beat("s41_not_causal", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h2), FadeIn(q)], 0.4),
                                     ("frac", 0.4), ("play", [FadeIn(m1)], 0.3), ("frac", 0.65), ("play", [FadeIn(m2)], 0.3)])

    # ------------------------------------------------------------------ ending
    def ending(self):
        h = heading("When is prediction enough?")
        u = card(["Carry an umbrella?", "needs a rain forecast", "→ ŷ problem"], MODEL, width=5.4, size=30).shift(LEFT * 3.2 + UP * 0.2)
        r = card(["Does a rain dance", "bring rain?", "→ β-hat problem"], ECON, width=5.4, size=30).shift(RIGHT * 3.2 + UP * 0.2)
        m = T("Prediction tells you where to act, not what works", 32, KEY, True).to_edge(DOWN, buff=0.7)
        cite = T("Kleinberg, Ludwig, Mullainathan and Obermeyer (2015)", 26, MUTED).next_to(m, DOWN, buff=0.15)
        self.beat("s42_policy", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h)], 0.3),
                                 ("frac", 0.1), ("play", [FadeIn(u)], 0.4), ("frac", 0.4), ("play", [FadeIn(r)], 0.4),
                                 ("frac", 0.75), ("play", [FadeIn(m), FadeIn(cite)], 0.4)])
        h2 = heading("Three things to remember")
        pts = VGroup(T("1  ŷ: what will happen?  β-hat: what would change it?", 32, TEXT),
                     T("2  Judge predictions on test data, not training fit", 32, TEXT),
                     T("3  More flexibility is not always better: overfitting", 32, TEXT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        self.beat("s43_recap", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(h2)], 0.3),
                                ("frac", 0.1), ("play", [FadeIn(pts[0], shift=RIGHT * 0.2)], 0.35),
                                ("frac", 0.45), ("play", [FadeIn(pts[1], shift=RIGHT * 0.2)], 0.35),
                                ("frac", 0.72), ("play", [FadeIn(pts[2], shift=RIGHT * 0.2)], 0.35)])
        nx = VGroup(T("Next week", 44, KEY, True), T("Naive Bayes · k-nearest neighbours · logistic regression", 32, TEXT),
                    T("Before then: do Tuesday's lab", 30, MODEL)).arrange(DOWN, buff=0.45)
        self.beat("s44_next", [("play", [FadeOut(*self.mobjects)], 0.3), ("play", [FadeIn(nx[0])], 0.3),
                               ("frac", 0.15), ("play", [FadeIn(nx[1])], 0.35), ("frac", 0.65), ("play", [FadeIn(nx[2])], 0.35)])


class Thumbnail(Scene):
    def construct(self):
        a = T("ŷ", 220, MODEL, True).shift(LEFT * 3.2 + UP * 0.4)
        b = bhat(220, ECON).shift(RIGHT * 3.2 + UP * 0.4)
        vs = T("or", 60, MUTED).shift(UP * 0.4)
        t = T("Predict or explain?", 72, TEXT, True).to_edge(DOWN, buff=1.0)
        w = T("Week 5", 40, KEY, True).to_corner(UL, buff=0.6)
        self.add(a, b, vs, t, w)
