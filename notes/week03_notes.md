# Week 3 notes: data cleaning and feature engineering

Data Mining · B.Sc. Economics · Module 2, Data preparation and visualisation · CO2: clean, explore and visualise economic data

These notes cover all three sessions of Week 3: the Monday lecture on data cleaning and feature engineering, Tuesday's Lab L1 (cleaning a household-survey extract in pandas, after Quiz 1), and Wednesday's Project Studio P1 (business understanding and Milestone M1). The worked examples use the lab's household-survey extract. That extract is **fictional**: a seeded Python script invented 300 households, modelled on NSS and PLFS fields, and then planted typical problems in them. Every number, table and chart below was produced by running code on that file; the code is in `web/build_week03.py` and in the lab folder.

## 1. Why cleaning comes first

### 1.1 Garbage in, garbage out

A data-mining model learns whatever is in the data, including the mistakes. If one household's spending is typed with two extra zeros, the average spending of its state jumps; if "Maharastra" and "Maharashtra" are both in the file, a state-wise table shows seven states instead of six. Analysts often say that cleaning and preparing data takes most of the time in a project. That is not wasted time: it is where you learn what the data really say.

Indian official statistics show how much data quality matters. In 2019 the Ministry of Statistics decided not to release the results of the 2017–18 Consumer Expenditure Survey, citing concerns about data quality. The next survey, the Household Consumption Expenditure Survey (HCES) 2022–23, was released in 2024. Poverty and inequality estimates for India rest on surveys like these, so their cleaning decisions affect policy.

### 1.2 What "clean" means in this course

Clean data are **fit for the decision they support**. Cleaning does not mean making data look tidy; it means every value is checked, every change is written down, and anyone can repeat the work. Four rules follow:

1. **Never edit the raw file.** Read it, clean a copy in code, save the clean file under a new name.
2. **Script every change.** A change made by hand in a spreadsheet cannot be checked or repeated.
3. **Log every change**: which step, which column, what problem, what action, how many rows.
4. **Flag what you invent.** If you fill in a missing value, add a 0/1 column that says so.

## 2. Data quality: six dimensions

| Dimension | Question | Household-survey example |
| --- | --- | --- |
| **Accuracy** | Is the value true? | Consumption typed as Rs 11,80,000 instead of Rs 11,800 |
| **Completeness** | Is anything missing? | 20 of 300 households have no consumption figure |
| **Consistency** | Is the same thing written the same way everywhere? | "Maharashtra", "maharashtra", "Maharastra", "MAHARASHTRA" |
| **Timeliness** | Are the data recent enough for the decision? | Using 2011–12 consumption data to target a 2025 scheme |
| **Validity** | Do values follow the rules of the field? | A household head aged 7 or 210; land of -99 acres |
| **Uniqueness** | Does each unit appear once? | The same household entered twice |

In the lab file, the six states were written in 18 different ways:

| label in the raw file | rows |
| --- | --- |
| `"Uttar Pradesh"` | 63 |
| `"Bihar"` | 55 |
| `"Maharashtra"` | 46 |
| `"Tamil Nadu"` | 41 |
| `"Kerala"` | 41 |
| `"West Bengal"` | 33 |
| `"Tamil Nadu "` | 5 |
| `"Bihar "` | 4 |
| `"bihar"` | 4 |
| `"Kerela"` | 4 |
| `"Maharastra"` | 3 |
| `"maharashtra"` | 3 |
| `"MAHARASHTRA"` | 2 |
| `"Tamilnadu"` | 2 |
| `"West Bangal"` | 1 |
| `"UP"` | 1 |
| `"Uttar pradesh"` | 1 |
| `"W. Bengal"` | 1 |


## 3. Missing values

### 3.1 Why values go missing: MCAR, MAR and MNAR

Statisticians classify missing data by **why** the values are missing, because the reason decides which fix is safe.

| Type | Meaning | Survey example | Is the observed mean biased? |
| --- | --- | --- | --- |
| **MCAR**, missing completely at random | Missingness has nothing to do with any variable | Some questionnaires were damaged in a flood, at random | No, only less precise |
| **MAR**, missing at random | Missingness depends on variables we observe | Urban households refuse the consumption module more often than rural ones, and sector is recorded | Yes overall, but fixable within groups (compare like with like) |
| **MNAR**, missing not at random | Missingness depends on the missing value itself | The richest households hide their spending because it is high | Yes, and the data alone cannot fix it |

A simulation shows the difference. We created 2,000 households with known consumption and removed 30% of the values in three ways:

| mechanism | answered | true mean (Rs) | observed mean (Rs) | bias (%) | rural: true / observed | urban: true / observed |
| --- | --- | --- | --- | --- | --- | --- |
| MCAR | 1404 | 21,489 | 21,573 | 0.4 | 17,121 / 17,299 | 29,154 / 29,088 |
| MAR (urban refuse 2.5 times as often) | 1394 | 21,489 | 20,379 | -5.2 | 17,121 / 17,144 | 29,154 / 29,534 |
| MNAR (refusal rises with spending) | 1385 | 21,489 | 18,594 | -13.5 | 17,121 / 15,431 | 29,154 / 25,593 |


Under MCAR the observed mean is close to the truth. Under MAR it is too low because urban households, which spend more, are missing more often; within each sector it would be close. Under MNAR, where the highest spenders are missing most often, the observed mean is far too low and no within-group fix can recover it.

### 3.2 Measuring missingness

Always count missing cells per column, and then check whether missingness differs across groups. In the lab file, after codes and impossible values were set to missing:

| column | missing | percent |
| --- | --- | --- |
| monthly_cons_rs | 20 | 6.7 |
| head_age | 9 | 3 |
| head_education | 15 | 5 |
| land_acres | 14 | 4.7 |


Consumption is missing far more often among urban households, so it is **not MCAR**:

| sector | households | consumption missing (%) |
| --- | --- | --- |
| Rural | 212 | 4.2 |
| Urban | 88 | 12.5 |


### 3.3 What to do about missing values

| Method | How | When it is reasonable | Danger |
| --- | --- | --- | --- |
| **Listwise deletion** | Drop every row with a missing value | Few rows missing and MCAR | Loses data; biased if not MCAR |
| **Mean imputation** | Fill with the column mean | Almost never for analysis | Shrinks the spread; weakens correlations |
| **Median imputation** | Fill with the column median | Skewed variable, few gaps, quick look | Also shrinks the spread; shifts the mean |
| **Group-median imputation** | Fill with the median of similar units (same state and sector) | MAR, where the groups explain missingness | Still understates spread within groups |
| **"Missing" category** | For a category: add "Not reported" | Categorical variables | None, if the analysis allows the extra category |
| **Model-based or multiple imputation** | Predict the value from other columns, several times | Serious research | Needs care; later courses |

Whatever you choose, add a flag column (for example `cons_imputed` = 1) so results can be checked with and without the filled values.

### 3.4 Why mean imputation shrinks the variance

Suppose n values are observed, with mean x̄ and variance s². We fill k gaps with x̄. The new values add nothing to the sum of squared deviations (each deviation is 0) but the count grows, so the new variance is

**s²(new) = s² × (n − 1) / (n + k − 1)**

The standard deviation always falls, and the more gaps you fill, the more it falls. In the lab file n = 280 and k = 20, so the formula predicts the SD falls from Rs 32,404 to Rs 31,301. The code measured Rs 31,301. The four methods compared on the lab data:

| method | n | mean | median | sd |
| --- | --- | --- | --- | --- |
| Drop missing rows | 280 | 23,493 | 17,215 | 32,404 |
| Mean imputation | 300 | 23,493 | 18,510 | 31,301 |
| Median imputation | 300 | 23,074 | 17,215 | 31,341 |
| Group-median imputation | 300 | 23,537 | 17,405 | 31,400 |


![Imputed values in red](week03_img/imputation_compare.png)

Mean imputation stacks all 20 filled values in one bar at the centre. Group-median imputation spreads them across the distribution, close to where similar households are.

## 4. Special codes

Survey files and administrative data often use numbers as codes: **-99** for "not reported", **9999** for "don't know", **0** for "not applicable". The codebook (the document that describes every variable) lists them. A code looks like a number to software, so it silently enters averages. In the lab file the land column had codes -99 and 9999 and a maximum of 9,999 acres; the mean land holding was 98.0 acres. After the codes were set to missing it was 0.99 acres.

Rule: **replace codes with missing values before any arithmetic**, and before any unit conversion. Otherwise -99 in "Rs thousand" becomes Rs -99,000.

## 5. Outliers

### 5.1 Three ways to flag

An **outlier** is a value far from the rest. Flagging is mechanical; deciding what to do needs judgement.

- **IQR rule.** Q1 and Q3 are the 25th and 75th percentiles; IQR = Q3 − Q1. Flag values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR. The multiplier 1.5 is a convention; 3 is used for "extreme" outliers.
- **z-score.** z = (x − mean) / SD. Flag |z| > 3. Weakness: the outlier itself inflates the mean and SD, which can hide it (**masking**).
- **Domain rule.** Use economics: a rural, landless household with an illiterate head cannot spend Rs 11.8 lakh a month; a household head cannot be 7 years old.

On per-capita consumption (MPCE) in the lab file:

| rule | threshold | households flagged |
| --- | --- | --- |
| IQR, k = 1.5, on MPCE | MPCE above Rs 11,385 | 15 |
| IQR, k = 3, on MPCE | MPCE above Rs 16,584 | 4 |
| z-score above 3, on MPCE | MPCE above Rs 53,309 | 2 |
| IQR, k = 1.5, on log MPCE | log MPCE above 9.96 (Rs 21,216) | 2 |


The IQR rule on MPCE flags many ordinary richer households because MPCE is **right-skewed**: most households are bunched at low values with a long tail of richer ones. On the log scale the distribution is roughly symmetric and only the two extreme households are flagged.

![MPCE and log MPCE](week03_img/outliers_box.png)

### 5.2 Error or genuine extreme?

The two households flagged by every rule:

| hh_id | state | district | sector | hh_size | monthly_cons_rs | head_education | land_acres | mpce | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HH1004 | Bihar | Gaya | Rural | 5 | 1,180,000 | Illiterate | 0 | 236,000 | 14.6 |
| HH1048 | Maharashtra | Pune | Urban | 4 | 485,000 | Graduate+ | 25 | 121,250 | 7.3 |


HH1004 is rural, landless, has an illiterate head and five members, yet reports Rs 11.8 lakh a month: almost certainly an extra two zeros, an **error**. HH1048 in urban Pune has a graduate head and 25 acres: a very rich household, a **genuine extreme**. A household survey that meets a crorepati should keep him. Deleting genuine rich households makes a country look more equal than it is; in fact, household surveys are known to under-represent the very rich already.

### 5.3 What to do with outliers

| Situation | Action |
| --- | --- |
| A clear error you can correct from another source (questionnaire, earlier round) | Correct it and log it |
| A clear error you cannot correct | Set to missing and log it |
| A genuine extreme | Keep it; use the median, logs or robust methods; report results with and without it |
| A model that is very sensitive to extremes | **Winsorise**: replace values above the 99th percentile with the 99th percentile, and say so |

Winsorising MPCE in the clean lab file at the 1st and 99th percentiles:

| MPCE (Rs) | before | after winsorising at 1% and 99% |
| --- | --- | --- |
| mean | 5,388 | 5,014 |
| SD | 7,382 | 3,027 |
| minimum | 947.5 | 1,208 |
| maximum | 121,250 | 16,323 |


## 6. Units and scales

Economic data come in many units. Mixing them is one of the most common and most damaging errors.

| Unit | In rupees | Example |
| --- | --- | --- |
| Rs thousand | × 1,000 | 17.9 means Rs 17,900 |
| Rs lakh | × 1,00,000 (one hundred thousand) | 3.6 lakh = Rs 3,60,000 |
| Rs crore | × 1,00,00,000 (ten million) = 100 lakh | 2 crore = Rs 2,00,00,000 |
| Monthly to annual | × 12 | Rs 4,000 a month = Rs 48,000 a year |
| 30-day vs 7-day recall | NSS uses different recall periods for different items | Convert to the same period before adding |

How to detect mixed units: look at the **range** of a column. In the lab file, 12 households reported total monthly spending between Rs 3.3 and Rs 54.7, while every other household spent more than Rs 1,500. Spending below Rs 500 a month for a whole household is impossible, so those 12 values were in Rs thousand. A rule like this works only when the two groups do not overlap; otherwise you need a unit column or the questionnaire.

Two more cautions. **Nominal vs real**: comparing spending across years needs prices held constant (deflate by a price index such as the CPI). **Per household vs per person**: totals rise with household size, which is why the next section builds MPCE.

## 7. Inconsistent categories, duplicates and type errors

**Inconsistent categories.** Clean text in three moves: remove spaces at the ends (`str.strip()`), make the case consistent (`str.title()` or `str.lower()`), then map the remaining spellings with a dictionary. Check the result with `value_counts()`. When you later join two files, names must match exactly: the NFHS file says "Andaman and Nicobar Island" where the RBI's state handbook says "Andaman & Nicobar Islands".

**Duplicates.** Exact duplicates are easy (`df.duplicated()`), but some duplicates hide behind a spelling difference. In the lab file 8 exact duplicates were found first, and 2 more appeared only after the state names were standardised. So: **standardise first, then deduplicate**, and check that the key column is unique.

**Type errors.** A number stored as text ("12,450", "Rs 9800", "five") turns the whole column into text, and `describe()` ignores it. Clean the text first, then convert with `pd.to_numeric`. Using `errors="coerce"` on uncleaned text turns those values into missing values without warning.

**Dates.** "05/03/2023" is 5 March in India and 3 May in the United States. Parse each known format explicitly.

## 8. Feature engineering

A **feature** is a variable built from the raw columns that helps a model or an analysis. Good features come from economics, not from trial and error.

### 8.1 Per-capita measures and ratios

**MPCE** (monthly per-capita consumption expenditure) = household consumption ÷ household size. It is the measure behind India's official consumption, poverty and inequality statistics; in HCES 2022–23 average MPCE was about Rs 3,773 in rural and Rs 6,459 in urban India. Other useful ratios: debt to income, food share of spending, credit to deposits, female to male literacy.

### 8.2 Logs for skewed variables

Income, consumption, firm sales and loan sizes are **right-skewed**. Taking the natural log pulls in the long right tail, so the distribution becomes closer to symmetric, extreme values carry less weight, and differences in logs read as approximate percentage differences: ln(4,950) − ln(4,500) = 0.095, close to the 10% difference. The skewness of MPCE in the lab file before and after the log:

| variable | skewness |
| --- | --- |
| household consumption (Rs) | 11.02 |
| MPCE (Rs) | 13.12 |
| log MPCE | 0.62 |


Two practical points: the log of 0 is not defined, so for variables with zeros use log(1 + x) and say so; and keep the original variable too.

### 8.3 Binning

**Binning** turns a number into groups. **Quantile bins** (quintiles, deciles) give equal numbers of households per group; **equal-width bins** give equal ranges. Consumption quintiles from the lab file:

| mpce_quintile | households | mean_mpce | min_mpce | max_mpce | share_urban | mean_hh_size |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 poorest | 60 | 2,017 | 947.5 | 2,525 | 0.02 | 4.17 |
| Q2 | 60 | 3,047 | 2,530 | 3,602 | 0.1 | 4.67 |
| Q3 | 60 | 4,253 | 3,618 | 4,977 | 0.27 | 4.78 |
| Q4 | 60 | 5,921 | 4,995 | 6,950 | 0.32 | 4.12 |
| Q5 richest | 60 | 11,699 | 6,960 | 121,250 | 0.77 | 4.37 |


The share of urban households rises from the poorest to the richest fifth, as in real Indian survey data. Domain bins follow official definitions: land holdings are often grouped as landless, marginal, small and larger.

### 8.4 Dummy variables

A **dummy** (indicator) variable is 1 if a condition holds and 0 if not, such as `urban` = 1 for urban households. A category with m levels needs m − 1 dummies in a regression with an intercept; the left-out level is the **base category**. Including all m creates the **dummy-variable trap** (perfect multicollinearity). In pandas: `pd.get_dummies(df["head_education"], prefix="edu", drop_first=True)`.

### 8.5 Dates

From a date you can build the month, quarter, day of the week, a festival-season dummy, or the time since an event. Surveys such as NSS and PLFS are run in sub-rounds through the year, and spending changes with seasons and festivals, so the survey month is often a useful feature.

## 9. The cleaning log and reproducibility

### 9.1 The log from Tuesday's lab

| step | column | problem | action | rows_affected |
| --- | --- | --- | --- | --- |
| 4 | all | exact duplicate rows | dropped repeated copies | 8 |
| 5 | state | spelling, case and spaces differ | stripped, title case, fixed spellings | 28 |
| 5 | sector | R, rural, RURAL, 'Urban ' | mapped to Rural / Urban | 14 |
| 5 | head_education | Sec, HSC, Grad, lower case | mapped to 5 standard levels | 12 |
| 5 | all | duplicates hidden by a misspelt state | dropped after standardising | 2 |
| 6 | monthly_cons_rs | text such as '12,450' and 'Rs 9800' | removed Rs and commas, made numeric | 14 |
| 6 | hh_size | numbers written as words | five -> 5, six -> 6 | 2 |
| 7 | monthly_cons_rs | -99 = not reported, 9999 = don't know | set to missing | 5 |
| 7 | head_age | -99 = not reported, 9999 = don't know | set to missing | 6 |
| 7 | land_acres | -99 = not reported, 9999 = don't know | set to missing | 8 |
| 8 | monthly_cons_rs | typed in Rs thousand | multiplied by 1000 | 12 |
| 9 | head_age | outside 15-100 years | set to missing | 3 |
| 10 | monthly_cons_rs | Rs 11.8 lakh/month, rural, landless: typing error | set to missing (kept the genuine rich household) | 1 |
| 11 | monthly_cons_rs | missing (blank, -99 or set missing) | group median of state x sector, flag cons_imputed = 1 | 20 |
| 11 | head_education | missing | own category 'Not reported' | 15 |
| 12 | survey_date | three date formats | parsed each format explicitly | 55 |


### 9.2 Order matters

| Do this | Before this | Because |
| --- | --- | --- |
| Standardise labels | Remove duplicates | Duplicates can hide behind spelling |
| Replace codes (-99, 9999) | Fix units | -99 × 1,000 = -99,000 |
| Fix units and errors | Detect outliers | Wrong units look like outliers |
| Fix errors | Impute | Imputing from wrong values spreads the error |
| Clean | Build features | MPCE from a wrong total is wrong |

### 9.3 Before and after

| statistic | before (raw, numbers only) | after (clean) |
| --- | --- | --- |
| count | 282 | 300 |
| mean | 25,945 | 23,537 |
| std | 76,071 | 31,400 |
| min | -99 | 1,570 |
| 25% | 9,558 | 11,155 |
| 50% | 16,295 | 17,405 |
| 75% | 27,590 | 29,588 |
| max | 1,180,000 | 485,000 |
| rows in file | 310 | 300 |


![Before and after cleaning](week03_img/before_after_hist.png)

## 10. Tuesday: Quiz 1 and Lab L1

**Quiz 1** (10 minutes, 8 questions, auto-scored on the website) covers Module 1: databases, keys, SQL (WHERE, GROUP BY, HAVING, JOIN), data warehouses and ETL, star schemas and OLAP operations.

**Lab L1** follows the cleaning steps of these notes in pandas, in 14 steps: set up, load, inspect, remove duplicates, standardise labels, convert text to numbers, replace codes, fix units, remove impossible values, handle outliers, impute missing values, parse dates, build features, and save the clean file with its log. The lab manual and the lab report (with the real output of every step) are in `labs/week03/l1_cleaning_household_survey/`.

## 11. Wednesday: Project Studio P1 and Milestone M1

### 11.1 CRISP-DM and business understanding

**CRISP-DM** (Cross-Industry Standard Process for Data Mining) has six phases: business understanding, data understanding, data preparation, modelling, evaluation and deployment. The semester project follows them. **Business understanding** comes first and has four tasks:

1. **Determine business objectives**: background, objectives, business success criteria.
2. **Assess the situation**: resources; requirements, assumptions and constraints; risks and contingencies; terminology; costs and benefits.
3. **Determine data-mining goals**: the task (classification, regression, clustering, association, forecasting), the target, and data-mining success criteria.
4. **Produce a project plan**: milestones, tools, first tasks.

### 11.2 A decision, not a topic

"Malnutrition in India" is a topic. "A nutrition programme must choose 30 of 341 districts for an intensive drive before the next budget" is a **decision**: it has a decision maker, a choice and a time. Data mining serves decisions.

### 11.3 The four tracks

| Track | Data | Unit | Example decision |
| --- | --- | --- | --- |
| A Credit risk | UCI German Credit: 1,000 applicants, 700 good and 300 bad | Applicant | Approve or decline, when a bad approval costs 5 times a good rejection |
| B Retail | UCI Online Retail II: about 1.07 million invoice lines, 2009–2011 | Customer | Whom to target in a retention campaign |
| C District development | NFHS-5 district fact sheets: 341 Phase 1 districts, 104 indicators | District | Which districts a nutrition programme should prioritise |
| D Firm distress | UCI Polish bankruptcy: 43,405 firm-years, 64 ratios | Firm-year | Which firms to put on an early-warning list |

### 11.4 Track C: reading the NFHS-5 file correctly

The NFHS-5 file is a compilation of the official district fact sheets (IIPS and MoHFW) by Pratap Vardhan, under a CC BY 4.0 licence. It covers **only the 341 districts of Phase 1** in 21 states and UTs; Uttar Pradesh, Madhya Pradesh, Rajasthan and other Phase 2 states are missing, so it cannot rank India's districts. It is in **long format**: one row per district and indicator, with columns `State, State-Code, District, Indicator, NFHS-5, NFHS-4, NFHS-5-note, NFHS-4-note`. Values "not shown" (fewer than 25 cases) are empty; values based on 25–49 cases carry a caution note. District names are unique only together with the state (Aurangabad is in Bihar and in Maharashtra). The first extract, a wide table of 341 districts, is pulled with SQL:

The extract has 341 rows (districts) and 18 columns. The first five rows, four of the columns:

| state | district | stunted_pct | women_10yr_school_pct | improved_sanitation_pct | clean_fuel_pct |
| --- | --- | --- | --- | --- | --- |
| Andaman and Nicobar Island | Nicobar | 21.6 | 53.5 | 83.5 | 56.9 |
| Andaman and Nicobar Island | North & Middle Andaman | 27 | 41 | 86.4 | 61.3 |
| Andaman and Nicobar Island | South Andaman | 21.1 | 57.5 | 89.3 | 91.9 |
| Andhra Pradesh | Anantapur | 36 | 31.3 | 71.3 | 86.4 |
| Andhra Pradesh | Chittoor | 27.1 | 40.3 | 74.6 | 86.6 |


### 11.5 Milestone M1

M1 contains the business-understanding page, the first extract with its code and three data-quality problems, and a data dictionary of at least 8 variables. It is marked on the course's 3-point scale. The studio guide and a fully worked Track C example are in `labs/week03/p1_business_understanding/`.

## 12. Common errors and how to fix them

| Error | What it means | Fix |
| --- | --- | --- |
| A numeric column has type `object` or `str` | Some cells contain text | Find them with `pd.to_numeric(col, errors="coerce").isna()`, clean the text, convert |
| The mean is negative or huge | Codes (-99, 9999) or units mixed in | Replace codes, check the range, fix units |
| Seven states instead of six | Spelling or spaces differ | `str.strip()`, `str.title()`, a mapping dictionary |
| Row count changes after a join | Duplicate keys | Check the key is unique before joining |
| SD falls after imputation | Mean or median imputation | Group-median or model-based imputation; a flag column |
| `ValueError` in `np.log` or `-inf` values | Log of zero or a negative number | Fix the values first; use log(1 + x) for zeros |
| Different results each run | Steps done by hand, or random steps without a seed | Script every step; set the seed |

## 13. Glossary

| Term | Meaning |
| --- | --- |
| Codebook | The document that defines every variable, its units and its codes |
| Data quality dimensions | Accuracy, completeness, consistency, timeliness, validity, uniqueness |
| MCAR, MAR, MNAR | Missing completely at random; at random given observed variables; not at random |
| Imputation | Filling in a missing value with an estimate |
| Imputation flag | A 0/1 column marking filled-in values |
| IQR | Interquartile range, Q3 − Q1 |
| z-score | (x − mean) / SD |
| Masking | An outlier inflating the SD so that it hides itself |
| Winsorising | Replacing values beyond a percentile with that percentile |
| MPCE | Monthly per-capita consumption expenditure |
| Feature engineering | Building new variables from raw columns |
| Quintile | One of five equal-sized groups after sorting |
| Dummy variable | A 0/1 variable for a category |
| Dummy-variable trap | Perfect multicollinearity from including a dummy for every category |
| Cleaning log | The record of every change made to the data |
| Reproducibility | Anyone can rerun the code and get the same result |
| CRISP-DM | Cross-Industry Standard Process for Data Mining |
| Data dictionary | A table that describes every variable in a dataset |

## 14. Practice questions

**A. Concepts**

1. Give a household-survey example of each data-quality dimension.
2. Explain MCAR, MAR and MNAR with one example each from a consumption survey.
3. Observed incomes are 10, 12, 14, 16 and 18 (Rs thousand). Five more households did not answer and are filled with the mean. What happens to the mean and the SD?
4. Q1 = 2,720 and Q3 = 6,186 for MPCE. Compute the upper IQR fence.
5. Why must codes be replaced before units are fixed?

**B. Applying**

6. A file gives annual income in Rs lakh. A household has 3.6. What is its monthly income in rupees?
7. A survey finds a household spending Rs 25 lakh a month in South Mumbai. What do you check, and what do you do?
8. Write the pandas code to create MPCE, log MPCE and MPCE quintiles from `monthly_cons_rs` and `hh_size`.
9. Education has five levels. How many dummies go into a regression with an intercept, and why?

**C. Think like an economist**

10. Mean imputation was used for missing consumption in a poverty study. Which way is the estimated inequality biased, and why?
11. The NFHS-5 Phase 1 file shows Meghalaya with the highest average stunting among the states covered. Can you say Meghalaya has the highest stunting in India? Why or why not?

### Answers

<details markdown="1"><summary>Show the answers</summary>

1. Accuracy: consumption typed with extra zeros. Completeness: a blank consumption cell. Consistency: "Maharastra" and "Maharashtra". Timeliness: an interview dated 2011 in a 2022–23 survey. Validity: a head aged 210. Uniqueness: the same household entered twice.
2. MCAR: questionnaires lost at random in transit. MAR: urban households refuse more often, and sector is recorded. MNAR: the richest households refuse because their spending is high.
3. The mean stays 14. The SD falls from 3.16 to 2.11, because the five new values add count but no spread: variance × (n − 1)/(n + k − 1) = 10 × 4/9 = 4.44.
4. IQR = 6,186 − 2,720 = 3,466; fence = 6,186 + 1.5 × 3,466 = Rs 11,385.
5. Codes such as -99 are below any unit cut-off, so a unit rule would multiply them by 1,000 and create Rs -99,000.
6. 3.6 lakh a year = Rs 3,60,000 ÷ 12 = Rs 30,000 a month.
7. Check the other columns: urban, house type, education, land and assets, number of members, and whether the interviewer noted anything. If they fit, keep it as a genuine extreme, report medians and logs, and show results with and without it. If they do not fit, check the questionnaire; if it cannot be corrected, set it to missing and log it.
8. `df["mpce"] = df["monthly_cons_rs"] / df["hh_size"]`; `df["log_mpce"] = np.log(df["mpce"])`; `df["mpce_quintile"] = pd.qcut(df["mpce"], 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"])`.
9. Four. Five dummies plus the intercept would add up exactly (perfect multicollinearity, the dummy-variable trap); the left-out level is the base category.
10. Downwards: every imputed household sits at the mean, so the spread, and any inequality measure, is too small.
11. No. The file covers only the 341 Phase 1 districts in 21 states and UTs; Uttar Pradesh, Madhya Pradesh, Rajasthan and other Phase 2 states are missing. Each figure is also a survey estimate with sampling error.

</details>


## 15. Readings and resources

- McKinney, W. (2022). *Python for Data Analysis*, 3rd ed. O'Reilly. Chapter 7, Data Cleaning and Preparation. Free online at wesmckinney.com/book.
- Han, J., Pei, J. and Tong, H. (2022). *Data Mining: Concepts and Techniques*, 4th ed. Morgan Kaufmann. The chapter on data preprocessing.
- Little, R. J. A. and Rubin, D. B. (2019). *Statistical Analysis with Missing Data*, 3rd ed. Wiley. Chapter 1 for MCAR, MAR and MNAR.
- Wickham, H. (2014). Tidy data. *Journal of Statistical Software*, 59(10).
- Chapman, P. et al. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*.
- Ministry of Statistics and Programme Implementation (2024). *Household Consumption Expenditure Survey 2022–23: Factsheet*.
- IIPS and ICF (2021). *NFHS-5 District Fact Sheets*; compiled by P. Vardhan, github.com/pratapvardhan/NFHS-5, CC BY 4.0.
