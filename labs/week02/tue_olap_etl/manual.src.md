# Lab L1: OLAP three ways (pivot tables, ETL and SQL)

Week 2 · Tuesday · 60 minutes · Guided lab (L1) · CO1: retrieve and aggregate economic data with SQL, warehouses and OLAP

## Aim

Answer a retail chain's head-office questions (which regions, states, months and categories sell most) in three tools: a **pivot table** in LibreOffice Calc, a small **ETL** pipeline in Python that builds a **star schema** in SQLite, and **SQL** queries on that warehouse. You will check that all three give the same numbers.

The chain, **Saathi Bazaar**, and all its figures are **fictional**. They are made by a seeded script, so every student gets exactly the same data.

## Learning outcomes

By the end of this lab you can:

1. Build a pivot table in LibreOffice Calc and use it to **roll up**, **drill down**, **slice**, **dice** and **pivot**.
2. Reproduce any pivot table with one line of pandas (`pd.pivot_table`).
3. Write an ETL script that extracts three messy files, transforms them (spellings, units, dates, duplicates) and loads a star schema.
4. Explain the **grain**, the **fact table**, the **dimension tables** and **surrogate keys** of a star schema.
5. Write OLAP queries in SQL with GROUP BY, WHERE and UNION ALL, and check them against pandas.

## Tools (all open source) and how to install them

| Tool | What for | How to get it |
| --- | --- | --- |
| LibreOffice Calc | Pivot tables (Parts 2 and 3) | Download from libreoffice.org, install with the default options. Free and open source. Do not use Excel for this lab. |
| Python 3 with pandas and matplotlib | ETL and checks (Parts 1, 4, 5) | Easiest: install **Anaconda** (anaconda.com), which includes both. Or, with plain Python: `pip install pandas matplotlib` |
| SQLite | The warehouse database | Comes with Python (`import sqlite3`). Nothing to install. |
| Jupyter or Spyder (optional) | Running code block by block | Both come with Anaconda. |
| DB Browser for SQLite (optional) | Looking inside `retail_star.db` | sqlitebrowser.org, free and open source |

To check Python works, open a terminal (on Windows: **Anaconda Prompt**) and type `python --version`. You should see Python 3.9 or newer.

## Background recap

- **OLTP** systems record each transaction (a bill at a till). **OLAP** systems summarise history (sales by state and month). A **data warehouse** is the database built for OLAP: subject-oriented, integrated, time-variant and non-volatile.
- **ETL** = **Extract** (copy the source data as it is), **Transform** (clean it and make it consistent), **Load** (write it into the warehouse).
- A **star schema** has one **fact table** of **measures** (numbers you add up) and several **dimension tables** (when, what, where). Each fact row carries the **surrogate keys** of its dimensions. The **grain** says what one fact row means.
- OLAP operations: **roll-up** (district → state → region), **drill-down** (the reverse), **slice** (fix one value, such as October), **dice** (keep a sub-block, such as two states × two categories), **pivot** (swap rows and columns).

## The data

| File | Rows | What it is |
| --- | --- | --- |
| `data/district_sales_2025.csv` | @@fact_rows@@ | Clean reference extract. Columns: region, state, district, month (2025-01 to 2025-12), month_name, quarter, category, sales_lakh |
| `data/raw/pos_northwest.csv` | 672 | North and West regional system: dates as dd/mm/yyyy, sales in Rs thousand, state names spelt several ways |
| `data/raw/pos_south.csv` | 252 | South system: months as yyyy-mm, sales in Rs lakh, lower-case categories, an old district name, some rows sent twice |
| `data/raw/pos_east.csv` | 241 | East system: months as Mon-yy, sales in rupees written with Indian digit grouping (27,20,000), old state name, a Grand Total line |

8 states, 24 districts, 12 months of 2025, 4 product categories (Apparel, Electronics, Grocery, Home & Kitchen). 1 lakh = 1,00,000 rupees; 100 lakh = 1 crore.

## Part 1. Set up (5 minutes)

1. Copy the folder `labs/week02/tue_olap_etl` to your PC (or open it on the shared drive). Keep its sub-folders as they are: `code`, `data`, `outputs`.
2. Open a terminal **in that folder**. On Windows: open Anaconda Prompt and type `cd ` followed by the folder path, for example `cd D:\labs\week02\tue_olap_etl`.
3. Make the data:

```text
python data/make_data.py
```

**What to look for:** the line `clean rows: 1152` and the three raw files' row counts. If you see `No module named pandas`, pandas is not installed: see the Tools table.

**Checkpoint 1.** The clean file has 1,152 rows, but the three raw files together have 672 + 252 + 241 = 1,165. Where could the 13 extra rows come from? (Guess now; Part 4 shows you.)

## Part 2. Pivot tables in Calc: roll-up and drill-down (12 minutes)

**Open the data.** In LibreOffice Calc: **File > Open…**, choose `data/district_sales_2025.csv`. The **Text Import** dialog opens. Set:

- Character set: **Unicode (UTF-8)**
- Separator options: **Separated by**, tick **Comma** only
- Look at the preview: the sales_lakh column should show numbers such as 36.76, right-aligned.

Click **OK**. Then **File > Save As…**, choose File type **ODF Spreadsheet (.ods)**, name it `week02_pivots.ods`, and click **Use ODF Format** if asked.

Every pivot below has a pandas line that gives the same table. You can run the whole script (`python code/step1_pivots.py`) at the end, or type the blocks into Jupyter one at a time. Start with the set-up block:

{{SETUP:step1_pivots.py}}

{{CODE:p0}}

### P1. A first pivot: sales by state and district

1. Click any cell inside the data, for example A2.
2. **Insert > Pivot Table…** In the **Select Source** dialog choose **Current selection** and click **OK**. Calc selects the whole block of data.
3. In the **Pivot Table Layout** dialog, drag **state** from *Available Fields* to **Row Fields**, then drag **district** under it.
4. Drag **sales_lakh** to **Data Fields**. It must say **Sum - sales_lakh**. If it says *Count - sales_lakh*, double-click it, choose **Sum**, and click OK.
5. Click **Options** (or the expander at the bottom) and check that **Total columns** and **Total rows** are ticked. Under **Source and Destination**, set Destination to **New sheet**. Click **OK**.

{{CODE:p1}}

**What to look for:** 24 district rows grouped under 8 states, a subtotal under each state, and a **Total Result** at the bottom.

### P2. Roll-up: district → state

1. Right-click any cell of the pivot table and choose **Properties…** (in newer versions it is called **Edit Layout…**).
2. Drag **district** out of Row Fields back to Available Fields. Click **OK**.

{{CODE:p2}}

How to read `pd.pivot_table`: `values` is Calc's Data Field, `index` is Row Fields, `columns` is Column Fields, `aggfunc="sum"` is *Sum*, and `margins=True` adds the totals row, which `margins_name` labels *Total Result* as in Calc.

### P3. Roll-up: state → region

1. Open the layout again. Drag **state** out of Row Fields and drag **region** in. Click **OK**.

{{CODE:p3}}

### P4. Drill-down: West → state → district, by quarter

1. Open the layout. Row Fields: **state**, then **district**. Column Fields: **quarter**. Drag **region** to **Filters** (called *Page Fields* in old versions). Click **OK**.
2. Above the table a filter box shows **region: - all -**. Click its arrow, untick everything except **West**, and click **OK**.
3. Tip: in recent versions you can double-click a number in the pivot to open a new sheet with the rows behind it. That is a drill-down to the raw data.

{{CODE:p4}}

**Checkpoint 2.** Write down the Total Result of P1, P2 and P3. Why must they be equal?

**Checkpoint 3.** Which state has the largest sales, and which district inside it is largest? Does this mean that state is the best-run? What would you need to know?

**Checkpoint 4.** In P4, which quarter is highest for every West district? Give one economic reason.

## Part 3. Pivot tables in Calc: slice, dice and pivot (10 minutes)

### P5. Slice: October 2025 only

1. Go back to the data sheet, click inside the data, **Insert > Pivot Table…**, **Current selection**, **OK**.
2. Row Fields: **state**. Column Fields: **category**. Data Fields: **Sum - sales_lakh**. Filters: **month**. Destination: **New sheet**. **OK**.
3. Click the arrow of the **month** filter above the table. Untick all (click *All* once), tick only **2025-10**, click **OK**.

{{CODE:p5}}

### P6. Dice: two states × two categories

1. New pivot: Row Fields **state**, then **category**. Column Fields **quarter**. Data Fields **Sum - sales_lakh**. **OK**.
2. In the table, click the small arrow on the **state** field button. Untick all, tick **Maharashtra** and **Tamil Nadu**, **OK**.
3. Click the arrow on the **category** field button. Keep only **Apparel** and **Electronics**, **OK**.

{{CODE:p6}}

### P7. Pivot: swap rows and columns

1. New pivot: Row Fields **region**, Column Fields **category**, Data Fields **Sum - sales_lakh**. **OK**.
2. Copy this pivot (or make it again), open its layout, and swap: drag **region** to Column Fields and **category** to Row Fields. **OK**.

{{CODE:p7}}

The last block of the script draws a chart of monthly sales by region:

{{CODE:p8}}

**Checkpoint 5.** In P5, October's total is how many percent above an average month? (An average month is the year's total divided by 12.)

**Checkpoint 6.** In P6, what share of the diced block's total is Maharashtra's? Is Maharashtra "better" than Tamil Nadu? What would you divide by to compare them fairly?

**Checkpoint 7.** After the pivot in P7, did any number change? What did change?

Save `week02_pivots.ods` (Ctrl+S, Keep current format).

## Part 4. ETL in Python: rebuild the warehouse (15 minutes)

The clean file you used in Calc was made from the three raw files. Now you make it yourself. Open `code/step2_etl.py`. Either run it all with `python code/step2_etl.py`, or type the blocks into Jupyter in order. Read the comment above each block before you run it. If you are short of time, run the whole script, read its printout block by block against the code below, and answer Checkpoints 8 to 12; finish typing the blocks at home.

Two Python words you will meet: `dtype=str` tells pandas to read every column as text; `assert` stops the script with an error if the condition after it is false.

Set-up block:

{{SETUP:step2_etl.py}}

### E1. Extract

{{CODE:e1}}

**What to look for:** three different sets of column names. Count the rows of each file.

### E2. Same column names

{{CODE:e2}}

### E3. Drop summary rows

{{CODE:e3}}

### E4. Dates

{{CODE:e4}}

### E5. Units

{{CODE:e5}}

### E6. Spellings

{{CODE:e6}}

**What to look for:** exactly 8 state names and 4 category names in the printout.

### E7. Duplicates

{{CODE:e7}}

### E8. Checks before loading

{{CODE:e8}}

**What to look for:** five lines starting with PASS. If any says FAIL, the script stops: find which transform is missing.

### E9. Load the star schema

{{CODE:e9}}

### E10. Reconcile with the reference file

{{CODE:e10}}

### E11. The data-quality log

{{CODE:e11}}

**Checkpoint 8.** Why does block E4 give `pd.to_datetime` an exact `format` for each source? What could go wrong with `01/10/2025` without it?

**Checkpoint 9.** How many rows does each source contribute after cleaning? Explain the difference from the raw row counts (this answers Checkpoint 1).

**Checkpoint 10.** Why must duplicates be removed *after* the spellings are fixed, not before?

**Checkpoint 11.** What would happen to the East region's total if the Grand Total row were loaded as data?

**Checkpoint 12.** What is the grain of `fact_sales`? Which line of the `CREATE TABLE` makes the database refuse a second row for the same district, month and category?

## Part 5. The same OLAP questions in SQL (13 minutes)

Run `python code/step3_olap_sql.py`, or run the queries one by one on the week's website (Tuesday tab, Part 5), where the same star schema runs in the browser. You can also open `outputs/retail_star.db` in DB Browser for SQLite and paste the queries into its *Execute SQL* tab.

{{SETUP:step3_olap_sql.py}}

### Q1. Roll-up to region (the star join)

{{CODE:q1}}

### Q2. State rows, region subtotals and a grand total

{{CODE:q2}}

### Q3. Drill-down: districts of the West

{{CODE:q3}}

### Q4. Slice: October 2025

{{CODE:q4}}

### Q5. Dice

{{CODE:q5}}

### Q6. Pivot as a cross-tab

{{CODE:q6}}

### Q7. Check SQL against pandas

{{CODE:q7}}

### Q8. Chart: category mix by region

{{CODE:q8}}

**Checkpoint 13.** Write one SQL query that rolls up to **state** for **Q4 only** (a slice plus a roll-up), sorted from largest to smallest. Which state is first?

**Checkpoint 14.** Why does Q2 need UNION ALL in SQLite? What would PostgreSQL let you write instead?

**Checkpoint 15.** Which region has the highest share of Electronics in its sales? Remembering that the data is fictional, what real-world reasons could produce such a pattern, and how would you test one of them?

## Part 6. Save and hand in (5 minutes)

- [ ] `week02_pivots.ods` with pivots P1 to P7, one per sheet
- [ ] `outputs/` contains the CSV files, `fig_region_month.png`, `fig_category_mix.png` and `retail_star.db`
- [ ] Your answers to Checkpoints 1 to 15, in a file `week02_answers.md`
- [ ] All of the above pushed to your GitHub lab portfolio, folder `week02/`

## If something goes wrong

| Problem | Likely cause | What to do |
| --- | --- | --- |
| Pivot shows **Count - sales_lakh** | Calc picked Count | Double-click the data field, choose Sum |
| sales_lakh is left-aligned text in Calc | Wrong separator or locale in Text Import | Re-open the file, choose comma only, and set the column type to Standard |
| `FileNotFoundError` in Python | The terminal is not in the `tue_olap_etl` folder | `cd` into the folder, or run the scripts from it |
| `No module named pandas` | pandas not installed | `pip install pandas matplotlib`, or use Anaconda Prompt |
| `no such table: fact_sales` | Step 3 ran before Step 2 | Run `python code/step2_etl.py` first |
| An AssertionError at E8 | A transform step was skipped or changed | Re-run the blocks in order from E1 |
