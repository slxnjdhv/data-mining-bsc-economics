# Studio P1 guide: business understanding and Milestone M1

Week 3 · Wednesday · Project Studio P1 · 60 minutes · teams of 3–4

## 1. Aim

Today your team starts the semester project. You choose one of four tracks, write down the **decision** your project will support, fill in the **CRISP-DM business-understanding page**, pull a **first extract** of the data with SQL or pandas, and start a **data dictionary**. Together these make **Milestone M1**.

The project follows CRISP-DM (Cross-Industry Standard Process for Data Mining) all semester. Business understanding comes first because a model that answers the wrong question is useless, however accurate it is.

## 2. Learning outcomes

By the end of the studio your team can:

1. State a business or policy decision in one sentence: who decides, what they choose between, and when.
2. Translate the decision into a data-mining goal with measurable success criteria.
3. Assess the situation: data, people, time, constraints, risks and ethics.
4. Pull a first extract of the project data with SQL or pandas and report its size and first quality problems.
5. Write a data dictionary that another team could use without asking you questions.

## 3. Tools: open source only

Python 3 with pandas (Anaconda, as in Tuesday's lab), SQLite (built into Python as `sqlite3`; DB Browser for SQLite to look at tables), LibreOffice Calc to view CSV files, Jupyter, and your team's GitHub repository. Track D also needs `scipy` (included in Anaconda; otherwise `pip install scipy`). Track B needs `openpyxl` to read Excel files (included in Anaconda; otherwise `pip install openpyxl`).

## 4. The minute plan

| Minutes | Station | Faculty does | Teams do |
| --- | --- | --- | --- |
| 00–05 | 1 Brief | Explain M1 and the four tracks; show the worked Track C example on the website | Read the track cards |
| 05–12 | 2 Teams and tracks | Approves teams of 3–4 and balances the tracks | Form teams, choose a track, assign roles (lead, data, writer, checker) |
| 12–27 | 3 Business-understanding page | Visits each team; challenges vague decisions | Write the decision statement and fill the CRISP-DM template |
| 27–42 | 4 First extract | Helps with code errors | Run the starter code for your track, record rows, columns and three quality problems |
| 42–52 | 5 Data dictionary | Checks one dictionary per team | Describe at least 8 variables |
| 52–60 | 6 M1 check and commit | Reads the checklist aloud; announces the M1 deadline | Tick the checklist, agree who finishes what, push the work to the team repository, folder `m1/` |

## 5. Roles in the team

| Role | Today | All semester |
| --- | --- | --- |
| Lead | Keeps time, makes sure every station is done | Plans each milestone, talks to the faculty |
| Data | Runs the extract code | Owns the data pipeline and the cleaning log |
| Writer | Types the business-understanding page | Owns the memo and the dashboard text |
| Checker | Checks numbers against the code output and the checklist | Reviews every commit before submission |

In a team of three, the lead is also the checker. Rotate roles at each milestone.

## 6. The four tracks

| Track | Data (all open, on the lab PCs) | Unit of analysis | A decision it can support |
| --- | --- | --- | --- |
| A Credit risk | UCI Statlog German Credit (Hofmann 1994), 1,000 loan applicants, 20 attributes, good/bad label. Folder `data/uci/german_credit` | Loan applicant | Which applicants a bank should approve, when wrongly approving a bad borrower costs 5 times as much as wrongly rejecting a good one |
| B Retail | UCI Online Retail II (Chen 2019), about 1.07 million invoice lines of a UK online gift retailer, Dec 2009 to Dec 2011. Folder `data/uci/online_retail_ii` | Customer, or invoice | Which customers a retention campaign should target, or how much stock to plan per month |
| C District development | NFHS-5 district fact sheets (IIPS/MoHFW, compiled by Pratap Vardhan, CC BY 4.0): 341 Phase 1 districts in 21 states and UTs, 104 indicators. File `nfhs5_districts_long.csv` | District | Which districts a nutrition or health programme should prioritise, and which conditions go with poor outcomes |
| D Firm distress | UCI Polish Companies Bankruptcy (Tomczak 2016), about 43,000 firm-year records, 64 financial ratios, bankrupt label. Folder `data/uci/polish_bankruptcy` | Firm-year | Which firms a lender should watch as early-warning cases of distress |

All UCI datasets are licensed CC BY 4.0: cite the dataset and UCI. NFHS-5: cite IIPS and ICF (2021) and the compilation (Vardhan and K, 2020), and say "Phase 1 districts only".

## 7. The CRISP-DM business-understanding page (template)

Copy this template into `m1/business_understanding.md` in your team repository and fill every heading. Keep it to about two pages.

```text
# M1 Business understanding: <project title>
Team: <names and roles>          Track: <A/B/C/D>          Date: <date>

## 1. Decision statement (one sentence)
<Who> must decide <what, choosing between which options> by <when>, and wants evidence on <what>.

## 2. Business objectives
2.1 Background: why the decision matters (2-4 sentences, with one number)
2.2 Objectives: what the decision maker wants to achieve (2-3 bullets)
2.3 Business success criteria: how the decision maker will judge success (measurable)

## 3. Situation assessment
3.1 Resources: data, people, tools, time
3.2 Requirements, assumptions and constraints (including licence and coverage of the data)
3.3 Risks and contingencies (what could go wrong, and plan B)
3.4 Terminology: 4-6 terms the decision maker needs explained
3.5 Costs and benefits: what a wrong decision costs, and what a good one gains
3.6 Ethics and privacy: personal data? groups that could be harmed?

## 4. Data-mining goals
4.1 Data-mining goals: the task type (classification, regression, clustering, association, forecasting)
    and the target variable, if any
4.2 Data-mining success criteria: a number to beat (for example, a simple baseline)

## 5. Project plan
Milestones M1-M7 with dates and owners; tools; the first three tasks for next week

## 6. First extract
The code you ran, the size of the extract, and three data-quality problems you found
```

**A good decision statement** names a decision maker, a choice and a time. "Study malnutrition in India" is a topic, not a decision. "The state nutrition mission must choose 30 districts for an intensive programme before the next budget" is a decision.

## 8. Data dictionary (template)

Save as `m1/data_dictionary.csv` (open it in LibreOffice Calc) with one row per variable:

| variable | description (source wording) | unit | type | allowed values or range | missing | source and licence | quality notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| *example:* stunted_pct | Children under 5 years who are stunted (height-for-age) | % of children under 5 | numeric | 0–100 | 0 of 341 | NFHS-5 district fact sheets, CC BY 4.0 | survey estimate; has sampling error |

Describe **at least 8 variables**, including the target (if any) and the identifiers.

## 9. How to pull a first extract

Copy your track's starter script from `code/` into your repository, run it, and read the output. Each script prints the size of the data and first quality checks, and saves the extract to `outputs/`. The scripts expect the course folder layout: change the file path at the top if your copy of the data is elsewhere.

### Track A · German Credit (pandas)

The file has no header row and uses spaces between values. Codes such as A11 are explained in `german.doc`.

```python
COLS = ["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "savings", "employment_since",
        "instalment_rate_pct", "personal_status_sex", "other_debtors", "residence_since", "property", "age_years",
        "other_instalment_plans", "housing", "existing_credits", "job", "dependents", "telephone", "foreign_worker", "class"]
g = pd.read_csv(os.path.join(ROOT, "data", "uci", "german_credit", "german.data"), sep=" ", header=None, names=COLS)
print("Rows, columns:", g.shape)
print(g.head(3).to_string())
```

Then decode the target: `class` is 1 for good and 2 for bad (see `track_a_german_credit_first_look.py`, Step 2).

### Track B · Online Retail II (pandas, then SQL if you like)

```python
r = pd.read_excel(os.path.join(ROOT, "data", "uci", "online_retail_ii", "online_retail_II.xlsx"), sheet_name="Year 2010-2011")
print("Rows, columns:", r.shape)
print(r.dtypes.to_string())
print(r.head(3).to_string())
```

To query it with SQL, save it into SQLite and filter out cancellations:

```python
import sqlite3
con = sqlite3.connect("retail.db")
r.to_sql("lines", con, if_exists="replace", index=False)
print(pd.read_sql("""SELECT Country, ROUND(SUM(Quantity * Price)) AS revenue_gbp
                     FROM lines WHERE Invoice NOT LIKE 'C%' AND Quantity > 0
                     GROUP BY Country ORDER BY revenue_gbp DESC LIMIT 5;""", con))
```

### Track C · NFHS-5 districts (SQL in SQLite)

The file is **long**: one row per district and indicator (341 × 104 = 35,464 rows). A model needs it **wide**: one row per district, one column per indicator. Load it, put it into SQLite, and pivot with `CASE WHEN`:

```python
import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
NFHS_FILE = os.path.join(HERE, "..", "data", "nfhs5_districts_long.csv")   # copy of the book's file; change if yours is elsewhere
pd.set_option("display.width", 140)

long = pd.read_csv(NFHS_FILE)
print("Rows, columns:", long.shape)
print(long.columns.tolist())
print("States/UTs:", long["State"].nunique(), "| districts (state + name):", long.groupby(["State", "District"]).ngroups,
      "| unique district names:", long["District"].nunique(), "| indicators:", long["Indicator"].nunique())
print(long.head(3).to_string())
```

```python
CHOSEN = {  # short name: indicator number in the fact sheet
    "stunted_pct": 73, "wasted_pct": 74, "underweight_pct": 76, "child_anaemia_pct": 81,
    "women_10yr_school_pct": 15, "women_literate_pct": 14, "child_marriage_pct": 16,
    "electricity_pct": 7, "improved_sanitation_pct": 9, "clean_fuel_pct": 10, "health_insurance_pct": 12,
    "institutional_births_pct": 42, "full_vaccination_pct": 49, "oop_delivery_rs": 39,
}
con = sqlite3.connect(":memory:")
db = long.rename(columns={"State": "state", "State-Code": "state_code", "District": "district", "Indicator": "indicator",
                          "NFHS-5": "nfhs5", "NFHS-4": "nfhs4", "NFHS-5-note": "note5", "NFHS-4-note": "note4"})
db.to_sql("nfhs_long", con, index=False)
cols = ",\n  ".join(f"MAX(CASE WHEN indicator LIKE '{n}. %' THEN nfhs5 END) AS {k}" for k, n in CHOSEN.items())
SQL = f"""SELECT state, state_code, district,
  {cols},
  MAX(CASE WHEN indicator LIKE '73. %' THEN nfhs4 END) AS stunted_pct_nfhs4
FROM nfhs_long
GROUP BY state, state_code, district
ORDER BY state, district;"""
print(SQL)
extract = pd.read_sql(SQL, con)
print("Extract:", extract.shape)
print(extract.head(5).to_string())
```

Group by state **and** district: "Aurangabad" is a district in both Bihar and Maharashtra.

### Track D · Polish bankruptcy (scipy and pandas)

The files are in ARFF format (from the Weka software); `?` marks a missing value.

```python
frames = []
for k in range(1, 6):
    data, meta = arff.loadarff(os.path.join(ROOT, "data", "uci", "polish_bankruptcy", f"{k}year.arff"))
    f = pd.DataFrame(data)
    f["bankrupt"] = f["class"].str.decode("utf-8").astype(int)
    f["file"] = f"{k}year"
    frames.append(f.drop(columns="class"))
p = pd.concat(frames, ignore_index=True)
print("Rows, columns:", p.shape)
```

## 10. Milestone M1 checklist

- [ ] Team of 3–4 with roles written down; track chosen.
- [ ] Decision statement in one sentence: decision maker, choice, time.
- [ ] All CRISP-DM headings filled: objectives, success criteria, situation, risks, terminology, costs and benefits, ethics.
- [ ] Data-mining goal names the task type and the target variable (or says there is none).
- [ ] At least one measurable data-mining success criterion, such as a baseline to beat.
- [ ] First extract: code runs from a clean start; the number of rows and columns is reported.
- [ ] Three data-quality problems found in the extract, each with a planned fix.
- [ ] Data dictionary with at least 8 variables, units and missing counts.
- [ ] Data source and licence cited; coverage limits stated.
- [ ] Everything pushed to the team repository in folder `m1/`.

## 11. M1 rubric

Milestones are marked on the course's 3-point scale.

| Criterion | 3 · Strong | 2 · Adequate | 1 · Weak |
| --- | --- | --- | --- |
| Decision statement | Names a decision maker, a choice and a time; clearly answerable with the data | A decision, but vague on who or when | A topic, not a decision |
| Business objectives and success criteria | Objectives tied to the decision; success measurable | Objectives present; success not measurable | Missing or generic |
| Situation assessment | Resources, constraints, coverage, risks with plan B, ethics all specific to the data | Most headings filled, some generic | Several headings missing |
| Data-mining goal | Task type and target fit the decision; a baseline to beat | Task type given, no measurable criterion | Missing or does not fit the decision |
| First extract | Code runs; size reported; three real quality problems with planned fixes | Code runs; problems vague | Code does not run or no extract |
| Data dictionary | 8 or more variables with units, ranges, missing counts and sources | Fewer than 8 or missing units | Missing |

## 12. After the studio

Next week (Studio P2) you clean the project data and log every change, exactly as in Tuesday's lab. Bring your M1 feedback.
