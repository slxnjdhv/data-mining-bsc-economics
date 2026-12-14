# Week 2 notes: data warehouses, OLAP and the data mining process

Data Mining · B.Sc. Economics · Module 1 ends (CO1: SQL, warehouses, OLAP) · Module 2 begins (CO2: clean, explore, visualise)

These notes cover the three sessions of Week 2: Monday's lecture on data warehouses, ETL, star schemas and OLAP; Tuesday's lab, which builds the warehouse in **MySQL 8** (an ETL written in SQL, a star schema and OLAP queries, in MySQL Workbench or on DB Fiddle); and Wednesday's lecture on what data mining is, its history in economics, and the CRISP-DM process. The retail examples use **Saathi Bazaar**, a **fictional** chain with 1,152 rows of monthly sales made by a seeded script. The credit examples use the real **German Credit** data (UCI Machine Learning Repository, CC BY 4.0). Every query, table and chart in these notes was produced by running the code on that data.

## 1. Two jobs for a database: OLTP and OLAP

### 1.1 Recording and analysing

Week 1's loan database recorded events as they happened: a loan is issued, a status changes. Systems like this do **online transaction processing (OLTP)**. A supermarket till, a bank's core banking system, IRCTC's booking system and every UPI payment app are OLTP systems.

Managers, analysts and economists ask a different kind of question: *What were 2025 sales by state and category? Did the festive month beat last year? Which bank groups grew credit fastest since 2015?* These questions read a large amount of history and add it up. This is **online analytical processing (OLAP)**.

| | OLTP (operational database) | OLAP (data warehouse) |
| --- | --- | --- |
| Purpose | Run the business: record each sale, payment, loan | Study the business: totals, trends, comparisons |
| Users | Cashiers, clerks, apps; thousands at once | Analysts, managers, economists; a few at a time |
| Typical work | Insert one bill; update one balance | Sum sales by state and month for a year |
| Rows touched per query | A few | Lakhs or crores |
| Data kept | Current values, constantly updated | History, loaded on a schedule, not edited |
| Design | Normalised (Week 1): one fact in one place | Dimensional: a fact table and dimension tables (Section 4) |
| What matters most | Speed and safety of each transaction | Speed of large summaries; consistent definitions |

**Economics link.** Each UPI payment is an OLTP transaction. The monthly UPI statistics published by NPCI, which economists use to track consumption, are OLAP summaries of crores of those transactions.

### 1.2 Why keep a separate warehouse?

1. **Performance.** A query that scans a year of bills slows the tills if it runs on the same system. Copying the data to a separate database protects the operational systems.
2. **History.** OLTP systems usually keep the current value (today's price, today's balance) and overwrite the old one. Analysis needs the old values too.
3. **Integration.** A firm has many operational systems (billing, stock, the online shop, regional systems after a merger). They spell, code and measure things differently. The warehouse brings them together under one set of definitions.

A **data warehouse** is a database designed for OLAP. A **data mart** is a smaller warehouse for one department or subject (for example, a sales mart).

## 2. What makes a data warehouse

### 2.1 Inmon's four properties

Bill Inmon, often called the father of the data warehouse, defined it in his book *Building the Data Warehouse* (1992) as a **subject-oriented, integrated, time-variant and non-volatile** collection of data in support of management's decisions.

| Property | Meaning | Saathi Bazaar example |
| --- | --- | --- |
| **Subject-oriented** | Organised around what the business analyses (sales, customers, loans), not around the applications that produce the data | The warehouse holds a Sales subject; payroll and shelf positions stay in the operational systems |
| **Integrated** | Data from many sources made consistent: names, codes, units, date formats | Maharastra, MAHARASHTRA → Maharashtra; Rs thousand and rupees → Rs lakh; three date formats → YYYYMM |
| **Time-variant** | Every row has a time stamp; history is kept | One row per district, month and category for all of 2025, so October can be compared with an average month |
| **Non-volatile** | Loaded on a schedule and then only read; rows are not edited | Each month's load adds 96 rows; last year's rows never change, so a report gives the same answer when rerun |

**Economics link.** The time-variant property is what makes price indices, growth rates and before-and-after comparisons possible. A system that overwrites last month's price cannot tell you inflation.

### 2.2 Two design traditions (for interest)

Inmon favoured one central, normalised enterprise warehouse from which department data marts are built ("top-down"). Ralph Kimball, in *The Data Warehouse Toolkit* (1996), favoured building subject-area marts with **dimensional models** (star schemas, Section 4) that share common dimensions ("bottom-up"). Most real warehouses mix the two. You only need to know that the star schema comes from the dimensional tradition.

## 3. ETL: extract, transform, load

### 3.1 The three stages

| Stage | What happens | Rule of thumb |
| --- | --- | --- |
| **Extract** | Copy data from each source system as it is | Change nothing; read every column as text so nothing is converted by guesswork |
| **Transform** | Clean the data and make it consistent | One written rule per problem, applied in code; log every fix |
| **Load** | Write the clean rows into the warehouse tables | Check first; load on a schedule (nightly, monthly) |

### 3.2 Data quality during the transform

Tuesday's lab extracts three regional exports of Saathi Bazaar and transforms them into one table. The problems are typical of real data, including official statistics:

| Problem | Example in the raw files | Fix (Tuesday's ETL) |
| --- | --- | --- |
| Different column names | `txn_date`, `month`, `period` for the same thing | Rename to one set of names |
| Summary rows mixed with data | A `Grand Total` line at the end of the East file | Drop rows whose period contains "Total" |
| Different date formats | `01/10/2025`, `2025-10`, `Oct-25` | Parse each with its exact format; store YYYYMM (202510) |
| Different units | Rs thousand, Rs lakh, rupees | Convert all to Rs lakh |
| Indian digit grouping | `27,20,000` rupees | Remove commas, then divide by 1,00,000 |
| Stray spaces | `" Kolkata "`, `"Punjab "` | Trim |
| Spelling variants and old names | Maharastra, U.P., TN, W. Bengal, Orissa, Bangalore Urban | Lookup tables: Maharashtra, Uttar Pradesh, Tamil Nadu, West Bengal, Odisha, Bengaluru Urban |
| Duplicates | 12 South rows sent twice | Drop repeats of the key (district, month, category) |

The data-quality log from the real run (MySQL 8.4 on DB Fiddle, lab Step E11) lists every fix, by source, in the order the fixes were made:

Output (14 rows):

| source | fix | n_rows |
| --- | --- | --- |
| pos_east | Grand Total row removed | 1 |
| pos_northwest | date converted to YYYYMM key | 672 |
| pos_south | date converted to YYYYMM key | 252 |
| pos_east | date converted to YYYYMM key | 240 |
| pos_northwest | Rs thousand divided by 100 | 672 |
| pos_east | Indian digit grouping removed; rupees divided by 1,00,000 | 240 |
| pos_northwest | spaces trimmed from state | 72 |
| pos_east | spaces trimmed from district | 240 |
| pos_northwest | state spelling standardised | 336 |
| pos_south | category spelling standardised | 252 |
| pos_south | state spelling standardised | 169 |
| pos_south | district spelling standardised | 25 |
| pos_east | state spelling standardised | 150 |
| pos_south | duplicate row removed | 12 |


### 3.3 Order matters

Some transforms must come before others. Duplicates are removed **after** spellings are fixed: before the fix, a row with `TN` and its copy with `Tamil Nadu` would not look identical. Units are converted **before** any totals are checked. Checks run **before** loading, so a bad file never reaches the warehouse.

### 3.4 Reconciliation

An ETL is accepted only when its output agrees with an independent source. Tuesday's reconciliation query (Step E10) compares all 1,152 warehouse cells with head office's reference extract: every cell matches and the totals agree (13,083.00 lakh). In a real firm the check might be against the accounts department's monthly sales figure.

### 3.5 ETL and ELT

Modern cloud warehouses often **load first and transform inside the warehouse** (ELT), because they have the computing power to do it. The data-quality ideas are exactly the same; only the place where the transform runs changes.

## 4. Dimensional modelling: star and snowflake schemas

### 4.1 Facts, measures and dimensions

A dimensional model has two kinds of table.

- The **fact table** records the events being measured. Its columns are **measures**, numbers you add up (sales_lakh, units_sold, discount), and **foreign keys** to the dimension tables.
- The **dimension tables** describe the context of each fact: **when** (date: month, quarter, year), **what** (product: category, brand), **where** (geography: district, state, region), and sometimes **who** (customer) or **how** (channel: store or online).

Dimensions usually contain **hierarchies**: district → state → region, month → quarter → year. OLAP's roll-up and drill-down move along these hierarchies.

### 4.2 The grain

The **grain** is what one row of the fact table means. Saathi Bazaar's grain is **one district, one month, one product category**. Decide the grain first: it fixes which dimensions are possible and how many rows there are (24 × 12 × 4 = 1,152). A finer grain (one bill) allows more questions but makes a much larger table.

**Economics link.** The grain is the **unit of observation**. Mixing grains in one table, such as monthly district rows and annual state rows, is like running a regression on a dataset where some rows are households and some are villages.

### 4.3 Surrogate keys

The warehouse gives each dimension row its own integer key, a **surrogate key** (geo_key 1 to 24, product_key 1 to 4). It does not reuse codes from the source systems, because those may differ between systems, may be reused for something else, or may change. The fact table stores only these keys and the measures.

### 4.4 Star or snowflake

| | Star schema | Snowflake schema |
| --- | --- | --- |
| Dimensions | One flat table each | Normalised into chains of tables |
| Example | dim_geography(geo_key, district, state, region) | dim_geography(geo_key, district, state_key) → dim_state(state_key, state, region_key) → dim_region |
| Repetition | "West" stored on 7 district rows | Each state and region stored once |
| Joins for "sales by region" | One | Three |
| Typical use | Most analytical warehouses: simpler and faster to query | When dimensions are very large or shared across many marts |

### 4.5 Saathi Bazaar's star schema

```sql
CREATE TABLE dim_date (
  date_key    INT PRIMARY KEY,           -- 202510 = October 2025
  year        INT NOT NULL,
  quarter     CHAR(2) NOT NULL,
  month_num   INT NOT NULL,
  month_name  CHAR(3) NOT NULL
);
CREATE TABLE dim_product (
  product_key INT AUTO_INCREMENT PRIMARY KEY,   -- surrogate key
  category    VARCHAR(30) NOT NULL UNIQUE
);
CREATE TABLE dim_geography (
  geo_key   INT AUTO_INCREMENT PRIMARY KEY,     -- surrogate key
  district  VARCHAR(40) NOT NULL UNIQUE,
  state     VARCHAR(30) NOT NULL,
  region    VARCHAR(10) NOT NULL
);
CREATE TABLE fact_sales (
  date_key     INT NOT NULL,
  product_key  INT NOT NULL,
  geo_key      INT NOT NULL,
  sales_lakh   DECIMAL(10,2) NOT NULL CHECK (sales_lakh > 0),   -- the measure
  PRIMARY KEY (date_key, product_key, geo_key),                 -- the grain
  FOREIGN KEY (date_key)    REFERENCES dim_date(date_key),
  FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
  FOREIGN KEY (geo_key)     REFERENCES dim_geography(geo_key)
);
```

The foreign keys are written on their own lines at the end: MySQL ignores `REFERENCES` written inside a column line.

The primary key of the fact table is the grain: the database refuses a second row for the same month, category and district. The size of each table:

```sql
SELECT 'dim_date' AS table_name, COUNT(*) AS n_rows FROM dim_date
UNION ALL SELECT 'dim_product', COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_geography', COUNT(*) FROM dim_geography
UNION ALL SELECT 'fact_sales', COUNT(*) FROM fact_sales;
```

Output (4 rows):

| table_name | n_rows |
| --- | --- |
| dim_date | 12 |
| dim_product | 4 |
| dim_geography | 24 |
| fact_sales | 1152 |


### 4.6 Additive and non-additive measures

Sales are **additive**: district sales add up to state sales, and months add up to the year. Some measures are not. A growth rate, an average price or a share must be **recomputed** from the summed parts, never averaged across rows: the average of two states' growth rates is not the growth rate of the two states together, because the states have different sizes.

## 5. OLAP operations and the data cube

### 5.1 The cube

Think of the fact table as a block of numbers with one axis per dimension: geography × product × time. Each cell is the total of the measure for one combination. A table on screen shows two axes at a time; the third is either added up over or fixed at one value. E. F. Codd and colleagues coined the term OLAP in 1993, and Gray and colleagues described the data cube as a database operator in 1996.

### 5.2 Roll-up

**Roll-up** climbs a hierarchy and adds up: district → state → region. In SQL, group by a coarser column. The total never changes.

```sql
SELECT g.region, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region
ORDER BY g.region;
```

Output (4 rows):

| region | sales_lakh |
| --- | --- |
| East | 1982.58 |
| North | 2853.5 |
| South | 3330.64 |
| West | 4916.28 |


### 5.3 Drill-down

**Drill-down** goes the other way, to finer detail: region → state → district, or quarter → month. In SQL, group by a finer column, usually with a WHERE on the part you are drilling into.

```sql
SELECT g.state, g.district, ROUND(SUM(f.sales_lakh), 2) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
WHERE g.region = 'West'
GROUP BY g.state, g.district
ORDER BY sales_lakh DESC;
```

Output (7 rows):

| state | district | sales_lakh |
| --- | --- | --- |
| Maharashtra | Mumbai Suburban | 1197.52 |
| Maharashtra | Pune | 873.95 |
| Gujarat | Ahmedabad | 805.06 |
| Gujarat | Surat | 693.34 |
| Maharashtra | Nagpur | 514.81 |
| Gujarat | Vadodara | 432.01 |
| Maharashtra | Nashik | 399.59 |


### 5.4 Slice

A **slice** fixes one dimension at one value. Here, time = October 2025:

```sql
SELECT p.category, ROUND(SUM(f.sales_lakh), 2) AS oct_sales_lakh,
       ROUND(100 * SUM(f.sales_lakh) / (SELECT SUM(f2.sales_lakh) / 12 FROM fact_sales f2 WHERE f2.product_key = p.product_key) - 100, 1) AS pct_above_avg_month
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
WHERE f.date_key = 202510
GROUP BY p.product_key, p.category
ORDER BY pct_above_avg_month DESC;
```

Output (4 rows):

| category | oct_sales_lakh | pct_above_avg_month |
| --- | --- | --- |
| Electronics | 425.75 | 55.6 |
| Apparel | 294.11 | 44.3 |
| Home & Kitchen | 195.58 | 40.0 |
| Grocery | 527.49 | 11.5 |


October's total is 1,442.93 lakh, about 32% above an average month (1,090.25). Electronics and apparel rise most in the Diwali month, as built into the fictional data.

### 5.5 Dice

A **dice** keeps a sub-block on two or more dimensions. Here, two states × two categories, by quarter:

```sql
SELECT g.state, p.category,
       ROUND(SUM(CASE WHEN d.quarter = 'Q1' THEN f.sales_lakh END), 2) AS q1,
       ROUND(SUM(CASE WHEN d.quarter = 'Q4' THEN f.sales_lakh END), 2) AS q4,
       ROUND(SUM(f.sales_lakh), 2) AS year_total
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE g.state IN ('Maharashtra', 'Tamil Nadu')
  AND p.category IN ('Apparel', 'Electronics')
GROUP BY g.state, p.category;
```

Output (4 rows):

| state | category | q1 | q4 | year_total |
| --- | --- | --- | --- | --- |
| Maharashtra | Apparel | 113.57 | 176.58 | 553.47 |
| Tamil Nadu | Apparel | 66.57 | 102.48 | 323.2 |
| Maharashtra | Electronics | 157.69 | 224.63 | 747.03 |
| Tamil Nadu | Electronics | 111.63 | 159.14 | 530.16 |


### 5.6 Pivot

A **pivot** (rotate) swaps rows and columns. The numbers do not change. SQL has no pivot button, so a cross-tab is written with `SUM(CASE WHEN ...)`:

```sql
SELECT p.category,
       ROUND(SUM(CASE WHEN g.region = 'East'  THEN f.sales_lakh END), 2) AS east,
       ROUND(SUM(CASE WHEN g.region = 'North' THEN f.sales_lakh END), 2) AS north,
       ROUND(SUM(CASE WHEN g.region = 'South' THEN f.sales_lakh END), 2) AS south,
       ROUND(SUM(CASE WHEN g.region = 'West'  THEN f.sales_lakh END), 2) AS west
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY p.category;
```

Output (4 rows):

| category | east | north | south | west |
| --- | --- | --- | --- | --- |
| Apparel | 363.57 | 597.55 | 576.85 | 907.7 |
| Electronics | 412.07 | 687.67 | 955.75 | 1227.18 |
| Grocery | 945.15 | 1205.29 | 1385.71 | 2142.67 |
| Home & Kitchen | 261.79 | 362.99 | 412.33 | 638.73 |


### 5.7 Subtotals with ROLLUP

`WITH ROLLUP` after a GROUP BY adds a subtotal row for each group of the first column and a grand total at the end. `GROUPING(column)` is 1 on the rows where that column has been added up, so `IF(GROUPING(g.state), '(all states)', g.state)` labels them:

```sql
SELECT IF(GROUPING(g.region), '(all regions)', g.region) AS region,
       IF(GROUPING(g.state),  '(all states)',  g.state)  AS state,
       SUM(f.sales_lakh) AS sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
GROUP BY g.region, g.state WITH ROLLUP;
```

Output (13 rows):

| region | state | sales_lakh |
| --- | --- | --- |
| East | Odisha | 670.53 |
| East | West Bengal | 1312.05 |
| East | (all states) | 1982.58 |
| North | Punjab | 1125.42 |
| North | Uttar Pradesh | 1728.08 |
| North | (all states) | 2853.5 |
| South | Karnataka | 1480.87 |
| South | Tamil Nadu | 1849.77 |
| South | (all states) | 3330.64 |
| West | Gujarat | 1930.41 |
| West | Maharashtra | 2985.87 |
| West | (all states) | 4916.28 |
| (all regions) | (all states) | 13083.0 |


MySQL writes `GROUP BY a, b WITH ROLLUP`; PostgreSQL, Oracle and SQL Server write `GROUP BY ROLLUP (a, b)`. Some small databases (SQLite) have neither, and you would stack one GROUP BY per level with `UNION ALL`.

### 5.8 One operation, two tools

| Operation | LibreOffice Calc pivot table | SQL (MySQL) |
| --- | --- | --- |
| Roll-up | Remove the finer field from Row Fields | `GROUP BY g.region` |
| Subtotals | Total rows ticked in Options | `GROUP BY g.region, g.state WITH ROLLUP` |
| Drill-down | Add a finer field to Row Fields | `GROUP BY g.state, g.district` with `WHERE g.region = 'West'` |
| Slice | Put the field in Filters and pick one value | `WHERE d.date_key = 202510` |
| Dice | Tick some items in two field buttons | `WHERE ... IN (...) AND ... IN (...)` |
| Pivot | Swap Row and Column Fields | `SUM(CASE WHEN ...)` cross-tab |

![Monthly sales by region, Saathi Bazaar (fictional), 2025](../labs/week02/tue_olap_etl/outputs/fig_region_month.png)

The chart is a drill-down on time (months) with geography rolled up to regions. Shares by category come from the lab's query Q7:

**Look at the result** (Workbench: an editor tab · DB Fiddle: the Query SQL box)

```sql
SELECT g.region,
       ROUND(100 * SUM(CASE WHEN p.category = 'Apparel'        THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS apparel_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Electronics'    THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS electronics_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Grocery'        THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS grocery_pct,
       ROUND(100 * SUM(CASE WHEN p.category = 'Home & Kitchen' THEN f.sales_lakh END) / SUM(f.sales_lakh), 1) AS home_kitchen_pct
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY g.region
ORDER BY g.region;
```

Output (4 rows):

| region | apparel_pct | electronics_pct | grocery_pct | home_kitchen_pct |
| --- | --- | --- | --- | --- |
| East | 18.3 | 20.8 | 47.7 | 13.2 |
| North | 20.9 | 24.1 | 42.2 | 12.7 |
| South | 17.3 | 28.7 | 41.6 | 12.4 |
| West | 18.5 | 25.0 | 43.6 | 13.0 |


The table shows shares: the East has the highest grocery share (47.7%) and the South the highest electronics share (28.7%). Shares make regions of different sizes comparable.

## 6. Warehouses in the Indian economy

| Source | Operational side (OLTP) | Analytical side (OLAP) | Typical question |
| --- | --- | --- | --- |
| A retail chain | Store tills, the online shop, the stock system | A sales warehouse: fact = sales; dimensions = store, product, date | Which districts drove the fall in electronics sales this quarter? |
| RBI's Database on Indian Economy (DBIE) | Returns filed by banks and other institutions | A public, warehouse-like portal of time series: prices, money and banking, the external sector, state finances | Credit to MSMEs by bank group, quarter by quarter |
| GSTN, the IT system behind GST (in force since 1 July 2017) | Filing returns and e-invoices | Analysis of collections and compliance on copies of the filed data | Which states' collections grew fastest after a rate change? |

When you download from a portal such as DBIE, find out the **grain** (monthly or quarterly? state or bank group?), the **units** (rupees, lakh or crore) and the **definitions** (financial year April to March, or calendar year) before you compare anything. These are the same questions an ETL asks.

## 7. What data mining is

### 7.1 Definitions

**Data mining** is the search for useful patterns in large datasets. Fayyad, Piatetsky-Shapiro and Smyth (1996) placed it inside a larger process, **knowledge discovery in databases (KDD)**, which they defined as "the nontrivial process of identifying valid, novel, potentially useful, and ultimately understandable patterns in data". In their framing, data mining is the step of KDD that applies algorithms to find the patterns; the other steps prepare the data and interpret the results.

### 7.2 Data mining tasks

| Task | Question | Indian economics example | In this course |
| --- | --- | --- | --- |
| **Classification** | Which class will this case fall in? | Will an MSME borrower default? | Weeks 7 to 9 |
| **Regression** (prediction) | What number will this be? | Next quarter's GST collections in a state | Weeks 6 and 10 |
| **Clustering** | Which cases are alike? | Groups of districts by NFHS-5 health indicators | Week 11 |
| **Association rules** | What goes together? | Items bought together in a kirana basket | Week 12 |
| **Anomaly detection** | What is unusual? | Fake GST invoices; unusual transactions | Week 13 |

Classification and regression have an outcome variable to predict (**supervised learning**). Clustering and association rules do not (**unsupervised learning**).

### 7.3 Data-driven decision making

A decision is **data-driven** when it uses evidence from data, and the evidence has been checked on cases it was not built from. Examples in economics: a bank's credit score tested on new applicants; a tax department's choice of which returns to audit; a state's targeting of a scheme to the districts most in need. The opposite is deciding by habit, by rule of thumb, or by the most senior opinion in the room.

## 8. A short history of data mining in economics

The history has two strands that met only recently. Statisticians and econometricians worried about what searching through data does to evidence; computer scientists built tools to search data on purpose.

| Year | Who | What |
| --- | --- | --- |
| 1962 | John W. Tukey | "The Future of Data Analysis" (*Annals of Mathematical Statistics*): data analysis as a science of its own |
| 1977 | John W. Tukey | *Exploratory Data Analysis*: look at the data (box plots, stem-and-leaf displays) before fitting models |
| 1978 | Edward E. Leamer | *Specification Searches*: how researchers search over models and what that does to inference |
| 1983 | Michael C. Lovell | "Data Mining" (*Review of Economics and Statistics*): choosing the best regressors from many candidates makes reported significance misleading |
| 1983 | Edward E. Leamer | "Let's Take the Con Out of Econometrics" (*American Economic Review*): results should survive other reasonable specifications |
| 1989 | Gregory Piatetsky-Shapiro | Organises the first workshop on Knowledge Discovery in Databases |
| 1993 | Agrawal, Imieliński and Swami | Mining association rules in large transaction databases: the start of market-basket analysis |
| 1996 | Fayyad, Piatetsky-Shapiro and Smyth | "From Data Mining to Knowledge Discovery in Databases" (*AI Magazine*): the KDD process |
| 1996–2000 | A consortium including SPSS, NCR and Daimler-Benz | CRISP-DM, a standard process for data mining projects; version 1.0 in 2000 |
| 2001 | Leo Breiman | "Statistical Modeling: The Two Cultures" (*Statistical Science*): fitting a data model versus judging algorithms by prediction |
| 2014 | Hal R. Varian | "Big Data: New Tricks for Econometrics" (*Journal of Economic Perspectives*) |
| 2017 | Sendhil Mullainathan and Jann Spiess | "Machine Learning: An Applied Econometric Approach" (*Journal of Economic Perspectives*): machine learning is for ŷ, not β̂ (beta-hat) |
| 2018 | Susan Athey | "The Impact of Machine Learning on Economics", a chapter in the NBER volume *The Economics of Artificial Intelligence* (published 2019) |

## 9. Two meanings of "data mining"

### 9.1 The econometrician's insult

For decades, calling an econometrician a "data miner" was a criticism. It meant a **specification search**: trying many regressors, functional forms or samples, keeping the version with significant t-statistics, and reporting it as if it had been the only one tried. Related terms are **data dredging**, **fishing** and, today, **p-hacking**. Leamer (1978, 1983) studied how such searches change what the evidence means, and Lovell (1983) showed that when the best regressors are picked from many candidates, the reported significance levels overstate the evidence, and suggested a rule of thumb for adjusting them.

### 9.2 The arithmetic

Suppose y and k candidate variables are all unrelated noise, and each variable is tested at the 5% level. If the tests are independent, the chance that **at least one** looks significant is

> P(at least one p < 0.05) = 1 − 0.95^k

That is 5% for one test, 40% for 10 and 64% for 20. Wednesday's activity simulated 2,000 researchers for each k, each with 50 observations (seed 1983):

| candidates_k | simulated_pct | theory_pct |
| --- | --- | --- |
| 1 | 4.8 | 5.0 |
| 5 | 22.9 | 22.6 |
| 10 | 39.6 | 40.1 |
| 20 | 64.5 | 64.2 |
| 50 | 91.7 | 92.3 |


![Specification search on pure noise](../labs/week02/wed_crispdm_activity/outputs/fig_spec_search.png)

The simulated rates match the formula up to sampling noise. With 20 tries, about two searches in three "find" something in pure noise.

### 9.3 The discipline's answer

Data mining as a discipline does not forbid searching. It requires that a pattern found by searching be judged on **fresh data** that played no part in the search: a **hold-out test set**, another year, other districts. Other safeguards: report how many models were tried; decide the test in advance (a pre-analysis plan); adjust the significance level for the number of tests. From Week 6 every model in this course is chosen on training data and judged on test data.

### 9.4 Prediction and causation: ŷ and β̂ (beta-hat)

Mullainathan and Spiess (2017) put the difference between the two traditions in one line: machine learning is built to produce good predictions, **ŷ**, while much of econometrics is about estimating the effect of one variable, **β̂ (beta-hat)**. Some economic questions are prediction problems (which loan applicants will default; which districts will have crop losses; Kleinberg and co-authors, 2015, call these "prediction policy problems"). Others are causal (what is the effect of a minimum support price on area sown). Athey (2018) argues that machine learning will change economics most when it is combined with methods for causal inference. Module 3 of this course returns to this distinction.

## 10. Process models: KDD and CRISP-DM

### 10.1 KDD's five steps

The figure in Fayyad, Piatetsky-Shapiro and Smyth (1996) shows five steps: **selection** (choose the target data), **preprocessing** (clean it), **transformation** (reduce and reshape it), **data mining** (find patterns) and **interpretation/evaluation** (turn patterns into knowledge). Their text also stresses understanding the application domain first and acting on the knowledge at the end.

### 10.2 CRISP-DM's six phases

CRISP-DM, the CRoss-Industry Standard Process for Data Mining, was written by a consortium of companies from 1996, and version 1.0 of its guide was published in 2000. It is neutral about industry and software.

| Phase | Generic tasks in CRISP-DM 1.0 | Credit-scoring example |
| --- | --- | --- |
| **Business understanding** | Determine business objectives; assess the situation; determine data mining goals; produce a project plan | Define a bad loan; price each mistake; set a target |
| **Data understanding** | Collect initial data; describe; explore; verify data quality | 1,000 past loans; 30% bad; bad-loan rate by account status |
| **Data preparation** | Select; clean; construct; integrate; format | Dummies for codes; join tables; decide which columns may be used |
| **Modelling** | Select a technique; generate a test design; build the model; assess it | Training and test split; logistic regression and a tree |
| **Evaluation** | Evaluate results against the business goal; review the process; decide next steps | Cost of mistakes against the current rule; fairness check |
| **Deployment** | Plan deployment; plan monitoring and maintenance; final report; review | Score on the loan screen; monthly drift report |

### 10.3 Mapping KDD onto CRISP-DM

| KDD step | CRISP-DM phase |
| --- | --- |
| Selection | Data understanding (guided by business understanding) |
| Preprocessing | Data preparation |
| Transformation | Data preparation |
| Data mining | Modelling |
| Interpretation / evaluation | Evaluation |

Business understanding and deployment have no KDD step of their own; CRISP-DM makes them full phases. That is its main contribution: a project starts from a question someone needs answered and ends with a decision being changed.

### 10.4 A cycle, not a line

The CRISP-DM diagram is a circle with arrows going back: data understanding often sends you back to sharpen the business question; modelling often sends you back to prepare a new variable; evaluation can send the whole project back to business understanding. Data preparation usually takes the most time; practitioners often report that it takes more than half of the effort.

## 11. Case: credit scoring through CRISP-DM

The German Credit data (Statlog, Hans Hofmann, 1994) has 1,000 past loan applicants with 20 attributes and an outcome, good or bad. Amounts are in Deutsche Mark. The numbers below are from Wednesday's activity script.

**Business understanding.** The dataset's documentation includes a cost matrix: classifying a bad applicant as good costs 5, classifying a good applicant as bad costs 1. Two naive rules already show why the goal must be stated in full:

| rule | bad_loans_approved | good_applicants_rejected | total_cost |
| --- | --- | --- | --- |
| Approve everyone | 300 | 0 | 1500 |
| Reject everyone | 0 | 700 | 700 |


Rejecting everyone looks cheaper only because the matrix leaves out the profit on good loans.

**Data understanding.** The outcome is 70% good and 30% bad, so a model that approves everyone is 70% accurate: accuracy alone cannot judge a credit model. The bad-loan rate depends strongly on the checking account:

| checking | applicants | bad_loans | bad_rate_pct |
| --- | --- | --- | --- |
| A11: below 0 DM | 274 | 135 | 49.3 |
| A12: 0 to 200 DM | 269 | 105 | 39.0 |
| A13: 200 DM or more | 63 | 14 | 22.2 |
| A14: no checking account | 394 | 46 | 11.7 |


![Bad-loan rate by checking-account status](../labs/week02/wed_crispdm_activity/outputs/fig_bad_rate_checking.png)

This is a pattern, not a cause: an overdrawn account (A11) is a sign of other things about the applicant.

**Data preparation.** Codes become dummy variables, and the bank decides which columns may be used at all. Attribute 9 combines personal status and sex, and attribute 20 records foreign-worker status; using them risks unfair or unlawful discrimination.

**Modelling, evaluation, deployment.** Weeks 7 and 8 fit logistic regression and decision trees on a training set and judge them on a test set, by the cost of mistakes against the bank's current rule. Deployment puts the score in front of the loan officer and monitors it every month for drift.

## 12. Common errors and how to avoid them

| Error | Why it is wrong | Instead |
| --- | --- | --- |
| Running heavy reports on the live OLTP system | Slows the tills; history may be missing | Copy to a warehouse or a reporting replica |
| Fixing spellings by hand each month | The same errors return with every load | Write the fix once as a lookup table in code |
| Removing duplicates before standardising | Copies spelt differently are missed | Standardise first, then deduplicate on the key |
| Loading summary rows as data | Totals double | Drop rows that are not data in the transform |
| Not stating the grain | Rows at different levels get mixed and double-counted | Write the grain down before designing the fact table |
| Putting descriptions in the fact table | Repetition and update anomalies (Week 1) | Descriptions go in dimensions; the fact table holds keys and measures |
| Averaging ratios when rolling up | Ignores the different sizes of the parts | Sum the parts, then recompute the ratio |
| A JOIN without ON in a star query | Every fact row pairs with every dimension row; totals explode | `JOIN dim_x ON dim_x.key = f.key` |
| Reporting the best of many regressions as if planned | Overstates the evidence (Lovell 1983) | Report the search, or test on fresh data |
| Starting with the model | An accurate model of the wrong question | Begin with business understanding |

## 13. Glossary

| Term | Meaning |
| --- | --- |
| OLTP | Online transaction processing: systems that record individual transactions |
| OLAP | Online analytical processing: summarising and comparing large amounts of history |
| Data warehouse | A subject-oriented, integrated, time-variant, non-volatile database built for analysis |
| Data mart | A smaller warehouse for one subject or department |
| ETL | Extract, transform, load: how data gets into the warehouse |
| ELT | Extract, load, then transform inside the warehouse |
| Staging table | A working table where data is cleaned before it is loaded |
| Lookup table | A small table of wrong → correct spellings (or codes → names), written once and reused |
| Reconciliation | Checking the warehouse against an independent source |
| Fact table | The central table of measures and dimension keys |
| Measure | A number in the fact table that you add up |
| Dimension | A table that describes when, what, where (or who, how) for each fact |
| Hierarchy | Levels within a dimension, such as district → state → region |
| Grain | What one fact row means |
| Surrogate key | An integer key made by the warehouse for each dimension row |
| Star schema | One fact table joined directly to flat dimension tables |
| Snowflake schema | A star schema whose dimensions are normalised into chains of tables |
| Data cube | The fact table seen as a block of totals with one axis per dimension |
| Roll-up / drill-down | Move up / down a hierarchy |
| WITH ROLLUP | MySQL's way to add subtotal and grand-total rows to a GROUP BY |
| Slice / dice | Fix one value of one dimension / keep a sub-block on two or more dimensions |
| Pivot | Swap rows and columns |
| Data mining | Finding useful patterns in large data; one step of KDD |
| KDD | Knowledge discovery in databases: the whole process from data to knowledge |
| CRISP-DM | Cross-industry standard process for data mining: six phases in a cycle |
| Specification search | Trying many models and reporting the best |
| p-hacking | Today's name for searching until p < 0.05 |
| Hold-out (test) set | Data kept aside to judge a model found by searching |
| ŷ and β̂ (beta-hat) | A prediction, and an estimated effect of one variable |

## 14. Practice questions

**A. Warehouses and ETL**

1. Classify each as OLTP or OLAP: (a) a farmer's PM-KISAN instalment credited to a bank account; (b) a table of PM-KISAN payments by state and instalment; (c) a hospital admitting a patient; (d) a ministry dashboard of hospital admissions by district and month.
2. A bank's loan system keeps only each loan's current status. Which warehouse property does it lack, and which analysis does that prevent?
3. Put these ETL steps in a safe order and explain one dependency: remove duplicates; fix state spellings; check one row per key; convert units; trim spaces.
4. An East-region export gives sales as "4,56,78,900" rupees. Convert it to Rs lakh and Rs crore.

**B. Schemas and OLAP**

5. A ride-hailing firm records each trip: pickup time, city, zone, vehicle type, fare, distance, rating. Design a star schema: name the fact table, its grain, its measures and three dimensions.
6. Should "state" go in the fact table of Saathi Bazaar? Give two reasons.
7. Name the OLAP operation: (a) from monthly to quarterly sales; (b) only Electronics; (c) only Electronics and Apparel in the South and East; (d) from region totals to district totals; (e) months as columns instead of rows.
8. Write SQL on Saathi Bazaar's star schema for Q2 2025 sales by region.

**C. Data mining and CRISP-DM**

9. Give the KDD definition of Fayyad et al. (1996) and say where data mining sits in KDD.
10. A researcher tries 10 unrelated indicators at the 5% level. What is the chance that at least one looks significant? What should she do?
11. Place in a CRISP-DM phase: (a) deciding that a "bad" loan means 90 days past due; (b) a box plot of loan amount by outcome; (c) creating a debt-to-income ratio; (d) choosing the depth of a tree using a validation set; (e) a monthly check that the score still works.
12. Explain, with one Indian example each, the difference between a ŷ question and a β̂ (beta-hat) question.

### Answers

<details markdown="1"><summary>Show the answers</summary>

1. (a) OLTP: one payment. (b) OLAP: totals by state and instalment. (c) OLTP. (d) OLAP.
2. Time-variant. Without the history of statuses you cannot see when loans went bad, build roll rates (how many 30-day-late loans become 90-day-late), or compare default rates across years.
3. Trim spaces → fix spellings → convert units → remove duplicates → check one row per key. Duplicates must come after the spelling fix, because copies spelt differently would not match; the final check must come last, after every fix.
4. 4,56,78,900 rupees = 456.789 lakh (÷ 1,00,000) = 4.56789 crore (÷ 1,00,00,000).
5. fact_trips, grain one trip; measures fare, distance, rating (rating is not additive: average it, do not sum it); dimensions dim_time (hour, day, month), dim_place (zone → city → state), dim_vehicle (vehicle type). A customer or driver dimension is also possible.
6. No. It describes where a sale happened, so it belongs in dim_geography; in the fact table it would be repeated on every row (Week 1's redundancy), and a change of a district's state would have to be made on many rows instead of one.
7. (a) Roll-up on time. (b) Slice on product. (c) Dice on product and geography. (d) Drill-down on geography. (e) Pivot.
8. One answer:

```sql
SELECT g.region, ROUND(SUM(f.sales_lakh), 2) AS q2_sales_lakh
FROM fact_sales f
JOIN dim_geography g ON g.geo_key = f.geo_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE d.quarter = 'Q2' AND d.year = 2025
GROUP BY g.region
ORDER BY g.region;
```

Output (4 rows):

| region | q2_sales_lakh |
| --- | --- |
| East | 488.19 |
| North | 688.72 |
| South | 801.41 |
| West | 1180.74 |


9. "The nontrivial process of identifying valid, novel, potentially useful, and ultimately understandable patterns in data." Data mining is one step of KDD, after selection, preprocessing and transformation and before interpretation/evaluation.
10. 1 − 0.95^10 ≈ 0.40, so about 40%. She should report that 10 were tried, test the finding on fresh data (another year or other districts), or adjust the significance level (Bonferroni: 0.05 ÷ 10 = 0.005).
11. (a) Business understanding. (b) Data understanding. (c) Data preparation (construct data). (d) Modelling (a validation set is part of the test design). (e) Deployment (monitoring).
12. ŷ: which MSME borrowers are likely to default next year (only the prediction matters). β̂ (beta-hat): the effect of a credit guarantee scheme on MSME investment (the effect of one policy variable, which needs a causal design).

</details>

## 15. Readings and resources

- Inmon, W. H. (1992). *Building the Data Warehouse*. QED/Wiley.
- Kimball, R. (1996). *The Data Warehouse Toolkit*. Wiley.
- Codd, E. F., Codd, S. B. and Salley, C. T. (1993). *Providing OLAP to User-Analysts: An IT Mandate*. White paper.
- Gray, J., Bosworth, A., Layman, A. and Pirahesh, H. (1996). Data Cube: A Relational Aggregation Operator Generalizing Group-By, Cross-Tab, and Sub-Totals. *Proceedings of the 12th International Conference on Data Engineering*.
- Tukey, J. W. (1962). The Future of Data Analysis. *Annals of Mathematical Statistics* 33(1), 1–67.
- Tukey, J. W. (1977). *Exploratory Data Analysis*. Addison-Wesley.
- Leamer, E. E. (1978). *Specification Searches: Ad Hoc Inference with Nonexperimental Data*. Wiley.
- Leamer, E. E. (1983). Let's Take the Con Out of Econometrics. *American Economic Review* 73(1), 31–43.
- Lovell, M. C. (1983). Data Mining. *Review of Economics and Statistics* 65(1), 1–12.
- Agrawal, R., Imieliński, T. and Swami, A. (1993). Mining Association Rules between Sets of Items in Large Databases. *Proceedings of ACM SIGMOD*.
- Fayyad, U., Piatetsky-Shapiro, G. and Smyth, P. (1996). From Data Mining to Knowledge Discovery in Databases. *AI Magazine* 17(3), 37–54.
- Chapman, P. et al. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. The CRISP-DM consortium.
- Breiman, L. (2001). Statistical Modeling: The Two Cultures. *Statistical Science* 16(3), 199–231.
- Varian, H. R. (2014). Big Data: New Tricks for Econometrics. *Journal of Economic Perspectives* 28(2), 3–28.
- Kleinberg, J., Ludwig, J., Mullainathan, S. and Obermeyer, Z. (2015). Prediction Policy Problems. *American Economic Review* 105(5), 491–495.
- Mullainathan, S. and Spiess, J. (2017). Machine Learning: An Applied Econometric Approach. *Journal of Economic Perspectives* 31(2), 87–106.
- Athey, S. (2018). The Impact of Machine Learning on Economics. In A. Agrawal, J. Gans and A. Goldfarb (eds), *The Economics of Artificial Intelligence: An Agenda*. University of Chicago Press (2019).
- Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository, CC BY 4.0.
- LibreOffice Calc help, Pivot Table: help.libreoffice.org
- RBI Database on Indian Economy: dbie.rbi.org.in
