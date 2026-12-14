"""Week 1 website: click any line of a SQL code block to see what it does, in a panel beside the code.

Every <pre><code class="language-sql"> block on week01_databases_sql.html becomes:
  code (left, each line clickable, keywords coloured)  |  explanation panel (right; below on phones)
The panel shows a summary of the query and the order SQL runs it in, then one explanation per clicked line,
with Prev / Next buttons and arrow keys to step through.

Safe to re-run: earlier wrappers, CSS and JS are removed first and the original code is restored from the lines.
Numbers quoted in the explanations were checked against labs/week01/lab1_build_database/data/week01_society.sql."""
import html, os, re

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()

# ------------------------------------------------------------------ explanations
# One entry per NON-BLANK line of each block, in order: "text" or ("text", "watch out").
# Markup: `code`, **bold**.
FROM_L = "Take the rows from the `loans` table: 16 loans in all."
FROM_B = "Take the rows from the `borrowers` table: 12 people in all."
FROM_LA = ("Take the rows from `loans`, and give the table the short name **l**. "
           "From now on `l.amount` means the amount column of loans.")
JOIN_B = ("Bring in `borrowers` (short name **b**) and glue each loan to the person who took it. "
          "The match rule after **ON**: the loan's `borrower_id` must equal the borrower's `borrower_id`.",
          "Leave out ON and every loan is paired with every borrower: 16 × 12 = 192 rows of nonsense.")
JOIN_S = ("Bring in the `states` table (short name **s**) so each row also gets its **region**. "
          "Match rule: the state written in `states` equals the borrower's state.")

BLOCKS = [
 {"sum": "The Tuesday lab's build script in MySQL 8: make the database `week01`, then three CREATE TABLE commands. "
         "They build three empty tables and write down the rules every row must follow. No data goes in yet.",
  "lines": [
   "Make a new, empty database called `week01`. In MySQL a database is also called a **schema**.",
   ("**USE week01** means: every table named from now on is inside `week01`.",
    "In Workbench, forgetting this gives Error Code 1046, No database selected."),
   "Start a new table called `borrowers`: one row per person.",
   ("`borrower_id` holds text of up to 5 characters (**VARCHAR(5)**), such as B01. **PRIMARY KEY** means it is unique and never empty, so it names exactly one person.",
    "Do not use the name as the key: two people can share a name."),
   "`name` is text of up to 40 characters. **NOT NULL** means the database refuses a borrower with no name.",
   "`state` is text and cannot be left empty either.",
   ("`age` is a whole number (**INT**). **CHECK (age >= 18)** refuses anyone under 18.",
    "A CHECK is a rule the database tests on every new row. A wrong row is refused, not saved."),
   "`income_lakh` is an exact decimal, **DECIMAL(4,1)**: up to 4 digits, 1 after the point, such as 12.0. Yearly income in Rs lakh. The text after `--` is a comment; the database ignores it.",
   "`occupation` is text with no rule, so it may be left empty. The `);` closes the table.",
   "Start the second table, `loans`: one row per loan.",
   "`loan_id` such as L101 is the primary key of loans: every loan has its own ID.",
   "`borrower_id` says who took the loan. It must be given (NOT NULL); the last line of the table makes it a foreign key.",
   "`amount` is a whole number in Rs thousand. It must be there (NOT NULL) and must be above zero (CHECK).",
   "`purpose` is text: Agriculture, MSME, Housing, Education or Vehicle.",
   "`rate` is the interest rate, % a year, an exact decimal.",
   ("`status` must be one of three words: Active, Repaid or Default. **IN (...)** lists the allowed values.",
    "MySQL compares text without regard to capitals, so it would let 'default' through and store it in small letters. Type the three words exactly."),
   ("**FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)** makes `borrower_id` a **foreign key**: the ID must already exist in `borrowers`. "
    "This is why a loan for B99, a person who does not exist, is refused (MySQL Error Code 1452).",
    "Write it on its own line. MySQL 8 ignores REFERENCES written at the end of the column line."),
   "Start the third table, `states`, a small lookup table.",
   "`state` is the primary key: each state is listed once.",
   "`region` (North, South, ...) must be filled in. Joining on `state` later lets us total loans by region.",
  ]},
 {"sum": "The simplest query: show every column and every row of one table.",
  "lines": [
   "**SELECT \\*** means \"all columns\". The star saves typing every column name.",
   ("**FROM borrowers** says which table to read. The `;` ends the statement. Output: 12 rows.",
    "On a real table with millions of rows, add LIMIT so you do not print all of them."),
  ]},
 {"sum": "The same idea for the loans table: show all of it.",
  "lines": [
   "**SELECT \\***: all columns.",
   "**FROM loans**: read the loans table. Output: 16 rows, one per loan.",
  ]},
 {"sum": "The pattern of almost every query. You write the parts in this order; only SELECT and FROM are required.",
  "lines": [
   "**SELECT**: which columns to show, separated by commas.",
   "**FROM**: which table to read. SQL actually starts here.",
   "**WHERE**: which rows to keep. Rows that fail the condition are dropped.",
   "**ORDER BY**: sort the result. Add **DESC** for largest first; the default (ASC) is smallest first.",
   ("**LIMIT n**: show only the first n rows.",
    "Without ORDER BY the database may return rows in any order, so 'the first n' means nothing."),
  ]},
 {"sum": "Who earns more than Rs 6 lakh a year, richest first? Result: 6 people.",
  "lines": [
   "Show three columns only: name, state and income.",
   FROM_B,
   ("**WHERE income_lakh > 6** keeps only people earning more than Rs 6 lakh.",
    "`> 6` leaves out someone earning exactly 6. Use `>= 6` to include them."),
   "Sort by income, **DESC** = largest first.",
  ]},
 {"sum": "MSME or vehicle loans above Rs 1 lakh, largest first. Result: 4 loans.",
  "lines": [
   "Show the loan ID, its purpose and its amount.",
   FROM_L,
   ("Keep a loan if its purpose is MSME **or** Vehicle, **and** its amount is above 100 (Rs thousand = Rs 1 lakh).",
    "The brackets matter. Without them SQL does AND first, so every Vehicle loan would pass, whatever its size."),
   "Largest loans first.",
  ]},
 {"sum": "The three largest loans: a \"top 3\" query.",
  "lines": [
   "Show the loan ID, who took it, and the amount.",
   FROM_L,
   "Sort from the largest amount down: L108 (650) comes first.",
   ("**LIMIT 3** keeps only the first three rows of the sorted list: L108, L112 and L104.",
    "Sort first, then cut. LIMIT without ORDER BY gives any 3 rows."),
  ]},
 {"sum": "Summary numbers for the whole loan book in one row: how many loans, the total, the average and the largest.",
  "lines": [
   ("**COUNT(\\*)** counts rows (16). **SUM** adds the amounts (3,725 = Rs 37.25 lakh). **AVG** is the mean, "
    "**ROUND(..., 1)** keeps one decimal, and **MAX** is the largest. **AS** gives each result a column name.",
    "These are aggregate functions: many rows go in, one number comes out."),
   FROM_L,
  ]},
 {"sum": "The same summary, but one row per purpose: how many loans of each kind, and their average size.",
  "lines": [
   "For each purpose: the number of loans and the average amount (one decimal).",
   FROM_L,
   ("**GROUP BY purpose** puts loans with the same purpose into one pile; COUNT and AVG are worked out for each pile. "
    "Five purposes, so five rows.",
    "Every column in SELECT must be either in GROUP BY or inside a function like COUNT or AVG."),
   "Show the purpose with the largest average loan first. You can sort by the new name `avg_k`.",
  ]},
 {"sum": "Average loan by purpose, counting only loans that are not in default, and showing only purposes whose average is above Rs 2 lakh.",
  "lines": [
   "Show each purpose and its average loan.",
   FROM_L,
   ("**WHERE status <> 'Default'** drops the 4 defaulted loans **before** grouping. `<>` means \"not equal\".",
    "WHERE filters single rows, before the groups are made."),
   "Make one group per purpose.",
   ("**HAVING AVG(amount) > 200** drops whole groups **after** grouping: only purposes with an average above 200 stay. "
    "MSME (average 122) is dropped.",
    "WHERE cannot use AVG, because the average does not exist yet when WHERE runs. That is what HAVING is for."),
   "Largest average first: Housing 460, Education 350, Agriculture 300, Vehicle 220.",
  ]},
 {"sum": "Join two tables: list each defaulted loan with the name and state of the person who took it.",
  "lines": [
   "Columns from both tables: `l.` columns come from loans, `b.` columns from borrowers.",
   FROM_LA,
   JOIN_B,
   ("Keep only loans in default: 4 rows.",
    "`l.status` tells SQL which table's status column you mean."),
  ]},
 {"sum": "Find borrowers who have **no** loan. A LEFT JOIN keeps every borrower, and the ones without a match are the answer.",
  "lines": [
   "Show the borrower's ID and name.",
   "Start from `borrowers` (short name b), because we want to keep every person.",
   ("**LEFT JOIN** keeps every borrower even if no loan matches. For a person with no loan, the loan columns are filled with **NULL** (empty).",
    "A plain JOIN would drop that person, and you could never find them."),
   ("**WHERE l.loan_id IS NULL** keeps only the rows where no loan was found. Result: Pooja Sharma.",
    "Write `IS NULL`, not `= NULL`. Nothing is ever equal to NULL, so `= NULL` returns 0 rows."),
  ]},
 {"sum": "Join, then group: the number of loans and the average loan in each borrower's state.",
  "lines": [
   "For each state: the number of loans and the average loan amount.",
   FROM_LA,
   JOIN_B,
   ("Group by the borrower's state: the state lives in `borrowers`, which is why we needed the join. 9 states have loans.",),
   ("Highest average first.",
    "A state with one big loan can top this list. Check `n_loans` before drawing conclusions."),
  ]},
 {"sum": "Three tables in one query: loans → borrowers → states, then totals by region.",
  "lines": [
   "For each region: the number of loans and the total amount.",
   FROM_LA,
   JOIN_B,
   JOIN_S,
   "One group per region: 5 regions.",
   "Largest total first.",
  ]},
 {"sum": "A trap: adding up borrower income **after** joining to loans gives the wrong answer, 108.8 instead of 78.1.",
  "lines": [
   ("Add up the income column, from the borrowers table.",
    "The answer, 108.8, is too big. See the next line."),
   "Start from borrowers (short name b).",
   ("After the join there is one row per **loan** (16 rows). Someone with three loans appears three times, so their income is added three times. "
    "Pooja, with no loan, disappears.",
    "Always ask: what does one row mean after the join? Here it is one loan, not one person."),
  ]},
 {"sum": "The right way: add up income in the borrowers table itself, where each person is one row. Answer: 78.1.",
  "lines": [
   "Add up income once per person.",
   "Read `borrowers` directly, with no join, so nobody is counted twice.",
  ]},
 {"sum": "Practice answer: loans with an interest rate from 9% to 11%, lowest rate first. Result: 5 loans.",
  "lines": [
   "Show the loan ID and its rate.",
   FROM_L,
   ("**BETWEEN 9 AND 11** keeps rates from 9 to 11, **including** 9 and 11 themselves.",
    "It is the same as `rate >= 9 AND rate <= 11`."),
   "Sort by rate, smallest first (ASC is the default).",
  ]},
 {"sum": "Practice answer: how many loans have each status?",
  "lines": [
   "For each status, count the loans.",
   FROM_L,
   ("One group per status: Active 8, Default 4, Repaid 4.",
    "There is no ORDER BY, so the rows may come out in any order."),
  ]},
 {"sum": "Practice answer: total lending per purpose, showing only purposes above Rs 5 lakh in total.",
  "lines": [
   "For each purpose, the total amount lent.",
   FROM_L,
   "One group per purpose.",
   ("**HAVING SUM(amount) > 500** keeps groups whose total is above 500 (Rs thousand): Agriculture 1,295, Housing 920 and MSME 610.",
    "This is a condition on a total, so it needs HAVING, not WHERE."),
  ]},
 {"sum": "Practice answer: how many loans each person has, including people with **zero** loans.",
  "lines": [
   ("Show the name and the number of loans. **COUNT(l.loan_id)** counts only real loans, so a person with no loan gets 0.",
    "COUNT(\\*) would count the empty row and give Pooja 1 loan instead of 0."),
   "Start from borrowers, so everyone is kept.",
   "LEFT JOIN: people without a loan stay in, with NULL in the loan columns.",
   ("One group per person. Grouping by the ID, not the name, keeps two people with the same name apart.",),
   "Most loans first; people with the same number are sorted by name.",
  ]},
 {"sum": "Practice answer: the share of loans in default, by region. A CASE turns each loan into 1 (default) or 0, and the average of those is the default rate.",
  "lines": [
   ("**CASE WHEN ... THEN 1.0 ELSE 0 END** gives 1 for a defaulted loan and 0 for any other. "
    "The average of 1s and 0s is the share of 1s: the default rate. ROUND keeps 3 decimals.",
    "Write 1.0, not 1. In some databases 1 and 0 make a whole-number average that rounds to 0."),
   FROM_LA,
   JOIN_B,
   JOIN_S,
   "One group per region.",
   "Highest default rate first.",
  ]},
]

# ------------------------------------------------------------------ helpers
ORDER = [("LEFT JOIN", "FROM"), ("JOIN", "FROM"), ("FROM", "FROM"), ("WHERE", "WHERE"), ("GROUP BY", "GROUP BY"),
         ("HAVING", "HAVING"), ("SELECT", "SELECT"), ("ORDER BY", "ORDER BY"), ("LIMIT", "LIMIT")]
RUN = ["FROM", "WHERE", "GROUP BY", "HAVING", "SELECT", "ORDER BY", "LIMIT"]
ORD = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th"]

def clause(line):
    t = line.strip().upper()
    for kw, c in ORDER:
        if t.startswith(kw): return c
    return None

def md(t):
    t = html.escape(t, quote=False).replace("\\*", "*")
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)

KW = (r"\b(CREATE TABLE|PRIMARY KEY|NOT NULL|REFERENCES|CHECK|INTEGER|TEXT|REAL|SELECT|FROM|WHERE|GROUP BY|HAVING|"
      r"ORDER BY|LIMIT|LEFT JOIN|JOIN|ON|AND|OR|AS|IN|IS|NULL|NOT|BETWEEN|COUNT|SUM|AVG|MIN|MAX|ROUND|DESC|ASC|"
      r"CASE|WHEN|THEN|ELSE|END)\b")

def colour(line):
    """Escaped, coloured HTML for one raw line (comment, strings, keywords, numbers)."""
    code, cm = line, ""
    if "--" in line:
        i = line.index("--"); code, cm = line[:i], line[i:]
    parts = re.split(r"('[^']*')", code)
    out = []
    for p in parts:
        if p.startswith("'") and p.endswith("'") and len(p) > 1:
            out.append(f'<span class="str">{html.escape(p, quote=False)}</span>'); continue
        e = html.escape(p, quote=False)
        e = re.sub(KW, r'<span class="kw">\1</span>', e)
        e = re.sub(r"(^|[\s(,=])(\d+(?:\.\d+)?)(?=[\s),;]|$)", r'\1<span class="num">\2</span>', e)
        out.append(e)
    if cm: out.append(f'<span class="cm">{html.escape(cm, quote=False)}</span>')
    return "".join(out)

# ------------------------------------------------------------------ remove an earlier run
def unwrap(m):
    inner = m.group(1)
    lines = re.findall(r'<span class="cx-l[^"]*"[^>]*>(.*?)</span><!--/l-->', inner, re.S)
    raw = [html.unescape(re.sub(r"<[^>]+>", "", l)) for l in lines]
    return '<pre><code class="language-sql">' + html.escape("\n".join(raw) + "\n", quote=False) + "</code></pre>"

s = re.sub(r'<!--cx-start \d+-->.*?<code class="language-sql cx-src">(.*?)</code>.*?<!--cx-end \d+-->', unwrap, s, flags=re.S)
s = re.sub(r"/\*cx-css-start\*/.*?/\*cx-css-end\*/", "", s, flags=re.S)
s = re.sub(r"\n?<script>/\*cx-js-start\*/.*?/\*cx-js-end\*/</script>", "", s, flags=re.S)

# ------------------------------------------------------------------ wrap every block
blocks = list(re.finditer(r'<pre><code class="language-sql">(.*?)</code></pre>', s, re.S))
assert len(blocks) == len(BLOCKS), (len(blocks), len(BLOCKS))
out, pos = [], 0
for n, (m, spec) in enumerate(zip(blocks, BLOCKS)):
    raw = html.unescape(m.group(1)).rstrip("\n").split("\n")
    real = [l for l in raw if l.strip()]
    assert len(real) == len(spec["lines"]), (n, len(real), len(spec["lines"]), real)
    used = []
    for l in real:
        c = clause(l)
        if c and c not in used: used.append(c)
    run_order = [c for c in RUN if c in used]
    spans, notes, k = [], [], 0
    for l in raw:
        if not l.strip():
            spans.append('<span class="cx-l cx-blank"></span><!--/l-->'); continue
        e = spec["lines"][k]
        text, tip = (e, None) if isinstance(e, str) else (e[0], e[1] if len(e) > 1 else None)
        c = clause(l)
        tag = (f"Runs {ORD[run_order.index(c)]} of {len(run_order)}" if c and len(run_order) > 1 else "")
        spans.append(f'<span class="cx-l" data-k="{k}" tabindex="0" role="button">{colour(l)}</span><!--/l-->')
        notes.append(f'<div class="cx-note" data-k="{k}" hidden>'
                     f'<div class="cx-line"><code>{html.escape(l.strip(), quote=False)}</code>'
                     + (f'<span class="cx-tag">{tag}</span>' if tag else "") + "</div>"
                     f"<p>{md(text)}</p>" + (f'<p class="cx-tip"><b>Watch out:</b> {md(tip)}</p>' if tip else "") + "</div>")
        k += 1
    order_html = ""
    if len(run_order) > 1:
        order_html = ('<p class="cx-order"><b>SQL runs it in this order:</b> '
                      + ' <span aria-hidden="true">&rarr;</span> '.join(f"<span>{c}</span>" for c in run_order) + "</p>")
    panel = (f'<aside class="cx-ex" aria-live="polite">'
             f'<div class="cx-head"><span class="cx-badge">Line by line</span>'
             f'<span class="cx-count">{k} lines</span></div>'
             f'<div class="cx-intro"><p>{md(spec["sum"])}</p>{order_html}'
             f'<p class="cx-hint">Click any line of the code to see what it does.</p></div>'
             + "".join(notes) +
             '<div class="cx-nav"><button type="button" class="cx-prev">&larr; Prev</button>'
             '<button type="button" class="cx-all">Overview</button>'
             '<button type="button" class="cx-next">Next &rarr;</button></div></aside>')
    wrapped = (f'<!--cx-start {n}--><div class="cx"><div class="cx-code"><pre><code class="language-sql cx-src">'
               + "".join(spans) + f"</code></pre></div>{panel}</div><!--cx-end {n}-->")
    out.append(s[pos:m.start()]); out.append(wrapped); pos = m.end()
out.append(s[pos:]); s = "".join(out)

CSS = """/*cx-css-start*/
.cx{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:12px;align-items:start;margin:10px 0 14px}
@media (max-width:760px){.cx{grid-template-columns:1fr}}
.cx-code pre{white-space:pre;overflow-x:auto;padding:8px 0}
.cx-l{display:block;padding:1px 12px;border-left:3px solid transparent;cursor:pointer;min-height:1.35em;white-space:pre}
.cx-l:hover{background:var(--accent-soft)}
.cx-l:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.cx-l.on{background:var(--hl);border-left-color:var(--accent)}
.cx-blank{cursor:default}.cx-blank:hover{background:none}
.cx-code .cm{color:var(--ink-2);font-style:italic}
.cx-code .str{color:var(--good)}
.cx-code .num{color:var(--bad)}
.cx-ex{border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:var(--r);background:var(--surface);padding:10px 14px;font-size:.95rem;line-height:1.5;position:sticky;top:12px}
.cx-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px}
.cx-badge{font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.cx-count{font-size:.8rem;color:var(--ink-2)}
.cx-ex p{margin:6px 0}
.cx-line{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.cx-line code{background:var(--sunk);padding:2px 6px;border-radius:4px;font-size:.85rem;white-space:pre-wrap}
.cx-tag{font-size:.75rem;background:var(--accent-soft);color:var(--accent);border-radius:999px;padding:1px 8px;font-weight:600}
.cx-tip{background:var(--bad-soft);border-radius:6px;padding:6px 8px}
.cx-order span{white-space:nowrap}
.cx-order span:not([aria-hidden]){font-family:var(--f-mono);font-size:.82rem;background:var(--sunk);padding:1px 5px;border-radius:4px}
.cx-hint{color:var(--ink-2);font-size:.85rem}
.cx-nav{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.cx-nav button{font:inherit;font-size:.82rem;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:6px;padding:3px 10px;cursor:pointer}
.cx-nav button:hover{border-color:var(--accent);color:var(--accent)}
.cx-nav button:disabled{opacity:.4;cursor:default}
.cx-note.pop{animation:cx-in .25s ease}
@keyframes cx-in{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.cx-note.pop{animation:none}}
body.teaching .cx-ex{font-size:1.1rem}
body.teaching .cx-code pre code{font-size:1rem}
@media print{.cx{grid-template-columns:1fr}.cx-nav,.cx-hint{display:none}.cx-ex{position:static}}
/*cx-css-end*/"""

JS = r"""<script>/*cx-js-start*/
(function(){
  document.querySelectorAll(".cx:not(.cx-live)").forEach(function(box){
    var lines = Array.prototype.slice.call(box.querySelectorAll(".cx-l[data-k]"));
    var notes = box.querySelectorAll(".cx-note"), intro = box.querySelector(".cx-intro");
    var prev = box.querySelector(".cx-prev"), next = box.querySelector(".cx-next"), all = box.querySelector(".cx-all");
    var count = box.querySelector(".cx-count"), cur = -1;
    function show(k){
      cur = k;
      lines.forEach(function(l, i){ l.classList.toggle("on", i === k); l.setAttribute("aria-pressed", i === k ? "true" : "false"); });
      intro.hidden = k >= 0;
      notes.forEach(function(n, i){ n.hidden = i !== k; n.classList.remove("pop"); });
      if (k >= 0){ void notes[k].offsetWidth; notes[k].classList.add("pop"); }
      count.textContent = k >= 0 ? "Line " + (k + 1) + " of " + lines.length : lines.length + " lines";
      prev.disabled = k <= 0; next.disabled = k >= lines.length - 1; all.disabled = k < 0;
    }
    lines.forEach(function(l, i){
      l.addEventListener("click", function(){ show(cur === i ? -1 : i); });
      l.addEventListener("keydown", function(e){
        if (e.key === "Enter" || e.key === " "){ e.preventDefault(); show(cur === i ? -1 : i); }
        else if (e.key === "ArrowDown" && i < lines.length - 1){ e.preventDefault(); lines[i + 1].focus(); show(i + 1); }
        else if (e.key === "ArrowUp" && i > 0){ e.preventDefault(); lines[i - 1].focus(); show(i - 1); }
      });
    });
    prev.addEventListener("click", function(){ if (cur > 0) show(cur - 1); });
    next.addEventListener("click", function(){ if (cur < lines.length - 1) show(cur + 1); });
    all.addEventListener("click", function(){ show(-1); });
    show(-1);
  });
})();
/*cx-js-end*/</script>"""

k = s.index("</style>"); s = s[:k] + CSS + s[k:]
k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
open(P, "w", encoding="utf-8").write(s)
print("code blocks with explanations:", s.count("<!--cx-start"), "bytes:", len(s.encode()))
