# Studio P3 report: a worked Milestone M2 for Track A (German Credit), with notes for Tracks B, C and D

Week 5 · Wednesday · Studio P3 worked example · every number below comes from a real run

## 1. How to use this report

This is a complete M2 for **Track A, credit risk**, built with `code/track_a_m2_eda_dashboard.py` on the UCI Statlog German Credit data (Hofmann 1994, CC BY 4.0). It shows what each part of the M2 checklist looks like when it is done well: the EDA steps with code and real output, the charts, the one-page dashboard and three findings written for a bank manager. Section 4 gives short notes, with real numbers from `code/tracks_bcd_m2_snapshot.py`, for the other three tracks.

Do not copy the wording. Your decision, your data and your findings are different; use this as a standard to aim at.

**The M1 decision this M2 supports.** A bank's retail-credit committee must decide which personal-loan applicants to approve, knowing that approving a borrower who later defaults costs about five times as much as turning away a good borrower (the cost matrix in `german.doc`).

## 2. The EDA notebook, step by step

### 2.1 Data and coverage

{{CODE:A:1}}

{{OUT:A:1}}

<!--EXPLAIN A:1-->
One row is one **past loan applicant** of one German bank: 1,000 rows, 20 attributes and the class. The codes (A11, A43, ...) are replaced by their meanings from `german.doc`; `bad` = 1 marks a loan that went bad. **Coverage:** the data are from 1994, amounts are in Deutsche Mark, and the applicants are people **the bank approved** (only approved loans can turn out good or bad). That last point matters for every finding below.
<!--/EXPLAIN-->

### 2.2 Quality and the target

{{CODE:A:2}}

{{OUT:A:2}}

<!--EXPLAIN A:2-->
No missing cells and no duplicate rows: this file needed almost no cleaning in P2, apart from decoding. The target: 700 good and 300 bad, a **default rate of 30%**. That is the base rate every later comparison is measured against, and the accuracy of the lazy rule "approve everyone" (70%) that any model in M3 must beat on cost. The median loan is 2,320 DM over 18 months; amounts are right-skewed (mean 3,271 DM, maximum 18,424 DM).
<!--/EXPLAIN-->

### 2.3 Good and bad applicants compared

{{CODE:A:3}}

{{OUT:A:3}}

<!--EXPLAIN A:3-->
Bad loans were longer (median 24 against 18 months) and somewhat larger (2,574.5 against 2,244 DM), and bad borrowers were a little younger (31 against 34). Medians are used because duration and amount are skewed.
<!--/EXPLAIN-->

### 2.4 Default rate by category, with n and a 95% interval

{{CODE:A:4}}

{{OUT:A:4}}

The other tables saved by this step:

{{CSV:A:trackA_rate_by_savings.csv:0}}

{{CSV:A:trackA_rate_by_age_band.csv:0}}

{{CSV:A:trackA_rate_by_purpose.csv:0}}

<!--EXPLAIN A:4-->
Every rate comes with its n and a 95% interval. The checking-account pattern is strong and precise: 49.3% default for a negative balance (n = 274) against 11.7% for applicants with no checking account (n = 394), and the intervals do not overlap. Default rises with loan duration, from 21.2% for loans up to a year to 51.7% for 37–72 months. Credit history looks **backwards**: applicants with a "critical account" defaulted least (17.1%), and those whose credits were all paid duly defaulted most (62.5% and 57.1%), but these last two groups are small (40 and 49) with wide intervals. Purposes with fewer than 25 applicants (retraining, n = 9; others, 12; domestic appliances, 12; repairs, 22) have intervals so wide that they say almost nothing; the simple interval formula is also unreliable at such small n.
<!--/EXPLAIN-->

### 2.5 Which columns separate good from bad most?

{{CODE:A:5}}

{{OUT:A:5}}

<!--EXPLAIN A:5-->
A quick screen: the gap between the highest and lowest default rate across a column's categories. Credit history and checking status separate most, then purpose and duration. This is a **descriptive ranking**: the purpose gap is inflated by tiny groups, and none of it says which column would matter in a model that uses all of them together (that is M3).
<!--/EXPLAIN-->

### 2.6 EDA charts

{{CODE:A:6}}

{{OUT:A:6}}

![](outputs/trackA_default_rates.png)

![](outputs/trackA_distributions.png)

<!--EXPLAIN A:6-->
The bar charts put the four strongest patterns side by side on the same 0–80% scale, with the 30% overall rate as a dashed line and n in every label. The histograms compare good and bad applicants: bad loans are spread towards longer durations; amounts overlap a lot; the youngest applicants include more bad loans.
<!--/EXPLAIN-->

### 2.7 The one-page dashboard

{{CODE:A:7}}

{{OUT:A:7}}

![](outputs/trackA_dashboard.png)

<!--EXPLAIN A:7-->
The dashboard follows the guide's layout: a **message title** ("Who defaults?"), a subtitle that warns "associations, not causes", four number tiles, four numbered charts that each answer one question, and a source line. Everything is drawn by code, so it updates if the data change. One page in A4 landscape: it prints, goes into the report as it is, and needs no software beyond matplotlib.
<!--/EXPLAIN-->

### 2.8 The numbers behind the findings, and a two-way check

{{CODE:A:8}}

{{OUT:A:8}}

<!--EXPLAIN A:8-->
Duration and amount are correlated (0.62): longer loans are usually bigger. The two-way table checks whether the duration pattern is really an amount pattern. Among loans up to 24 months, default is about the same for small and large amounts (26.5% and 24.4%); among loans over 24 months it is much higher in both columns (64.7% and 42.7%). So duration goes with default even at similar amounts. But the "long and small" cell has only **17 applicants**, so its 64.7% is very uncertain.
<!--/EXPLAIN-->

## 3. Three findings for the credit committee

**Finding 1: the checking account is the clearest warning sign in past data.** Applicants with a negative checking balance defaulted on 49% of their loans (135 of 274), against 30% overall and 12% for applicants with no checking account at this bank (46 of 394). *So what:* the balance is cheap to observe at application, so it belongs in any screening rule or model in M3. *Caveat:* this is an association. A negative balance may signal money trouble, or simply a type of customer; it does not show that the balance itself causes default, and "no checking account" applicants may differ in ways the file does not record.

**Finding 2: longer loans went bad more often, also at similar loan amounts.** Default was 21% for loans of up to 12 months (n = 359) and 52% for loans of 37–72 months (n = 87). Duration and amount move together (correlation 0.62), but among loans over 24 months default was high both for amounts above the median (43% of 213) and at or below it (65%, though only 17 applicants). *So what:* the committee should look at duration and amount together rather than amount alone. *Caveat:* we cannot say that shortening a loan would lower its risk; borrowers who ask for long loans may already be different.

**Finding 3: credit history behaves "backwards", which tells us about the data, not about borrowers.** Applicants with a "critical account / credits elsewhere" defaulted least (17%, n = 293), while those with no credits or all credits paid duly defaulted most (63% of 40 and 57% of 49). The most likely reason is **selection**: these are applicants the bank approved, so a "critical" history probably passed only with other strong signs, while a clean-looking history let weaker applicants through. *So what:* do not build a rule that rewards a critical history; treat this column with care in M3 and ask the bank how past approvals were made. *Caveat:* the two "paid duly" groups are small, and the selection story is a hypothesis we cannot test with this file.

**Ethics note for M3.** `personal_status_sex` mixes marital status and sex, and `foreign_worker` marks a protected group. They are described in the EDA, but whether a lending model may use them is a fairness and legal question for Weeks 14 and 15, not a modelling choice.

**What the data cannot tell us.** (1) Rejected applicants are missing, so every rate is a rate among approved loans. (2) One bank in Germany in 1994: conditions in Indian retail lending today differ. (3) No dates, so no way to see how risk changes over time. (4) All findings are associations.

## 4. Model notes for the other tracks

### 4.1 Track B · retail (UCI Online Retail II)

{{CODE:BCD:1}}

{{OUT:BCD:1}}

**Dashboard tiles.** Customers with an ID (4,338), the share who bought only once (34.4%), the share of revenue from the top 10% of customers (61.3%), and monthly revenue. **Charts.** Monthly revenue and active customers (the build-up to November is the story); revenue by customer decile; top countries. **Watch out.** These numbers use sales lines with a customer ID only (cancellations, zero prices and lines without an ID removed); say so on the page. December 2011 stops on the 9th, so its low figure is a partial month, not a collapse. A finding like "the top 10% of customers bring 61% of revenue" is descriptive; it does not say that targeting them would raise sales.

### 4.2 Track C · district development (NFHS-5)

{{CODE:BCD:2}}

{{OUT:BCD:2}}

**Dashboard tiles.** Districts (341, Phase 1 only), median stunting, the range, the number of states and UTs (21). **Charts.** Distribution of stunting; stunting by state; stunting by quartile of women's schooling (above: from 40.4% in the lowest quartile to 28.5% in the highest); a top-20 table of districts. **Watch out.** Say "Phase 1 districts" on every chart, never "India". The schooling gradient is an association across districts: richer districts have both more schooled women and better-fed children. Do not move from districts to individuals (the **ecological fallacy**): a district pattern does not say that a particular schooled mother's child is less likely to be stunted. Tuesday's lab is a ready-made start for Track C's M3.

### 4.3 Track D · firm distress (UCI Polish Companies Bankruptcy)

{{CODE:BCD:3}}

{{OUT:BCD:3}}

**Dashboard tiles.** Firm-years (43,405 across the five files), the bankruptcy share (3.9% to 6.9% by file), and the medians of two ratios by outcome. **Charts.** Bankruptcy share by file; box plots of a few ratios by outcome on a clipped or log scale (the ratios have extreme values); missing values by ratio. **Watch out.** The files differ in forecasting horizon: `1year` holds ratios from the first year of the forecasting period with the bankruptcy status after five years, while `5year` has the shortest horizon. Keep a column that records the file. Bankrupt firms had a median return on assets of 0.003 against 0.053 for the others, and higher leverage (0.669 against 0.462): useful warning signs, not causes, and with a target this rare, accuracy will be a misleading measure in M3.

## 5. Sources

- Hofmann, H. (1994). Statlog (German Credit Data) [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/144. CC BY 4.0.
- Chen, D. (2019). Online Retail II [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/502. CC BY 4.0.
- Tomczak, S. (2016). Polish Companies Bankruptcy [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/365. CC BY 4.0.
- International Institute for Population Sciences (IIPS) and ICF (2021). National Family Health Survey (NFHS-5), 2019–21: District Fact Sheets. Compiled by P. Vardhan, https://github.com/pratapvardhan/NFHS-5, CC BY 4.0. Phase 1 districts only.
