-- week01_lab1.sql: Tuesday lab, all steps in order (FICTIONAL data)
PRAGMA foreign_keys = ON;

-- Step 1: Create borrowers
CREATE TABLE borrowers(
  borrower_id TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  state       TEXT NOT NULL,
  age         INTEGER CHECK (age >= 18),
  income_lakh REAL,
  occupation  TEXT);

-- Step 2: Create loans, linked to borrowers
CREATE TABLE loans(
  loan_id     TEXT PRIMARY KEY,
  borrower_id TEXT NOT NULL REFERENCES borrowers(borrower_id),
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- Rs thousand
  purpose     TEXT,
  rate        REAL,                                  -- % a year
  status      TEXT CHECK (status IN ('Active','Repaid','Default')));

-- Step 3: Create states
CREATE TABLE states(
  state  TEXT PRIMARY KEY,
  region TEXT NOT NULL);

-- Step 4: Insert the 12 borrowers
BEGIN;
INSERT INTO borrowers VALUES('B01', 'Asha Patil', 'Maharashtra', 34, 4.8, 'Farmer');
INSERT INTO borrowers VALUES('B02', 'Ravi Kumar', 'Bihar', 29, 3.2, 'Shopkeeper');
INSERT INTO borrowers VALUES('B03', 'Meena Iyer', 'Tamil Nadu', 41, 9.5, 'Teacher');
INSERT INTO borrowers VALUES('B04', 'Imran Shaikh', 'Maharashtra', 38, 6.1, 'Tailoring unit');
INSERT INTO borrowers VALUES('B05', 'Lakshmi Reddy', 'Telangana', 45, 7.4, 'Dairy farmer');
INSERT INTO borrowers VALUES('B06', 'Gurpreet Singh', 'Punjab', 52, 12.0, 'Farmer');
INSERT INTO borrowers VALUES('B07', 'Anita Das', 'West Bengal', 27, 3.9, 'Weaver');
INSERT INTO borrowers VALUES('B08', 'Suresh Yadav', 'Uttar Pradesh', 36, 4.2, 'Driver');
INSERT INTO borrowers VALUES('B09', 'Fatima Khan', 'Uttar Pradesh', 31, 5.0, 'Beautician');
INSERT INTO borrowers VALUES('B10', 'Kiran Joshi', 'Gujarat', 47, 10.8, 'Trader');
INSERT INTO borrowers VALUES('B11', 'Deepak Nair', 'Kerala', 33, 8.6, 'Software tester');
INSERT INTO borrowers VALUES('B12', 'Pooja Sharma', 'Rajasthan', 24, 2.6, 'Student');
COMMIT;

-- Step 5: Insert the 16 loans
BEGIN;
INSERT INTO loans VALUES('L101', 'B01', 150, 'Agriculture', 7.0, 'Repaid');
INSERT INTO loans VALUES('L102', 'B01', 220, 'Agriculture', 7.5, 'Active');
INSERT INTO loans VALUES('L103', 'B02', 80, 'MSME', 12.5, 'Default');
INSERT INTO loans VALUES('L104', 'B03', 400, 'Housing', 8.6, 'Active');
INSERT INTO loans VALUES('L105', 'B04', 260, 'MSME', 11.0, 'Active');
INSERT INTO loans VALUES('L106', 'B04', 120, 'MSME', 11.5, 'Repaid');
INSERT INTO loans VALUES('L107', 'B05', 180, 'Agriculture', 7.2, 'Active');
INSERT INTO loans VALUES('L108', 'B06', 650, 'Agriculture', 6.8, 'Repaid');
INSERT INTO loans VALUES('L109', 'B07', 60, 'MSME', 13.0, 'Default');
INSERT INTO loans VALUES('L110', 'B08', 300, 'Vehicle', 9.8, 'Active');
INSERT INTO loans VALUES('L111', 'B09', 90, 'MSME', 12.0, 'Active');
INSERT INTO loans VALUES('L112', 'B10', 520, 'Housing', 8.4, 'Active');
INSERT INTO loans VALUES('L113', 'B10', 140, 'Vehicle', 9.5, 'Repaid');
INSERT INTO loans VALUES('L114', 'B11', 350, 'Education', 9.9, 'Active');
INSERT INTO loans VALUES('L115', 'B08', 110, 'Education', 10.5, 'Default');
INSERT INTO loans VALUES('L116', 'B05', 95, 'Agriculture', 7.4, 'Default');
COMMIT;

-- Step 6: Insert the 10 states
BEGIN;
INSERT INTO states VALUES('Maharashtra', 'West');
INSERT INTO states VALUES('Gujarat', 'West');
INSERT INTO states VALUES('Rajasthan', 'North');
INSERT INTO states VALUES('Punjab', 'North');
INSERT INTO states VALUES('Uttar Pradesh', 'Central');
INSERT INTO states VALUES('Bihar', 'East');
INSERT INTO states VALUES('West Bengal', 'East');
INSERT INTO states VALUES('Tamil Nadu', 'South');
INSERT INTO states VALUES('Telangana', 'South');
INSERT INTO states VALUES('Kerala', 'South');
COMMIT;

-- Step 7: Reuse loan ID L101
INSERT INTO loans VALUES('L101','B03',100,'MSME',10.0,'Active');

-- Step 8: A loan for borrower B99
INSERT INTO loans VALUES('L117','B99',100,'MSME',10.0,'Active');

-- Step 9: A negative amount
INSERT INTO loans VALUES('L118','B03',-20,'MSME',10.0,'Active');

-- Step 10: Pooja's first loan
INSERT INTO loans VALUES('L119','B12',75,'Education',10.0,'Active');

-- Step 11: See every borrower
SELECT * FROM borrowers;

-- Step 12: Filter and sort
SELECT name, state, income_lakh
FROM borrowers
WHERE income_lakh > 6
ORDER BY income_lakh DESC;

-- Step 13: Your turn: borrowers over 40
SELECT name, age
FROM borrowers
WHERE age > 40
ORDER BY age DESC;

-- Step 14: Loans per purpose
SELECT purpose, COUNT(*) AS n_loans
FROM loans
GROUP BY purpose;

-- Step 15: Your turn: average income by state
SELECT state, AVG(income_lakh) AS avg_income_lakh
FROM borrowers
GROUP BY state;

-- Step 16: The manager's question: average loan size by state
SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY avg_loan_k DESC;

-- Step 17a: Change one thing: Active loans only
SELECT b.state,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
WHERE l.status = 'Active'
GROUP BY b.state
ORDER BY avg_loan_k DESC;

-- Step 17b: Change one thing: MAX instead of AVG
SELECT b.state,
       COUNT(*)                AS n_loans,
       MAX(l.amount)           AS max_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY b.state
ORDER BY max_loan_k DESC;

-- Step 17c: Change one thing: group by purpose
SELECT l.purpose,
       COUNT(*)                AS n_loans,
       ROUND(AVG(l.amount), 1) AS avg_loan_k
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
GROUP BY l.purpose
ORDER BY avg_loan_k DESC;
