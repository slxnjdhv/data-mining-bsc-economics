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

{{CODE:C:1}}

{{OUT:C:1}}

The file has 8 columns and one row per district and indicator. There are 341 districts but only 340 district names, because a district is identified by its state **and** its name.

**Step 2: quality checks on the long file.**

{{CODE:C:2}}

{{OUT:C:2}}

Every district has all 104 indicator rows. "Aurangabad" is a district in Bihar and in Maharashtra, so `district` alone is not a key. 2,016 NFHS-5 values are "not shown" because they rest on fewer than 25 cases, and the file already leaves those cells empty; another 2,720 values carry the caution "Based on 25–49 unweighted cases". NFHS-4 is missing far more often (16,427 cells) because many districts did not exist in 2015–16 and some indicators were new in NFHS-5. Twelve indicators share their wording with another: the blood sugar and blood pressure questions appear once for women (86–88, 92–94) and once for men (89–91, 95–97). They can only be told apart by their number, so the extract identifies indicators by number. The digits glued to some names, such as "mg/dl)23", are footnote numbers from the fact sheets, not data.

**Step 3: the SQL extract.**

{{CODE:C:3}}

{{OUT:C:3}}

The query turns the long table into a wide one: `CASE WHEN` picks the value of one indicator, and `MAX` collapses the 104 rows of each district into one row. The result has 341 rows, one per district, and 18 columns.

**Step 4: the same extract with pandas, as a check.**

{{CODE:C:4}}

{{OUT:C:4}}

SQL and pandas agree, which protects against a mistake in either one.

**Step 5: the data dictionary.**

{{CODE:C:5}}

{{OUT:C:5}}

The full dictionary, saved as `outputs/trackC_data_dictionary.csv`:

{{CSV:C:trackC_data_dictionary.csv:0}}

**Step 6: a first look.**

{{CODE:C:6}}

{{OUT:C:6}}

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

{{CODE:A:1}}

{{OUT:A:1}}

{{CODE:A:2}}

{{OUT:A:2}}

**What it shows.** 1,000 applicants, no missing cells, no duplicates; 700 good and 300 bad, so a model that says "good" for everyone is right 70% of the time, and that is the baseline to beat. Applicants with no checking account have the lowest bad rate (11.7%) and those with a negative balance the highest (49.3%). Amounts are in Deutsche Mark (the data are from 1994), so do not read them as rupees.

**Data-mining goal.** Classification of `bad` (1) against good (0), judged by expected cost with the 5:1 cost matrix rather than by accuracy. **Quality and ethics notes.** Most columns are codes (A11, A43) that need decoding from `german.doc`. `personal_status_sex` mixes marital status and sex, and `foreign_worker` is a protected characteristic: both need a fairness discussion before they go into a model (Week 14).

### 3.2 Track B · retail (UCI Online Retail II)

**Decision statement (example).** The retailer's marketing manager must choose which customers to include in a retention campaign before the Christmas season, and how much stock to plan for each month.

**First extract** (sheet "Year 2010-2011"; the file also has a sheet for 2009–2010).

{{CODE:B:1}}

{{OUT:B:1}}

{{CODE:B:2}}

{{OUT:B:2}}

{{CODE:B:3}}

{{OUT:B:3}}

**What it shows.** 541,910 invoice lines from 25,900 invoices. A quarter of the lines (135,080) have no Customer ID, so customer-level analysis must drop or separate them. 9,288 lines are cancellations (invoice numbers starting with C) and 10,624 have zero or negative quantity; they must not be counted as sales. 5,268 lines are exact duplicates. About 85% of sales by value are in the United Kingdom, and sales rise sharply from September to November, the gift season.

**Data-mining goals.** Customer segmentation with RFM features (recency, frequency, monetary value) and clustering (M5); association rules for products bought together; a monthly sales forecast (M6). **Quality notes.** Prices are in pounds sterling; `StockCode` mixes numbers and text; some descriptions have stray spaces; customer IDs are stored as decimals and should be text.

### 3.3 Track D · firm distress (UCI Polish Companies Bankruptcy)

**Decision statement (example).** A bank's credit-monitoring team must decide each year which corporate borrowers to place on an early-warning watch list, so that relationship managers act before a firm fails.

**First extract.**

{{CODE:D:1}}

{{OUT:D:1}}

{{CODE:D:2}}

{{OUT:D:2}}

{{CODE:D:3}}

{{OUT:D:3}}

**What it shows.** 43,405 firm-year records in five files. Only 3.9% to 6.9% of records are bankrupt, so the classes are **imbalanced**: a model that predicts "not bankrupt" for everyone is right about 95% of the time and useless. More than half the records have at least one missing ratio; Attr37 is missing in 43.7% of records. The ratios have extreme values (net profit to total assets from −464 to 94, against a typical range of about −0.6 to 0.6), which come from dividing by very small totals.

**Data-mining goal.** Classification of `bankrupt`, judged by recall (the share of bankrupt firms that make the watch list) at a fixed list size and by AUC (area under the ROC curve, Week 11), not by accuracy. **Quality notes.** The 64 ratios are named only Attr1 to Attr64; take their definitions from the UCI dataset page into the data dictionary. The year files describe different forecasting horizons (`1year` uses ratios from the first year of the forecasting period and the bankruptcy status after five years), so do not pool them without a column that records the file.

## 4. Sources

- International Institute for Population Sciences (IIPS) and ICF (2021). *National Family Health Survey (NFHS-5), 2019–21: District Fact Sheets*. Mumbai: IIPS. Compiled by P. Vardhan and B. K (2020), github.com/pratapvardhan/NFHS-5, CC BY 4.0. Phase 1 districts only.
- Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository, CC BY 4.0.
- Chen, D. (2019). Online Retail II. UCI Machine Learning Repository, CC BY 4.0.
- Tomczak, S. (2016). Polish Companies Bankruptcy. UCI Machine Learning Repository, CC BY 4.0.
- Chapman, P. et al. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.
