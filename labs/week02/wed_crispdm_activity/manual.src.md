# In-class activity: the data mining process

Week 2 · Wednesday · 60-minute theory session with an in-class activity · Module 2 begins · CO2

## Aim

Understand what data mining is, why economists once used the phrase as an insult, and how a data mining project runs from the first question to deployment, using the **CRISP-DM** process on a real credit-scoring case.

This sheet goes with Wednesday's stations on the week's website. Work in pairs. A pen is enough; the Python steps at the end are optional homework.

## Learning outcomes

By the end of the session you can:

1. Define data mining and knowledge discovery in databases (KDD), and name five data mining tasks with an economics example of each.
2. Explain the two meanings of "data mining": the econometrician's specification search, and the discipline that tests patterns on fresh data.
3. Calculate the chance of a false "discovery" when k variables are tried at the 5% level.
4. List KDD's five steps and CRISP-DM's six phases, and map one onto the other.
5. Place the tasks of a real project into the right CRISP-DM phase, and say what goes wrong if a phase is skipped.

## Tools (optional, for the homework steps)

Python 3 with pandas, scipy and matplotlib: install **Anaconda** (anaconda.com), or `pip install pandas scipy matplotlib`. The data file `data/german.data` is the Statlog (German Credit Data) set by Hans Hofmann (1994), from the UCI Machine Learning Repository, licence CC BY 4.0.

## Background recap

- **Data mining**: finding useful patterns in large data. Main tasks: classification, regression (prediction), clustering, association rules, anomaly detection.
- **KDD** (Fayyad, Piatetsky-Shapiro and Smyth, 1996): "the nontrivial process of identifying valid, novel, potentially useful, and ultimately understandable patterns in data". Five steps: selection, preprocessing, transformation, data mining, interpretation/evaluation. Data mining is one step of KDD.
- **CRISP-DM** (version 1.0, 2000): six phases, arranged as a cycle: business understanding, data understanding, data preparation, modelling, evaluation, deployment.
- **Specification search**: trying many variables or models and reporting the best. Lovell (1983) showed that this makes reported significance levels misleading. If you try k unrelated variables, each at the 5% level, the chance that at least one looks significant is **1 − 0.95^k**.

## Task 1. Searching noise (Station 3, 6 minutes)

A researcher has 50 districts. The outcome y and every candidate variable are pure random noise. She tries k variables, one at a time, and reports the one with the smallest p-value.

1. Before the simulator runs, **predict**: out of 100 such researchers, how many will "find" a variable with p < 0.05?

| Variables tried, k | Your prediction (out of 100) | 1 − 0.95^k (calculate) | Simulator result |
| --- | --- | --- | --- |
| 1 | | | |
| 5 | | | |
| 10 | | | |
| 20 | | | |
| 50 | | | |

2. Write one sentence: why is a p-value of 0.01 from the best of 20 tries weaker evidence than a p-value of 0.01 from one planned test?
3. Name two things a careful researcher can do instead of hiding the search.

## Task 2. Card sort (Station 5, 10 minutes)

These are tasks from a bank's credit-scoring project. Write the CRISP-DM phase of each card: **BU** business understanding, **DU** data understanding, **DP** data preparation, **M** modelling, **E** evaluation, **D** deployment. There are three cards for each phase.

| Card | Task | Phase |
| --- | --- | --- |
@@cards_blank@@

Hint: cards 12 and 13 both "check the model". Ask yourself whether the check is technical (is it a good model?) or about the business goal (does it solve the problem?).

## Task 3. KDD and CRISP-DM (Station 4, 4 minutes)

Fill the right-hand column: which CRISP-DM phase (or phases) does each KDD step belong to?

| KDD step (Fayyad et al., 1996) | CRISP-DM phase |
| --- | --- |
| 1. Selection | |
| 2. Preprocessing | |
| 3. Transformation | |
| 4. Data mining | |
| 5. Interpretation / evaluation | |

Which two CRISP-DM phases have no KDD step of their own? Why do they matter in a real organisation?

## Task 4. The credit-scoring case (Station 6, 9 minutes)

A bank wants a score to help decide which loan applications to approve. It has 1,000 past applicants from the German Credit data, each labelled good (repaid) or bad.

**4a. Data understanding.** The table counts applicants by the status of their checking (current) account. Calculate the bad-loan rate of each group, in per cent, to one decimal.

@@g2_blank@@

Which group is the riskiest? Is checking-account status a *cause* of default? Explain in one sentence.

**4b. Business understanding and evaluation.** The dataset's documentation gives a cost matrix: approving a bad applicant costs **5**, rejecting a good applicant costs **1**. Of the 1,000 applicants, 700 were good and 300 bad. Calculate the total cost of two naive rules:

| Rule | Bad loans approved | Good applicants rejected | Total cost |
| --- | --- | --- | --- |
| Approve everyone | | | |
| Reject everyone | | | |

The cheaper rule is clearly a bad policy for a bank. What is missing from the cost matrix?

**4c. The six phases.** For each phase write one thing the bank does and one thing that goes wrong if the phase is skipped.

| Phase | What the bank does | What goes wrong if skipped |
| --- | --- | --- |
| Business understanding | | |
| Data understanding | | |
| Data preparation | | |
| Modelling | | |
| Evaluation | | |
| Deployment | | |

**4d. Fairness.** Attribute 9 of the data combines personal status and sex, and attribute 20 records whether the applicant is a foreign worker. In which phase do you decide whether to use them, and what would you decide?

## Task 5. Exit reflection (Station 7)

1. In one sentence each: what did "data mining" mean to Lovell in 1983, and what does it mean to Fayyad and colleagues in 1996?
2. Mullainathan and Spiess (2017) say machine learning is about ŷ, not β̂ (beta-hat). Give one Indian economic question of each kind.
3. Which CRISP-DM phase do you expect to be hardest in your own semester project, and why?

## Optional homework: run the numbers yourself

From the folder `wed_crispdm_activity`, run the three scripts. They print the numbers behind Tasks 1, 2 and 4 and save tables and charts in `outputs/`.

```text
python code/step1_german_profile.py
python code/step2_spec_search.py
python code/step3_check_sort.py
```

Step 1, data understanding for the credit case:

{{SETUP:step1_german_profile.py}}

{{CODE:g1}}

{{CODE:g2}}

{{CODE:g3}}

{{CODE:g4}}

Step 2, the specification-search simulation:

{{SETUP:step2_spec_search.py}}

{{CODE:s1}}

{{CODE:s2}}

Step 3 checks a card sort. To check yours, make a file `data/my_sort.csv` with a header line `card,phase` and one line per card, for example `1,Business understanding`, using the phase names exactly as in this sheet (Modelling with two l's). Then run the script.

{{CODE:c1}}

{{CODE:c2}}
