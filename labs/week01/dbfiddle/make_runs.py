"""Week 1 labs on DB Fiddle (www.db-fiddle.com, PostgreSQL 16).

DB Fiddle's SQLite engine did not run on 2026-12-01 (its server answered "Cannot read properties of undefined
(reading 'version')"), so the online route uses PostgreSQL 16, which enforces every key and rule.

This script
  1. writes the PostgreSQL setup script  ../lab1_build_database/data/week01_society_postgres.sql  (and a copy in lab2),
  2. writes runs.json: every (Schema SQL, Query SQL) pair the two labs ask students to run on DB Fiddle.
The runs were executed on DB Fiddle in Chrome; the raw answers are saved in results.json, and
make_dbfiddle_docs.py turns them into the report sections.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
W1 = os.path.dirname(HERE)
SQLITE = open(os.path.join(W1, "lab1_build_database", "data", "week01_society.sql"), encoding="utf-8").read()

# ---- PostgreSQL versions of the three tables (REAL -> NUMERIC(4,1): exact decimals, clean averages)
CREATE_B = """CREATE TABLE borrowers(
  borrower_id TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  state       TEXT NOT NULL,
  age         INTEGER CHECK (age >= 18),
  income_lakh NUMERIC(4,1),
  occupation  TEXT);"""
CREATE_L = """CREATE TABLE loans(
  loan_id     TEXT PRIMARY KEY,
  borrower_id TEXT NOT NULL REFERENCES borrowers(borrower_id),
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     TEXT,
  rate        NUMERIC(4,1),                          -- % a year
  status      TEXT CHECK (status IN ('Active','Repaid','Default')));"""
CREATE_S = """CREATE TABLE states(
  state  TEXT PRIMARY KEY,
  region TEXT NOT NULL);"""

def rows(t):
    return [l for l in SQLITE.splitlines() if l.startswith(f"INSERT INTO {t} ")]
INS = {t: "BEGIN;\n" + "\n".join(rows(t)) + "\nCOMMIT;" for t in ["borrowers", "loans", "states"]}
assert len(rows("borrowers")) == 12 and len(rows("loans")) == 16 and len(rows("states")) == 10

HEAD = ("-- week01_society_postgres.sql: Deccan Teaching Credit Society (FICTIONAL data, for teaching only)\n"
        "-- PostgreSQL version for DB Fiddle (www.db-fiddle.com, choose Database: PostgreSQL v16).\n"
        "-- Paste ALL of this into the left box, Schema SQL. 12 borrowers, 16 loans, 10 states.\n\n")
FULL = HEAD + "\n\n".join([CREATE_B, CREATE_L, CREATE_S, INS["borrowers"], INS["loans"], INS["states"]]) + "\n"
for lab in ["lab1_build_database", "lab2_joins_having"]:
    open(os.path.join(W1, lab, "data", "week01_society_postgres.sql"), "w", encoding="utf-8").write(FULL)

POOJA = "INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');"
S1, S2, S3 = CREATE_B, CREATE_B + "\n\n" + CREATE_L, CREATE_B + "\n\n" + CREATE_L + "\n\n" + CREATE_S
S4 = S3 + "\n\n" + INS["borrowers"]; S5 = S4 + "\n\n" + INS["loans"]; S6 = S5 + "\n\n" + INS["states"]
S10 = S6 + "\n\n" + POOJA
MGR = """SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC, b.state;"""
COUNTS = ("SELECT (SELECT COUNT(*) FROM borrowers) AS borrowers,\n"
          "       (SELECT COUNT(*) FROM loans)     AS loans,\n"
          "       (SELECT COUNT(*) FROM states)    AS states;")

runs = []
def run(rid, schema, query): runs.append({"id": rid, "schema": schema, "query": query})

# ---------------- Lab 1
run("l1_s1", S1, "SELECT * FROM borrowers;")
run("l1_s2", S2, "SELECT * FROM loans;")
run("l1_s3", S3, "SELECT table_name FROM information_schema.tables\nWHERE table_schema = 'public'\nORDER BY table_name;")
run("l1_s4", S4, COUNTS)
run("l1_s5", S5, COUNTS)
run("l1_s6", S6, COUNTS)
run("l1_s7", S6, "INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');")
run("l1_s8", S6, "INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');")
run("l1_s9", S6, "INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');")
run("l1_s10", S6, POOJA + "\nSELECT * FROM loans WHERE borrower_id = 'B12';")
run("l1_s10b", S10, COUNTS)
run("l1_s11", S10, "SELECT * FROM borrowers;")
run("l1_s12", S10, "SELECT name, state, income_lakh\nFROM borrowers\nWHERE income_lakh > 6\nORDER BY income_lakh DESC;")
run("l1_s13", S10, "SELECT name, age\nFROM borrowers\nWHERE age > 40\nORDER BY age DESC;")
run("l1_s14", S10, "SELECT purpose, COUNT(*) AS n_loans\nFROM loans\nGROUP BY purpose\nORDER BY purpose;")
run("l1_s15raw", S10, "SELECT state, AVG(income_lakh)\nFROM borrowers\nGROUP BY state\nORDER BY state;")
run("l1_s15", S10, "SELECT state, ROUND(AVG(income_lakh), 2) AS avg_income_lakh\nFROM borrowers\nGROUP BY state\nORDER BY state;")
run("l1_s16", S10, MGR)
run("l1_s17a", S10, MGR.replace("GROUP BY b.state", "WHERE l.status = 'Active'\nGROUP BY b.state"))
# common errors
run("l1_e_order", S3 + "\n\n" + INS["loans"] + "\n\n" + INS["borrowers"], COUNTS)
run("l1_e_twice", S6 + "\n\n" + CREATE_B, COUNTS)
run("l1_e_typo", S10, "SELECT * FROM loan;")
run("l1_e_dquote", S10, "SELECT loan_id FROM loans WHERE status = \"Default\";")
run("l1_e_nogroup", S10, "SELECT state, AVG(income_lakh) AS avg_income_lakh FROM borrowers;")
run("l1_e_semicolon", S10, "SELECT name FROM borrowers WHERE age > 40\nSELECT name FROM borrowers;")

# ---------------- Lab 2 (16 loans, no L119)
L2 = S6
run("l2_p1", L2, "SELECT COUNT(*) FROM borrowers b JOIN loans l ON l.borrower_id = b.borrower_id;")
run("l2_p2", L2, "SELECT COUNT(*) FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id;")
run("l2_p3", L2, "SELECT COUNT(*) FROM borrowers CROSS JOIN loans;")
run("l2_p4", L2, "SELECT COUNT(*) FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id IS NULL;")
run("l2_p2rows", L2, "SELECT b.borrower_id, b.name, l.loan_id, l.amount\nFROM borrowers b\nLEFT JOIN loans l ON l.borrower_id = b.borrower_id\nORDER BY b.borrower_id, l.loan_id;")
CH = {
 1: "SELECT name, state FROM borrowers WHERE state = 'Maharashtra';",
 2: "SELECT loan_id, amount FROM loans WHERE amount > 200;",
 3: "SELECT COUNT(*) AS n_default FROM loans WHERE status = 'Default';",
 4: "SELECT purpose, ROUND(AVG(amount), 1) AS avg_amount\nFROM loans\nGROUP BY purpose\nORDER BY avg_amount DESC;",
 5: "SELECT purpose, SUM(amount) AS total\nFROM loans\nGROUP BY purpose\nHAVING SUM(amount) > 500\nORDER BY purpose;",
 6: "SELECT borrower_id, COUNT(*) AS n\nFROM loans\nGROUP BY borrower_id\nHAVING COUNT(*) > 1\nORDER BY borrower_id;",
 7: "SELECT l.loan_id, b.name, l.amount\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nORDER BY l.loan_id;",
 8: "SELECT b.state,\n       ROUND(AVG(CASE WHEN l.status = 'Default' THEN 1.0 ELSE 0 END), 2) AS default_rate\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY b.state;",
 9: "SELECT b.name\nFROM borrowers b\nLEFT JOIN loans l ON l.borrower_id = b.borrower_id\nWHERE l.loan_id IS NULL;",
 10: "SELECT b.state, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nHAVING SUM(l.amount) > 400\nORDER BY total DESC;",
 11: "SELECT purpose, COUNT(*) AS defaults\nFROM loans\nWHERE status = 'Default'\nGROUP BY purpose\nHAVING COUNT(*) >= 2;",
 12: "SELECT s.region, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nJOIN states s ON s.state = b.state\nGROUP BY s.region\nORDER BY total DESC;",
}
for k, q in CH.items(): run(f"l2_ch{k:02d}", L2, q)
run("l2_ch03_noalias", L2, "SELECT COUNT(*) FROM loans WHERE status = 'Default';")
run("l2_ch04_raw", L2, "SELECT purpose, AVG(amount) AS avg_amount FROM loans GROUP BY purpose ORDER BY avg_amount DESC;")
run("l2_ch10_all", L2, "SELECT b.state, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nGROUP BY b.state\nORDER BY total DESC, b.state;")
run("l2_e_ambiguous", L2, "SELECT borrower_id, name, amount FROM loans l JOIN borrowers b ON l.borrower_id = b.borrower_id;")
run("l2_e_aggwhere", L2, "SELECT purpose, SUM(amount) FROM loans WHERE SUM(amount) > 500 GROUP BY purpose;")
run("l2_e_alias", L2, "SELECT l.amount FROM loans;")
run("l2_e_eqnull", L2, "SELECT b.name FROM borrowers b LEFT JOIN loans l ON l.borrower_id = b.borrower_id WHERE l.loan_id = NULL;")
run("l2_e_noon", L2, "SELECT s.region, SUM(l.amount) AS total\nFROM loans l\nJOIN borrowers b ON l.borrower_id = b.borrower_id\nCROSS JOIN states s\nGROUP BY s.region\nORDER BY total DESC;")
run("l2_e_joinnoon", L2, "SELECT s.region, SUM(l.amount) AS total
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN states s
GROUP BY s.region
ORDER BY total DESC;")
run("l2_e_lower", L2, "SELECT name FROM borrowers WHERE state = 'maharashtra';")

json.dump(runs, open(os.path.join(HERE, "runs.json"), "w", encoding="utf-8"), indent=1)
print(len(runs), "runs; setup script", len(FULL), "chars")
