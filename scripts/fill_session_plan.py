import sys, copy, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter
from plan_data import *

SRC = r"d:\LEctures\Format_Session Plan-BSC (1).xlsx"
DST = sys.argv[1]
DAY = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday"}

wb = openpyxl.load_workbook(SRC)

def copy_style(src, dst):
    dst.font = copy.copy(src.font); dst.fill = copy.copy(src.fill); dst.border = copy.copy(src.border)
    dst.alignment = copy.copy(src.alignment); dst.number_format = src.number_format; dst.protection = copy.copy(src.protection)

wrap = Alignment(wrap_text=True, vertical="center")
wrapc = Alignment(wrap_text=True, vertical="center", horizontal="center")

# ---------------- Session plan sheet ----------------
ws = wb["CO PO Session Plan"]
ws.unmerge_cells("A1:N1")
ws["A1"] = "Session Plan: Data Mining (Hands-on, Project-based)"
ws.merge_cells("A1:Q1")
ws["C3"] = "B.Sc. (Economics)"
ws["C7"] = "T3761"
ws["C8"] = "Data Mining"
ws["C9"] = 3
ws["C11"] = "Dr. Sulaxan Jadhav"
for i, (code, text, bl) in enumerate(COS):
    r = 13 + i
    ws.cell(r, 3).value = f"{text} (Bloom's level {bl[1]})"
    ws.cell(r, 3).alignment = wrap
    k = ws.cell(r, 11)
    if k.value is None:
        copy_style(ws["K13"], k)
    k.value = CO_STANDARD[i]
books = [
    "Han, J., Pei, J. and Tong, H. (2022). Data Mining: Concepts and Techniques, 4th ed. Morgan Kaufmann.",
    "Dunham, M. H. (2006). Data Mining: Introductory and Advanced Topics. Pearson Education.",
    "Ponniah, P. (2010). Data Warehousing Fundamentals for IT Professionals, 2nd ed. Wiley.",
    "References: James et al. (2023) An Introduction to Statistical Learning with Python (ISLP, free online); Tan, Steinbach, Karpatne and Kumar (2019) Introduction to Data Mining, 2nd ed.; McKinney (2022) Python for Data Analysis, 3rd ed.; Hyndman and Athanasopoulos (2021) Forecasting: Principles and Practice, 3rd ed.; Provost and Fawcett (2013) Data Science for Business; Knaflic (2015) Storytelling with Data.",
]
for i, b in enumerate(books):
    c = ws.cell(19 + i, 3); c.value = b; c.alignment = wrap
ws["C23"] = ("Mullainathan, S. and Spiess, J. (2017), Machine Learning: An Applied Econometric Approach, Journal of Economic Perspectives 31(2); "
             "International Journal of Forecasting; Expert Systems with Applications; Journal of Banking and Finance")
ws["C24"] = ("Pre-course bridge (Kaggle Learn: Python, Pandas, Intro to SQL); flipped videos (8-12 min) before each Monday lecture; "
             "Google Colab lab notebooks; GitHub lab portfolio and team project repository; datasets: UCI German Credit, Polish Companies Bankruptcy, "
             "Online Retail II, NFHS-5 district indicators, RBI DBIE, MoSPI; 2 industry guest lectures (weeks 8 and 14)")
for a in ("C23", "C24"):
    ws[a].alignment = wrap

# CO5 / CO6 mapping columns
for col, label in ((16, "CO5 Mapping with SO"), (17, "CO6 Mapping with SO")):
    copy_style(ws.cell(25, 15), ws.cell(25, col)); ws.cell(25, col).value = label
    ws.column_dimensions[get_column_letter(col)].width = ws.column_dimensions["O"].width or 14

# remove old session rows beyond the 45 we need
ws.delete_rows(71, 91 - 70)

for i, s in enumerate(SESSIONS):
    wk, day, topic, sub, so, pre, nature, meth, post, assess, links = s
    r = 26 + i
    for col in (16, 17):
        copy_style(ws.cell(r, 15), ws.cell(r, col))
    vals = [i + 1, topic, f"Week {wk}, {DAY[day]}: {sub}", "1 hour", so, pre, nature, meth, post, assess, "1 hour"] + links
    for j, v in enumerate(vals):
        c = ws.cell(r, j + 1)
        c.value = v
        c.alignment = wrapc if j in (0, 3, 6, 9, 10) or j >= 11 else wrap
    ws.row_dimensions[r].height = 75

# linkage dropdown (template list pointed at session numbers; rebuilt with a helper list)
ws.data_validations.dataValidation = []
ws["S25"] = "Linkage options"
for i, v in enumerate([S, M, W, N]):
    ws.cell(26 + i, 19).value = v
dv = DataValidation(type="list", formula1="$S$26:$S$29", allow_blank=True)
dv.add("L26:Q70")
ws.add_data_validation(dv)

# ---------------- Assessment Outcome Mapping ----------------
wa = wb["Assessment Outcome Mapping "]
for rng in ("B5:B6", "C5:C6", "D5:D6", "B2:K2", "H3:K3"):
    wa.unmerge_cells(rng)
wa.merge_cells("B2:M2"); wa.merge_cells("H3:M3")
for col, label in ((12, "CO5"), (13, "CO6")):
    copy_style(wa.cell(4, 11), wa.cell(4, col)); wa.cell(4, col).value = label
    copy_style(wa.cell(3, 11), wa.cell(3, col))
    wa.column_dimensions[get_column_letter(col)].width = wa.column_dimensions["K"].width or 16
for i, a in enumerate(ASSESSMENTS):
    r = 5 + i
    task, marks, desc, elem, bloom, wgt, links = a
    for col in range(2, 14):
        src = wa.cell(min(r, 10), col if col <= 11 else 11)
        if r == 11 or col > 11:
            copy_style(src, wa.cell(r, col))
    vals = [task, marks, desc, elem, bloom, wgt] + links
    for j, v in enumerate(vals):
        c = wa.cell(r, 2 + j); c.value = v
        c.alignment = wrap if j in (2, 3) else wrapc
    wa.cell(r, 7).number_format = "0%"
    wa.row_dimensions[r].height = 70
wa["B12"] = "Total"; wa["C12"] = "Marks are scaled to the weightage"; wa["G12"] = "=SUM(G5:G11)"; wa["G12"].number_format = "0%"
for dvx in wa.data_validations.dataValidation:
    dvx.sqref = openpyxl.worksheet.cell_range.MultiCellRange("H5:M11")

# ---------------- CO PO Mapping ----------------
wm = wb["CO PO Mapping"]
for col, label in ((8, "CO5"), (9, "CO6")):
    copy_style(wm.cell(4, 7), wm.cell(4, col)); wm.cell(4, col).value = label
    wm.column_dimensions[get_column_letter(col)].width = wm.column_dimensions["G"].width or 10
for p in range(5):
    for c in range(6):
        cell = wm.cell(5 + p, 4 + c)
        if c >= 4:
            copy_style(wm.cell(5 + p, 7), cell)
        cell.value = "Yes" if CO_PO[c][p] else "No"

wb.calculation.fullCalcOnLoad = True
wb.save(DST)
print("saved", DST)
