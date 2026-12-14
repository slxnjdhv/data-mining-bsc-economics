"""Build the Week 4 Studio P2 Colab notebooks: one per track, a student copy and an executed "_solved" copy.

    p2_track_b_colab.ipynb  (+ _solved)   Track B, the full worked example: UCI Online Retail II
    p2_track_a_colab.ipynb  (+ _solved)   Track A: UCI Statlog German Credit
    p2_track_c_colab.ipynb  (+ _solved)   Track C: NFHS-5 districts (course GitHub repository)
    p2_track_d_colab.ipynb  (+ _solved)   Track D: UCI Polish Companies Bankruptcy

Every notebook: downloads the data from the official source (or uses the course copy in data/uci when it runs
inside the course folder), checks the dataset with asserts on the real counts, explains each step before and
after it, comments every code line, ends with a cleaning log that reconciles the rows and saves the clean file.
The student copy has empty "Your turn" cells; the solved copy has answers and all outputs.

Run with the course venv (needs nbformat and nbclient):
    D:/LEctures/Book/.venv/Scripts/python.exe labs/week04/p2_data_preparation/code/make_colab_p2.py [--no-run]
The solved copies are executed here with the local data (Online Retail II takes 1-2 minutes) and the
p2_outputs/ folder the notebooks write is deleted afterwards (the course outputs/ folder is not touched)."""
import os, shutil, sys
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "slxnjdhv/data-mining-bsc-economics"
NB_DIR = "labs/week04/p2_data_preparation/code"
def colab_url(name): return f"https://colab.research.google.com/github/{REPO}/blob/main/{NB_DIR}/{name}.ipynb"

# ---------------------------------------------------------------- shared cells
FIND_UP = '''def find_up(*parts):                                  # look for a file here and in up to 6 folders above
    here = os.getcwd()                                 # start in the notebook's own folder
    for _ in range(7):                                 # climb at most 6 levels
        p = os.path.join(here, *parts)                 # the candidate path at this level
        if os.path.exists(p):                          # is the file there?
            return p                                   # yes: return its full path
        here = os.path.dirname(here)                   # no: go one folder up
    return None                                        # not found: we are not inside the course folder'''

def get_uci(var, rel, url, zipname, inner):
    return f'''import os, zipfile, urllib.request                 # os: files and folders · zipfile: .zip files · urllib: downloads
URL = "{url}"   # official UCI download (licence CC BY 4.0)
{FIND_UP}

{var} = find_up("data", "uci", {rel})   # the course copy (exists only on the teacher's computer)
if {var} is None:                                      # not found, e.g. on Google Colab: download it once
    os.makedirs("data_p2", exist_ok=True)              # a folder for the download
    z = os.path.join("data_p2", "{zipname}")           # where the zip file will be saved
    if not os.path.exists(z):                          # download only if we do not have it yet
        urllib.request.urlretrieve(URL, z)             # fetch the zip from UCI
    zipfile.ZipFile(z).extractall("data_p2")           # unzip it into data_p2/
    {var} = os.path.join("data_p2", {inner})   # the unzipped data
    print("Downloaded from UCI:", URL)                 # say where the data came from
else:                                                  # we are inside the course folder
    print("Using the course copy in data/uci")         # no download needed
print("Data:", os.path.basename({var}), "| size:", round(os.path.getsize({var}) / 1e6, 1), "MB")   # file name and size'''

def header(title, track, data_line, minutes, name):
    return (f"# Week 4 · Studio P2 · {track}: {title}\n\n"
            f'<a href="{colab_url(name)}" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>\n\n'
            f"**Data mining for B.Sc. Economics.** CRISP-DM phase 3, *data preparation*: turn the raw file into a clean file that the "
            f"dashboard (M2) and the models will use.\n\n**Data:** {data_line}\n\n"
            "**Three rules for this notebook**\n1. Never edit the raw file: every change is code you can run again.\n"
            "2. Log every change with the number of rows before and after.\n3. Set aside rather than destroy.\n\n"
            f"**How to use it:** run the cells from top to bottom (Shift+Enter, or *Runtime → Run all*). The whole notebook takes about {minutes}. "
            "Before each step a short text says what the step does and why; after it, another text says how to read the output. "
            "Every line of code has a comment after `#` in plain words.")

YOURTURN = "## Your turn\nTry these before you look at the solved copy. Write your code in the empty cells."

def md(t): return new_markdown_cell(t.strip("\n"))
def code(t): return new_code_cell(t.strip("\n"))

# ================================================================= TRACK B
def track_b(solved):
    C = []
    C.append(md(header("cleaning Online Retail II (the worked example)", "Track B (retail)",
        "UCI Online Retail II (Chen 2019), licence CC BY 4.0: every invoice line of one UK online gift shop, 1 Dec 2009 to 9 Dec 2011, in an Excel "
        "workbook with two sheets. <https://archive.ics.uci.edu/dataset/502>", "3 minutes on Colab (the 45 MB Excel file is the slow part)", "p2_track_b_colab")))
    C.append(md("""## 0 · Set up
We load three libraries: **pandas** (tables), **NumPy** (numbers) and **matplotlib** (charts). A *library* is a package of ready-made tools."""))
    C.append(code('''import os                                              # files and folders
import numpy as np                                     # numbers and maths
import pandas as pd                                    # tables (DataFrames)
import matplotlib.pyplot as plt                        # charts
pd.set_option("display.width", 130)                    # print wide tables on one line
OUT = "p2_outputs"                                     # folder for everything this notebook saves
os.makedirs(OUT, exist_ok=True)                        # create it (no error if it already exists)
print("pandas", pd.__version__)                        # show the pandas version'''))
    C.append(md("""## 1 · Get the data
The cell looks for the course copy first (on the teacher's computer). On Colab it downloads the zip file from the **UCI Machine Learning
Repository** and unzips it. The Excel file is 45 MB; reading it takes 1–2 minutes, so the next cell also saves a **cache**, a compressed CSV
copy that later runs read in seconds."""))
    C.append(code(get_uci("XLSX", '"online_retail_ii", "online_retail_II.xlsx"', "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip",
                          "online_retail_ii.zip", '"online_retail_II.xlsx"')))
    C.append(md("""## Step 1 · Load BOTH sheets and stack them
**What and why.** The workbook has two sheets, one per year. `pd.read_excel(..., sheet_name=None)` reads **every** sheet (the default reads only
the first and you would lose half the data). We add a column `sheet` so each row remembers where it came from, then stack the two tables with
`pd.concat`. Invoice and StockCode are read as **text** because codes such as C489449 and 79323P are labels, not numbers."""))
    C.append(code('''CACHE = find_up("labs", "week04", "p2_data_preparation", "outputs", "cache", "online_retail_ii_both_sheets.csv.gz")   # course cache, if any
if CACHE is None:                                      # no course cache (e.g. on Colab): use our own cache file
    CACHE = os.path.join(OUT, "online_retail_ii_both_sheets.csv.gz")   # it is made on the first run
TEXT = {"Invoice": str, "StockCode": str, "Description": str, "Country": str, "sheet": str}   # columns to read as text
if os.path.exists(CACHE):                              # a cache exists: read it (seconds)
    r = pd.read_csv(CACHE, dtype=TEXT, parse_dates=["InvoiceDate"])   # parse_dates: turn the date text into real dates
    print("Read the cache:", os.path.basename(CACHE))  # say which file we read
else:                                                  # first run: read the Excel workbook (1-2 minutes)
    sheets = pd.read_excel(XLSX, sheet_name=None, dtype={"Invoice": str, "StockCode": str})   # None = every sheet -> {name: table}
    r = pd.concat([s.assign(sheet=name) for name, s in sheets.items()], ignore_index=True)   # label each sheet, then stack
    r.to_csv(CACHE, index=False, compression="gzip")   # save the cache for next time
    print("Read the workbook; cache saved:", round(os.path.getsize(CACHE) / 1e6, 1), "MB")   # size of the cache
print(r.groupby("sheet").size().rename("rows").to_string())   # rows per sheet
print("Stacked:", r.shape)                             # (rows, columns)'''))
    C.append(md("""**How to read the output.** Two sheets of 525,461 and 541,910 lines, together **1,067,371 lines × 9 columns** (the 8 columns of the workbook plus
our `sheet` label). 'Read the cache' means the fast copy was used."""))
    C.append(md("""## 2 · Check the dataset
Before cleaning anything we look at the data: its **shape** (rows × columns), the **column names**, the **data type** of each column, the
**missing values** per column and the number of **exact duplicate rows**. The `assert` lines stop the notebook with an error if a number is not
what this course found, so you know at once if your file is different."""))
    C.append(code('''print("Shape:", r.shape)                               # rows and columns
print("Columns:", list(r.columns))                     # the column names
print(r.dtypes.to_string())                            # the data type of each column
print("Missing values per column:")                    # a heading
print(r.isna().sum().to_string())                      # isna() is True for an empty cell; sum() counts them per column
dups = int(r.drop(columns="sheet").duplicated().sum()) # rows equal to an earlier row in all 8 real columns
print("Exact duplicate rows:", dups)                   # show the count
print(r.head(3).to_string())                           # always look at a few real rows
assert r.shape == (1067371, 9)                         # 525,461 + 541,910 rows, 8 columns + sheet
assert r.groupby("sheet").size().tolist() == [525461, 541910]   # rows per sheet
assert int(r["Customer ID"].isna().sum()) == 243007    # lines with no customer
assert int(r["Description"].isna().sum()) == 4382      # lines with no description
assert dups == 34335                                   # exact duplicates
print("All checks passed.")                            # we only get here if every assert is true'''))
    C.append(md("""**How to read the output.** 243,007 lines (23%) have no Customer ID and 4,382 no Description; 34,335 lines are exact copies. Customer ID is a
`float64` (decimal) column only because it has empty cells; we turn it into text in Step 10."""))
    C.append(md("""### The cleaning log
Each cleaning step below calls `record(...)`, which writes one row of the **cleaning log**: what was wrong, what we did, rows before, rows
removed, rows after and the money (GBP) removed. At the end the log must **reconcile**: rows before − rows removed = rows after, and each step
starts where the last one ended."""))
    C.append(code('''log = []                                               # the cleaning log: one dictionary per step
def value(d):                                          # net value of a set of lines, in GBP
    return (d["Quantity"] * d["Price"]).sum()          # quantity x price, added up
def record(step, problem, action, before, after):      # write one row of the log and print it
    log.append({"step": step, "problem": problem, "action": action,          # what and why
                "rows_before": len(before), "rows_removed": len(before) - len(after), "rows_after": len(after),   # the row counts
                "value_removed_gbp": round(value(before) - value(after))})   # the money removed
    print(f"LOG step {step}: {len(before):,} -> {len(after):,} rows ({len(before) - len(after):,} removed)")   # say what happened'''))
    C.append(md("""## Step 2 · Profile: count every problem BEFORE fixing anything
**What and why.** A doctor writes down every symptom before giving medicine. We count each problem in the raw table, so every later step can be
checked against these numbers. A comparison such as `r["Quantity"] < 0` gives True/False per row; `.sum()` counts the Trues."""))
    C.append(code('''inv = r["Invoice"].astype(str)                         # invoice numbers as text
profile = pd.Series({                                  # a labelled list of counts
    "invoice lines": len(r),                           # all rows
    "exact duplicate lines": dups,                     # from the check above
    "cancellation lines (invoice starts with C)": int(inv.str.startswith("C").sum()),   # C = cancelled invoice
    "lines with quantity < 0": int((r["Quantity"] < 0).sum()),   # negative quantities
    "lines with price = 0": int((r["Price"] == 0).sum()),        # zero prices
    "lines with price < 0": int((r["Price"] < 0).sum()),         # negative prices
    "lines with no Customer ID": int(r["Customer ID"].isna().sum()),   # missing customer
    "invoices starting with A (bad-debt adjustments)": int(inv.str.startswith("A").sum()),   # accounting entries
}, name="count")                                       # call the column 'count'
print(profile.to_string())                             # show all counts
RAW = {"lines": len(r), "invoices": r["Invoice"].nunique(), "customers": r["Customer ID"].nunique(), "revenue": value(r)}   # raw totals
print(f"Raw: {RAW['invoices']:,} invoices, {RAW['customers']:,} customer IDs, net value GBP {RAW['revenue'] / 1e6:.2f} million")   # print them
assert profile["cancellation lines (invoice starts with C)"] == 19494 and profile["lines with quantity < 0"] == 22950   # course counts
assert RAW["invoices"] == 53628 and RAW["customers"] == 5942   # course counts'''))
    C.append(md("""**How to read the output.** Nothing has been removed yet. The categories overlap (most cancellations also have a negative quantity), so the counts
cannot be added up. The raw net value, GBP 19.29 million, is the starting point of the money check at the end."""))
    C.append(md("""## Step 3 · The two sheets overlap in December 2010
**What and why.** Sheet 1 ends on 9 Dec 2010 but sheet 2 starts on 1 Dec 2010. A **set** keeps each value once; `set(a) & set(b)` gives the invoice
numbers found in **both** sheets."""))
    C.append(code('''span = r.groupby("sheet")["InvoiceDate"].agg(["min", "max"])   # first and last date of each sheet
print(span.to_string())                                # show the two date ranges
a = r.loc[r["sheet"] == span.index[0], "Invoice"]      # invoices of sheet 1
b = r.loc[r["sheet"] == span.index[1], "Invoice"]      # invoices of sheet 2
both = set(a) & set(b)                                 # invoice numbers in both sheets
print(f"Invoices in BOTH sheets: {len(both):,}, with {int(a.isin(both).sum()):,} lines in each sheet")   # size of the overlap
assert len(both) == 1088                               # course count'''))
    C.append(md("""**How to read the output.** 1,088 invoices (22,523 lines) from 1–9 December 2010 are in both sheets: stacked as they are, those busy pre-Christmas
days would be counted twice."""))
    C.append(md("""## Step 4 · Remove exact duplicate lines
**What and why.** `drop_duplicates` keeps the first copy of each row and removes later exact copies. `subset=cols` compares only the 8 real
columns; if we also compared `sheet`, the overlap copies would look different and stay."""))
    C.append(code('''r0 = r                                                 # the table before this step (for the log)
cols = [c for c in r.columns if c != "sheet"]          # the 8 real columns
r = r.drop_duplicates(subset=cols).reset_index(drop=True)   # keep the first copy; renumber rows 0, 1, 2, ...
record(4, "exact duplicate lines, incl. the Dec 2010 overlap", "drop_duplicates on 8 columns", r0, r)   # log it
still = set(r.loc[r["sheet"] == span.index[0], "Invoice"]) & set(r.loc[r["sheet"] == span.index[1], "Invoice"])   # repeat the Step 3 test
print("Invoices still in both sheets:", len(still))    # should be 0
assert len(r) == 1033036 and len(still) == 0           # course counts'''))
    C.append(md("""**How to read the output.** 34,335 lines removed, worth GBP 431,717 of double-counted sales; no invoice is in both sheets any more."""))
    C.append(md("""## Step 5 · Set cancellations aside
**What and why.** Invoices starting with **C** are cancellations (returns), not sales. We do not destroy them: they go to their own file, because a
customer's return rate may matter later. `~` flips a True/False mask, so `r[~is_c]` keeps the rows that are **not** cancellations."""))
    C.append(code('''is_c = r["Invoice"].str.startswith("C")               # True for cancellation lines
cancel = r[is_c].copy()                                # the cancellation lines, as their own table
print(f"Cancellation lines: {len(cancel):,}, value GBP {value(cancel):,.0f}")   # how many, and their value
cancel.to_csv(os.path.join(OUT, "trackB_cancellations.csv.gz"), index=False, compression="gzip")   # set aside in a file
r0 = r                                                 # before this step
r = r[~is_c].copy()                                    # keep everything that is not a cancellation
record(5, "cancellations (C invoices) are returns, not sales", "moved to trackB_cancellations.csv.gz", r0, r)   # log it
assert len(cancel) == 19104 and len(r) == 1013932      # course counts'''))
    C.append(md("""**How to read the output.** 19,104 lines worth GBP −1.46 million moved to their own file; 1,013,932 sales lines remain."""))
    C.append(md("""## Step 6 · Quantity ≤ 0 outside cancellations: stock write-offs
**What and why.** Some lines have a zero or negative quantity but no C invoice. We look at them before deciding. `value_counts()` counts each
different description, most common first."""))
    C.append(code('''neg = r[r["Quantity"] <= 0]                            # lines with quantity 0 or below
print(f"Lines: {len(neg):,} | prices: {neg['Price'].unique()} | with a Customer ID: {int(neg['Customer ID'].notna().sum())}")   # what they look like
print(neg["Description"].fillna("(blank)").str.lower().value_counts().head(6).to_string())   # their descriptions
r0 = r                                                 # before this step
r = r[r["Quantity"] > 0]                               # keep positive quantities only
record(6, "quantity <= 0 outside cancellations: stock write-offs", "dropped", r0, r)   # log it
assert len(neg) == 3393 and len(r) == 1010539          # course counts'''))
    C.append(md("""**How to read the output.** All 3,393 lines have price 0 and no customer; descriptions such as 'damaged' and 'missing' show the warehouse correcting
its stock. Not sales: dropped, worth GBP 0."""))
    C.append(md("""## Step 7 · Zero and negative prices
**What and why.** A sale must cost something. Price 0 lines are free or unknown items; negative prices are 'Adjust bad debt' accounting entries."""))
    C.append(code('''zero = r[r["Price"] <= 0]                              # price 0 or below
print(f"Price = 0: {int((zero['Price'] == 0).sum()):,} | price < 0: {int((zero['Price'] < 0).sum())}")   # the two kinds
print(zero.loc[zero["Price"] < 0, ["Invoice", "StockCode", "Description", "Price"]].to_string(index=False))   # the negative ones
r0 = r                                                 # before this step
r = r[r["Price"] > 0]                                  # keep positive prices only
record(7, "price <= 0: free items, unknown items, bad-debt adjustments", "dropped", r0, r)   # log it
assert len(r) == 1007913                               # course count'''))
    C.append(md("""**How to read the output.** 2,626 lines removed. Their value is negative (GBP −158,676), so revenue goes **up** after this step."""))
    C.append(md("""## Step 8 · Codes that are not products
**What and why.** Real product codes start with a digit. Codes such as POST (postage), M (manual) or BANK CHARGES are services. Some codes without a
digit (DCGS…, PADS) are real products, so the rule is a **written list** of service codes, not 'no digit'."""))
    C.append(code('''non_digit = r[~r["StockCode"].str[0].str.isdigit()]  # codes whose first character is not a digit
print(non_digit["StockCode"].value_counts().head(10).to_string())   # the most common suspects
SERVICE = ["POST", "DOT", "M", "m", "C2", "D", "S", "BANK CHARGES", "ADJUST", "ADJUST2", "AMAZONFEE", "B", "CRUK", "TEST001", "TEST002"]   # our decision
is_service = r["StockCode"].isin(SERVICE) | r["StockCode"].str.startswith("gift_0001")   # in the list, or a gift voucher
print(f"Service lines: {int(is_service.sum()):,}, value GBP {value(r[is_service]):,.0f}")   # how many and how much
r0 = r                                                 # before this step
r = r[~is_service]                                     # keep the product lines
record(8, "non-product codes (postage, fees, manual, test, vouchers)", "dropped from product sales", r0, r)   # log it
assert len(r) == 1003357                               # course count'''))
    C.append(md("""**How to read the output.** 4,556 service lines worth GBP 832,399 leave the product sales; 1,003,357 clean sales lines remain."""))
    C.append(md("""## Step 9 · Missing Customer ID: two clean files
**What and why.** A line without a Customer ID is a real sale (a guest checkout?) but we cannot say who bought it. For **sales totals** we keep it;
for **customer analysis** we leave it out. So we make two files."""))
    C.append(code('''miss = r["Customer ID"].isna()                         # True where the customer is unknown
print(f"No Customer ID: {int(miss.sum()):,} lines ({100 * miss.mean():.1f}%), {100 * value(r[miss]) / value(r):.1f}% of revenue")   # size of the problem
sales = r.copy()                                       # file 1: every clean line
cust_lines = r[~miss].copy()                           # file 2: only lines with a customer
record(9, "no Customer ID (guest checkouts or missing records)", "kept in sales file; dropped from customer file", sales, cust_lines)   # log it
assert len(cust_lines) == 776596                       # course count'''))
    C.append(md("""**How to read the output.** 22.6% of the lines but only 13.1% of revenue have no customer. Sales file: 1,003,357 lines; customer file: 776,596."""))
    C.append(md("""## Step 10 · Types and features
**What and why.** Every later question needs revenue per line and a month. Customer IDs are labels, so they become text ('13085', not 13085.0).
`groupby("Customer ID").agg(...)` squeezes all lines of a customer into one row."""))
    C.append(code('''for d in (sales, cust_lines):                          # do the same for both files
    d["revenue_gbp"] = d["Quantity"] * d["Price"]      # revenue of each line
    d["month"] = d["InvoiceDate"].dt.to_period("M").astype(str)   # e.g. 2009-12
cust_lines["Customer ID"] = cust_lines["Customer ID"].astype(int).astype(str)   # 13085.0 -> '13085'
customers = cust_lines.groupby("Customer ID").agg(country=("Country", "first"), invoices=("Invoice", "nunique"),   # one row per customer
                                                   revenue_gbp=("revenue_gbp", "sum"), first=("InvoiceDate", "min"), last=("InvoiceDate", "max"))   # total spend, first and last purchase
print(f"Customers: {len(customers):,} | median GBP {customers['revenue_gbp'].median():,.0f} | mean GBP {customers['revenue_gbp'].mean():,.0f}")   # summary
assert len(customers) == 5852                          # course count'''))
    C.append(md("""**How to read the output.** 5,852 customers. The median customer spent GBP 856 in two years but the mean is GBP 2,917: a few big buyers pull the mean
up (right skew)."""))
    C.append(md("""## Step 11 · The cleaning log: does it reconcile?
**What and why.** Like a bank statement, the log must balance: in every row rows_before − rows_removed = rows_after, each step starts where the last
ended, and the money too: raw value − value removed in steps 4–8 = clean sales value."""))
    C.append(code('''logdf = pd.DataFrame(log)                              # the log as a table
print(logdf[["step", "problem", "rows_before", "rows_removed", "rows_after", "value_removed_gbp"]].to_string(index=False))   # show it
assert (logdf["rows_before"] - logdf["rows_removed"] == logdf["rows_after"]).all()   # each row balances
assert (logdf["rows_before"].iloc[1:].values == logdf["rows_after"].iloc[:-1].values).all()   # each step starts where the last ended
assert logdf["rows_before"].iloc[0] == RAW["lines"]    # the log starts from the raw file
removed = logdf.loc[logdf["step"] < 9, "value_removed_gbp"].sum()   # GBP removed in steps 4-8
print(f"Money check: raw {RAW['revenue']:,.0f} - removed {removed:,.0f} = {RAW['revenue'] - removed:,.0f}; clean sales {sales['revenue_gbp'].sum():,.0f}")   # the money check
assert abs(RAW["revenue"] - removed - sales["revenue_gbp"].sum()) < 10   # equal (up to rounding)
logdf.to_csv(os.path.join(OUT, "trackB_cleaning_log.csv"), index=False)   # save the log
print("The log reconciles.")                           # we only get here if all asserts pass'''))
    C.append(md("""**How to read the output.** 1,067,371 − 34,335 − 19,104 − 3,393 − 2,626 − 4,556 = 1,003,357 sales lines, and 1,003,357 − 226,761 = 776,596 customer
lines. Clean revenue (GBP 19.64 m) is higher than raw (19.29 m) because the removed lines include cancellations and bad-debt entries with
negative value."""))
    C.append(md("""## Charts and the clean files
Two charts check the result by eye: rows left after each step, and monthly revenue from the clean sales lines. Then we save the clean files."""))
    C.append(code('''fig, ax = plt.subplots(1, 2, figsize=(13, 3.8))       # one figure, two charts side by side
vals = [RAW["lines"]] + list(logdf["rows_after"])      # bar heights: raw, then after each step
ax[0].bar(["raw"] + [f"step {s}" for s in logdf["step"]], vals, color=["#b8c2cc"] + ["#2747a8"] * len(logdf))   # the bars
ax[0].set_ylim(0, vals[0] * 1.1); ax[0].set_title("Lines left after each step (step 9 = customer file)", loc="left")   # start at 0; title
m = sales.groupby("month")["revenue_gbp"].sum() / 1000 # monthly revenue in GBP thousand
ax[1].plot(m.index, m.values, marker="o", color="#2747a8")   # a line with a dot per month
ax[1].set_xticks(range(0, len(m), 3)); ax[1].set_xticklabels(m.index[::3], fontsize=8)   # every third month labelled
ax[1].set_ylim(0, m.max() * 1.1); ax[1].set_title("Monthly revenue, GBP thousand (Dec 2011 has 9 days)", loc="left")   # start at 0; title
plt.tight_layout(); plt.show()                         # draw the figure'''))
    C.append(code('''sales.drop(columns="sheet").to_csv(os.path.join(OUT, "trackB_sales_clean.csv.gz"), index=False, compression="gzip")   # clean file 1
customers.round({"revenue_gbp": 2}).to_csv(os.path.join(OUT, "trackB_customers.csv"))   # clean file 2 (one row per customer)
for f in sorted(os.listdir(OUT)):                      # list what we saved
    if f.startswith("trackB"):                         # only the Track B files
        print(f"{f:34s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:6.2f} MB")   # name and size'''))
    C.append(md("""**How to read the output.** The bars fall a little at each step and a lot at step 9 (the customer file). The monthly line peaks every November before
Christmas. The clean sales file is about 17 MB: under the 20 MB limit for the team repository."""))
    C.append(md(YOURTURN + """

1. Which five countries have the most **cancellation** lines? (Hint: `cancel["Country"].value_counts()`.)
2. What share of the clean **sales** revenue comes from the United Kingdom?"""))
    C.append(code('''# 1. Countries with the most cancellation lines
print(cancel["Country"].value_counts().head(5))        # count the countries, top 5''' if solved else "# 1. Your code here\n"))
    C.append(code('''# 2. Share of clean sales revenue from the United Kingdom
uk = sales.loc[sales["Country"] == "United Kingdom", "revenue_gbp"].sum()   # UK revenue
print(f"UK share: {100 * uk / sales['revenue_gbp'].sum():.1f}%")            # as a percentage of all revenue''' if solved else "# 2. Your code here\n"))
    return C

# ================================================================= TRACK A
def track_a(solved):
    C = []
    C.append(md(header("preparing German Credit", "Track A (credit risk)",
        "UCI Statlog (German Credit Data), Hofmann (1994), licence CC BY 4.0: 1,000 loan applicants, 20 attributes and a good/bad outcome. "
        "Codes such as A14 are explained in `german.doc`. <https://archive.ics.uci.edu/dataset/144>", "under a minute", "p2_track_a_colab")))
    C.append(md("## 0 · Set up and get the data\nWe load pandas and NumPy, then find the course copy or download the zip file from UCI (30 KB)."))
    C.append(code('''import numpy as np                                     # numbers and maths
import pandas as pd                                    # tables (DataFrames)
pd.set_option("display.width", 130)                    # print wide tables on one line
OUT = "p2_outputs"                                     # folder for what we save'''))
    C.append(code(get_uci("DATA", '"german_credit", "german.data"', "https://archive.ics.uci.edu/static/public/144/statlog+german+credit+data.zip",
                          "german_credit.zip", '"german.data"') + '\nos.makedirs(OUT, exist_ok=True)                        # the output folder'))
    C.append(md("""## Step 1 · Load the file with column names
**What and why.** `german.data` has values separated by spaces and **no header row**, so we give the 21 column names ourselves, in the order of
`german.doc`. `header=None` says the first line is data."""))
    C.append(code('''COLS = ["checking_status", "duration_months", "credit_history", "purpose", "credit_amount_dm", "savings", "employment_since",   # names 1-7
        "instalment_rate_pct", "personal_status_sex", "other_debtors", "residence_since", "property", "age_years",   # names 8-13
        "other_instalment_plans", "housing", "existing_credits", "job", "dependents", "telephone", "foreign_worker", "class"]   # names 14-21
g = pd.read_csv(DATA, sep=" ", header=None, names=COLS)   # read: space-separated, no header, our names
print(g.head(3).to_string())                           # look at three real rows'''))
    C.append(md("**How to read the output.** Each row is one applicant. Most columns hold codes (A11, A34, …); `class` is 1 (good) or 2 (bad)."))
    C.append(md("""## 2 · Check the dataset
Shape, column names, data types, missing values and duplicates, with `assert` checks on the counts this course found."""))
    C.append(code('''print("Shape:", g.shape)                               # rows and columns
print(g.dtypes.value_counts().to_string())             # how many text (object) and number (int64) columns
print("Missing cells:", int(g.isna().sum().sum()))     # empty cells in the whole table
print("Duplicate rows:", int(g.duplicated().sum()))    # exact repeated applicants
print("class counts:", g["class"].value_counts().to_dict())   # 1 = good, 2 = bad
assert g.shape == (1000, 21)                           # 1,000 applicants, 21 columns
assert int(g.isna().sum().sum()) == 0 and int(g.duplicated().sum()) == 0   # nothing empty, no copies
assert g["class"].value_counts().to_dict() == {1: 700, 2: 300}   # 700 good, 300 bad
print("All checks passed.")                            # we only get here if every assert is true'''))
    C.append(md("**How to read the output.** 13 text columns and 8 number columns; nothing is empty and no applicant is repeated. 30% of loans went bad."))
    C.append(md("""## Step 2 · Missing values that hide inside codes
**What and why.** No cell is empty, but some codes mean 'none' or 'unknown': A14 (no checking account), A65 (savings unknown or none), A124 (no
known property). They are real categories, not gaps, so we count them instead of filling them."""))
    C.append(code('''hidden = {"A14 no checking account": int((g["checking_status"] == "A14").sum()),   # count each 'none' code
          "A65 savings unknown / none": int((g["savings"] == "A65").sum()),
          "A124 property unknown / none": int((g["property"] == "A124").sum())}
for k, v in hidden.items():                            # print each count
    print(f"  {k:32s} {v} applicants")                 # label, padded to 32 characters, then the count
print("personal_status_sex:", g["personal_status_sex"].value_counts().sort_index().to_dict())   # A95 never occurs
assert list(hidden.values()) == [394, 183, 154]        # course counts'''))
    C.append(md("""**How to read the output.** 394, 183 and 154 applicants carry a 'none/unknown' code. Code A95 (female, single) never occurs, so the data cannot
separate single women from other women: a fairness question for later weeks."""))
    C.append(md("""## Step 3 · Target, log of the amount, and one-hot encoding
**What and why.** (1) The **target** `bad` = 1 for class 2. (2) Credit amounts have a long right tail; `np.log` makes them nearly symmetric.
(3) Models need numbers, so **one-hot encoding** (`get_dummies`) turns each code column into 0/1 columns; `drop_first=True` drops one code per
column because it is known when all the others are 0."""))
    C.append(code('''g["bad"] = (g["class"] == 2).astype(int)               # target: 1 = bad loan, 0 = good
g["log_credit_amount"] = np.log(g["credit_amount_dm"]) # natural log of the amount
g["sex"] = g["personal_status_sex"].map({"A91": "male", "A92": "female", "A93": "male", "A94": "male", "A95": "female"})   # sex from the mixed code
print(g[["credit_amount_dm", "log_credit_amount", "duration_months", "age_years"]].skew().round(2).to_string())   # skew: 0 = symmetric
print("Bad share by savings code:", g.groupby("savings")["bad"].mean().round(2).to_dict())   # bad rate of each savings code
X = pd.get_dummies(g.drop(columns=["class", "bad", "personal_status_sex"]), drop_first=True, dtype=int)   # one-hot encode
print("Model-ready table:", X.shape)                   # rows x columns
assert round(g["credit_amount_dm"].skew(), 2) == 1.95 and round(g["log_credit_amount"].skew(), 2) == 0.13   # course values
assert X.shape == (1000, 47)                           # course value'''))
    C.append(md("""**How to read the output.** Skew falls from 1.95 to 0.13 after the log. Applicants with A65 (unknown savings) have a bad rate of 0.17, close to the
richest savers: imputing A65 as 'missing' would destroy information. The model-ready table has 1,000 rows × 47 columns. Amounts are 1990s
Deutsche Mark, not rupees."""))
    C.append(md("""## Cleaning log and the clean file
No row was removed in Track A: the log still records every step, and it must reconcile."""))
    C.append(code('''log = pd.DataFrame([                                   # one row per step
    {"step": 1, "change": "load with 21 column names", "rows_before": 1000, "rows_removed": 0, "rows_after": len(g)},
    {"step": 2, "change": "count 'none' codes (A14, A65, A124); kept as categories", "rows_before": len(g), "rows_removed": 0, "rows_after": len(g)},
    {"step": 3, "change": "add bad, log_credit_amount, sex; one-hot table X (1000 x 47)", "rows_before": len(g), "rows_removed": 0, "rows_after": len(X)},
])
print(log.to_string(index=False))                      # show the log
assert (log["rows_before"] - log["rows_removed"] == log["rows_after"]).all()   # each row balances
g.to_csv(os.path.join(OUT, "trackA_prepared.csv"), index=False)   # save the prepared table
log.to_csv(os.path.join(OUT, "trackA_cleaning_log.csv"), index=False)   # save the log
print("Saved:", sorted(os.listdir(OUT)))               # list the saved files'''))
    C.append(md("**How to read the output.** 1,000 rows in, 1,000 rows out: every step balances. The prepared file has the codes, `bad`, the log amount and `sex`."))
    C.append(md(YOURTURN + "\n\n1. What is the bad share for each `checking_status` code?\n2. How many applicants are foreign workers (`foreign_worker == \"A201\"`)?"))
    C.append(code('''# 1. Bad share by checking-account code
print(g.groupby("checking_status")["bad"].mean().round(2))   # mean of 0/1 = share of bad loans''' if solved else "# 1. Your code here\n"))
    C.append(code('''# 2. Foreign workers
print(int((g["foreign_worker"] == "A201").sum()))      # True/False per applicant, summed''' if solved else "# 2. Your code here\n"))
    return C

# ================================================================= TRACK C
def track_c(solved):
    C = []
    RAWURL = "https://raw.githubusercontent.com/slxnjdhv/data-mining-bsc-economics/main/labs/week04/l1_eda_nfhs_dashboard/data/nfhs5_districts_long.csv"
    C.append(md(header("preparing the NFHS-5 district file", "Track C (district development)",
        "NFHS-5 Phase 1 district fact sheets (IIPS and MoHFW), compiled by Pratap Vardhan, licence CC BY 4.0: 104 indicators for 341 districts, "
        "in long format. The notebook reads it from the course GitHub repository.", "under a minute", "p2_track_c_colab")))
    C.append(md("## 0 · Set up and get the data\nThe file is read straight from GitHub (4 MB), or from the course folder when the notebook runs there."))
    C.append(code(f'''import os                                              # files and folders
import pandas as pd                                    # tables (DataFrames)
pd.set_option("display.width", 130)                    # print wide tables on one line
OUT = "p2_outputs"                                     # folder for what we save
os.makedirs(OUT, exist_ok=True)                        # create it
URL = "{RAWURL}"   # the course copy on GitHub
{FIND_UP}

FILE = find_up("labs", "week04", "l1_eda_nfhs_dashboard", "data", "nfhs5_districts_long.csv")   # the course folder copy, if any
long = pd.read_csv(FILE if FILE else URL)              # read the local copy, else the GitHub copy
print("Read from", "the course folder" if FILE else "GitHub")   # say which one'''))
    C.append(md("""## 1 · Check the dataset
Shape, column names, types, missing values and duplicates. The **key** of a long file is State + District + Indicator: each combination must
appear once."""))
    C.append(code('''print("Shape:", long.shape)                            # rows and columns
print("Columns:", list(long.columns))                  # column names
print(long.dtypes.to_string())                         # type of each column
print("Missing values per column:"); print(long.isna().sum().to_string())   # empty cells per column
key_dups = int(long.duplicated(subset=["State", "District", "Indicator"]).sum())   # repeated keys
print("Exact duplicate rows:", int(long.duplicated().sum()), "| repeated State+District+Indicator:", key_dups)   # duplicates
assert long.shape == (35464, 8)                        # 341 districts x 104 indicators, 8 columns
assert int(long["NFHS-5"].isna().sum()) == 2018 and int(long["NFHS-4"].isna().sum()) == 16427   # course counts
assert key_dups == 0                                   # every key once
print("All checks passed.")                            # we only get here if every assert is true'''))
    C.append(md("**How to read the output.** 35,464 rows = 341 × 104. NFHS-5 is blank in 2,018 rows, NFHS-4 in 16,427 (46%). No key is repeated."))
    C.append(md("""## Step 1 · Notes, missing values and the key
**What and why.** Each indicator text starts with its number ('73. Children under 5 …'); a **regular expression** `^(\\d+)\\.` (digits at the
start, then a dot) pulls it out. The notes say when a value rests on too few cases. And we check whether a district name is unique."""))
    C.append(code('''long["num"] = long["Indicator"].str.extract(r"^(\\d+)\\.")[0].astype(int)   # the indicator number, e.g. 73
note = long["NFHS-5-note"].fillna("")                  # empty notes become empty text
print("districts (State + District):", long[["State", "District"]].drop_duplicates().shape[0], "| names:", long["District"].nunique())   # 341 vs 340
print("names in two states:", long.groupby("District")["State"].nunique().loc[lambda s: s > 1].index.tolist())   # which name
n_hidden = int(note.str.startswith("Percentage not shown").sum())   # values not shown (fewer than 25 cases)
n_caution = int(note.str.startswith("Based on 25-49").sum())   # values on 25-49 cases
print("not shown:", n_hidden, "| caution (25-49 cases):", n_caution)   # show both
no4_d = long.groupby(["State", "District"])["NFHS-4"].apply(lambda s: s.isna().all()).sum()   # districts with no NFHS-4 at all
no4_i = long.groupby("num")["NFHS-4"].apply(lambda s: s.isna().all()).sum()   # indicators never in NFHS-4
print("districts without NFHS-4:", no4_d, "| indicators without NFHS-4:", no4_i)   # why NFHS-4 is so empty
assert (n_hidden, n_caution, no4_d, no4_i) == (2016, 2720, 79, 26)   # course counts'''))
    C.append(md("""**How to read the output.** 'Aurangabad' is a district in Bihar and in Maharashtra, so the key is **State + District** (341), never the name
alone. 2,016 values are 'not shown' (already blank) and 2,720 rest on 25–49 cases (use with caution). NFHS-4 is missing for 79 newer
districts and 26 indicators."""))
    C.append(md("""## Step 2 · Keep 8 indicators and pivot to one row per district
**What and why.** The dashboard and models need **one row per district** and one column per indicator. `pivot_table` does this reshape.
`mask` blanks 'not shown' values (a rule made explicit), and a 0/1 **flag column** keeps the caution note next to the value."""))
    C.append(code('''IND = {73: "stunted_pct", 74: "wasted_pct", 15: "women_school10_pct", 10: "clean_fuel_pct", 9: "sanitation_pct",   # number -> name
       81: "child_anaemia_pct", 49: "full_vaccination_pct", 39: "oop_delivery_rs"}
c = long[long["num"].isin(IND)].copy()                 # keep the 8 indicators
c["value"] = c["NFHS-5"].mask(c["NFHS-5-note"].fillna("").str.startswith("Percentage not shown"))   # not shown -> NaN
wide = c.pivot_table(index=["State", "District"], columns="num", values="value").rename(columns=IND)[list(IND.values())]   # long -> wide
c["caution"] = c["NFHS-5-note"].fillna("").str.startswith("Based on 25-49")   # True if based on 25-49 cases
flags = c.pivot_table(index=["State", "District"], columns="num", values="caution", aggfunc="max")   # the same pivot for the notes
for k in (49, 39):                                     # vaccination and out-of-pocket cost have many notes
    wide[f"{IND[k]}_caution"] = flags[k].astype(int)   # add a 0/1 flag column
wide = wide.reset_index()                              # State and District back as normal columns
print("Long rows kept:", len(c), "| wide:", wide.shape)   # sizes
print(wide.isna().sum().loc[lambda s: s > 0].to_string())   # columns with missing values
print(wide[["full_vaccination_pct_caution", "oop_delivery_rs_caution"]].sum().to_string())   # how many flags
assert len(c) == 2728 and wide.shape == (341, 12)      # course counts'''))
    C.append(md("""**How to read the output.** 2,728 long rows (341 × 8) became 341 wide rows × 12 columns. Full vaccination is missing in 8 districts and carries a
caution flag in 140; one out-of-pocket value is missing and stays missing (no imputation here)."""))
    C.append(md("## Cleaning log and the clean file\nThe log records the filter and the reshape; the reshape is checked with 341 × 8 = 2,728."))
    C.append(code('''log = pd.DataFrame([                                   # one row per change
    {"step": 1, "change": "keep 8 of 104 indicators", "rows_before": len(long), "rows_removed": len(long) - len(c), "rows_after": len(c)},
    {"step": 2, "change": "pivot long -> wide (8 rows per district become 1)", "rows_before": len(c), "rows_removed": len(c) - len(wide), "rows_after": len(wide)},
])
print(log.to_string(index=False))                      # show the log
assert (log["rows_before"] - log["rows_removed"] == log["rows_after"]).all()   # each row balances
assert len(wide) * len(IND) == len(c)                  # 341 x 8 = 2,728: nothing lost in the reshape
wide.to_csv(os.path.join(OUT, "trackC_prepared.csv"), index=False)   # save the clean table
log.to_csv(os.path.join(OUT, "trackC_cleaning_log.csv"), index=False)   # save the log
print("Saved:", sorted(os.listdir(OUT)))               # list the saved files'''))
    C.append(md("**How to read the output.** 35,464 → 2,728 → 341 rows, and 341 × 8 = 2,728 proves the pivot lost nothing."))
    C.append(md(YOURTURN + "\n\n1. Which five districts have the highest stunting (`stunted_pct`)?\n2. How many districts have full vaccination below 70%?"))
    C.append(code('''# 1. Five districts with the highest stunting
print(wide.nlargest(5, "stunted_pct")[["State", "District", "stunted_pct"]].to_string(index=False))   # top 5 rows''' if solved else "# 1. Your code here\n"))
    C.append(code('''# 2. Districts with full vaccination below 70%
print(int((wide["full_vaccination_pct"] < 70).sum()))   # NaN counts as False''' if solved else "# 2. Your code here\n"))
    return C

# ================================================================= TRACK D
def track_d(solved):
    C = []
    C.append(md(header("preparing Polish bankruptcy ratios", "Track D (firm distress)",
        "UCI Polish Companies Bankruptcy (Tomczak 2016), licence CC BY 4.0: 64 financial ratios (Attr1–Attr64) for Polish firms, five files by "
        "forecast horizon, in ARFF format ('?' = missing). <https://archive.ics.uci.edu/dataset/365>", "under a minute", "p2_track_d_colab")))
    C.append(md("## 0 · Set up and get the data\nWe need pandas, NumPy and `scipy.io.arff` (it reads ARFF files). The zip from UCI is 9 MB."))
    C.append(code('''import numpy as np                                     # numbers and maths
import pandas as pd                                    # tables (DataFrames)
from scipy.io import arff                              # reads the ARFF files
pd.set_option("display.width", 130)                    # print wide tables on one line
OUT = "p2_outputs"                                     # folder for what we save'''))
    C.append(code(get_uci("FIRST", '"polish_bankruptcy", "1year.arff"', "https://archive.ics.uci.edu/static/public/365/polish+companies+bankruptcy+data.zip",
                          "polish_bankruptcy.zip", '"1year.arff"') + '\nFOLDER = os.path.dirname(FIRST)                        # the folder with all five files\nos.makedirs(OUT, exist_ok=True)                        # the output folder'))
    C.append(md("""## Step 1 · Load the five files and stack them
**What and why.** Each file is one forecast horizon (1year … 5year). The label `class` arrives as **bytes** (b'0', b'1'); `.str.decode("utf-8")`
turns bytes into text and `astype(int)` into 0/1. We remember the file in a column, then stack the five tables."""))
    C.append(code('''frames = []                                            # one table per file
for k in range(1, 6):                                  # k = 1, 2, 3, 4, 5
    data, meta = arff.loadarff(os.path.join(FOLDER, f"{k}year.arff"))   # read one ARFF file
    f = pd.DataFrame(data)                             # into a DataFrame
    f["bankrupt"] = f["class"].str.decode("utf-8").astype(int)   # bytes -> text -> 0/1
    f["file"] = f"{k}year"                             # remember the file
    frames.append(f.drop(columns="class"))             # keep it, without the old label
p = pd.concat(frames, ignore_index=True)               # stack the five tables
ratios = [c for c in p.columns if c.startswith("Attr")]   # the 64 ratio columns
print(p.groupby("file")["bankrupt"].agg(["size", "mean"]).round(3).to_string())   # rows and bankrupt share per file'''))
    C.append(md("**How to read the output.** 5,910 to 10,503 firm-years per file; the bankrupt share rises from 3.9% (1year) to 6.9% (5year)."))
    C.append(md("## 2 · Check the dataset\nShape, column types, missing values, duplicates and the class balance, with `assert` checks on the course counts."))
    C.append(code('''print("Shape:", p.shape)                               # rows and columns
print(p.dtypes.value_counts().to_string())             # 64 float ratios, the label and the file name
miss_cells = int(p[ratios].isna().sum().sum())         # empty ratio cells
miss_rows = int(p[ratios].isna().any(axis=1).sum())    # rows with at least one empty ratio
print("Missing cells:", miss_cells, "| rows with any missing:", miss_rows)   # size of the gaps
dups = int(p.duplicated().sum())                       # exact duplicate rows
print("Exact duplicate rows:", dups, "| bankrupt share: {:.1%}".format(p["bankrupt"].mean()))   # copies and class balance
assert p.shape == (43405, 66)                          # 64 ratios + bankrupt + file
assert (miss_cells, miss_rows, dups) == (41322, 23438, 401)   # course counts
print("All checks passed.")                            # we only get here if every assert is true'''))
    C.append(md("""**How to read the output.** 43,405 firm-years, only 4.8% bankrupt: a model that always says 'not bankrupt' is 95% accurate, so accuracy will
mislead. 54% of rows have a gap, so dropping incomplete rows would throw away more than half the data. 401 rows are exact copies."""))
    C.append(md("""## Step 2 · Missing values per ratio
**What and why.** Instead of dropping rows we decide **per ratio**. A ratio missing in almost half the rows needs a decision of its own; the others
can later be filled with the median of the training data plus a 0/1 flag (median imputation)."""))
    C.append(code('''miss = p[ratios].isna().mean().mul(100).round(1).sort_values(ascending=False)   # % missing per ratio, largest first
print(miss.head(6).to_string())                        # the six most-missing ratios
assert miss["Attr37"] == 43.7                          # course value'''))
    C.append(md("**How to read the output.** Attr37 is missing in 43.7% of rows (drop it, or keep it with a flag); the rest are missing in under 14%."))
    C.append(md("""## Step 3 · Extreme values and winsorising
**What and why.** A ratio explodes when its denominator is near zero. `describe` with percentiles shows the spread; **winsorising** with `clip`
pulls every value below the 1st percentile up to it and every value above the 99th down to it. No firm is deleted."""))
    C.append(code('''d = p[ratios].describe(percentiles=[.01, .5, .99]).T   # one row per ratio: min, 1%, median, 99%, max ...
print("Ratios with max > 1,000 x their 99th percentile:", int((d["max"].abs() > 1000 * d["99%"].abs()).sum()))   # how many explode
print(d.loc[["Attr1", "Attr2", "Attr27"], ["min", "1%", "50%", "99%", "max"]].round(2).to_string())   # three examples
w = p[ratios].clip(p[ratios].quantile(.01), p[ratios].quantile(.99), axis=1)   # winsorise every ratio at 1% and 99%
print("Attr27 SD before and after:", round(p["Attr27"].std(), 1), "->", round(w["Attr27"].std(), 1))   # spread before and after
assert int((d["max"].abs() > 1000 * d["99%"].abs()).sum()) == 33   # course count'''))
    C.append(md("""**How to read the output.** 33 of 64 ratios have a maximum more than 1,000 times their 99th percentile. Attr27 runs from −259,010 to 4,208,800,
but winsorising cuts its SD from 35,012 to 764. Later in the course, compute these percentiles (and medians) on the **training** data only,
so the clean file below keeps the raw ratios."""))
    C.append(md("## Cleaning log and the clean file\nThe only rows we remove are the 401 exact duplicates. The log must reconcile."))
    C.append(code('''clean = p.drop_duplicates().reset_index(drop=True)     # remove the exact copies
log = pd.DataFrame([                                   # one row per change
    {"step": 1, "change": "stack the five files", "rows_before": len(p), "rows_removed": 0, "rows_after": len(p)},
    {"step": 2, "change": "drop exact duplicate rows", "rows_before": len(p), "rows_removed": len(p) - len(clean), "rows_after": len(clean)},
    {"step": 3, "change": "winsorise 1%/99% (shown; to be fitted on training data later)", "rows_before": len(clean), "rows_removed": 0, "rows_after": len(clean)},
])
print(log.to_string(index=False))                      # show the log
assert (log["rows_before"] - log["rows_removed"] == log["rows_after"]).all() and len(clean) == 43004   # balances; course count
clean.to_csv(os.path.join(OUT, "trackD_clean.csv.gz"), index=False, compression="gzip")   # save the clean file (compressed)
log.to_csv(os.path.join(OUT, "trackD_cleaning_log.csv"), index=False)   # save the log
print("Saved:", sorted(os.listdir(OUT)))               # list the saved files'''))
    C.append(md("**How to read the output.** 43,405 − 401 = 43,004 firm-years in the clean file; the gaps are kept as NaN for now, to be filled on the training data."))
    C.append(md(YOURTURN + "\n\n1. Is Attr37 missing more often for bankrupt firms? Compare the missing share by `bankrupt`.\n2. What is the median of Attr1 for bankrupt and for other firms?"))
    C.append(code('''# 1. Missing share of Attr37 by outcome
print(clean.groupby("bankrupt")["Attr37"].apply(lambda s: s.isna().mean()).round(3))   # share missing in each group''' if solved else "# 1. Your code here\n"))
    C.append(code('''# 2. Median Attr1 (net profit / total assets) by outcome
print(clean.groupby("bankrupt")["Attr1"].median().round(3))   # the median is not moved by extreme values''' if solved else "# 2. Your code here\n"))
    return C

# ================================================================= build
TRACKS = {"b": track_b, "a": track_a, "c": track_c, "d": track_d}
META = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"}, "colab": {"provenance": []}}

def write(cells, path):
    nb = new_notebook(cells=cells, metadata=META)
    nbformat.write(nb, path)

def main(run=True):
    from nbclient import NotebookClient
    for k, fn in TRACKS.items():
        stu = os.path.join(HERE, f"p2_track_{k}_colab.ipynb")
        sol = os.path.join(HERE, f"p2_track_{k}_colab_solved.ipynb")
        write(fn(False), stu)
        write(fn(True), sol)
        print("wrote", os.path.basename(stu), "and", os.path.basename(sol))
        if run:
            nb = nbformat.read(sol, as_version=4)
            NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": HERE}}).execute()
            nbformat.write(nb, sol)
            errs = [o for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error"]
            print("  executed", os.path.basename(sol), "| code cells:", sum(c.cell_type == "code" for c in nb.cells), "| errors:", len(errs))
    for d in ("p2_outputs", "data_p2"):                # what the notebooks wrote next to themselves
        shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)

if __name__ == "__main__":
    main(run="--no-run" not in sys.argv)
