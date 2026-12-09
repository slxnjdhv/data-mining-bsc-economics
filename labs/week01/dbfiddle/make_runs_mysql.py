"""Week 1 Wednesday lab (joins and HAVING) on MySQL 8.

Writes
  ../lab2_joins_having/data/week01_society_mysql.sql   the society's database for MySQL 8 (DB Fiddle or MySQL Workbench)
  runs_mysql.json            every (Schema SQL, Query SQL) pair the report needs
  runs_mysql_compact.js      the same, compact, to paste into the DB Fiddle page
The runs are executed on www.db-fiddle.com (Database: MySQL v8) in Chrome; the raw answers are saved in
results_mysql.txt (same format as results_dbfiddle.txt) and rendered by fiddle_md.py ({{M:run_id}})."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
W1 = os.path.dirname(HERE)
SQLITE = open(os.path.join(W1, "lab1_build_database", "data", "week01_society.sql"), encoding="utf-8").read()

# MySQL notes: a key column must be VARCHAR (not TEXT); a foreign key must be written as a separate
# FOREIGN KEY line (MySQL silently ignores REFERENCES written inside a column); CHECK is enforced from 8.0.16.
CREATE = """CREATE TABLE borrowers(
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
  region VARCHAR(20) NOT NULL);"""

def rows(t):
    return [l for l in SQLITE.splitlines() if l.startswith(f"INSERT INTO {t} ")]
assert len(rows("borrowers")) == 12 and len(rows("loans")) == 16 and len(rows("states")) == 10
INS = "\n\n".join("START TRANSACTION;\n" + "\n".join(rows(t)) + "\nCOMMIT;" for t in ["borrowers", "loans", "states"])

HEAD = ("-- week01_society_mysql.sql: Deccan Teaching Credit Society (FICTIONAL data, for teaching only)\n"
        "-- MySQL 8. 12 borrowers, 16 loans, 10 states (Tuesday's Steps 1-6, without Pooja's test loan L119).\n"
        "-- DB Fiddle (www.db-fiddle.com, Database: MySQL v8): paste ALL of this into the left box, Schema SQL.\n"
        "-- MySQL Workbench: open this file (File > Open SQL Script) and run it all (the lightning-bolt button).\n\n")
WB = ("CREATE DATABASE IF NOT EXISTS week01;\nUSE week01;\n"
      "DROP TABLE IF EXISTS loans, borrowers, states;   -- start clean if you run the file again\n\n")
SCHEMA = WB + CREATE + "\n\n" + INS
FULL = HEAD + SCHEMA + "\n"
open(os.path.join(W1, "lab2_joins_having", "data", "week01_society_mysql.sql"), "w", encoding="utf-8").write(FULL)

L119 = "INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');"
P = {1: "SELECT COUNT(*) FROM borrowers b JOIN loans l ON l.borrower_id = b.borrower_id;",
     2: "SELECT COUNT(*) FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id;",
     3: "SELECT COUNT(*) FROM borrowers CROSS JOIN loans;",
     4: "SELECT COUNT(*) FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;"}
CH = {
 1: "SELECT name, state FROM borrowers WHERE state = 'Maharashtra';",
 2: "SELECT loan_id, amount FROM loans WHERE amount > 200;",
 3: "SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';",
 4: "SELECT purpose, ROUND(AVG(amount), 1) AS avg_amount\nFROM loans\nGROUP BY purpose\nORDER BY avg_amount DESC;",
 5: "SELECT purpose, SUM(amount) AS total\nFROM loans\nGROUP BY purpose\nHAVING SUM(amount) > 500;",
 6: "SELECT borrower_id, COUNT(*) AS n\nFROM loans\nGROUP BY borrower_id\nHAVING COUNT(*) > 1;",
 7: "SELECT l.loan_id, b.name, l.amount\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nORDER BY l.loan_id;",
 8: "SELECT b.state,\n       ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 2) AS default_rate\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY b.state;",
 9: "SELECT b.name\nFROM borrowers b\nLEFT JOIN loans l ON l.borrower_id = b.borrower_id\nWHERE l.loan_id IS NULL;",
 10: "SELECT b.state, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nHAVING SUM(l.amount) > 400\nORDER BY total DESC;",
 11: "SELECT purpose, COUNT(*) AS defaults\nFROM loans\nWHERE status = 'Default'\nGROUP BY purpose\nHAVING COUNT(*) >= 2;",
 12: "SELECT s.region, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nJOIN states s ON s.state = b.state\nGROUP BY s.region\nORDER BY total DESC;",
}
runs = []
def run(rid, query, schema=SCHEMA): runs.append({"id": rid, "schema": schema, "query": query})

run("m_check", "SELECT COUNT(*) AS n_loans FROM loans;\nSELECT VERSION() AS mysql_version;")
for k, q in P.items(): run(f"m_p{k}", q)
run("m_p2rows", "SELECT b.borrower_id, b.name, l.loan_id, l.amount\nFROM borrowers b\nLEFT JOIN loans l ON l.borrower_id = b.borrower_id\nORDER BY b.borrower_id, l.loan_id;")
run("m_p_l119", "\n".join(P.values()), schema=SCHEMA + "\n\n" + L119)
for k, q in CH.items(): run(f"m_ch{k:02d}", q)
run("m_ch03_noalias", "SELECT COUNT(*) FROM loans WHERE status = 'Default';")
run("m_ch04_raw", "SELECT purpose, AVG(amount) AS avg_amount\nFROM loans\nGROUP BY purpose\nORDER BY avg_amount DESC;")
run("m_ch08_raw", "SELECT b.state, AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END) AS default_rate\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY b.state;")
run("m_ch08_n", "SELECT b.state, COUNT(*) AS n_loans,\n       SUM(CASE WHEN l.status = 'Default' THEN 1 ELSE 0 END) AS n_default,\n       ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 2) AS default_rate\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY default_rate DESC, n_loans DESC, b.state;")
run("m_ch10_all", "SELECT b.state, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY total DESC, b.state;")
run("m_ch12_n", "SELECT s.region, COUNT(*) AS n_loans, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nJOIN states s ON s.state = b.state\nGROUP BY s.region\nORDER BY total DESC;")
run("m_part3", "SELECT b.occupation, l.loan_id, l.amount, l.purpose\nFROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id\nWHERE l.status = 'Default'\nORDER BY l.amount DESC;")
# common errors and surprises
run("m_e_ambiguous", "SELECT borrower_id, name, amount FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;")
run("m_e_aggwhere", "SELECT purpose, SUM(amount) FROM loans WHERE SUM(amount) > 500 GROUP BY purpose;")
run("m_e_alias", "SELECT l.amount FROM loans;")
run("m_e_typo", "SELECT * FROM loan;")
run("m_e_eqnull", "SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id = NULL;")
run("m_e_lower", "SELECT name, state FROM borrowers WHERE state = 'maharashtra';")
run("m_e_dquote", "SELECT COUNT(*) AS n_default FROM loans WHERE status = \"Default\";")
run("m_e_nogroup", "SELECT purpose, SUM(amount) AS total FROM loans;")
run("m_e_joinnoon", "SELECT s.region, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nJOIN states s\nGROUP BY s.region\nORDER BY total DESC;")
run("m_e_joinnoon_n", "SELECT COUNT(*) AS n_rows, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nJOIN states s;")
run("m_e_noon", "SELECT s.region, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nCROSS JOIN states s\nGROUP BY s.region\nORDER BY total DESC;")
run("m_e_semicolon", "SELECT name FROM borrowers WHERE state = 'Bihar'\nSELECT name FROM borrowers;")

json.dump(runs, open(os.path.join(HERE, "runs_mysql.json"), "w", encoding="utf-8"), indent=1)
# compact form for the browser: the schema is the same for all but one run
js = ("window.RUNS_M=" + json.dumps([{"id": r["id"], "q": r["query"], "l119": r["schema"] != SCHEMA} for r in runs])
      + ";window.SCHEMA_M=" + json.dumps(SCHEMA) + ";window.L119_M=" + json.dumps(L119) + ";'loaded '+RUNS_M.length")
open(os.path.join(HERE, "runs_mysql_compact.js"), "w", encoding="utf-8").write(js)
print(len(runs), "runs; setup script", len(FULL), "chars; compact js", len(js))
