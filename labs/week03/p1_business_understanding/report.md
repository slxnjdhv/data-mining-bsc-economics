# Studio P1 report: a worked Milestone M1 for Track C, with notes for Tracks A, B and D

Week 3 · Wednesday · Project Studio P1 · worked example · every output below is pasted from a real run

## 1. How to use this report

This is a model answer for Milestone M1. Section 2 is a complete M1 for **Track C (district development)** written the way a strong team would write it, with the real first extract and data dictionary produced by running `code/track_c_nfhs_first_extract.py` on `nfhs5_districts_long.csv`. Section 3 gives shorter model notes for Tracks A, B and D, each with a first extract that was actually run. Use it to see the standard expected; do not copy its decision statement, because your team must make its own choices.

## 2. Track C worked example: which districts should a nutrition programme prioritise?

### 2.1 Decision statement

A national nutrition programme team (our role-play client) must choose **30 of the 341 NFHS-5 Phase 1 districts** for an intensive two-year child-nutrition drive before the next budget cycle, and wants evidence on **which districts have the worst child nutrition and which district conditions go with it**.

### 2.2 Business objectives

**Background.** A stunted child is too short for his or her age, the result of long-term under-nutrition. Stunting is linked to lower schooling and lower adult earnings, so it is an economic problem as well as a health one. In the 341 Phase 1 districts, the share of children under five who are stunted ranges from 15.5% to 59.0% (median 33.8%), so where the money goes matters.

**Objectives.**

- Direct the drive to districts where child under-nutrition is worst.
- Within those districts, know which conditions (mothers' schooling, sanitation, clean cooking fuel, health insurance, child marriage) to work on alongside food.
- Be able to explain the choice to state governments in plain language.

**Business success criteria.** The programme team accepts a list of 30 districts with a one-line reason for each; every district on the list is in the top quarter on at least one of stunting, wasting or underweight; and the list can be reproduced from the code.

### 2.3 Situation assessment

**Resources.** Data: NFHS-5 district fact sheets, Phase 1, long format, 35,464 rows (341 districts × 104 indicators), with NFHS-4 (2015–16) values where they exist. Team of four for 12 weeks; Python, pandas, SQLite and scikit-learn; faculty mentoring in each studio.

**Requirements, assumptions and constraints.**

- Licence: the compilation is CC BY 4.0. We must credit IIPS/MoHFW and Pratap Vardhan and say we changed the format.
- Coverage: **Phase 1 only**: 21 states and UTs. Uttar Pradesh, Madhya Pradesh, Rajasthan, Odisha, Jharkhand, Chhattisgarh and other Phase 2 states are missing. Our ranking is a ranking of Phase 1 districts, not of India.
- The values are survey estimates. Each has sampling error, and some are based on few cases (see the quality notes below).
- We assume that the indicator definitions are the same in every district, which holds because NFHS uses one questionnaire.

**Risks and contingencies.**

| Risk | Plan B |
| --- | --- |
| Small-sample estimates make some districts look worse or better than they are | Flag indicators with "Based on 25–49 unweighted cases"; do not rank on an indicator that is missing or flagged in many districts |
| Reading correlation as cause: districts with more schooled mothers have less stunting, but schooling may stand in for income | Call these "conditions that go with stunting", not causes; test robustness with several conditions together |
| Ecological fallacy: district averages say nothing certain about individual children | Keep every statement at district level |
| Districts created after 2015–16 have no NFHS-4 value | Use NFHS-4 only for the change analysis, on the 262 districts that have it |
| Naming districts as "worst" can stigmatise them | Present the list as "priority for support", with reasons |

**Terminology.** *Stunting*: low height for age (chronic under-nutrition). *Wasting*: low weight for height (acute under-nutrition). *Underweight*: low weight for age (a mix of both). *Anaemia*: low haemoglobin in the blood. *Phase 1 district*: a district surveyed and released in the first phase of NFHS-5. *Unweighted cases*: the number of people actually interviewed behind a percentage.

**Costs and benefits.** Choosing a district that does not need the drive wastes a slot that a worse-off district needed. Missing a high-need district leaves children at risk for two more years, a cost that is hard to reverse because stunting after age two is largely permanent. A clear, reproducible list also lowers the political cost of the choice.

**Ethics and privacy.** The data are district aggregates: no individual can be identified, so there is no personal data under the DPDP Act 2023. The ethical risks are misreading uncertain estimates and stigmatising districts, both handled above.

### 2.4 Data-mining goals

1. **Regression** (Milestone M3): predict a district's stunting percentage from its conditions (schooling, sanitation, fuel, insurance, child marriage, births in a facility). Target: `stunted_pct`.
2. **Explanation** (M4): show which conditions the model relies on most, with SHAP values (a method you meet in Week 11 that measures how much each variable moves a prediction), and say clearly that this is association.
3. **Clustering** (M5): group districts with similar profiles and name each group, so that each group gets a matching package of actions.
4. **Dashboard** (M2): a district explorer the programme team can filter by state.

**Data-mining success criteria.** On districts the model has not seen (cross-validation, Week 8), the regression's mean absolute error must be at least 20% lower than a simple baseline that predicts each district's state average. Clusters must be stable when the model is rerun and describable in one sentence each.

### 2.5 Project plan

| Milestone | Week | What we deliver | Owner |
| --- | --- | --- | --- |
| M1 | 3 | This page, the first extract and the data dictionary | Lead and writer |
| P2 (studio) | 4 | Clean data and cleaning log: notes, missing values, district names | Data |
| M2 | 5 | EDA notebook and a published dashboard | Writer and data |
| M3 | 8 | Baseline plus two stronger regression models, cross-validated | Data and checker |
| M4 | 11 | Evaluation and SHAP explanation | Checker |
| M5 | 12 | District clusters, one action per cluster | Lead |
| M6 | 13 | A forecast of a related series (NFHS gives only two survey rounds, so the series is agreed with the faculty) | Data |
| P8 (studio) | 14 | Privacy and ethics checklist | Writer |
| M7 | 15 | Model card, bias check, memo and pitch | Whole team |

The first three tasks for next week: turn the "not shown" notes into missing values with a flag; decide what to do with the 8 districts missing full vaccination; check district names against a list of Phase 1 districts.

### 2.6 First extract: the code and what it returned

**Step 1: load the long file.**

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

```text
Rows, columns: (35464, 8)
['State', 'State-Code', 'District', 'Indicator', 'NFHS-5', 'NFHS-4', 'NFHS-5-note', 'NFHS-4-note']
States/UTs: 21 | districts (state + name): 341 | unique district names: 340 | indicators: 104
                        State State-Code District                                                                Indicator  NFHS-5  NFHS-4 NFHS-5-note NFHS-4-note
0  Andaman and Nicobar Island         AN  Nicobar  1. Female population age 6 years and above who ever attended school (%)    78.0    77.2         NaN         NaN
1  Andaman and Nicobar Island         AN  Nicobar                                     2. Population below age 15 years (%)    23.0    25.4         NaN         NaN
2  Andaman and Nicobar Island         AN  Nicobar           3. Sex ratio of the total population (females per 1,000 males)   973.0   957.0         NaN         NaN
```

The file has 8 columns and one row per district and indicator. There are 341 districts but only 340 district names, because a district is identified by its state **and** its name.

**Step 2: quality checks on the long file.**

```python
per_district = long.groupby(["State", "District"]).size()
print("Rows per district:", per_district.value_counts().to_dict())
dup_names = long.groupby("District")["State"].nunique()
print("District names used in two states:", dup_names[dup_names > 1].index.tolist())
print()
print("NFHS-5 notes:")
print(long["NFHS-5-note"].value_counts(dropna=False).to_string())
hidden = long["NFHS-5-note"].str.startswith("Percentage not shown", na=False)
print("Rows with 'not shown' that still carry a number:", int(long.loc[hidden, "NFHS-5"].notna().sum()))
print("Missing NFHS-5 values:", int(long["NFHS-5"].isna().sum()), "| missing NFHS-4 values:", int(long["NFHS-4"].isna().sum()))
names = pd.Series(long["Indicator"].unique())
wording = names.str.replace(r"^\d+\.\s*", "", regex=True)
twice = names[wording.duplicated(keep=False)]
print("Indicators whose wording appears under two numbers:", len(twice), "(blood sugar and blood pressure: women first, then men)")
print(twice.str[:60].tolist())
```

```text
Rows per district: {104: 341}
District names used in two states: ['Aurangabad']

NFHS-5 notes:
NFHS-5-note
NaN                                                              30728
Based on 25-49 unweighted cases                                   2720
Percentage not shown; based on fewer than 25 unweighted cases     2016
Rows with 'not shown' that still carry a number: 0
Missing NFHS-5 values: 2018 | missing NFHS-4 values: 16427
Indicators whose wording appears under two numbers: 12 (blood sugar and blood pressure: women first, then men)
['86. Blood sugar level - high (141-160 mg/dl)23 (%)', '87. Blood sugar level - very high (>160 mg/dl)23 (%)', '88. Blood sugar level - high or very high (>140 mg/dl) or ta', '89. Blood sugar level - high (141-160 mg/dl)23 (%)', '90. Blood sugar level - very high (>160 mg/dl)23 (%)', '91. Blood sugar level - high or very high (>140 mg/dl) or ta', '92. Mildly elevated blood pressure (Systolic 140-159 mm of H', '93. Moderately or severely elevated blood pressure (Systolic', '94. Elevated blood pressure (Systolic ≥140 mm of Hg and/or D', '95. Mildly elevated blood pressure (Systolic 140-159 mm of H', '96. Moderately or severely elevated blood pressure (Systolic', '97. Elevated blood pressure (Systolic ≥140 mm of Hg and/or D']
```

Every district has all 104 indicator rows. "Aurangabad" is a district in Bihar and in Maharashtra, so `district` alone is not a key. 2,016 NFHS-5 values are "not shown" because they rest on fewer than 25 cases, and the file already leaves those cells empty; another 2,720 values carry the caution "Based on 25–49 unweighted cases". NFHS-4 is missing far more often (16,427 cells) because many districts did not exist in 2015–16 and some indicators were new in NFHS-5. Twelve indicators share their wording with another: the blood sugar and blood pressure questions appear once for women (86–88, 92–94) and once for men (89–91, 95–97). They can only be told apart by their number, so the extract identifies indicators by number. The digits glued to some names, such as "mg/dl)23", are footnote numbers from the fact sheets, not data.

**Step 3: the SQL extract.**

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

```text
SELECT state, state_code, district,
  MAX(CASE WHEN indicator LIKE '73. %' THEN nfhs5 END) AS stunted_pct,
  MAX(CASE WHEN indicator LIKE '74. %' THEN nfhs5 END) AS wasted_pct,
  MAX(CASE WHEN indicator LIKE '76. %' THEN nfhs5 END) AS underweight_pct,
  MAX(CASE WHEN indicator LIKE '81. %' THEN nfhs5 END) AS child_anaemia_pct,
  MAX(CASE WHEN indicator LIKE '15. %' THEN nfhs5 END) AS women_10yr_school_pct,
  MAX(CASE WHEN indicator LIKE '14. %' THEN nfhs5 END) AS women_literate_pct,
  MAX(CASE WHEN indicator LIKE '16. %' THEN nfhs5 END) AS child_marriage_pct,
  MAX(CASE WHEN indicator LIKE '7. %' THEN nfhs5 END) AS electricity_pct,
  MAX(CASE WHEN indicator LIKE '9. %' THEN nfhs5 END) AS improved_sanitation_pct,
  MAX(CASE WHEN indicator LIKE '10. %' THEN nfhs5 END) AS clean_fuel_pct,
  MAX(CASE WHEN indicator LIKE '12. %' THEN nfhs5 END) AS health_insurance_pct,
  MAX(CASE WHEN indicator LIKE '42. %' THEN nfhs5 END) AS institutional_births_pct,
  MAX(CASE WHEN indicator LIKE '49. %' THEN nfhs5 END) AS full_vaccination_pct,
  MAX(CASE WHEN indicator LIKE '39. %' THEN nfhs5 END) AS oop_delivery_rs,
  MAX(CASE WHEN indicator LIKE '73. %' THEN nfhs4 END) AS stunted_pct_nfhs4
FROM nfhs_long
GROUP BY state, state_code, district
ORDER BY state, district;
Extract: (341, 18)
                        state state_code                district  stunted_pct  wasted_pct  underweight_pct  child_anaemia_pct  women_10yr_school_pct  women_literate_pct  child_marriage_pct  electricity_pct  improved_sanitation_pct  clean_fuel_pct  health_insurance_pct  institutional_births_pct  full_vaccination_pct  oop_delivery_rs  stunted_pct_nfhs4
0  Andaman and Nicobar Island         AN                 Nicobar         21.6        15.7             24.6               37.7                   53.5                87.5                11.4             97.9                     83.5            56.9                   2.7                      97.8                  64.2           2278.0               20.3
1  Andaman and Nicobar Island         AN  North & Middle Andaman         27.0        27.0             42.8               30.4                   41.0                84.0                15.4             93.2                     86.4            61.3                   2.1                      97.7                   NaN           1904.0               32.5
2  Andaman and Nicobar Island         AN           South Andaman         21.1        12.6             17.4               43.4                   57.5                86.7                17.1             99.6                     89.3            91.9                   1.2                      99.5                  76.3           3460.0               20.1
3              Andhra Pradesh         AP               Anantapur         36.0        19.3             40.6               55.8                   31.3                63.6                37.3             99.6                     71.3            86.4                  73.2                      94.7                  81.8           2682.0               40.3
4              Andhra Pradesh         AP                Chittoor         27.1        14.8             27.9               54.9                   40.3                69.3                28.1             99.7                     74.6            86.6                  70.7                      97.1                  66.6           2533.0               31.4
```

The query turns the long table into a wide one: `CASE WHEN` picks the value of one indicator, and `MAX` collapses the 104 rows of each district into one row. The result has 341 rows, one per district, and 18 columns.

**Step 4: the same extract with pandas, as a check.**

```python
pick = long[long["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int).isin(CHOSEN.values())].copy()
pick["num"] = pick["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
wide = pick.pivot_table(index=["State", "District"], columns="num", values="NFHS-5", aggfunc="max")
wide = wide.rename(columns={n: k for k, n in CHOSEN.items()})
check = extract.set_index(["state", "district"])[list(CHOSEN)]
same = np.allclose(check.sort_index().to_numpy(dtype=float), wide.sort_index()[list(CHOSEN)].to_numpy(dtype=float), equal_nan=True)
print("SQL and pandas give the same numbers:", same)
```

```text
SQL and pandas give the same numbers: True
```

SQL and pandas agree, which protects against a mistake in either one.

**Step 5: the data dictionary.**

```python
full_text = long.drop_duplicates("Indicator").set_index(long.drop_duplicates("Indicator")["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int))["Indicator"]
caution = long[long["NFHS-5-note"].str.startswith("Based on 25-49", na=False)]
caution_n = caution["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int).value_counts()
rows = [{"variable": "state", "nfhs_indicator": "State or UT name as in the file", "unit": "text", "type": "category (21 values)",
         "non_missing": extract["state"].notna().sum(), "missing": 0, "caution_25_49_cases": 0, "min": "", "median": "", "max": ""},
        {"variable": "state_code", "nfhs_indicator": "Two-letter state code", "unit": "text", "type": "category",
         "non_missing": extract["state_code"].notna().sum(), "missing": 0, "caution_25_49_cases": 0, "min": "", "median": "", "max": ""},
        {"variable": "district", "nfhs_indicator": "District name (unique only together with state)", "unit": "text", "type": "identifier",
         "non_missing": extract["district"].notna().sum(), "missing": 0, "caution_25_49_cases": 0, "min": "", "median": "", "max": ""}]
for k, n in list(CHOSEN.items()) + [("stunted_pct_nfhs4", 73)]:
    v = extract[k]
    rows.append({"variable": k, "nfhs_indicator": full_text[n] + (" [NFHS-4, 2015-16]" if k.endswith("nfhs4") else " [NFHS-5, 2019-21]"),
                 "unit": "Rs per delivery" if k == "oop_delivery_rs" else "% of the group named", "type": "numeric",
                 "non_missing": int(v.notna().sum()), "missing": int(v.isna().sum()),
                 "caution_25_49_cases": 0 if k.endswith("nfhs4") else int(caution_n.get(n, 0)),
                 "min": round(v.min(), 1), "median": round(v.median(), 1), "max": round(v.max(), 1)})
dd = pd.DataFrame(rows)
print(dd.drop(columns="nfhs_indicator").to_string(index=False))
dd.to_csv(os.path.join(OUT, "trackC_data_dictionary.csv"), index=False)
```

```text
                variable                 unit                 type  non_missing  missing  caution_25_49_cases    min  median      max
                   state                 text category (21 values)          341        0                    0                        
              state_code                 text             category          341        0                    0                        
                district                 text           identifier          341        0                    0                        
             stunted_pct % of the group named              numeric          341        0                    0   15.5    33.8     59.0
              wasted_pct % of the group named              numeric          341        0                    0    4.5    19.8     48.0
         underweight_pct % of the group named              numeric          341        0                    0    7.2    31.1     57.2
       child_anaemia_pct % of the group named              numeric          341        0                    0   28.0    67.9     95.5
   women_10yr_school_pct % of the group named              numeric          341        0                    0   13.9    40.3     85.8
      women_literate_pct % of the group named              numeric          341        0                    0   42.1    76.9     99.7
      child_marriage_pct % of the group named              numeric          341        0                    0    0.0    22.5     57.6
         electricity_pct % of the group named              numeric          341        0                    0   75.4    98.8    100.0
 improved_sanitation_pct % of the group named              numeric          341        0                    0   29.2    74.7     99.9
          clean_fuel_pct % of the group named              numeric          341        0                    0    8.6    61.3     99.5
    health_insurance_pct % of the group named              numeric          341        0                    0    1.2    33.9     79.5
institutional_births_pct % of the group named              numeric          341        0                    0   21.4    93.2    100.0
    full_vaccination_pct % of the group named              numeric          333        8                  140   38.3    77.0    100.0
         oop_delivery_rs      Rs per delivery              numeric          340        1                   13  502.0  3671.0  18578.0
       stunted_pct_nfhs4 % of the group named              numeric          262       79                    0   12.4    33.5     57.3
```

The full dictionary, saved as `outputs/trackC_data_dictionary.csv`:

| variable | nfhs_indicator | unit | type | non_missing | missing | caution_25_49_cases | min | median | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| state | State or UT name as in the file | text | category (21 values) | 341 | 0 | 0 |  |  |  |
| state_code | Two-letter state code | text | category | 341 | 0 | 0 |  |  |  |
| district | District name (unique only together with state) | text | identifier | 341 | 0 | 0 |  |  |  |
| stunted_pct | 73. Children under 5 years who are stunted (height-for-age)18 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 15.5 | 33.8 | 59 |
| wasted_pct | 74. Children under 5 years who are wasted (weight-for-height)18 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 4.5 | 19.8 | 48 |
| underweight_pct | 76. Children under 5 years who are underweight (weight-for-age)18 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 7.2 | 31.1 | 57.2 |
| child_anaemia_pct | 81. Children age 6-59 months who are anaemic (<11.0 g/dl)22 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 28 | 67.9 | 95.5 |
| women_10yr_school_pct | 15. Women with 10 or more years of schooling (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 13.9 | 40.3 | 85.8 |
| women_literate_pct | 14. Women who are literate4 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 42.1 | 76.9 | 99.7 |
| child_marriage_pct | 16. Women age 20-24 years married before age 18 years (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 0 | 22.5 | 57.6 |
| electricity_pct | 7. Population living in households with electricity (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 75.4 | 98.8 | 100 |
| improved_sanitation_pct | 9. Population living in households that use an improved sanitation facility2 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 29.2 | 74.7 | 99.9 |
| clean_fuel_pct | 10. Households using clean fuel for cooking3 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 8.6 | 61.3 | 99.5 |
| health_insurance_pct | 12. Households with any usual member covered under a health insurance/financing scheme (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 1.2 | 33.9 | 79.5 |
| institutional_births_pct | 42. Institutional births (%) [NFHS-5, 2019-21] | % of the group named | numeric | 341 | 0 | 0 | 21.4 | 93.2 | 100 |
| full_vaccination_pct | 49. Children age 12-23 months fully vaccinated based on information from either vaccination card or mother's recall11 (%) [NFHS-5, 2019-21] | % of the group named | numeric | 333 | 8 | 140 | 38.3 | 77 | 100 |
| oop_delivery_rs | 39. Average out-of-pocket expenditure per delivery in a public health facility (Rs.) [NFHS-5, 2019-21] | Rs per delivery | numeric | 340 | 1 | 13 | 502 | 3,671 | 18,578 |
| stunted_pct_nfhs4 | 73. Children under 5 years who are stunted (height-for-age)18 (%) [NFHS-4, 2015-16] | % of the group named | numeric | 262 | 79 | 0 | 12.4 | 33.5 | 57.3 |


**Step 6: a first look.**

```python
print(extract[["stunted_pct", "women_10yr_school_pct", "improved_sanitation_pct", "clean_fuel_pct"]].describe().round(1).to_string())
by_state = extract.groupby("state").agg(districts=("district", "count"), mean_stunted=("stunted_pct", "mean"),
                                        max_stunted=("stunted_pct", "max")).round(1).sort_values("mean_stunted", ascending=False)
print(by_state.to_string())
by_state.to_csv(os.path.join(OUT, "trackC_states_covered.csv"))
r = extract[["women_10yr_school_pct", "stunted_pct"]].corr().iloc[0, 1]
print(f"Correlation, women's 10+ years of schooling vs child stunting: {r:.2f}")
change = (extract["stunted_pct"] - extract["stunted_pct_nfhs4"]).describe().round(1)
print("Change in stunting, NFHS-5 minus NFHS-4 (percentage points):", change[["count", "mean", "min", "max"]].to_dict())
top = extract.nlargest(10, "stunted_pct")[["state", "district", "stunted_pct", "women_10yr_school_pct", "improved_sanitation_pct"]]
print(top.to_string(index=False))
top.to_csv(os.path.join(OUT, "trackC_top10_stunting.csv"), index=False)
extract.to_csv(os.path.join(OUT, "trackC_first_extract.csv"), index=False)

fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].hist(extract["stunted_pct"].dropna(), bins=25, color="#2747a8")
ax[0].set_xlabel("children under 5 who are stunted (%)"); ax[0].set_ylabel("districts"); ax[0].set_title("Stunting across 341 Phase 1 districts", fontsize=9)
ax[1].scatter(extract["women_10yr_school_pct"], extract["stunted_pct"], s=10, alpha=.6, color="#0d7568")
ax[1].set_xlabel("women with 10+ years of schooling (%)"); ax[1].set_ylabel("stunted (%)"); ax[1].set_title(f"Schooling and stunting, r = {r:.2f}", fontsize=9)
fig.text(0.01, 0.01, "Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only.", fontsize=6.5)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(os.path.join(OUT, "trackC_first_look.png"), dpi=130); plt.close(fig)
print("Saved trackC_first_extract.csv, trackC_data_dictionary.csv, trackC_states_covered.csv, trackC_top10_stunting.csv, trackC_first_look.png")
```

```text
       stunted_pct  women_10yr_school_pct  improved_sanitation_pct  clean_fuel_pct
count        341.0                  341.0                    341.0           341.0
mean          34.1                   40.9                     72.8            59.9
std            8.2                   14.8                     15.1            23.9
min           15.5                   13.9                     29.2             8.6
25%           28.3                   30.0                     62.8            40.3
50%           33.8                   40.3                     74.7            61.3
75%           39.6                   48.8                     84.4            80.1
max           59.0                   85.8                     99.9            99.5
                                      districts  mean_stunted  max_stunted
state                                                                     
Meghalaya                                    11          43.0         59.0
Bihar                                        38          42.6         54.2
Gujarat                                      33          38.7         55.3
Assam                                        33          35.7         48.5
Dadra & Nagar Haveli and Daman & Diu          3          35.4         42.4
Maharashtra                                  36          35.1         45.8
Karnataka                                    30          34.6         57.6
Telangana                                    31          33.2         49.7
West Bengal                                  20          33.2         44.8
Nagaland                                     11          33.2         44.0
Tripura                                       8          33.0         47.0
Himachal Pradesh                             12          31.6         42.6
Mizoram                                       8          30.5         43.8
Ladakh                                        2          30.4         36.5
Andhra Pradesh                               13          30.4         50.5
Jammu and Kashmir                            20          26.2         37.3
Goa                                           2          26.2         28.3
Sikkim                                        4          24.9         31.8
Manipur                                       9          24.6         34.0
Kerala                                       14          23.3         31.3
Andaman and Nicobar Island                    3          23.2         27.0
Correlation, women's 10+ years of schooling vs child stunting: -0.55
Change in stunting, NFHS-5 minus NFHS-4 (percentage points): {'count': 262.0, 'mean': -0.6, 'min': -18.6, 'max': 16.9}
         state               district  stunted_pct  women_10yr_school_pct  improved_sanitation_pct
     Meghalaya       West Khasi Hills         59.0                   16.4                     87.8
     Karnataka                 Yadgir         57.6                   26.4                     37.4
       Gujarat                  Dahod         55.3                   23.1                     35.9
         Bihar              Sitamarhi         54.2                   19.2                     50.7
         Bihar             Sheikhpura         53.6                   28.3                     54.2
     Meghalaya South West Khasi Hills         51.4                   23.4                     89.6
Andhra Pradesh                Kurnool         50.5                   33.4                     73.5
       Gujarat                  Patan         50.5                   22.6                     73.1
         Bihar                 Araria         49.9                   16.8                     32.2
     Meghalaya     East Jaintia Hills         49.8                   23.0                     83.6
Saved trackC_first_extract.csv, trackC_data_dictionary.csv, trackC_states_covered.csv, trackC_top10_stunting.csv, trackC_first_look.png
```

![](outputs/trackC_first_look.png)

### 2.7 What the first extract tells the programme team

- **Spread.** Stunting runs from 15.5% to 59.0% across Phase 1 districts, with a median of 33.8%. The ten worst districts are in Meghalaya, Karnataka, Gujarat, Bihar and Andhra Pradesh. West Khasi Hills (Meghalaya) has the highest share, 59.0%.
- **States differ, but so do districts within them.** Meghalaya and Bihar have the highest state averages among the districts covered (43.0% and 42.6%), yet Karnataka, with an average of 34.6%, contains Yadgir at 57.6%. Choosing whole states would miss such districts.
- **A first association.** Districts where more women have 10 or more years of schooling have less stunting (correlation −0.55). This is a lead for M3, not a cause: schooling also stands for income, roads and health services.
- **Little change since NFHS-4.** In the 262 districts with both rounds, stunting changed by −0.6 percentage points on average, but some districts improved by 18.6 points and others worsened by 16.9.

### 2.8 Data-quality problems found, and the plan for next week

| Problem | Where | Planned fix (Studio P2) |
| --- | --- | --- |
| Values not shown (fewer than 25 cases) are empty | full vaccination: 8 districts | Keep as missing with a flag; do not impute an outcome used for ranking |
| Values based on only 25–49 cases | full vaccination: 140 districts; out-of-pocket delivery cost: 13 | Add a caution flag; check results with and without these districts |
| District name is not a key | Aurangabad in Bihar and Maharashtra | Always use state + district as the key |
| NFHS-4 missing for new districts | stunting: 79 of 341 districts | Use change only for the 262 districts with both rounds |
| Indicator wording repeated for women and men | indicators 86–97 | Identify indicators by number, never by text |
| State names differ from other files | "Andaman and Nicobar Island" here; "Andaman & Nicobar Islands" in the RBI state file | A mapping table before any join, as in Tuesday's lab |

## 3. Model notes for the other tracks

### 3.1 Track A · credit risk (UCI German Credit)

**Decision statement (example).** A bank's retail-credit committee must decide which personal-loan applicants to approve, knowing that approving a borrower who later defaults costs about five times as much as turning away a good borrower (the cost matrix in `german.doc`).

**First extract.**

```python
COLS = ["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "savings", "employment_since",
        "instalment_rate_pct", "personal_status_sex", "other_debtors", "residence_since", "property", "age_years",
        "other_instalment_plans", "housing", "existing_credits", "job", "dependents", "telephone", "foreign_worker", "class"]
g = pd.read_csv(os.path.join(ROOT, "data", "uci", "german_credit", "german.data"), sep=" ", header=None, names=COLS)
print("Rows, columns:", g.shape)
print(g.head(3).to_string())
```

```text
Rows, columns: (1000, 21)
  checking_status  duration_months credit_history purpose  credit_amount_dm savings employment_since  instalment_rate_pct personal_status_sex other_debtors  residence_since property  age_years other_instalment_plans housing  existing_credits   job  dependents telephone foreign_worker  class
0             A11                6            A34     A43              1169     A65              A75                    4                 A93          A101                4     A121         67                   A143    A152                 2  A173           1      A192           A201      1
1             A12               48            A32     A43              5951     A61              A73                    2                 A92          A101                2     A121         22                   A143    A152                 1  A173           1      A191           A201      2
2             A14               12            A34     A46              2096     A61              A74                    2                 A93          A101                3     A121         49                   A143    A152                 1  A172           2      A191           A201      1
```

```python
g["bad"] = (g["class"] == 2).astype(int)                    # german.doc: 1 = good, 2 = bad
PURPOSE = {"A40": "car (new)", "A41": "car (used)", "A42": "furniture/equipment", "A43": "radio/television",
           "A44": "domestic appliances", "A45": "repairs", "A46": "education", "A48": "retraining", "A49": "business", "A410": "others"}
CHECKING = {"A11": "< 0 DM", "A12": "0 to < 200 DM", "A13": ">= 200 DM or salary account", "A14": "no checking account"}
g["purpose"] = g["purpose"].map(PURPOSE)
g["checking_status"] = g["checking_status"].map(CHECKING)
print("Missing cells:", int(g.isna().sum().sum()), "| duplicate rows:", int(g.duplicated().sum()))
print("Good vs bad:", g["bad"].value_counts().rename({0: "good", 1: "bad"}).to_dict())
print(g[["duration_months", "credit_amount_dm", "age_years"]].describe().round(0).to_string())
tab = g.groupby("checking_status").agg(applicants=("bad", "size"), bad_rate=("bad", "mean")).round(3).sort_values("bad_rate", ascending=False)
print(tab.to_string())
tab.to_csv(os.path.join(OUT, "trackA_bad_rate_by_checking.csv"))
g.to_csv(os.path.join(OUT, "trackA_first_extract.csv"), index=False)
print("Saved trackA_first_extract.csv and trackA_bad_rate_by_checking.csv")
```

```text
Missing cells: 0 | duplicate rows: 0
Good vs bad: {'good': 700, 'bad': 300}
       duration_months  credit_amount_dm  age_years
count           1000.0            1000.0     1000.0
mean              21.0            3271.0       36.0
std               12.0            2823.0       11.0
min                4.0             250.0       19.0
25%               12.0            1366.0       27.0
50%               18.0            2320.0       33.0
75%               24.0            3972.0       42.0
max               72.0           18424.0       75.0
                             applicants  bad_rate
checking_status                                  
< 0 DM                              274     0.493
0 to < 200 DM                       269     0.390
>= 200 DM or salary account          63     0.222
no checking account                 394     0.117
Saved trackA_first_extract.csv and trackA_bad_rate_by_checking.csv
```

**What it shows.** 1,000 applicants, no missing cells, no duplicates; 700 good and 300 bad, so a model that says "good" for everyone is right 70% of the time, and that is the baseline to beat. Applicants with no checking account have the lowest bad rate (11.7%) and those with a negative balance the highest (49.3%). Amounts are in Deutsche Mark (the data are from 1994), so do not read them as rupees.

**Data-mining goal.** Classification of `bad` (1) against good (0), judged by expected cost with the 5:1 cost matrix rather than by accuracy. **Quality and ethics notes.** Most columns are codes (A11, A43) that need decoding from `german.doc`. `personal_status_sex` mixes marital status and sex, and `foreign_worker` is a protected characteristic: both need a fairness discussion before they go into a model (Week 14).

### 3.2 Track B · retail (UCI Online Retail II)

**Decision statement (example).** The retailer's marketing manager must choose which customers to include in a retention campaign before the Christmas season, and how much stock to plan for each month.

**First extract** (sheet "Year 2010-2011"; the file also has a sheet for 2009–2010).

```python
r = pd.read_excel(os.path.join(ROOT, "data", "uci", "online_retail_ii", "online_retail_II.xlsx"), sheet_name="Year 2010-2011")
print("Rows, columns:", r.shape)
print(r.dtypes.to_string())
print(r.head(3).to_string())
```

```text
Rows, columns: (541910, 8)
Invoice                object
StockCode              object
Description            object
Quantity                int64
InvoiceDate    datetime64[us]
Price                 float64
Customer ID           float64
Country                   str
  Invoice StockCode                         Description  Quantity         InvoiceDate  Price  Customer ID         Country
0  536365    85123A  WHITE HANGING HEART T-LIGHT HOLDER         6 2010-12-01 08:26:00   2.55      17850.0  United Kingdom
1  536365     71053                 WHITE METAL LANTERN         6 2010-12-01 08:26:00   3.39      17850.0  United Kingdom
2  536365    84406B      CREAM CUPID HEARTS COAT HANGER         8 2010-12-01 08:26:00   2.75      17850.0  United Kingdom
```

```python
r["Invoice"] = r["Invoice"].astype(str)
checks = {
    "invoice lines": len(r),
    "invoices": r["Invoice"].nunique(),
    "customers (non-missing ID)": r["Customer ID"].nunique(),
    "lines with no Customer ID": int(r["Customer ID"].isna().sum()),
    "cancellation lines (invoice starts with C)": int(r["Invoice"].str.startswith("C").sum()),
    "lines with quantity <= 0": int((r["Quantity"] <= 0).sum()),
    "lines with price <= 0": int((r["Price"] <= 0).sum()),
    "exact duplicate lines": int(r.duplicated().sum()),
    "countries": r["Country"].nunique(),
    "first date": str(r["InvoiceDate"].min()), "last date": str(r["InvoiceDate"].max()),
}
for k, v in checks.items():
    print(f"{k:45s} {v}")
pd.Series(checks).to_csv(os.path.join(OUT, "trackB_quality_checks.csv"), header=["value"])
```

```text
invoice lines                                 541910
invoices                                      25900
customers (non-missing ID)                    4372
lines with no Customer ID                     135080
cancellation lines (invoice starts with C)    9288
lines with quantity <= 0                      10624
lines with price <= 0                         2517
exact duplicate lines                         5268
countries                                     38
first date                                    2010-12-01 08:26:00
last date                                     2011-12-09 12:50:00
```

```python
s = r[(r["Quantity"] > 0) & (r["Price"] > 0) & ~r["Invoice"].str.startswith("C")].copy()
s["revenue_gbp"] = s["Quantity"] * s["Price"]
s["month"] = s["InvoiceDate"].dt.to_period("M").astype(str)
top = s.groupby("Country")["revenue_gbp"].sum().sort_values(ascending=False).head(5).round(0)
print(top.to_string())
monthly = s.pivot_table(index="month", columns=s["Country"].where(s["Country"] == "United Kingdom", "Rest of world"),
                        values="revenue_gbp", aggfunc="sum").round(0)
print(monthly.to_string())
monthly.to_csv(os.path.join(OUT, "trackB_monthly_revenue.csv"))
print("Saved trackB_quality_checks.csv and trackB_monthly_revenue.csv")
```

```text
Country
United Kingdom    9025222.0
Netherlands        285446.0
EIRE               283454.0
Germany            228867.0
France             209733.0
Country  Rest of world  United Kingdom
month                                 
2010-12        75477.0        748269.0
2011-01       130075.0        561290.0
2011-02        93604.0        430028.0
2011-03       131409.0        586230.0
2011-04        61291.0        476518.0
2011-05       131222.0        639314.0
2011-06       142229.0        619511.0
2011-07       117226.0        601995.0
2011-08       151091.0        608047.0
2011-09       161514.0        897076.0
2011-10       216004.0        938975.0
2011-11       184150.0       1325346.0
2011-12        46189.0        592622.0
Saved trackB_quality_checks.csv and trackB_monthly_revenue.csv
```

**What it shows.** 541,910 invoice lines from 25,900 invoices. A quarter of the lines (135,080) have no Customer ID, so customer-level analysis must drop or separate them. 9,288 lines are cancellations (invoice numbers starting with C) and 10,624 have zero or negative quantity; they must not be counted as sales. 5,268 lines are exact duplicates. About 85% of sales by value are in the United Kingdom, and sales rise sharply from September to November, the gift season.

**Data-mining goals.** Customer segmentation with RFM features (recency, frequency, monetary value) and clustering (M5); association rules for products bought together; a monthly sales forecast (M6). **Quality notes.** Prices are in pounds sterling; `StockCode` mixes numbers and text; some descriptions have stray spaces; customer IDs are stored as decimals and should be text.

### 3.3 Track D · firm distress (UCI Polish Companies Bankruptcy)

**Decision statement (example).** A bank's credit-monitoring team must decide each year which corporate borrowers to place on an early-warning watch list, so that relationship managers act before a firm fails.

**First extract.**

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

```text
Rows, columns: (43405, 66)
```

```python
summary = p.groupby("file").agg(firms=("bankrupt", "size"), bankrupt=("bankrupt", "sum"), bankrupt_share=("bankrupt", "mean"))
summary["rows_with_any_missing"] = p.drop(columns=["bankrupt", "file"]).isna().any(axis=1).groupby(p["file"]).sum()
print(summary.round(3).to_string())
summary.round(3).to_csv(os.path.join(OUT, "trackD_summary_by_file.csv"))
miss = p.drop(columns=["bankrupt", "file"]).isna().mean().sort_values(ascending=False).head(5).mul(100).round(1)
print("Ratios with the most missing values (%):")
print(miss.to_string())
```

```text
       firms  bankrupt  bankrupt_share  rows_with_any_missing
file                                                         
1year   7027       271           0.039                   3833
2year  10173       400           0.039                   6085
3year  10503       495           0.047                   5618
4year   9792       515           0.053                   5023
5year   5910       410           0.069                   2879
Ratios with the most missing values (%):
Attr37    43.7
Attr21    13.5
Attr27     6.4
Attr60     5.0
Attr45     4.9
```

```python
NAMES = {"Attr1": "net profit / total assets", "Attr2": "total liabilities / total assets", "Attr10": "equity / total assets"}
d = p[list(NAMES)].describe(percentiles=[.01, .5, .99]).T.round(2)
d.index = [f"{a} ({NAMES[a]})" for a in d.index]
print(d.to_string())
d.to_csv(os.path.join(OUT, "trackD_three_ratios.csv"))
print("Saved trackD_summary_by_file.csv and trackD_three_ratios.csv")
```

```text
                                            count  mean    std     min    1%   50%   99%      max
Attr1 (net profit / total assets)         43397.0  0.04   2.99 -463.89 -0.58  0.05  0.61    94.28
Attr2 (total liabilities / total assets)  43397.0  0.59   5.84 -430.87  0.02  0.47  2.06   480.96
Attr10 (equity / total assets)            43397.0  0.63  14.67 -479.91 -1.10  0.51  0.98  1099.50
Saved trackD_summary_by_file.csv and trackD_three_ratios.csv
```

**What it shows.** 43,405 firm-year records in five files. Only 3.9% to 6.9% of records are bankrupt, so the classes are **imbalanced**: a model that predicts "not bankrupt" for everyone is right about 95% of the time and useless. More than half the records have at least one missing ratio; Attr37 is missing in 43.7% of records. The ratios have extreme values (net profit to total assets from −464 to 94, against a typical range of about −0.6 to 0.6), which come from dividing by very small totals.

**Data-mining goal.** Classification of `bankrupt`, judged by recall (the share of bankrupt firms that make the watch list) at a fixed list size and by AUC (area under the ROC curve, Week 11), not by accuracy. **Quality notes.** The 64 ratios are named only Attr1 to Attr64; take their definitions from the UCI dataset page into the data dictionary. The year files describe different forecasting horizons (`1year` uses ratios from the first year of the forecasting period and the bankruptcy status after five years), so do not pool them without a column that records the file.

## 4. Sources

- International Institute for Population Sciences (IIPS) and ICF (2021). *National Family Health Survey (NFHS-5), 2019–21: District Fact Sheets*. Mumbai: IIPS. Compiled by P. Vardhan and B. K (2020), github.com/pratapvardhan/NFHS-5, CC BY 4.0. Phase 1 districts only.
- Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository, CC BY 4.0.
- Chen, D. (2019). Online Retail II. UCI Machine Learning Repository, CC BY 4.0.
- Tomczak, S. (2016). Polish Companies Bankruptcy. UCI Machine Learning Repository, CC BY 4.0.
- Chapman, P. et al. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.
