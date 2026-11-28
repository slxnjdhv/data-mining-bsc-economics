# Studio P2 worked example: cleaning Online Retail II, with notes for Tracks A, C and D

Week 4 · Wednesday · Project Studio P2 · worked example · every output below is pasted from a real run

## 1. What this example contains

A complete data-preparation job for **Track B**, done on the real **UCI Online Retail II** data (Chen 2019, CC BY 4.0): the invoice lines of one UK online gift retailer from 1 December 2009 to 9 December 2011, in an Excel workbook with **two sheets**. Every step shows the code, the real output and what it means. Section 4 then gives short notes, with real counts, for Tracks A, C and D.

Summary of the run: the two sheets hold {{K:b_raw}} invoice lines. After six logged steps the **clean sales file** has {{K:b_sales}} lines ({{K:b_invoices}} invoices, GBP {{K:b_rev_sales}} million), and the **clean customer file** has {{K:b_cust_lines}} lines from {{K:b_customers}} customers. The {{K:b_s5}} cancellation lines are kept in their own file.

The decision this supports (from a Track B M1): *which customers should a retention campaign target before the Christmas season?* That decision needs clean **sales** (not returns) linked to **customers**.

## 2. Track B, step by step

### Set-up block

{{CODE:B:0}}

### Step 1. Load both sheets and stack them

{{CODE:B:1}}

{{OUT:B:1}}

<!--EXPLAIN B:1-->
The workbook has two sheets, "Year 2009-2010" with 525,461 lines and "Year 2010-2011" with 541,910, together {{K:b_raw}}. `sheet_name=None` reads every sheet into a dictionary, so neither year is forgotten; a common mistake is to read only the default first sheet and lose half the data. Reading the 45 MB workbook took about 1.5 minutes, so the first run saved a compressed CSV copy ({{K:b_cache_mb}} MB) in `outputs/cache/`; this run read that copy, which is why the first line says "Read the cached copy". Invoice and StockCode are read as **text**: invoice numbers such as "C489449" and stock codes such as "79323P" are labels, not numbers.
<!--/EXPLAIN-->

### Step 2. Profile the raw data

{{CODE:B:2}}

{{OUT:B:2}}

<!--EXPLAIN B:2-->
Count every problem **before** changing anything, so the log can be checked against these numbers. Of {{K:b_raw}} lines: {{K:b_dup}} are exact duplicates, {{K:b_c_raw}} belong to cancellations, {{K:b_negq_raw}} have a negative quantity, {{K:b_zero_raw}} have a price of zero, {{K:b_negp_raw}} have a negative price, and {{K:b_nocust_raw}} (23%) have no Customer ID. The raw net value, adding everything including returns and adjustments, is GBP {{K:b_rev_raw}} million. The categories overlap (most cancellations also have negative quantities), so the counts cannot simply be added.
<!--/EXPLAIN-->

### Step 3. The two sheets overlap

{{CODE:B:3}}

{{OUT:B:3}}

<!--EXPLAIN B:3-->
The first sheet runs to 9 December 2010, but the second starts on 1 December 2010. {{K:b_overlap_inv}} invoices from 1 to 9 December 2010, {{K:b_overlap_lines}} lines, are in **both** sheets. Stacking the sheets without checking would count the first nine days of December 2010, the busiest pre-Christmas weeks, twice: monthly revenue for December 2010 would be inflated.
<!--/EXPLAIN-->

### Step 4. Remove exact duplicate lines

{{CODE:B:4}}

{{OUT:B:4}}

<!--EXPLAIN B:4-->
`drop_duplicates(subset=cols)` compares all eight real columns and ignores the `sheet` label (otherwise the overlap lines would look different only because of the sheet name). It removes {{K:b_s4}} lines: the overlap plus lines that appear twice inside a sheet. Afterwards no invoice appears in both sheets. Is a repeated line ever genuine? A customer could buy the same item twice in one invoice at the same minute, but then the shop system adds the quantities in one line; identical lines in one invoice are almost certainly double entries.
<!--/EXPLAIN-->

### Step 5. Set cancellations aside

{{CODE:B:5}}

{{OUT:B:5}}

<!--EXPLAIN B:5-->
After de-duplication {{K:b_s5}} lines belong to cancellation invoices (numbers starting with "C"); all but one have a negative quantity. Together they are worth GBP −1.46 million. They are **returns**, not sales, so they leave the sales file, but they are not thrown away: `trackB_cancellations.csv.gz` keeps them, because a retention model may want each customer's return rate. Deleting them would lose that information; leaving them in would subtract returns from sales in unpredictable months.
<!--/EXPLAIN-->

### Step 6. Remaining non-positive quantities

{{CODE:B:6}}

{{OUT:B:6}}

<!--EXPLAIN B:6-->
{{K:b_s6}} lines have a zero or negative quantity but are not cancellations. All have price 0 and no customer, and their descriptions ("damaged", "missing", "check", "?", or blank) show they are **stock write-offs**, the warehouse correcting its inventory. They are not sales, so they are dropped.
<!--/EXPLAIN-->

### Step 7. Zero and negative prices

{{CODE:B:7}}

{{OUT:B:7}}

<!--EXPLAIN B:7-->
{{K:b_s7}} more lines go: price 0 (free items, unknown items, missing descriptions) and the five "Adjust bad debt" lines with negative prices (accounting entries of up to GBP −53,594, invoices starting with "A"). One bad-debt line with a positive price (A563185, GBP 11,062.06) was already offset; it has the stock code B and is removed in Step 8 as a non-product code. None of these are purchases by customers.
<!--/EXPLAIN-->

### Step 8. Codes that are not products

{{CODE:B:8}}

{{OUT:B:8}}

<!--EXPLAIN B:8-->
Real product codes start with a digit (85048, 79323P). The table lists codes that do not. Some are services or accounting entries: POST and DOT (postage), C2 (carriage), M (manual entries), BANK CHARGES, AMAZONFEE, ADJUST, test products and gift vouchers. Others are genuine products sold through the "dotcom" shop (DCGS codes, PADS), so they **stay**: the rule is a list of service codes, not "drop everything without a digit". The {{K:b_s8}} service lines are worth GBP 832,399; postage and manual entries are real money for the shop, but they say nothing about which products a customer likes.
<!--/EXPLAIN-->

### Step 9. Missing Customer ID

{{CODE:B:9}}

{{OUT:B:9}}

<!--EXPLAIN B:9-->
{{K:b_nocust_pct}}% of the remaining lines have no Customer ID but only 13.1% of revenue, and almost all are in the United Kingdom: they look like guest checkouts or orders without an account. There is no way to impute a customer, so the rule depends on the question. For **sales totals** they stay (dropping them would understate revenue by 13%); for **customer analysis** (the retention decision) they are dropped. So the job produces two files, and the log records both.
<!--/EXPLAIN-->

### Step 10. Types and features

{{CODE:B:10}}

{{OUT:B:10}}

<!--EXPLAIN B:10-->
Revenue = quantity × price is the feature every Track B question needs; `month` allows monthly totals. Customer ID becomes text (13085, not 13085.0) because it is a label. Country labels are left as they are but noted: "EIRE" is Ireland, "RSA" is South Africa, and "Unspecified" and "European Community" are not single countries. The customer table has {{K:b_customers}} customers; the median customer spent GBP 856 over two years but the mean is GBP 2,917, the usual right skew of customer spending (a log scale will help in M2).
<!--/EXPLAIN-->

### Step 11. Before and after, the log, charts and files

{{CODE:B:11}}

{{OUT:B:11}}

![](outputs/trackB_rows_by_step.png)

![](outputs/trackB_monthly_revenue_clean.png)

<!--EXPLAIN B:11-->
The log reconciles: {{K:b_raw}} − {{K:b_s4}} − {{K:b_s5}} − {{K:b_s6}} − {{K:b_s7}} − {{K:b_s8}} = {{K:b_sales}} sales lines, and {{K:b_sales}} − {{K:b_s9}} = {{K:b_cust_lines}} customer lines. The new column `value_removed_gbp` reconciles money as well as rows. Clean sales revenue (GBP {{K:b_rev_sales}} million) is **higher** than the raw net value (GBP {{K:b_rev_raw}} million) even though we removed lines, because the removed lines include cancellations worth GBP {{K:b_v5}} and bad-debt adjustments worth GBP {{K:b_v7}}, which outweigh the duplicates (GBP {{K:b_v4}}) and the service lines (GBP {{K:b_v8}}) that were also removed. Without de-duplication, sales would have been overstated by GBP {{K:b_v4}}. The monthly chart shows the November peaks before Christmas; December 2011 looks low only because the data end on 9 December. The clean sales file is {{K:b_sales_mb}} MB compressed, under the 20 MB limit.
<!--/EXPLAIN-->

### The cleaning log

{{CSV:B:trackB_cleaning_log.csv:0}}

### Before and after

{{CSV:B:trackB_before_after.csv:0}}

## 3. Track B: answers to the six report questions

1. **Problems and counts**: overlapping sheets ({{K:b_overlap_inv}} invoices, {{K:b_overlap_lines}} lines in each), {{K:b_dup}} exact duplicates in total, {{K:b_s5}} cancellation lines, {{K:b_s6}} stock write-offs, {{K:b_s7}} zero or negative prices, {{K:b_s8}} service lines, {{K:b_s9}} lines without a customer (after the other steps).
2. **Rules**: duplicates dropped because identical lines are double entries; cancellations set aside because they are returns; write-offs, zero prices and service codes dropped because they are not customer purchases; missing customers kept for revenue, dropped for customer analysis, because a customer cannot be imputed.
3. **Set aside**: cancellations, for return rates in modelling.
4. **What changed**: 1.07 million lines became 1.00 million sales lines and 0.78 million customer lines; revenue moved from a raw net GBP {{K:b_rev_raw}} million to GBP {{K:b_rev_sales}} million of clean sales; December 2010 is no longer double-counted.
5. **Remaining problems**: country labels (Unspecified, European Community); very large wholesale orders that may need a separate rule; products whose description changes over time.
6. **Rebuild**: yes. The script reads the workbook (or its cache) and rebuilds every file; the log and the before-after table are written by the code.

## 4. Notes for Tracks A, C and D

### Track A · German Credit

{{CODE:A:1}}

{{OUT:A:1}}

{{CODE:A:2}}

{{OUT:A:2}}

<!--EXPLAIN A:2-->
There is **nothing empty** in German Credit, and no duplicates, but missing information hides in codes: 394 applicants have no checking account (A14), 183 have unknown or no savings (A65), 154 have no known property (A124). These are meaningful categories: applicants with A65 have a bad rate of 0.17, close to the richest savers, so treating A65 as "missing" and imputing it would destroy information. The personal-status column mixes sex and marital status, and the code A95 (female, single) never occurs, so the data cannot separate single women from other women; deriving `sex` from it raises a fairness question for later weeks. Credit amount has skew 1.95; its log has skew 0.13. One-hot encoding with `drop_first=True` gives a model-ready table of 1,000 rows × 47 columns. Amounts are in Deutsche Mark from the 1990s and must not be read as rupees.
<!--/EXPLAIN-->

### Track C · NFHS-5 districts

{{CODE:C:1}}

{{OUT:C:1}}

{{CODE:C:2}}

{{OUT:C:2}}

<!--EXPLAIN C:2-->
Across all 104 indicators, 2,016 NFHS-5 values are "not shown" (fewer than 25 cases) and already blank, and 2,720 rest on 25–49 cases. Child-feeding and diarrhoea-treatment indicators (68, 69, 71, 62, 63) are blank or uncertain in most districts: avoid them as model inputs. NFHS-4 is blank in 16,427 of 35,464 rows (46%) for two reasons: 79 districts have no NFHS-4 value at all (mostly districts created after 2015–16), and 26 of the 104 indicators have no NFHS-4 value in any district (indicators that the NFHS-4 district fact sheets did not report); any change-since-NFHS-4 analysis covers fewer districts. In the eight indicators prepared here, full vaccination is missing in 8 districts and based on few cases in 140, so it carries a caution flag column; the one missing out-of-pocket value stays missing. The key is State + District (341), because "Aurangabad" is in two states.
<!--/EXPLAIN-->

### Track D · Polish bankruptcy

{{CODE:D:1}}

{{OUT:D:1}}

{{CODE:D:2}}

{{OUT:D:2}}

<!--EXPLAIN D:2-->
43,405 firm-years, 4.8% bankrupt: accuracy will be misleading (a model that says "never bankrupt" is 95% accurate). 41,322 cells are missing, in 23,438 rows, so dropping incomplete rows would throw away more than half the data; instead decide per ratio: Attr37 is missing in 43.7% of rows (drop it or keep it with a flag), the rest are missing in under 14% (impute with the median plus a flag). 401 rows are exact duplicates. Financial ratios explode when the denominator is close to zero: in 33 of 64 ratios the maximum is more than 1,000 times the 99th percentile, and Attr27 runs from −259,010 to 4,208,800. Winsorising at the 1st and 99th percentiles cuts its SD from 35,012 to 764 without deleting any firm. Once the data are split into training and test sets (later in the course), compute these percentiles and medians on the training data only.
<!--/EXPLAIN-->
