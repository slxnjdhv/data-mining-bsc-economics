"""Week 1 Tuesday lab (build the database) on MySQL 8.

Writes
  ../lab1_build_database/data/week01_society_mysql.sql   Steps 1-6 in one file (MySQL Workbench or DB Fiddle)
  runs_tue_mysql.json           every (Schema SQL, Query SQL) pair the Tuesday report needs
  runs_tue_mysql_compact.js     the same, compact, to paste into the DB Fiddle page (schema = list of part names)
The runs are executed on www.db-fiddle.com (Database: MySQL v8) in Chrome; the raw answers are saved in
results_tue_mysql.txt and rendered by fiddle_md.py through {{M:run_id}} (the same placeholder as Wednesday)."""
import json, os
from make_runs_mysql import CREATE, rows   # the Wednesday script holds the shared MySQL table definitions

HERE = os.path.dirname(os.path.abspath(__file__))
W1 = os.path.dirname(HERE)

CB, CL, CS = [c.strip() + ("" if c.strip().endswith(";") else ";") for c in CREATE.split(";\n\n")]
CL_INLINE = CL.replace("  borrower_id VARCHAR(5)   NOT NULL,", "  borrower_id VARCHAR(5)   NOT NULL REFERENCES borrowers(borrower_id),") \
              .replace(",\n  FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id));", ");")
assert "FOREIGN KEY" not in CL_INLINE and "REFERENCES" in CL_INLINE
PARTS = {
    "DB": "CREATE DATABASE week01;\nUSE week01;",
    "CB": CB, "CL": CL, "CS": CS, "CLI": CL_INLINE,
    "IB": "START TRANSACTION;\n" + "\n".join(rows("borrowers")) + "\nCOMMIT;",
    "IL": "START TRANSACTION;\n" + "\n".join(rows("loans")) + "\nCOMMIT;",
    "IS": "START TRANSACTION;\n" + "\n".join(rows("states")) + "\nCOMMIT;",
    "P":  "INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');",
}
S1, S2, S3 = ["DB", "CB"], ["DB", "CB", "CL"], ["DB", "CB", "CL", "CS"]
S4, S5, S6 = S3 + ["IB"], S3 + ["IB", "IL"], S3 + ["IB", "IL", "IS"]
S10 = S6 + ["P"]

COUNTS = ("SELECT (SELECT COUNT(*) FROM borrowers) AS borrowers,\n"
          "       (SELECT COUNT(*) FROM loans)     AS loans,\n"
          "       (SELECT COUNT(*) FROM states)    AS states;")
MGR = """SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC, b.state;"""
POOJA = PARTS["P"]

runs = []
def run(rid, schema, query): runs.append({"id": rid, "s": schema, "q": query})

run("t_p1", ["DB"], "SELECT DATABASE() AS current_database;")
run("t_s1", S1, "DESCRIBE borrowers;\nSELECT * FROM borrowers;")
run("t_s2", S2, "DESCRIBE loans;")
run("t_s3", S3, "SHOW TABLES;")
run("t_s4", S4, COUNTS)
run("t_s5", S5, COUNTS)
run("t_s6", S6, COUNTS)
run("t_s7", S6, "INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');")
run("t_s8", S6, "INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');")
run("t_s9", S6, "INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');")
run("t_s10", S6, POOJA + "\nSELECT * FROM loans WHERE borrower_id = 'B12';")
run("t_s10b", S10, COUNTS)
run("t_s11", S10, "SELECT * FROM borrowers;")
run("t_s12", S10, "SELECT name, state, income_lakh\nFROM borrowers\nWHERE income_lakh > 6\nORDER BY income_lakh DESC;")
run("t_s13", S10, "SELECT name, age\nFROM borrowers\nWHERE age > 40\nORDER BY age DESC;")
run("t_s14", S10, "SELECT purpose, COUNT(*) AS n_loans\nFROM loans\nGROUP BY purpose\nORDER BY purpose;")
run("t_s15raw", S10, "SELECT state, AVG(income_lakh)\nFROM borrowers\nGROUP BY state\nORDER BY state;")
run("t_s15", S10, "SELECT state, ROUND(AVG(income_lakh), 2) AS avg_income_lakh\nFROM borrowers\nGROUP BY state\nORDER BY state;")
run("t_s16", S10, MGR)
run("t_s17a", S10, MGR.replace("GROUP BY b.state", "WHERE l.status = 'Active'\nGROUP BY b.state"))
run("t_s17b", S10, MGR.replace("ROUND(AVG(l.amount), 1) AS avg_loan_k", "MAX(l.amount)           AS max_loan_k").replace("ORDER BY avg_loan_k", "ORDER BY max_loan_k"))
run("t_s17c", S10, MGR.replace("b.state", "l.purpose"))
# teaching extras
run("t_trap", ["DB", "CB", "CLI", "IB"], "INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');\nSELECT loan_id, borrower_id, amount FROM loans;")
run("t_rollback", S6, "START TRANSACTION;\nINSERT INTO loans VALUES('L120','B03',100,'MSME',10.0,'Active');\n"
                      "SELECT COUNT(*) AS loans_inside FROM loans;\nROLLBACK;\nSELECT COUNT(*) AS loans_after_rollback FROM loans;")
run("t_constraints", S3, "SELECT constraint_name, constraint_type, table_name\nFROM information_schema.table_constraints\n"
                         "WHERE table_schema = 'week01'\nORDER BY table_name, constraint_type, constraint_name;")
# common errors
run("t_e_order", S3 + ["IL"], COUNTS)
run("t_e_twice", S6 + ["CB"], COUNTS)
run("t_e_dbtwice", ["DB", "DB"], "SELECT DATABASE() AS current_database;")
run("t_e_textkey", ["DB"], "CREATE TABLE t(borrower_id TEXT PRIMARY KEY);")
run("t_e_status", S6, "INSERT INTO loans VALUES('L121','B03',100,'MSME',10.0,'Closed');")
run("t_e_age", S6, "INSERT INTO borrowers VALUES('B13','Ritu Ghosh','Bihar',16,1.2,'Student');")
run("t_e_typo", S10, "SELECT * FROM loan;")
run("t_e_dquote", S10, "SELECT loan_id FROM loans WHERE status = \"Default\";")
run("t_e_nogroup", S10, "SELECT state, AVG(income_lakh) AS avg_income_lakh FROM borrowers;")
run("t_e_semicolon", S10, "SELECT name FROM borrowers WHERE age > 40\nSELECT name FROM borrowers;")
run("t_e_comma", S10, "SELECT name state FROM borrowers WHERE age > 50;")

HEAD = ("-- week01_society_mysql.sql: Deccan Teaching Credit Society (FICTIONAL data, for teaching only)\n"
        "-- MySQL 8. Tuesday's Steps 1-6 in one file: 12 borrowers, 16 loans, 10 states (no test loan L119).\n"
        "-- Use it if you fall behind on Tuesday, and to start Wednesday's lab.\n"
        "-- MySQL Workbench: File > Open SQL Script, then the lightning bolt (run everything).\n"
        "-- DB Fiddle (www.db-fiddle.com, Database: MySQL v8): paste ALL of this into the left box, Schema SQL.\n"
        "-- WARNING: the DROP line deletes the three tables (and anything in them) before building them again.\n\n")
SCRIPT = ("CREATE DATABASE IF NOT EXISTS week01;\nUSE week01;\n"
          "DROP TABLE IF EXISTS loans, borrowers, states;   -- start clean if you run the file again\n\n"
          + "\n\n".join(PARTS[k] for k in ["CB", "CL", "CS", "IB", "IL", "IS"]) + "\n")
open(os.path.join(W1, "lab1_build_database", "data", "week01_society_mysql.sql"), "w", encoding="utf-8").write(HEAD + SCRIPT)
wed = open(os.path.join(W1, "lab2_joins_having", "data", "week01_society_mysql.sql"), encoding="utf-8").read()
assert SCRIPT.strip() in wed.replace("\n\n\n", "\n\n"), "Tuesday's Steps 1-6 must equal Wednesday's setup script"

json.dump([{"id": r["id"], "schema": "\n\n".join(PARTS[k] for k in r["s"]), "query": r["q"]} for r in runs],
          open(os.path.join(HERE, "runs_tue_mysql.json"), "w", encoding="utf-8"), indent=1)
js = "window.PARTS_T=" + json.dumps(PARTS) + ";window.RUNS_T=" + json.dumps(runs) + ";'loaded '+RUNS_T.length"
open(os.path.join(HERE, "runs_tue_mysql_compact.js"), "w", encoding="utf-8").write(js)
print(len(runs), "runs; compact js", len(js), "chars")
