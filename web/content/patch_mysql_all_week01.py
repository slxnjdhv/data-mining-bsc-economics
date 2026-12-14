"""Week 1 page: finish the move from SQLite to MySQL 8 (run LAST, after patch_easy_tue_week01.py).

- The practice tables are defined with the MySQL schema the labs use (VARCHAR, INT, DECIMAL,
  a separate FOREIGN KEY line). The in-browser engine (sql.js) gets a translated copy in which
  text columns ignore capitals, as MySQL's default collation does.
- Every error the page shows is reworded as MySQL 8 would word it, with its error code
  (messages checked on DB Fiddle, MySQL v8, 2026-12-14).
- Buttons and status lines no longer say "SQLite".
Safe to re-run: each change is skipped when it is already there.
"""
import os, re

PAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")
page = open(PAGE, encoding="utf-8").read()
miss = []

def rep(old, new, count=1):
    global page
    if old not in page and (not new or new in page):
        return
    if old not in page:
        miss.append(old[:70]); return
    page = page.replace(old, new) if count == 0 else page.replace(old, new, count)

# ---- 1. the practice schema: MySQL text shown, translated copy run ----
OLD_SCHEMA = re.search(r"/\* ---------------- SQLite ---------------- \*/\nconst SCHEMA = `PRAGMA foreign_keys = ON;\n.*?`;\n", page, flags=re.S)
NEW_SCHEMA = """/* ---------------- practice engine (MySQL schema; sql.js runs a translated copy) ---------------- */
const SCHEMA = `CREATE TABLE borrowers(
  borrower_id VARCHAR(5)   PRIMARY KEY,
  name        VARCHAR(40)  NOT NULL,
  state       VARCHAR(30)  NOT NULL,
  age         INT          CHECK (age >= 18),
  income_lakh DECIMAL(4,1),                          -- annual income, Rs lakh
  occupation  VARCHAR(40));
CREATE TABLE loans(
  loan_id     VARCHAR(5)   PRIMARY KEY,
  borrower_id VARCHAR(5)   NOT NULL,
  amount      INT          NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     VARCHAR(20),
  rate        DECIMAL(4,1),                               -- % a year
  status      VARCHAR(10)  CHECK (status IN ('Active','Repaid','Default')),
  FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id));
CREATE TABLE states(
  state  VARCHAR(30) PRIMARY KEY,
  region VARCHAR(20) NOT NULL);`;
/* MySQL compares text without regard to capitals, a primary key is never NULL, DECIMAL keeps 4.8 as 4.8 */
const liteSchema = s => "PRAGMA foreign_keys = ON;\\n" + s.replace(/VARCHAR\\((\\d+)\\)/g, "VARCHAR($1) COLLATE NOCASE")
  .replace(/PRIMARY KEY/g, "NOT NULL PRIMARY KEY").replace(/DECIMAL\\(4,1\\)/g, "REAL");
/* the same message MySQL 8 gives, with its error code */
function mysqlMsg(m, sql, ctx){
  m = String(m||""); sql = String(sql||""); ctx = ctx || {}; let r;
  if ((r = m.match(/UNIQUE constraint failed: (\\w+)\\.(\\w+)/))) return `Duplicate entry '${ctx.value||"…"}' for key '${r[1]}.PRIMARY' (error 1062)`;
  if (/FOREIGN KEY constraint failed/.test(m)) return ctx.del
    ? "Cannot delete or update a parent row: a foreign key constraint fails (`week01`.`loans`, CONSTRAINT `loans_ibfk_1` FOREIGN KEY (`borrower_id`) REFERENCES `borrowers` (`borrower_id`)) (error 1451)"
    : "Cannot add or update a child row: a foreign key constraint fails (`week01`.`loans`, CONSTRAINT `loans_ibfk_1` FOREIGN KEY (`borrower_id`) REFERENCES `borrowers` (`borrower_id`)) (error 1452)";
  if (/CHECK constraint failed/.test(m)){
    const n = /amount/.test(m) ? "loans_chk_1" : /status/.test(m) ? "loans_chk_2" : /age/.test(m) ? "borrowers_chk_1" : "…";
    return `Check constraint '${n}' is violated. (error 3819)`; }
  if ((r = m.match(/NOT NULL constraint failed: \\w+\\.(\\w+)/))) return `Column '${r[1]}' cannot be null (error 1048)`;
  if ((r = m.match(/no such table: (?:\\w+\\.)?(\\w+)/))) return `Table 'week01.${r[1]}' doesn't exist (error 1146)`;
  if ((r = m.match(/no such column: ([\\w.]+)/))) return `Unknown column '${r[1]}' in 'field list' (error 1054)`;
  if ((r = m.match(/ambiguous column name: ([\\w.]+)/))) return `Column '${r[1]}' in field list is ambiguous (error 1052)`;
  if (/misuse of aggregate/.test(m)) return "Invalid use of group function (error 1111)";
  if ((r = m.match(/near "([^"]*)": syntax error/)) || /incomplete input/.test(m)){
    let near = "";
    if (r){ const i = sql.indexOf(r[1]); near = (i >= 0 ? sql.slice(i) : r[1]).replace(/\\s+/g, " ").trim().slice(0, 60); }
    return `You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near '${near}' (error 1064)`; }
  if (/already exists/.test(m) && (r = m.match(/table (\\w+) already exists/))) return `Table '${r[1]}' already exists (error 1050)`;
  return m;
}
"""
if OLD_SCHEMA:
    page = page.replace(OLD_SCHEMA.group(0), NEW_SCHEMA, 1)
elif "function mysqlMsg(" not in page:
    miss.append("SCHEMA block")
rep('const SEED = SCHEMA + "\\n" +', 'const SEED = liteSchema(SCHEMA) + "\\n" +')

# ---- 2. status lines and buttons ----
rep('$("#engine").textContent = "SQLite is ready.";', '$("#engine").textContent = "The practice database is ready.";')
rep('$("#engine").textContent = "SQLite could not start. The animations still work."; $("#labStatus").textContent = "SQLite could not start.";',
    '$("#engine").textContent = "The practice database could not start. The animations still work."; $("#labStatus").textContent = "The practice database could not start. Use MySQL Workbench or DB Fiddle with the manual.";')
rep('$("#engine").textContent = "SQLite could not load (offline?). The animations still work.";',
    '$("#engine").textContent = "The practice database could not load (offline?). The animations still work.";')
rep('<span class="status" id="labStatus">Loading SQLite…</span>', '<span class="status" id="labStatus">Loading the practice database…</span>')
rep('<span class="status" id="engine">Loading SQLite…</span>', '<span class="status" id="engine">Loading the practice database…</span>')
rep('<span class="chip">Real SQLite runs in this page</span>', '<span class="chip">Practise MySQL in this page</span>')
rep('<button class="btn" id="selReal">Check in SQLite</button>', '<button class="btn" id="selReal">Check with the database</button>')
rep('"SQLite is still loading."', '"The practice database is still loading."', 0)
rep("'<div class=\"msg info\">SQLite is still loading.</div>'", "'<div class=\"msg info\">The practice database is still loading.</div>'")
rep('say("info","SQLite is still loading.");', 'say("info","The practice database is still loading.");')

# ---- 3. every error the page shows, in MySQL's words ----
rep('$("#insEngine").textContent = "Real SQLite agrees: the row was accepted (then rolled back, so the console data stays clean)."; }',
    '$("#insEngine").textContent = "The database agrees: the row was accepted (then rolled back, so the console data stays clean)."; }')
rep('catch(err){ $("#insEngine").textContent = "Real SQLite says: " + err.message; } finally { try{ d.exec("ROLLBACK TO sim; RELEASE sim;"); }',
    'catch(err){ $("#insEngine").textContent = "MySQL says: " + mysqlMsg(err.message, "", {value:id}); } finally { try{ d.exec("ROLLBACK TO sim; RELEASE sim;"); }')
rep('$("#insEngine").textContent="Real SQLite allowed the delete."; }', '$("#insEngine").textContent="The database allowed the delete."; }')
rep('catch(err){ $("#insEngine").textContent = "Real SQLite says: " + err.message; } finally { try{ d.exec("ROLLBACK TO del; RELEASE del;"); }',
    'catch(err){ $("#insEngine").textContent = "MySQL says: " + mysqlMsg(err.message, "", {del:true}); } finally { try{ d.exec("ROLLBACK TO del; RELEASE del;"); }')
rep('$("#selRealOut").textContent = `SQLite returned ${r.rows.length} rows', '$("#selRealOut").textContent = `The database returned ${r.rows.length} rows')
rep('}catch(e){ $("#selRealOut").textContent = e.message; } });', '}catch(e){ $("#selRealOut").textContent = "MySQL says: " + mysqlMsg(e.message, selSqlText()); } });')
rep('<div class="msg bad">SQLite error: ${esc(e.message)}. Check spelling', '<div class="msg bad">MySQL says: ${esc(mysqlMsg(e.message, $("#sqlIn") ? $("#sqlIn").value : ""))}. Check spelling')
rep('<div class="msg bad">SQLite error: ${esc(e.message)}</div>', '<div class="msg bad">MySQL says: ${esc(mysqlMsg(e.message, $("#sqlIn") ? $("#sqlIn").value : ""))}</div>')
rep("(This page's engine, SQLite, words it: ${esc(e.message)}.) ", "")
rep('`This page\'s engine (SQLite) says: ${esc(e.message)}. ${esc(labFriendly(e.message))}`', '`MySQL says: ${esc(mysqlMsg(e.message, ta.value))}. ${esc(labFriendly(e.message))}`', 0)
rep('$("#reflNote").textContent = "SQLite says: " + e.message;', '$("#reflNote").textContent = "MySQL says: " + mysqlMsg(e.message, m[0]);')

# ---- 4. explanations that still named SQLite ----
rep("The boxes on this page run a small engine (SQLite) inside your browser: it accepts the same MySQL code and gives the same rows; for Steps 7",
    "The boxes on this page run a small practice engine inside your browser: it accepts the same MySQL code, gives the same rows and shows MySQL's messages; for Steps 7")
rep("The practice boxes on this page run SQLite inside your browser and load it for you; every query in this lab gives the same rows there as in MySQL.",
    "The practice boxes on this page load it for you inside your browser; every query in this lab gives the same rows there as in MySQL, and errors are shown in MySQL's words.")
rep("This box runs SQLite inside your browser, so its error messages are SQLite's. Run the same query on DB Fiddle (MySQL v8) or in MySQL Workbench to see MySQL's message; ",
    "This box runs a practice engine inside your browser and shows each error in MySQL's words, with its error code. Run the same query on DB Fiddle (MySQL v8) or in MySQL Workbench to see it from MySQL itself; ")
rep("A <b>database management system (DBMS)</b> such as SQLite, MySQL or PostgreSQL is the software",
    "A <b>database management system (DBMS)</b> such as MySQL (the one this course uses), PostgreSQL or Oracle is the software")
rep('case "PRAGMA": h = "A SQLite setting. " + C("PRAGMA foreign_keys = ON") + " tells SQLite to check foreign keys, which it does not do unless asked."; break;',
    'case "PRAGMA": h = "A setting of some other database systems (not MySQL). MySQL checks foreign keys without being asked."; break;')
rep("The SQL engine is SQLite compiled to JavaScript (sql.js).",
    "The labs use MySQL 8; the practice boxes run sql.js, a small engine in the browser, with the same tables, and show MySQL's messages.")
rep('MySQL says: ${esc(mysqlMsg(e.message, $("#sqlIn") ? $("#sqlIn").value : ""))}. Check spelling of table and column names, quotes around text, and commas between columns.</div>',
    'MySQL says: ${esc(mysqlMsg(e.message, $("#sqlIn") ? $("#sqlIn").value : ""))}${/no such|syntax|incomplete/.test(e.message) ? ". Check spelling of table and column names, quotes around text, and commas between columns." : ""}</div>')

open(PAGE, "w", encoding="utf-8").write(page)
left =[m.start() for m in re.finditer("SQLite", page)]
print("mysql-all: done |", len(miss), "not found:", *miss, sep="\n  " if miss else " ")
print("SQLite mentions left in page:", len(left))
