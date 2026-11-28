# Shared content for the B.Sc. hands-on session plan (Data Mining, T3761)

COS = [
    ("CO1", "Retrieve and aggregate economic data with SQL, and explain how data warehouses and OLAP support analysis.", "L3"),
    ("CO2", "Clean, explore and visualise economic data, and build an interactive dashboard that supports a decision.", "L3"),
    ("CO3", "Build classification models for economic outcomes, and contrast machine-learning prediction with econometric inference.", "L4"),
    ("CO4", "Evaluate and explain models with industry metrics (precision, recall, ROC-AUC, Gini, KS) and SHAP.", "L5"),
    ("CO5", "Segment customers and regions with clustering and association rules, and forecast economic time series with accuracy checks.", "L4"),
    ("CO6", "Assess ethical, privacy (DPDP Act 2023, GDPR, CCPA) and bias risks, and communicate a data-mining project to non-technical decision makers.", "L6"),
]
CO_STANDARD = ["Strong", "Strong", "Strong", "Moderate", "Moderate", "Moderate"]

# CO-PO articulation (3 strong, 2 moderate, 1 weak, None = not mapped); PO1..PO5
CO_PO = [
    [2, None, 3, 2, 3],
    [2, 1, 3, 2, 3],
    [3, None, 3, 3, 2],
    [3, 2, 3, 3, 2],
    [3, None, 3, 3, 2],
    [1, 3, 2, 2, 3],
]

S, M, W, N = "Strong Linkage", "Moderate Linkage", "Weak Linkage", "No Linkage"

def link(**kw):
    out = [N] * 6
    for k, v in kw.items():
        out[int(k[2:]) - 1] = v
    return out

M1 = "Data foundations: databases, SQL, warehouses, OLAP"
M2 = "Data mining in economics, data preparation and visualisation"
M3 = "Prediction and classification"
M4 = "Model evaluation and explainability"
M5 = "Clustering, segmentation and association rules"
M6 = "Forecasting economic and business time series"
M7 = "Ethics, privacy and responsible data mining"
PJ = "Course project (project development)"

LAB_PRE = "Revise the Monday lecture notes and open the lab notebook in Colab"
PUSH = "Push the completed notebook to the GitHub lab portfolio"

# (week, day, topic, subtopic, session objective, pre-class, nature, methodology, post-class, assessment, links)
SESSIONS = [
    # Week 1
    (1, "Mon", M1, "Database concepts and architecture; relational model and keys; SQL SELECT, WHERE, GROUP BY, HAVING, JOIN",
     "Explain how a relational database stores economic data and write basic SQL queries",
     "Kaggle Learn Intro to SQL (pre-course bridge); flipped video 1", "Lecture",
     "Lecture with a bank-loan case, PPT and worked SQL examples; diagnostic quiz (ungraded, last 10 minutes)",
     "Write 3 SQL queries for the loan case in the reflection log", "1, 2, ESE", link(co1=S)),
    (1, "Tue", M1, "Lab L1: build a 3-table loan database in SQLite; average loan size by state",
     "Create tables with primary and foreign keys and run SELECT and GROUP BY queries in SQLite",
     "Install DB Browser for SQLite", "Hands On", "Lab L1 (guided): faculty codes live, students run a complete notebook",
     PUSH, "3, 4", link(co1=S)),
    (1, "Wed", M1, "Lab L1: joins and HAVING practice on the loan database",
     "Join borrower and repayment tables and filter groups with HAVING", LAB_PRE, "Hands On",
     "Lab L1 (guided): live coding and paired practice", PUSH + "; write one business question the join answers", "3, 4", link(co1=S)),
    # Week 2
    (2, "Mon", M1, "Database vs data warehouse; ETL; star and snowflake schemas; OLAP operations (roll-up, drill-down, slice, dice, pivot)",
     "Distinguish a database from a data warehouse and explain ETL, schemas and OLAP operations",
     "Flipped video 2; Ponniah (2010), dimensional modelling chapter", "Lecture",
     "Lecture with a retail-chain warehouse case and PPT", "Draw a star schema for a retail sales case", "1, 2, ESE", link(co1=S)),
    (2, "Tue", M1, "Lab L1: Excel pivot OLAP on district retail sales; a small ETL script in Python",
     "Perform roll-up, drill-down, slice and dice with an Excel pivot and run an ETL step", "Download the lab dataset",
     "Hands On", "Lab L1 (guided)", PUSH + "; note one insight from the pivot", "3, 4", link(co1=S, co2=W)),
    (2, "Wed", M2, "What data mining is; data-driven decision making in economics; history of data mining in economics; KDD and CRISP-DM",
     "Explain the KDD process and the six CRISP-DM phases using an economic case",
     "Flipped video 3; Han, Pei and Tong (2022), chapter 1", "Lecture",
     "Lecture with a credit-scoring case, PPT and class discussion", "Map one news story on data use in economics to CRISP-DM",
     "1, 2, ESE", link(co2=S, co6=W)),
    # Week 3
    (3, "Mon", M2, "Data cleaning: missing values, outliers, units, feature engineering",
     "Choose suitable treatments for missing values and outliers and create new features",
     "Flipped video 4; McKinney (2022), chapter 7", "Lecture", "Lecture with a household-survey example and PPT",
     "List 3 data-quality problems in a dataset of your choice", "1, 2, ESE", link(co2=S)),
    (3, "Tue", M2, "Quiz 1 (Module 1); Lab L1: clean a messy household-survey extract in pandas",
     "Clean a messy survey extract in pandas and document each step", "Revise Module 1 for Quiz 1", "Hands On",
     "Quiz 1 (10 minutes), then Lab L1 (guided)", PUSH + " with a cleaning log", "2, 3, 4", link(co1=M, co2=S)),
    (3, "Wed", PJ, "Studio P1 - Business understanding: form teams of 3-4, choose a track, write the decision statement and CRISP-DM page, SQL extract (Milestone M1)",
     "Frame a business or policy decision and extract the project data with SQL", "Read the four project track briefs",
     "Project", "Team studio; faculty mentors each team", "Submit M1 to the team GitHub repository", "6",
     link(co1=S, co2=M, co6=M)),
    # Week 4
    (4, "Mon", M2, "Exploratory data analysis; dashboards and data storytelling in Power BI",
     "Choose suitable charts to explore economic data and design a one-page dashboard for a decision",
     "Flipped video 5; Knaflic (2015), chapters 1-2", "Lecture", "Lecture with PPT and a dashboard critique activity",
     "Critique one public dashboard in 5 lines; choose a seminar topic", "1, 2, 5, ESE", link(co2=S, co6=M)),
    (4, "Tue", M2, "Lab L1: EDA on NFHS-5 district data; one-page Power BI dashboard",
     "Produce 5 EDA charts and publish a one-page Power BI dashboard", "Install Power BI Desktop", "Hands On",
     "Lab L1 (guided)", PUSH + "; write 3 findings", "3, 4", link(co2=S, co6=W)),
    (4, "Wed", PJ, "Studio P2 - Data preparation: clean the project data and log every change",
     "Clean the project dataset and record every transformation", "Read the M1 feedback", "Project", "Team studio",
     "Commit the cleaning log and clean dataset", "6", link(co2=S)),
    # Week 5
    (5, "Mon", M3, "The prediction task; prediction vs causal inference; linear regression as a prediction model; train/test split",
     "Distinguish prediction from causal inference and evaluate a linear model on a test set",
     "Flipped video 6; ISLP chapters 2-3; Mullainathan and Spiess (2017)", "Lecture",
     "Lecture with PPT and an econometrics-vs-machine-learning discussion",
     "Write one question in economics that needs a cause and one that needs a prediction", "1, 2, ESE", link(co3=S)),
    (5, "Tue", M3, "Lab L1: fit linear regression and a decision tree to the same data and compare",
     "Fit and compare a linear regression and a decision tree on held-out data", "Revise reading OLS output", "Hands On",
     "Lab L1 (guided)", PUSH, "3, 4", link(co3=S)),
    (5, "Wed", PJ, "Studio P3 - Data understanding and story: project EDA notebook and published dashboard (Milestone M2)",
     "Explore the project data and publish a dashboard that answers the team's decision", "Finish the cleaning log",
     "Project", "Team studio with dashboard peer review", "Submit M2", "6", link(co2=S, co6=M)),
    # Week 6
    (6, "Mon", M3, "Naive Bayes, Bayesian networks and k-nearest neighbour",
     "Explain how Naive Bayes and kNN classify and why scaling matters",
     "Flipped video 7; Han, Pei and Tong (2022), classification chapter", "Lecture",
     "Lecture with PPT and a worked Bayes example on loan defaults", "Hand-compute one Naive Bayes posterior", "1, 2, ESE", link(co3=S)),
    (6, "Tue", M3, "Quiz 2 (Module 2); Lab L2: Naive Bayes and kNN on German Credit, varying k and scaling",
     "Complete a fill-the-gaps notebook for Naive Bayes and kNN and compare results", "Revise Module 2 for Quiz 2",
     "Hands On", "Quiz 2 (10 minutes), then Lab L2 (fill the gaps)", PUSH, "2, 3, 4", link(co2=M, co3=S)),
    (6, "Wed", M3, "Logistic regression and credit scorecards",
     "Interpret logistic regression coefficients as odds and explain how a scorecard assigns points",
     "Flipped video 8; ISLP chapter 4", "Lecture", "Lecture with a bank scorecard case and PPT",
     "Convert one coefficient into an odds ratio", "1, 2, ESE", link(co3=S, co4=W)),
    # Week 7
    (7, "Mon", M3, "Decision trees; random forests; gradient boosting (XGBoost); bankruptcy prediction case",
     "Explain how trees split and how bagging and boosting improve them", "Flipped video 9; ISLP chapter 8",
     "Lecture", "Lecture with a bankruptcy case and PPT", "Sketch a 3-level tree for a credit decision", "1, 2, ESE", link(co3=S)),
    (7, "Tue", M3, "Lab L2: build a scorecard from a logistic model; choose a tree depth on Polish Companies data",
     "Build a points-based scorecard and choose a tree depth with evidence", LAB_PRE, "Hands On", "Lab L2 (fill the gaps)",
     PUSH + "; Lab test 1 this week (test slot)", "3, 4", link(co3=S, co4=W)),
    (7, "Wed", M3, "Lab L2: random forest vs XGBoost; tune two settings each",
     "Train and tune random forest and XGBoost models and compare them fairly", LAB_PRE, "Hands On",
     "Lab L2 (fill the gaps)", PUSH, "3, 4", link(co3=S)),
    # Week 8
    (8, "Mon", M3, "Experiments: train/validation/test split, cross-validation, data leakage",
     "Design a fair model comparison with cross-validation and spot data leakage", "Flipped video 10; ISLP chapter 5",
     "Lecture", "Lecture with a lending leakage case and PPT", "Write 2 leakage risks in your project", "1, 2, ESE",
     link(co3=S, co4=M)),
    (8, "Tue", M3, "Lab L2: find and fix a planted leak; rerun with 5-fold cross-validation",
     "Detect a leak and rerun models with 5-fold cross-validation", LAB_PRE, "Hands On", "Lab L2 (fill the gaps)",
     PUSH, "3, 4", link(co3=S, co4=M)),
    (8, "Wed", PJ, "Studio P4 - Modelling: baseline plus two stronger models, cross-validated results table (Milestone M3); peer rating 1",
     "Build and compare a baseline and two stronger models on the project data", "Finish M2 corrections", "Project",
     "Team studio", "Submit M3 and peer rating; attend guest lecture 1 (outside contact hours)", "6", link(co3=S, co4=M)),
    # Week 9
    (9, "Mon", M4, "Confusion matrix; accuracy, precision, recall, F1; cost of errors; ROC, AUC, Gini, KS",
     "Calculate classification metrics and choose a metric from the cost of errors",
     "Flipped video 11; Provost and Fawcett (2013), chapters 7-8", "Lecture",
     "Lecture with a rupee cost-of-errors case and PPT", "Submit the seminar (recorded talk and 1-page note)", "1, 2, 5, ESE",
     link(co4=S, co3=M)),
    (9, "Tue", M4, "Lab L2: put rupee costs on each cell; compute AUC, Gini and KS",
     "Choose the cheapest threshold and compute AUC, Gini and KS", LAB_PRE, "Hands On", "Lab L2 (fill the gaps)",
     PUSH, "3, 4", link(co4=S)),
    (9, "Wed", M4, "Imbalanced classes and SMOTE; feature importance and SHAP",
     "Explain why accuracy misleads on imbalanced data and how SHAP explains a single prediction",
     "Flipped video 12; Lundberg and Lee (2017) summary", "Lecture", "Lecture with a rejected-applicant case and PPT",
     "Write a 3-sentence explanation of a loan rejection for the customer", "1, 2, ESE", link(co4=S, co6=M)),
    # Week 10
    (10, "Mon", M5, "Clustering: k-means and hierarchical; elbow, silhouette, dendrograms",
     "Explain how k-means and hierarchical clustering group units and choose the number of clusters",
     "Flipped video 13; ISLP chapter 12", "Lecture", "Lecture with a state-development case and PPT",
     "Revise Modules 1-4 for unit test 1", "1, 2, ESE", link(co5=S)),
    (10, "Tue", M4, "Lab L2: class weights vs SMOTE; feature importance and SHAP plots for one rejected applicant",
     "Compare rebalancing methods and produce SHAP plots for one applicant", LAB_PRE, "Hands On", "Lab L2 (fill the gaps)",
     PUSH + "; unit test 1 this week (test slot)", "3, 4", link(co4=S)),
    (10, "Wed", M5, "Lab L2: cluster NFHS-5 districts and defend the number of clusters",
     "Cluster districts and justify the number of clusters with elbow and silhouette", LAB_PRE, "Hands On",
     "Lab L2 (fill the gaps)", PUSH, "3, 4", link(co5=S)),
    # Week 11
    (11, "Mon", M5, "RFM customer segmentation; market basket analysis with Apriori (support, confidence, lift)",
     "Compute RFM scores and interpret support, confidence and lift",
     "Flipped video 14; Tan et al. (2019), association analysis chapter", "Lecture", "Lecture with a retail case and PPT",
     "Find one association rule in your own shopping", "1, 2, ESE", link(co5=S)),
    (11, "Tue", M5, "Quiz 3 (Modules 3-4); Lab L3: segment Online Retail II customers and find 3 useful rules",
     "Segment customers independently and report three useful association rules", "Revise Modules 3-4 for Quiz 3",
     "Hands On", "Quiz 3 (10 minutes), then Lab L3 (challenge brief, no starter code)", PUSH, "2, 3, 4",
     link(co3=M, co4=M, co5=S)),
    (11, "Wed", PJ, "Studio P5 - Evaluation: cost-based threshold, AUC/Gini/KS and SHAP on the project model (Milestone M4)",
     "Evaluate and explain the project model with a cost-based threshold and SHAP", "Finish M3 corrections", "Project",
     "Team studio", "Submit M4", "6", link(co4=S, co6=M)),
    # Week 12
    (12, "Mon", M6, "Time series: trend, seasonality, stationarity; moving averages; exponential smoothing",
     "Decompose an economic series and forecast it with moving averages and exponential smoothing",
     "Flipped video 15; Hyndman and Athanasopoulos (2021), chapters 2-3 and 8", "Lecture",
     "Lecture with an RBI inflation case and PPT", "Plot one Indian economic series and describe its trend and seasonality",
     "1, 2, ESE", link(co5=S)),
    (12, "Tue", M6, "Lab L3: decompose RBI CPI inflation and forecast 12 months",
     "Decompose CPI inflation and produce a 12-month forecast independently", LAB_PRE, "Hands On",
     "Lab L3 (challenge brief)", PUSH + "; Lab test 2 this week (test slot)", "3, 4", link(co5=S)),
    (12, "Wed", PJ, "Studio P6 - Segmentation: cluster the project's units, name each segment, one action each (Milestone M5)",
     "Segment the project's units and propose one action per segment", "Finish M4 corrections", "Project", "Team studio",
     "Submit M5", "6", link(co5=S, co6=M)),
    # Week 13
    (13, "Mon", M6, "Introduction to ARIMA; forecast accuracy (MAE, RMSE, MAPE, MASE); machine-learning forecasting with lag features",
     "Fit an ARIMA model, compare forecasts with accuracy measures and build lag features",
     "Flipped video 16; Hyndman and Athanasopoulos (2021), chapters 5 and 9", "Lecture",
     "Lecture with a demand-forecasting case and PPT", "Explain in 3 lines when MAPE misleads", "1, 2, ESE", link(co5=S)),
    (13, "Tue", M6, "Lab L3: demand forecast for Online Retail II and an IIP forecast; beat Holt-Winters with ARIMA or XGBoost",
     "Beat a Holt-Winters benchmark on a holdout using ARIMA or XGBoost", LAB_PRE, "Hands On", "Lab L3 (challenge brief)",
     PUSH, "3, 4", link(co5=S)),
    (13, "Wed", PJ, "Studio P7 - Forecasting: forecast a series linked to the project against a naive forecast (Milestone M6)",
     "Forecast a project series and compare it with a naive forecast on a holdout", "Choose the project series",
     "Project", "Team studio", "Submit M6", "6", link(co5=S)),
    # Week 14
    (14, "Mon", M7, "Ethics in economic data analysis; GDPR, CCPA and India's DPDP Act 2023; consent and purpose limitation",
     "Identify personal data and explain obligations under the DPDP Act, GDPR and CCPA",
     "Flipped video 17; summary of the DPDP Act 2023", "Lecture", "Lecture with a digital-lending case and PPT",
     "Revise Modules 5-6 for unit test 2", "1, 2, 5, ESE", link(co6=S)),
    (14, "Tue", M7, "Lab L3: find and mask the personal data in a loan file",
     "Detect and mask personal data while keeping the file usable for analysis", LAB_PRE, "Hands On",
     "Lab L3 (challenge brief)", PUSH + "; unit test 2 this week (test slot)", "3, 4", link(co6=S, co2=W)),
    (14, "Wed", PJ, "Studio P8 - Privacy: privacy checklist for the project data; update the dashboard",
     "Apply a privacy checklist to the project data and update the dashboard", "Read the privacy checklist", "Project",
     "Team studio", "Commit the privacy checklist; attend guest lecture 2 (outside contact hours)", "6", link(co6=S, co2=W)),
    # Week 15
    (15, "Mon", M7, "Sources of bias and discrimination (lending and hiring cases); fairness checks and mitigation; model documentation, governance and monitoring",
     "Measure bias across groups, suggest a mitigation and document a model with a model card",
     "Flipped video 18; Barocas, Hardt and Narayanan, Fairness and Machine Learning, chapter 1", "Lecture",
     "Lecture with a biased hiring-algorithm case and PPT", "Reflect on one fairness trade-off in 5 lines", "1, 2, 5, ESE",
     link(co6=S, co4=M)),
    (15, "Tue", M7, "Lab L3: measure the approval gap by age in German Credit, try one fix, write a model card",
     "Audit a credit model for age bias, try one fix and write a model card independently", LAB_PRE, "Hands On",
     "Lab L3 (challenge brief)", PUSH, "3, 4", link(co6=S, co4=M)),
    (15, "Wed", PJ, "Studio P9 - Deployment and review: bias audit, model card, draft memo, pitch rehearsal (Milestone M7); peer rating 2",
     "Release the project model responsibly and rehearse the pitch for a non-technical panel", "Finish M5-M6 corrections",
     "Project", "Team studio with a mock panel", "Submit M7 and peer rating; final memo and pitch in the exam-preparation week",
     "6", link(co6=S, co4=M)),
]
assert len(SESSIONS) == 45

# Assessment plan: (task, marks, description, elements/rubric, bloom, weight, links CO1..CO6)
ASSESSMENTS = [
    ("Assessment 1", 40, "Unit tests (2): unit test 1 in week 10 (Modules 1-4, 20 marks); unit test 2 in week 14 (Modules 5-6, 20 marks); in university test slots",
     "Short answers and questions that ask students to interpret model output; marked on a model answer scheme", "2, 3, 4, 5", 0.10,
     [M, M, S, S, S, N]),
    ("Assessment 2", 30, "Quizzes (3): weeks 3, 6 and 11, first 10 minutes of the Tuesday lab; the week-1 diagnostic quiz is ungraded",
     "Multiple-choice and short items on the previous module", "1, 2", 0.05, [S, S, M, M, N, N]),
    ("Assessment 3", 40, "Practical lab tests (2): week 7 (L1 skills) and week 12 (L2 skills); 45 minutes, open notebook, unseen dataset; in test slots",
     "Code that runs and gives correct output (50%), justified choices (30%), interpretation in economic terms (20%)", "3, 5", 0.05,
     [S, S, S, S, N, N]),
    ("Assessment 4", 30, "Lab portfolio on GitHub: all 18 lab notebooks, checked in weeks 5, 10 and 15",
     "Each notebook complete and running, with a 3-line interpretation of the result", "3, 4", 0.05, [M, M, M, M, M, M]),
    ("Assessment 5", 20, "Seminar: an industry case of data mining in economics; pairs; 5-minute recorded talk and 1-page note; topics in week 4, due week 9",
     "Case analysis (10), ethics and privacy (5), communication (5)", "4, 5, 6", 0.05, [N, N, W, N, W, S]),
    ("Assessment 6", 70, "Course project in teams of 3-4: milestones M1-M7 (35 marks) and final review with a 2-page memo and 10-minute pitch (35 marks); peer rating can move individual marks by up to 20%",
     "Milestones on a 3-point scale; final review on a 7-criterion rubric (framing, pipeline, modelling, explanation, forecast, ethics, memo and pitch)",
     "3, 4, 5, 6", 0.20, [S, S, S, S, S, S]),
    ("End Sem", 100, "End-semester examination: Section A 10 x 2 marks, Section B 6 x 8 marks, Section C 2 x 16 marks (case questions with model output)",
     "University model answer scheme", "1, 2, 3, 4, 5, 6", 0.50, [S, S, S, S, S, S]),
]

# OBE question papers: (question text, marks, CO, BL)
CA_QP = {
    "CA1_QP": [
        ("Name of the Component: Unit tests. Unit test 1, Section A: databases, SQL, warehouses and OLAP (Module 1)", 5, "CO1", "L2"),
        ("Unit test 1, Section B: data mining process, cleaning and EDA (Module 2)", 5, "CO2", "L2"),
        ("Unit test 1, Section C: classification methods; prediction vs causation (Module 3)", 5, "CO3", "L4"),
        ("Unit test 1, Section D: evaluation metrics and explainability (Module 4)", 5, "CO4", "L5"),
        ("Unit test 2, Section A: clustering, RFM and association rules (Module 5)", 10, "CO5", "L3"),
        ("Unit test 2, Section B: time-series forecasting and accuracy (Module 6)", 10, "CO5", "L4"),
    ],
    "CA2_QP": [
        ("Name of the Component: Quizzes. Quiz 1 (week 3): Module 1", 10, "CO1", "L1"),
        ("Quiz 2 (week 6): Module 2", 10, "CO2", "L2"),
        ("Quiz 3 (week 11): Module 3", 5, "CO3", "L2"),
        ("Quiz 3 (week 11): Module 4", 5, "CO4", "L2"),
    ],
    "CA3_QP": [
        ("Name of the Component: Practical lab tests. Lab test 1 (week 7), Task A: SQL extraction and aggregation", 10, "CO1", "L3"),
        ("Lab test 1, Task B: cleaning and EDA in pandas", 10, "CO2", "L3"),
        ("Lab test 2 (week 12), Task A: build and tune a classifier", 10, "CO3", "L3"),
        ("Lab test 2, Task B: cost-based threshold, AUC/Gini/KS and SHAP", 10, "CO4", "L5"),
    ],
    "CA4_QP": [
        ("Name of the Component: Lab portfolio on GitHub. L1 labs, Module 1 (weeks 1-2)", 5, "CO1", "L3"),
        ("L1 labs, Module 2 (weeks 3-4)", 5, "CO2", "L3"),
        ("L1-L2 labs, Module 3 (weeks 5-8)", 5, "CO3", "L3"),
        ("L2 labs, Module 4 (weeks 9-10)", 5, "CO4", "L4"),
        ("L2-L3 labs, Modules 5-6 (weeks 10-13)", 5, "CO5", "L4"),
        ("L3 labs, Module 7 (weeks 14-15)", 5, "CO6", "L5"),
    ],
    "CA5_QP": [
        ("Name of the Component: Seminar (industry case of data mining in economics). Case analysis: economic problem, data and technique", 10, "CO6", "L4"),
        ("Seminar: ethics, privacy and bias in the case", 5, "CO6", "L5"),
        ("Seminar: communication (5-minute recorded talk and 1-page note)", 5, "CO6", "L6"),
    ],
    "CA6_QP": [
        ("Name of the Component: Course project. M1 Business understanding and SQL extract (P1)", 5, "CO1", "L3"),
        ("M2 Data story: cleaning log, EDA notebook, dashboard (P3)", 5, "CO2", "L3"),
        ("M3 First models: baseline plus two stronger models (P4)", 5, "CO3", "L4"),
        ("M4 Trusted model: cost-based threshold, metrics, SHAP (P5)", 5, "CO4", "L5"),
        ("M5 Segmentation (P6)", 5, "CO5", "L4"),
        ("M6 Forecast against a naive benchmark (P7)", 5, "CO5", "L4"),
        ("M7 Responsible release: privacy, bias audit, model card (P9)", 5, "CO6", "L5"),
        ("Final review: problem framing and reproducible pipeline", 10, "CO2", "L4"),
        ("Final review: modelling and evaluation", 10, "CO4", "L5"),
        ("Final review: 2-page memo and 10-minute pitch", 15, "CO6", "L6"),
    ],
}

ESE_QP = [
    ("Section A: define a data warehouse and one OLAP operation", 2, "CO1", "L1"),
    ("Section A: write a SQL query using GROUP BY and HAVING", 2, "CO1", "L3"),
    ("Section A: name the six CRISP-DM phases", 2, "CO2", "L1"),
    ("Section A: choose a treatment for missing values", 2, "CO2", "L2"),
    ("Section A: prediction vs causal inference", 2, "CO3", "L2"),
    ("Section A: how Naive Bayes or kNN classifies", 2, "CO3", "L2"),
    ("Section A: precision vs recall", 2, "CO4", "L2"),
    ("Section A: Gini and KS in credit risk", 2, "CO4", "L2"),
    ("Section A: support, confidence and lift", 2, "CO5", "L2"),
    ("Section A: personal data and consent under the DPDP Act 2023", 2, "CO6", "L1"),
    ("Section B: design a star schema and explain roll-up and drill-down for a case", 8, "CO1", "L3"),
    ("Section B: plan the cleaning and EDA of an economic dataset", 8, "CO2", "L3"),
    ("Section B: compare logistic regression, a tree and a random forest for a credit problem", 8, "CO3", "L4"),
    ("Section B: segment customers or regions with clustering or RFM", 8, "CO5", "L4"),
    ("Section B: choose and evaluate a forecasting model (MAE, RMSE, MASE)", 8, "CO5", "L4"),
    ("Section B: sources of bias and one fairness check", 8, "CO6", "L5"),
    ("Section C (case): interpret a confusion matrix, ROC/Gini/KS and SHAP output and recommend a threshold", 16, "CO4", "L5"),
    ("Section C (case): responsible-deployment memo for a lending model (privacy, bias, model card)", 16, "CO6", "L6"),
]
assert sum(q[1] for q in ESE_QP) == 100
