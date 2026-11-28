"""Build Week 1: run every notes query in SQLite, write the notes (Markdown for GitHub and an
HTML fragment), and inject teaching blocks + the Notes tab into the website. Safe to re-run."""
import re, sqlite3, html, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "content"))
import markdown
from week01_teaching import TEACH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "notes", "week01_notes.src.md")
OUT_MD = os.path.join(ROOT, "notes", "week01_notes.md")
OUT_FRAG = os.path.join(ROOT, "notes", "week01_notes.fragment.html")
PAGE = os.path.join(ROOT, "web", "week01_databases_sql.html")

BORROWERS = [("B01","Asha Patil","Maharashtra",34,4.8,"Farmer"),("B02","Ravi Kumar","Bihar",29,3.2,"Shopkeeper"),
 ("B03","Meena Iyer","Tamil Nadu",41,9.5,"Teacher"),("B04","Imran Shaikh","Maharashtra",38,6.1,"Tailoring unit"),
 ("B05","Lakshmi Reddy","Telangana",45,7.4,"Dairy farmer"),("B06","Gurpreet Singh","Punjab",52,12.0,"Farmer"),
 ("B07","Anita Das","West Bengal",27,3.9,"Weaver"),("B08","Suresh Yadav","Uttar Pradesh",36,4.2,"Driver"),
 ("B09","Fatima Khan","Uttar Pradesh",31,5.0,"Beautician"),("B10","Kiran Joshi","Gujarat",47,10.8,"Trader"),
 ("B11","Deepak Nair","Kerala",33,8.6,"Software tester"),("B12","Pooja Sharma","Rajasthan",24,2.6,"Student")]
LOANS = [("L101","B01",150,"Agriculture",7.0,"Repaid"),("L102","B01",220,"Agriculture",7.5,"Active"),
 ("L103","B02",80,"MSME",12.5,"Default"),("L104","B03",400,"Housing",8.6,"Active"),("L105","B04",260,"MSME",11.0,"Active"),
 ("L106","B04",120,"MSME",11.5,"Repaid"),("L107","B05",180,"Agriculture",7.2,"Active"),("L108","B06",650,"Agriculture",6.8,"Repaid"),
 ("L109","B07",60,"MSME",13.0,"Default"),("L110","B08",300,"Vehicle",9.8,"Active"),("L111","B09",90,"MSME",12.0,"Active"),
 ("L112","B10",520,"Housing",8.4,"Active"),("L113","B10",140,"Vehicle",9.5,"Repaid"),("L114","B11",350,"Education",9.9,"Active"),
 ("L115","B08",110,"Education",10.5,"Default"),("L116","B05",95,"Agriculture",7.4,"Default")]
STATES = [("Maharashtra","West"),("Gujarat","West"),("Rajasthan","North"),("Punjab","North"),("Uttar Pradesh","Central"),
 ("Bihar","East"),("West Bengal","East"),("Tamil Nadu","South"),("Telangana","South"),("Kerala","South")]

db = sqlite3.connect(":memory:")
db.executescript("""PRAGMA foreign_keys=ON;
CREATE TABLE borrowers(borrower_id TEXT PRIMARY KEY, name TEXT NOT NULL, state TEXT NOT NULL, age INTEGER CHECK(age>=18), income_lakh REAL, occupation TEXT);
CREATE TABLE loans(loan_id TEXT PRIMARY KEY, borrower_id TEXT NOT NULL REFERENCES borrowers(borrower_id), amount INTEGER NOT NULL CHECK(amount>0), purpose TEXT, rate REAL, status TEXT CHECK(status IN ('Active','Repaid','Default')));
CREATE TABLE states(state TEXT PRIMARY KEY, region TEXT NOT NULL);""")
db.executemany("INSERT INTO borrowers VALUES(?,?,?,?,?,?)", BORROWERS)
db.executemany("INSERT INTO loans VALUES(?,?,?,?,?,?)", LOANS)
db.executemany("INSERT INTO states VALUES(?,?)", STATES)

def fmt(v):
    if v is None: return "NULL"
    if isinstance(v, float): return f"{v:g}" if abs(v - round(v, 3)) < 1e-9 else f"{v:.3f}"
    return str(v)

def pretty_sql(sql):
    s = sql.strip()
    for kw in [" FROM ", " WHERE ", " GROUP BY ", " HAVING ", " ORDER BY ", " LIMIT ", " LEFT JOIN ", " JOIN "]:
        s = s.replace(kw, "\n" + kw.strip() + " ")
    s = s.replace("\nLEFT\nJOIN ", "\nLEFT JOIN ").replace("LEFT \nJOIN", "LEFT JOIN")
    return s

def qblock(sql):
    cur = db.execute(sql); cols = [d[0] for d in cur.description]; rows = cur.fetchall()
    t = "| " + " | ".join(cols) + " |\n| " + " | ".join("---" for _ in cols) + " |\n"
    t += "".join("| " + " | ".join(fmt(v) for v in r) + " |\n" for r in rows)
    n = len(rows)
    return f"```sql\n{pretty_sql(sql)}\n```\n\nOutput ({n} row{'s' if n != 1 else ''}):\n\n{t}"

def val(sql):
    return db.execute(sql).fetchone()[0]

income_join = val("SELECT SUM(b.income_lakh) FROM borrowers b JOIN loans l ON l.borrower_id=b.borrower_id")
income_true = val("SELECT SUM(income_lakh) FROM borrowers")

ANSWERS = f"""### Answers

<details markdown="1"><summary>Show the answers</summary>

**A. Concepts**

1. Update: a household moves district, and the district is changed on only one member's row. Delete: deleting the last surveyed member's row also deletes the household's district and consumption. Insert: a household cannot be recorded until at least one member row exists.
2. Two members can share a name, and people change names (for example after marriage). Use a surrogate key such as `borrower_id`.
3. The firm and the quarter together: (firm_id, quarter), where firm_id is a stable code such as the CIN or an exchange symbol. It is a composite key.
4. The database is the data (the society's tables); the DBMS is the software (SQLite). "Our loan book" is a database; "MySQL" is a DBMS.
5. Deleting a borrower would silently delete all their loans, so repayment history, which credit analysis and audits need, would be lost. RESTRICT is safer.

**B. Queries**

**6.**

{qblock("SELECT loan_id, rate FROM loans WHERE rate BETWEEN 9 AND 11 ORDER BY rate;")}
**7.**

{qblock("SELECT status, COUNT(*) AS n_loans FROM loans GROUP BY status;")}
**8.**

{qblock("SELECT purpose, SUM(amount) AS total_k FROM loans GROUP BY purpose HAVING SUM(amount) > 500;")}
**9.**

{qblock("SELECT b.name, COUNT(l.loan_id) AS n_loans FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id GROUP BY b.borrower_id ORDER BY n_loans DESC, b.name;")}
`COUNT(l.loan_id)` counts only matched loans, so Pooja gets 0. `COUNT(*)` would give her 1.
**10.**

{qblock("SELECT s.region, ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 3) AS default_rate FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id JOIN states s ON s.state = b.state GROUP BY s.region ORDER BY default_rate DESC;")}

**C. Think like an economist**

11. Punjab has one loan, so its average describes one borrower. You would need many loans per state, the same purpose mix in each state (farm loans versus housing loans), and borrower incomes, before comparing states.
12. Borrowers with two loans were counted twice. The join gives ₹{income_join:g} lakh, but the true total income of the 12 borrowers is ₹{income_true:g} lakh. Sum income from `borrowers` alone.

</details>
"""

src = open(SRC, encoding="utf-8").read()
src = src.replace("₹97.6 lakh", f"₹{income_join:g} lakh")
md_out = re.sub(r"\{\{Q:(.*?)\}\}", lambda m: qblock(m.group(1)), src)
md_out = md_out.replace("{{ANSWERS}}", ANSWERS)
open(OUT_MD, "w", encoding="utf-8").write(md_out)

# ---- HTML fragment for the website's Notes tab: one station per "## " section ----
body = md_out.split("\n", 1)[1]  # drop the H1
parts = re.split(r"(?m)^## ", body)
intro_html = markdown.markdown(parts[0], extensions=["tables", "fenced_code", "md_in_html"])
secs = []
for i, p in enumerate(parts[1:], 1):
    title, rest = p.split("\n", 1)
    inner = markdown.markdown(rest, extensions=["tables", "fenced_code", "md_in_html"])
    inner = inner.replace("<table>", '<div class="tbl-wrap"><table class="dt">').replace("</table>", "</table></div>")
    secs.append(f'<section class="station wrap notes-sec" id="n{i}" data-min="0"><div class="st-head"><h2>{html.escape(title.strip())}</h2></div><div class="notes-body">{inner}</div></section>')
frag = (f'<div class="wrap dayhead"><div class="eyebrow">Week 1 · detailed notes</div><h2>Databases and SQL: notes</h2>'
        f'<div class="notes-body">{intro_html}</div></div>\n' + "\n".join(secs))
open(OUT_FRAG, "w", encoding="utf-8").write(frag)

# ---- inject into the website ----
page = open(PAGE, encoding="utf-8").read()

def teach_html(sid, t):
    pts = "".join(f"<li>{p}</li>" for p in t["points"])
    ex = f'<div class="ex"><b>Worked example.</b> {t["example"]}</div>' if t.get("example") else ""
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in t.get("notes", []))
    return (f'<!--teach-start {sid}--><div class="teach">'
            f'<div class="teach-main"><div class="lab-title">Key points</div><ol class="points">{pts}</ol>'
            f'<button class="btn small nextpt" type="button">Next point</button>{ex}</div>'
            f'<aside class="teach-side"><div class="ask"><b>Ask the class</b><p>{t["ask"]}</p>'
            f'<button class="btn small reveal" type="button">Show the answer</button><p class="ans" hidden>{t["answer"]}</p></div>'
            f'<div class="pitfall"><b>Common mistake</b><p>{t["pitfall"]}</p></div>'
            f'<div class="takeaway"><b>Takeaway</b><p>{t["takeaway"]}</p></div></aside>'
            + (f'<details class="tnote"><summary>Teacher notes</summary><ul>{notes}</ul></details>' if notes else "")
            + f'</div><!--teach-end {sid}-->')

for sid, t in TEACH.items():
    page = re.sub(rf"<!--teach-start {sid}-->.*?<!--teach-end {sid}-->", "", page, flags=re.S)
    m = re.search(rf'<section class="station wrap" id="{sid}"[^>]*>', page)
    assert m, sid
    sec_end = page.index("</section>", m.end())
    lab = page.find('<div class="lab"', m.end())
    pos = lab if 0 <= lab < sec_end else sec_end
    page = page[:pos] + teach_html(sid, t) + "\n  " + page[pos:]

NOTES_DAY = f'<!--notes-start--><div class="day" data-day="notes" id="notes" hidden>\n{frag}\n</div><!--notes-end-->'
if "<!--notes-start-->" in page:
    page = re.sub(r"<!--notes-start-->.*?<!--notes-end-->", lambda _: NOTES_DAY, page, flags=re.S)
else:
    page = page.replace("</main>", NOTES_DAY + "\n</main>", 1)
open(PAGE, "w", encoding="utf-8").write(page)
print("notes:", OUT_MD, "| sections:", len(secs), "| income join/true:", income_join, income_true)
