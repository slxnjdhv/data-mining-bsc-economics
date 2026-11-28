"""Fill the OBE workbook by editing sheet XML directly, so charts, drawings and
Excel-2010 data validations survive (openpyxl would drop them)."""
import sys, re, zipfile, shutil
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lxml import etree
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.utils.cell import coordinate_from_string
from plan_data import COS, CO_PO, CA_QP, ESE_QP

SRC = r"d:\LEctures\BSc_OBE Format (1).xlsx"
DST = sys.argv[1]
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RNS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
q = lambda t: f"{{{NS}}}{t}"

zin = zipfile.ZipFile(SRC)
files = {n: zin.read(n) for n in zin.namelist()}

# sheet name -> part path
wbx = etree.fromstring(files["xl/workbook.xml"])
rels = etree.fromstring(files["xl/_rels/workbook.xml.rels"])
rid2t = {r.get("Id"): r.get("Target") for r in rels}
sheet_part = {}
for s in wbx.iter(q("sheet")):
    t = rid2t[s.get(f"{{{RNS}}}id")]
    sheet_part[s.get("name")] = "xl/" + t.lstrip("/").replace("xl/", "")

trees = {}
def tree(name):
    p = sheet_part[name]
    if p not in trees:
        trees[p] = etree.fromstring(files[p])
    return trees[p]

def get_cell(root, ref, style_from=None):
    col, row = coordinate_from_string(ref)
    sd = root.find(q("sheetData"))
    rowel = None
    for r in sd.findall(q("row")):
        if int(r.get("r")) == row:
            rowel = r; break
        if int(r.get("r")) > row:
            rowel = etree.Element(q("row"), r=str(row)); r.addprevious(rowel); break
    if rowel is None:
        rowel = etree.SubElement(sd, q("row"), r=str(row))
    ci = column_index_from_string(col)
    for c in rowel.findall(q("c")):
        cc, _ = coordinate_from_string(c.get("r"))
        k = column_index_from_string(cc)
        if k == ci:
            return c
        if k > ci:
            new = etree.Element(q("c"), r=ref); c.addprevious(new); break
    else:
        new = etree.SubElement(rowel, q("c"), r=ref)
    if style_from is not None:
        src = get_cell(root, style_from)
        if src.get("s"): new.set("s", src.get("s"))
    if rowel.get("spans"): del rowel.attrib["spans"]
    return new

def setv(name, ref, value, style_from=None):
    c = get_cell(tree(name), ref, style_from)
    for ch in list(c):
        c.remove(ch)
    if "t" in c.attrib: del c.attrib["t"]
    if value is None:
        return
    if isinstance(value, str) and value.startswith("="):
        f = etree.SubElement(c, q("f")); f.text = value[1:]
    elif isinstance(value, (int, float)):
        v = etree.SubElement(c, q("v")); v.text = str(value)
    else:
        c.set("t", "inlineStr")
        is_ = etree.SubElement(c, q("is")); t = etree.SubElement(is_, q("t")); t.text = str(value)
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")

# ---- Course_Info ----
setv("Course_Info", "C7", "Data Mining")
setv("Course_Info", "C8", "T3761")
setv("Course_Info", "C10", 3)
setv("Course_Info", "C11", "Dr. Sulaxan Jadhav")

# ---- CO_List ----
for i, (code, text, bl) in enumerate(COS):
    r = 14 + i
    setv("CO_List", f"A{r}", code, style_from="A14")
    setv("CO_List", f"B{r}", text, style_from="B14")
    setv("CO_List", f"J{r}", 60, style_from="J14")

# ---- question papers ----
def fill_qp(sheet, items, first=8, last=41):
    for r in range(first, last + 1):
        for col in "ABGHI":
            setv(sheet, f"{col}{r}", None)
    for i, (text, marks, co, bl) in enumerate(items):
        r = first + i
        setv(sheet, f"A{r}", i + 1, style_from="A8")
        setv(sheet, f"B{r}", text, style_from="B8")
        setv(sheet, f"G{r}", marks, style_from="G8")
        setv(sheet, f"H{r}", co, style_from="H8")
        setv(sheet, f"I{r}", bl, style_from="I8")
    # CO6 row of the CO summary (missing in the CA sheets of the template)
    setv(sheet, "K13", '=IF(ISBLANK(CO_List!A19),"",CO_List!A19)', style_from="K12")

for sheet, items in CA_QP.items():
    fill_qp(sheet, items)
fill_qp("ESE_QP", ESE_QP)

# ---- PO_Attainment: CO-PO articulation and CO list ----
for i in range(6):
    for p in range(5):
        v = CO_PO[i][p]
        setv("PO_Attainment", f"{get_column_letter(4 + p)}{15 + i}", v if v else None, style_from=f"{get_column_letter(4 + p)}15")
    setv("PO_Attainment", f"C{28 + i}", COS[i][0], style_from="C28")
    setv("PO_Attainment", f"D{28 + i}", COS[i][1], style_from="D28")

# CO5 / CO6 links the template left out
setv("Final_CO_Attn", "F14", "=CA5_Marks!B250", style_from="F13")
setv("Final_CO_Attn", "G14", "=CA6_Marks!B250", style_from="G13")
setv("Final_CO_Attn", "F15", "=CA5_Marks!B251", style_from="F13")
setv("Final_CO_Attn", "G15", "=CA6_Marks!B251", style_from="G13")
setv("PO_Attainment", "C19", '=IF(B19="",0,Final_CO_Attn!J14)', style_from="C18")
setv("PO_Attainment", "C20", '=IF(B20="",0,Final_CO_Attn!J15)', style_from="C18")

# rewire the marks-sheet headers (CA2-CA6 were wired for one question only; ESE had typed values)
def rewire(sheet, qp, last_col):
    for ci in range(6, column_index_from_string(last_col) + 1):
        col = get_column_letter(ci); qr = 8 + (ci - 6)
        setv(sheet, f"{col}7", f'=IF({qp}!$A{qr}=0,"",{qp}!$A{qr})', style_from="F7")
        setv(sheet, f"{col}8", f'=IF({qp}!$H{qr}=0,"",{qp}!$H{qr})', style_from="F8")
        setv(sheet, f"{col}9", f'=IF({qp}!$G{qr}=0,"",{qp}!$G{qr})', style_from="F9")
for k in range(2, 7):
    rewire(f"CA{k}_Marks", f"CA{k}_QP", "AB")
    setv(f"CA{k}_Marks", "E7", f"CA-{k}", style_from="E7")
rewire("ESE_MKS", "ESE_QP", "AM")
for r in range(10, 243):
    setv("ESE_MKS", f"E{r}", f"=SUM(F{r}:AM{r})", style_from="E11")
    for col in "BCD":
        c = get_cell(tree("ESE_MKS"), f"{col}{r}")
        if c.find(q("f")) is None:
            setv("ESE_MKS", f"{col}{r}", f"=Roll_List!{col}{r - 2}", style_from=f"{col}11")

# clear the template's sample roll list (real students of another course; keep the formulas)
for row in tree("Roll_List").find(q("sheetData")).findall(q("row")):
    if int(row.get("r")) >= 8:
        for c in row.findall(q("c")):
            if c.find(q("f")) is None:
                for ch in list(c): c.remove(ch)
                if "t" in c.attrib: del c.attrib["t"]

# clear the template's sample student marks (typed constants only; formulas stay)
cleared = 0
for sheet in ["ESE_MKS"] + [f"CA{i}_Marks" for i in range(1, 7)]:
    root = tree(sheet)
    for row in root.find(q("sheetData")).findall(q("row")):
        r = int(row.get("r"))
        if not (10 <= r <= 242):
            continue
        for c in row.findall(q("c")):
            col, _ = coordinate_from_string(c.get("r"))
            if column_index_from_string(col) >= 5 and c.find(q("f")) is None and (c.find(q("v")) is not None or c.find(q("is")) is not None):
                for ch in list(c): c.remove(ch)
                if "t" in c.attrib: del c.attrib["t"]
                cleared += 1
print("sample marks cleared:", cleared)

# ---- write back ----
for p, t in trees.items():
    files[p] = etree.tostring(t, xml_declaration=True, encoding="UTF-8", standalone=True)

# force full recalculation on open; drop calcChain (Excel rebuilds it)
w = files["xl/workbook.xml"].decode("utf-8")
w = re.sub(r"<calcPr([^>]*)/>", lambda m: "<calcPr" + re.sub(r'\s*fullCalcOnLoad="[^"]*"', "", m.group(1)) + ' fullCalcOnLoad="1"/>', w)
files["xl/workbook.xml"] = w.encode("utf-8")
if "xl/calcChain.xml" in files:
    del files["xl/calcChain.xml"]
    files["xl/_rels/workbook.xml.rels"] = re.sub(rb'<Relationship [^>]*calcChain[^>]*/>', b"", files["xl/_rels/workbook.xml.rels"])
    files["[Content_Types].xml"] = re.sub(rb'<Override [^>]*calcChain[^>]*/>', b"", files["[Content_Types].xml"])

with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        if info.filename in files:
            zout.writestr(info, files[info.filename])
print("saved", DST)
