"""Week 1 website: click-to-explain for the code students run and edit (Tue lab steps, Wed challenge box,
Monday's SQL boxes). Those boxes are built by JavaScript and students change the code, so the explanation
is worked out in the browser from whatever line is clicked (a rule-based SQL explainer), and shown in a
panel beside the box (below it on phones).

It never says whether a Part 4 "break the rules" row will be accepted: students must predict that first.
Safe to re-run: earlier CSS and JS from this script are replaced. Needs patch_codex_week01.py (shared .cx CSS)."""
import os, re

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "week01_databases_sql.html")
s = open(P, encoding="utf-8").read()

CSS = """/*cxl-css-start*/
.cx-code .kw{color:var(--accent);font-weight:600}
.cx-live{margin:8px 0}
.cx-live .cx-left{min-width:0}
.cx-live .cx-left textarea{width:100%}
.cx-tawrap{position:relative;background:var(--surface);border-radius:6px}
.cx-tawrap textarea{position:relative;z-index:1;background:transparent!important;display:block}
.cx-band{position:absolute;z-index:0;pointer-events:none;background:var(--hl);box-shadow:inset 4px 0 0 var(--accent)}
.cx-live .sql{margin:0}
.cx-live .sql .cx-l{padding:1px 6px;margin:0 -6px;border-left:0;border-radius:3px}
.cx-l.cx-sel{background:var(--hl);border-left-color:var(--accent)}
.cx-live .sql .cx-l.cx-sel{box-shadow:inset 3px 0 0 var(--accent)}
.cx-body ul{margin:4px 0 4px 18px;padding:0}
.cx-body li{margin:2px 0}
.cx-body table{border-collapse:collapse;font-size:.85rem;margin:6px 0}
.cx-body td,.cx-body th{border:1px solid var(--line);padding:2px 8px;text-align:left}
.cx-body th{background:var(--sunk);font-weight:600}
.cx-part{margin:6px 0;padding-top:6px;border-top:1px dashed var(--line)}
.cx-part:first-child{border-top:0;padding-top:0}
.cx-kw{font-family:var(--f-mono);font-size:.8rem;font-weight:700;color:var(--accent);margin-right:4px}
/*cxl-css-end*/"""

JS = r"""<script>/*cxl-js-start*/
(function(){
var SCHEMA = {borrowers:["borrower_id","name","state","age","income_lakh","occupation"],
              loans:["loan_id","borrower_id","amount","purpose","rate","status"], states:["state","region"]};
var TBL = {borrowers:"one row per person who borrows", loans:"one row per loan", states:"one row per state, with its region"};
var COLS = {borrower_id:"the borrower's ID, such as B01", name:"the borrower's name", state:"the state", age:"age in years",
  income_lakh:"yearly income in Rs lakh", occupation:"the job", loan_id:"the loan's ID, such as L101",
  amount:"the loan amount in Rs thousand", purpose:"what the loan is for", rate:"the interest rate, % a year",
  status:"Active, Repaid or Default", region:"the region: North, South, East, West or Northeast"};
var RUN = ["FROM","WHERE","GROUP BY","HAVING","SELECT","ORDER BY","LIMIT"], ORD = ["1st","2nd","3rd","4th","5th","6th","7th"];
var OPS = {"=":"equals", "<>":"is not equal to", "!=":"is not equal to", ">":"is greater than", ">=":"is at least",
           "<":"is less than", "<=":"is at most"};

function esc(t){ return String(t).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }
function C(t){ return "<code>" + esc(t) + "</code>"; }
function rep(ch, n){ var r = ""; for (var i = 0; i < n; i++) r += ch; return r; }
// hide strings and comments (same length) so keyword search ignores them
function mask(t){
  return t.replace(/'[^']*'?/g, function(m){ return m.length < 2 ? "_" : "'" + rep("_", m.length - 2) + "'"; })
          .replace(/--[^\n]*/g, function(m){ return rep(" ", m.length); });
}
function depths(m){ var d = 0, out = []; for (var i = 0; i < m.length; i++){ if (m[i] === "(") d++; out.push(d); if (m[i] === ")") d = Math.max(0, d - 1); } return out; }
function splitTop(t, sep){
  var parts = [], d = 0, q = false, cur = "";
  for (var i = 0; i < t.length; i++){
    var c = t[i];
    if (c === "'") q = !q;
    if (!q){ if (c === "(") d++; if (c === ")") d--; }
    if (!q && d === 0 && c === sep){ parts.push(cur); cur = ""; } else cur += c;
  }
  if (cur.trim()) parts.push(cur);
  return parts.map(function(p){ return p.trim(); }).filter(Boolean);
}
function plural(n, w){ return n + " " + w + (n === 1 ? "" : "s"); }

// ------------------------------------------------------------ parse the whole text
var KW = /\b(CREATE\s+TABLE|INSERT\s+INTO|VALUES|SELECT|DELETE\s+FROM|FROM|LEFT\s+(?:OUTER\s+)?JOIN|INNER\s+JOIN|CROSS\s+JOIN|JOIN|WHERE|GROUP\s+BY|HAVING|ORDER\s+BY|LIMIT|UPDATE|SET|BEGIN|COMMIT|PRAGMA)\b/gi;
function parse(text){
  var m = mask(text), dep = depths(m), stmts = [], a = 0;
  for (var i = 0; i <= m.length; i++){
    if (i === m.length || (m[i] === ";" && dep[i] === 0)){ stmts.push({a:a, b:Math.min(i + 1, m.length)}); a = i + 1; }
  }
  stmts.forEach(function(st){
    var sm = m.slice(st.a, st.b), cl = [], r; KW.lastIndex = 0;
    while ((r = KW.exec(sm))){
      if (dep[st.a + r.index] > 0) continue;
      cl.push({kw:r[1].toUpperCase().replace(/\s+/g, " ").replace("LEFT OUTER JOIN", "LEFT JOIN"), a:st.a + r.index, k:r[0].length});
    }
    cl.forEach(function(c, j){ c.b = j + 1 < cl.length ? cl[j + 1].a : st.b; c.body = text.slice(c.a + c.k, c.b).replace(/;\s*$/, "").trim(); });
    st.cl = cl; st.text = text.slice(st.a, st.b); st.masked = sm;
    st.kind = cl.length ? cl[0].kw : "";
    var al = {}, re = /\b(?:FROM|JOIN)\s+(\w+)(?:\s+(?:AS\s+)?(\w+))?/gi, x;
    while ((x = re.exec(sm))){ var t = x[1].toLowerCase(); al[t] = t; if (x[2] && !/^(ON|WHERE|GROUP|ORDER|LEFT|INNER|CROSS|JOIN|HAVING|LIMIT)$/i.test(x[2])) al[x[2].toLowerCase()] = t; }
    st.alias = al;
    st.grouped = /\bGROUP\s+BY\b/i.test(sm);
    var used = [];
    cl.forEach(function(c){ var k = /JOIN/.test(c.kw) ? "FROM" : c.kw; if (RUN.indexOf(k) >= 0 && used.indexOf(k) < 0) used.push(k); });
    st.order = RUN.filter(function(k){ return used.indexOf(k) >= 0; });
  });
  return stmts;
}

// ------------------------------------------------------------ pieces of English
function colEn(x, st){
  var p = x.split("."), name = p[p.length - 1], tbl = p.length > 1 ? st.alias[p[0].toLowerCase()] : null;
  var d = COLS[name.toLowerCase()];
  return C(x) + (d ? " (" + d + (tbl && tbl !== p[0] ? ", from " + C(tbl) : "") + ")" : (tbl && tbl !== p[0] ? " from " + C(tbl) : ""));
}
function exprEn(x, st){
  x = x.trim(); var m;
  if (x === "*") return "every column";
  if ((m = /^ROUND\s*\(([\s\S]*),\s*(\d+)\s*\)$/i.exec(x))) return exprEn(m[1], st) + ", rounded to " + plural(+m[2], "decimal place");
  if ((m = /^(COUNT|SUM|AVG|MIN|MAX)\s*\(\s*(DISTINCT\s+)?([\s\S]*)\)$/i.exec(x))){
    var f = m[1].toUpperCase(), arg = m[3].trim(), per = st.grouped ? " in each group" : " over all the rows";
    if (f === "COUNT" && arg === "*") return "the number of rows" + per;
    if (f === "COUNT") return "the number of " + (m[2] ? "different values of " : "rows where ") + C(arg) + (m[2] ? "" : " is not empty (NULL is not counted)") + per;
    return {SUM:"the total of ", AVG:"the average of ", MIN:"the smallest ", MAX:"the largest "}[f] + exprEn(arg, st) + per;
  }
  if ((m = /^CASE\s+WHEN\s+([\s\S]*?)\s+THEN\s+([\s\S]*?)\s+ELSE\s+([\s\S]*?)\s+END$/i.exec(x)))
    return C(m[2]) + " when " + C(m[1]) + ", otherwise " + C(m[3]) + " (a 1/0 flag)";
  if (/^\w+(\.\w+)?$/.test(x) && !/^\d/.test(x)) return colEn(x, st);
  if (/^-?\d+(\.\d+)?$/.test(x)) return "the number " + x;
  if (/^'.*'$/.test(x)) return "the text " + C(x);
  return "the value worked out from " + C(x);
}
function itemEn(it, st){
  var m = /^([\s\S]*?)\s+AS\s+(\w+)$/i.exec(it);
  var e = m ? m[1] : it, al = m ? m[2] : null;
  var x = /^\w+(\.\w+)?$/.test(e.trim()) && !/^\d/.test(e.trim()) ? colEn(e.trim(), st) : C(e) + ": " + exprEn(e, st);
  return x + (al ? ". Shown under the name " + C(al) : "");
}
function condEn(body, st, having){
  var out = [], tips = [], m, r;
  var t = body;
  r = /([\w.]+(?:\([^)]*\))?)\s+IS\s+(NOT\s+)?NULL/gi;
  while ((m = r.exec(t))) out.push(C(m[1]) + (m[2] ? " is not empty" : " is empty (NULL). After a LEFT JOIN this means no match was found"));
  r = /([\w.]+(?:\([^)]*\))?)\s+BETWEEN\s+(\S+)\s+AND\s+(\S+)/gi;
  while ((m = r.exec(t))) out.push(C(m[1]) + " is from " + C(m[2]) + " to " + C(m[3]) + ", both ends included");
  r = /([\w.]+)\s+(NOT\s+)?IN\s*\(([^)]*)\)/gi;
  while ((m = r.exec(t))) out.push(C(m[1]) + (m[2] ? " is not" : " is") + " one of " + C(m[3].trim()));
  r = /([\w.]+)\s+(NOT\s+)?LIKE\s+('[^']*')/gi;
  while ((m = r.exec(t))) out.push(C(m[1]) + (m[2] ? " does not match " : " matches ") + C(m[3]) + " (% stands for any text)");
  r = /([\w.]+(?:\([^)]*\))?)\s*(<>|!=|>=|<=|=|>|<)\s*('[^']*'|"[^"]*"|-?[\w.]+(?:\([^)]*\))?)/g;
  while ((m = r.exec(t))){
    if (/^NULL$/i.test(m[3])){ tips.push("Write " + C(m[1] + " IS NULL") + ", not " + C("= NULL") + ". Nothing is ever equal to NULL, so this keeps 0 rows."); continue; }
    out.push(C(m[1]) + " " + OPS[m[2]] + " " + C(m[3]));
  }
  var mm = mask(body), nAnd = (mm.match(/\bAND\b/gi) || []).length - (mm.match(/\bBETWEEN\b/gi) || []).length;
  var joins = [];
  if (nAnd > 0) joins.push("<b>AND</b>: every condition must be true");
  if (/\bOR\b/i.test(mm)) joins.push("<b>OR</b>: at least one condition must be true");
  if (/\(/.test(mm.replace(/\w+\s*\([^)]*\)/g, ""))) joins.push("brackets: the part inside is worked out first");
  if (/'[^']*'/.test(body)) joins.push("text goes in single quotes and must match exactly, capitals too");
  if (/"[^"]*"/.test(body)) tips.push("Use single quotes for text: " + C("'Default'") + ". Double quotes mean a column name.");
  if (!having && /\b(COUNT|SUM|AVG|MIN|MAX)\s*\(/i.test(body)) tips.push("WHERE cannot use COUNT, SUM or AVG: the groups do not exist yet when WHERE runs. Put this condition in HAVING, after GROUP BY.");
  var h = out.length ? "<ul>" + out.map(function(o){ return "<li>" + o + "</li>"; }).join("") + "</ul>" : "";
  if (joins.length) h += "<p>" + joins.join("; ") + ".</p>";
  return {html:h, tips:tips};
}

// ------------------------------------------------------------ one clause
function clauseEn(c, st, part){
  var b = c.body, tips = [], h = "", m;
  switch (c.kw){
  case "SELECT":
    var items = splitTop(part != null ? part : b, ",");
    if (!items.length){ h = "Start a query. Type the columns to show after SELECT."; break; }
    if (/^DISTINCT\s+/i.test(items[0])){ items[0] = items[0].replace(/^DISTINCT\s+/i, ""); h = "<b>DISTINCT</b> removes repeated result rows. "; }
    h += (part != null && c.a < st.lineA ? "More of the SELECT list. " : "Choose what each result row shows") +
         (items.length > 1 || part == null ? ":" : "") + "<ul>" + items.map(function(i){ return "<li>" + itemEn(i, st) + "</li>"; }).join("") + "</ul>";
    if (st.grouped) h += "<p>With GROUP BY, each column here must be in GROUP BY or inside a function such as COUNT or AVG.</p>";
    break;
  case "FROM":
    m = /^(\w+)(?:\s+(?:AS\s+)?(\w+))?/i.exec(b) || [];
    var t = (m[1] || "").toLowerCase();
    h = "Read the rows of the " + C(m[1] || "?") + " table" + (TBL[t] ? ": " + TBL[t] : "") + ". SQL starts here: it picks the table first, then does the rest.";
    if (m[2]) h += " The short name " + C(m[2]) + " stands for " + C(m[1]) + ", so " + C(m[2] + ".column") + " means a column of this table.";
    if (t && !SCHEMA[t]) tips.push("There is no table called " + C(m[1]) + " here. The tables are borrowers, loans and states. Check the spelling.");
    break;
  case "JOIN": case "INNER JOIN": case "LEFT JOIN": case "CROSS JOIN":
    m = /^(\w+)(?:\s+(?:AS\s+)?(?!ON\b)(\w+))?(?:\s+ON\s+([\s\S]*))?$/i.exec(b) || [];
    h = (c.kw === "LEFT JOIN" ? "<b>LEFT JOIN</b> brings in " + C(m[1] || "?") + " but keeps <b>every</b> row of the first table, even with no match; the missing columns are filled with NULL."
       : c.kw === "CROSS JOIN" ? "<b>CROSS JOIN</b> pairs every row with every row of " + C(m[1] || "?") + " (rows × rows). This is rarely what you want."
       : "<b>JOIN</b> brings in " + C(m[1] || "?") + " and keeps only rows that have a match in both tables.");
    if (m[2]) h += " Short name: " + C(m[2]) + ".";
    if (m[3]) h += "<p>Match rule after <b>ON</b>: " + C(m[3].trim()) + ". A row is glued to another row when these values are equal.</p>";
    else if (c.kw !== "CROSS JOIN") tips.push("There is no ON. Say how the rows match, for example " + C("ON l.borrower_id = b.borrower_id") + ".");
    break;
  case "WHERE": case "HAVING":
    var ce = condEn(b, st, c.kw === "HAVING");
    h = c.kw === "WHERE" ? "Keep only the <b>rows</b> where this is true; the rest are dropped before any grouping:"
                         : "Keep only the <b>groups</b> where this is true. HAVING runs after GROUP BY, so it can use COUNT, SUM or AVG:";
    h += ce.html; tips = tips.concat(ce.tips);
    break;
  case "GROUP BY":
    var g = splitTop(b, ",");
    h = "Put rows with the same " + g.map(function(x){ return C(x); }).join(" and ") + " into one group. COUNT, SUM and AVG are then worked out once per group, so the result has one row per group.";
    break;
  case "ORDER BY":
    h = "Sort the result by:<ul>" + splitTop(b, ",").map(function(x, i){
      var d = /\s+DESC$/i.test(x), n = x.replace(/\s+(ASC|DESC)$/i, "");
      return "<li>" + C(n) + (d ? ", largest first (DESC)" : ", smallest first (A to Z for text)") + (i ? ", to break ties" : "") + "</li>"; }).join("") + "</ul>";
    break;
  case "LIMIT":
    h = "Show only the first " + C(b) + " rows of the sorted result.";
    if (!/\bORDER\s+BY\b/i.test(st.masked)) tips.push("There is no ORDER BY, so the 'first' rows are in no fixed order.");
    break;
  case "BEGIN": h = "<b>BEGIN</b> starts a transaction: everything up to COMMIT is saved together, or not at all."; break;
  case "COMMIT": h = "<b>COMMIT</b> saves everything since BEGIN for good."; break;
  case "PRAGMA": h = "A SQLite setting. " + C("PRAGMA foreign_keys = ON") + " tells SQLite to check foreign keys, which it does not do unless asked."; break;
  case "UPDATE": h = "Change existing rows of " + C(b) + "."; break;
  case "SET": h = "The new values: " + C(b) + "."; break;
  case "DELETE FROM": h = "Delete rows from " + C(b.split(/\s/)[0]) + ". Without a WHERE, every row is deleted."; break;
  default: h = "Part of the " + c.kw + " clause.";
  }
  return {html:h, tips:tips};
}

function insertEn(st){
  var m = /INSERT\s+INTO\s+(\w+)\s*(?:\(([^)]*)\))?\s*VALUES\s*\(([\s\S]*)\)\s*;?\s*$/i.exec(st.text.trim());
  if (!m) return {html:"<b>INSERT INTO</b> adds new rows to a table.", tips:[]};
  var t = m[1].toLowerCase(), cols = m[2] ? splitTop(m[2], ",") : (SCHEMA[t] || []), vals = splitTop(m[3], ","), tips = [];
  var h = "Add <b>one new row</b> to " + C(m[1]) + ":<table><tr><th>column</th><th>value</th></tr>" +
    vals.map(function(v, i){ return "<tr><td>" + esc(cols[i] || "?") + "</td><td>" + esc(v) + "</td></tr>"; }).join("") + "</table>" +
    "<p>The database checks the new row against every rule of the table (primary key, NOT NULL, CHECK, foreign key). If one rule fails, the row is refused and nothing is saved.</p>";
  if (cols.length && vals.length !== cols.length) tips.push("This row has " + vals.length + " values but the table has " + cols.length + " columns.");
  return {html:h, tips:tips};
}

var TYPES = {TEXT:"text", INTEGER:"a whole number", INT:"a whole number", REAL:"a number with decimals",
             NUMERIC:"an exact decimal number", DATE:"a date", BOOLEAN:"true or false"};
function createLine(line, isHead){
  var t = line.trim(), m, parts = [];
  if (isHead && (m = /CREATE\s+TABLE\s+(\w+)/i.exec(t)))
    return {html:"Make a new, empty table called " + C(m[1]) + ". The lines inside the brackets list its columns: a name, a type and any rules.", tips:[]};
  if (/^\)\s*;?$/.test(t)) return {html:"Closes the list of columns and ends the CREATE TABLE.", tips:[]};
  if ((m = /^(PRIMARY\s+KEY|FOREIGN\s+KEY|UNIQUE)\s*\(([^)]*)\)/i.exec(t)))
    return {html:"A rule for the whole table: " + C(m[1].toUpperCase()) + " on " + C(m[2]) + ".", tips:[]};
  m = /^(\w+)\s+(\w+)(\s*\([\d,\s]+\))?([\s\S]*)$/.exec(t.replace(/--.*$/, "").replace(/[,;]\s*$/, ""));
  if (!m) return null;
  var name = m[1], type = m[2].toUpperCase(), rest = m[4];
  var d = TYPES[type] || ("type " + type);
  parts.push("Column " + C(name) + " holds " + d + (COLS[name] ? ": " + COLS[name] : "") + ".");
  if (/PRIMARY\s+KEY/i.test(rest)) parts.push("<b>PRIMARY KEY</b>: every value is different, so it picks out exactly one row.");
  if (/NOT\s+NULL/i.test(rest)) parts.push("<b>NOT NULL</b>: it cannot be left empty.");
  if (/\bUNIQUE\b/i.test(rest)) parts.push("<b>UNIQUE</b>: no two rows may have the same value.");
  var ci = rest.search(/CHECK\s*\(/i);
  if (ci >= 0){ var o = rest.indexOf("(", ci), dd = 0, e = o;
    for (; e < rest.length; e++){ if (rest[e] === "(") dd++; if (rest[e] === ")"){ dd--; if (!dd) break; } }
    parts.push("<b>CHECK</b> " + C(rest.slice(o, e + 1)) + ": a row that breaks this test is refused."); }
  var rf = /REFERENCES\s+(\w+)\s*\((\w+)\)/i.exec(rest);
  if (rf) parts.push("<b>REFERENCES</b> makes it a <b>foreign key</b>: the value must already exist in " + C(rf[1] + "." + rf[2]) + ".");
  var df = /DEFAULT\s+(\S+)/i.exec(rest);
  if (df) parts.push("<b>DEFAULT</b> " + C(df[1]) + ": used when no value is given.");
  if (/--/.test(t)) parts.push("The text after " + C("--") + " is a comment; the database ignores it.");
  if (/\)\s*;\s*(--.*)?$/.test(t)) parts.push("The " + C(");") + " closes the table.");
  return {html:parts.join(" "), tips:[]};
}

// ------------------------------------------------------------ explain one line
function explain(text, li){
  var lines = text.split("\n"), line = lines[li] || "", lineA = 0;
  for (var i = 0; i < li; i++) lineA += lines[i].length + 1;
  var lineB = lineA + line.length, t = line.trim();
  if (!t) return {html:"An empty line. Click a line with code on it.", tips:[], tag:""};
  if (/^--/.test(t)) return {html:"A <b>comment</b>. Text after " + C("--") + " is for people; the database ignores it." + (/your query/i.test(t) ? " Write your query on the lines below." : ""), tips:[], tag:""};
  var stmts = parse(text), first = lineA + line.search(/\S/), st = null;
  for (var k = 0; k < stmts.length; k++) if (first >= stmts[k].a && first < stmts[k].b){ st = stmts[k]; break; }
  if (!st) st = stmts[stmts.length - 1];
  st.lineA = lineA;
  if (st.kind === "CREATE TABLE"){
    var isHead = st.cl.length && st.cl[0].a >= lineA && st.cl[0].a < lineB, r = createLine(line, isHead);
    if (r){ r.tag = ""; return r; }
  }
  if (st.kind === "INSERT INTO"){ var ins = insertEn(st); ins.tag = ""; return ins; }
  var over = st.cl.filter(function(c){ return c.a < lineB && c.b > lineA && text.slice(Math.max(c.a, lineA), Math.min(c.b, lineB)).trim(); });
  if (!over.length) return {html:"This line continues the statement above it.", tips:[], tag:""};
  var parts = [], tips = [];
  over.forEach(function(c){
    var part = null;
    if (c.kw === "SELECT" && (c.a < lineA || c.b > lineB)){
      part = text.slice(Math.max(c.a + (c.a >= lineA ? c.k : 0), lineA), Math.min(c.b, lineB)).replace(/--.*$/, "").replace(/;\s*$/, "");
      if (c.a >= lineA && c.b <= lineB) part = null;
    }
    var r = clauseEn(c, st, part);
    parts.push({kw:c.kw, html:(c.a < lineA && c.kw !== "SELECT" ? "<p class=\"cx-hint\">This line continues the " + c.kw + " part.</p>" : "") + r.html});
    tips = tips.concat(r.tips);
  });
  if (/\S\s*--/.test(line.replace(/'[^']*'/g, ""))) parts[parts.length - 1].html += "<p>The text after " + C("--") + " is a comment; the database ignores it.</p>";
  var tag = "";
  if (over.length === 1){
    var k1 = /JOIN/.test(over[0].kw) ? "FROM" : over[0].kw, j = st.order.indexOf(k1);
    if (j >= 0 && st.order.length > 1) tag = "Runs " + ORD[j] + " of " + st.order.length;
  }
  var html = parts.length === 1 ? parts[0].html : parts.map(function(p){ return "<div class=\"cx-part\"><span class=\"cx-kw\">" + p.kw + "</span>" + p.html + "</div>"; }).join("");
  if (parts.length > 1 && st.order.length > 1) html += "<p class=\"cx-order\"><b>SQL runs it in this order:</b> " + st.order.map(function(o){ return "<span>" + o + "</span>"; }).join(" &rarr; ") + "</p>";
  return {html:html, tips:tips, tag:tag};
}
function overview(text){
  var stmts = parse(text).filter(function(s){ return s.text.trim() && s.cl.length; });
  if (!stmts.length) return "<p>Type or paste SQL in the box, then click any line to see what it does.</p>";
  var kinds = {}, h = "";
  stmts.forEach(function(s){ kinds[s.kind] = (kinds[s.kind] || 0) + 1; });
  var names = {"CREATE TABLE":"CREATE TABLE (makes a table)", "INSERT INTO":"INSERT (adds a row)", "SELECT":"SELECT (asks a question)",
               "BEGIN":"BEGIN", "COMMIT":"COMMIT", "PRAGMA":"PRAGMA (a setting)"};
  h += "<p>This box has " + plural(stmts.length, "statement") + ": " + Object.keys(kinds).map(function(k){ return kinds[k] + " × " + (names[k] || k); }).join(", ") + ".</p>";
  var sel = stmts.filter(function(s){ return s.kind === "SELECT" && s.order.length > 1; })[0];
  if (sel) h += "<p class=\"cx-order\"><b>SQL runs the query in this order:</b> " + sel.order.map(function(o){ return "<span>" + o + "</span>"; }).join(" &rarr; ") + "</p>";
  return h + "<p class=\"cx-hint\">Click any line of the code to see what it does.</p>";
}

// ------------------------------------------------------------ panel
function panel(){
  var a = document.createElement("aside"); a.className = "cx-ex"; a.setAttribute("aria-live", "polite");
  a.innerHTML = '<div class="cx-head"><span class="cx-badge">Line by line</span><span class="cx-count"></span></div>' +
    '<div class="cx-body"></div><div class="cx-nav"><button type="button" class="cx-prev">&larr; Prev</button>' +
    '<button type="button" class="cx-all">Overview</button><button type="button" class="cx-next">Next &rarr;</button></div>';
  return a;
}
function paint(p, text, li){
  var lines = text.split("\n"), real = [];
  lines.forEach(function(l, i){ if (l.trim()) real.push(i); });
  var body = p.querySelector(".cx-body"), cnt = p.querySelector(".cx-count");
  if (li == null || li < 0){
    body.innerHTML = '<div class="cx-intro">' + overview(text) + "</div>";
    cnt.textContent = plural(real.length, "line");
  } else {
    var r = explain(text, li);
    body.innerHTML = '<div class="cx-note pop"><div class="cx-line"><code>' + esc(lines[li].trim() || " ") + "</code>" +
      (r.tag ? '<span class="cx-tag">' + r.tag + "</span>" : "") + "</div><div>" + r.html + "</div>" +
      r.tips.map(function(x){ return '<p class="cx-tip"><b>Watch out:</b> ' + x + "</p>"; }).join("") + "</div>";
    var pos = real.indexOf(li);
    cnt.textContent = pos >= 0 ? "Line " + (pos + 1) + " of " + real.length : "";
  }
  var pos2 = real.indexOf(li);
  p.querySelector(".cx-prev").disabled = !(li >= 0) || pos2 <= 0;
  p.querySelector(".cx-next").disabled = real.length === 0 || (li >= 0 && pos2 >= real.length - 1);
  p.querySelector(".cx-all").disabled = !(li >= 0);
  return real;
}
function wrap(el){
  var box = document.createElement("div"); box.className = "cx cx-live";
  var left = document.createElement("div"); left.className = "cx-left";
  el.parentNode.insertBefore(box, el); left.appendChild(el); box.appendChild(left);
  var p = panel(); box.appendChild(p); return p;
}

// editable boxes: Tue step cards, Wed challenge box
function attachTA(ta){
  if (ta.dataset.cx) return; ta.dataset.cx = "1";
  var p = wrap(ta), cur = -1;
  // highlight band behind the clicked line (a textarea cannot colour one line itself)
  var holder = document.createElement("div"); holder.className = "cx-tawrap";
  ta.parentNode.insertBefore(holder, ta); holder.appendChild(ta);
  var band = document.createElement("div"); band.className = "cx-band"; band.hidden = true; holder.insertBefore(band, ta);
  function mark(){
    if (cur < 0){ band.hidden = true; return; }
    var cs = getComputedStyle(ta), mir = document.createElement("div");
    ["fontFamily","fontSize","fontWeight","lineHeight","letterSpacing","paddingTop","paddingRight","paddingBottom","paddingLeft",
     "borderTopWidth","borderRightWidth","borderBottomWidth","borderLeftWidth","boxSizing","tabSize","wordSpacing"].forEach(function(k){ mir.style[k] = cs[k]; });
    mir.style.cssText += ";position:absolute;visibility:hidden;top:0;left:-9999px;white-space:pre-wrap;overflow-wrap:break-word;border-style:solid";
    mir.style.width = ta.clientWidth + parseFloat(cs.borderLeftWidth) + parseFloat(cs.borderRightWidth) + "px";
    var ls = ta.value.split("\n"), before = ls.slice(0, cur).join("\n");
    mir.appendChild(document.createTextNode(before + (cur > 0 ? "\n" : "")));
    var sp = document.createElement("span"); sp.textContent = (ls[cur] || "") + "​"; mir.appendChild(sp);
    document.body.appendChild(mir);
    var top = sp.offsetTop - ta.scrollTop, h = sp.offsetHeight;
    document.body.removeChild(mir);
    var bt = parseFloat(cs.borderTopWidth), vis = ta.clientHeight + bt;
    if (top + h <= bt || top >= vis){ band.hidden = true; return; }
    band.hidden = false;
    band.style.top = (ta.offsetTop + Math.max(top, bt)) + "px";
    band.style.height = (Math.min(top + h, vis) - Math.max(top, bt)) + "px";
    band.style.left = (ta.offsetLeft + parseFloat(cs.borderLeftWidth)) + "px";
    band.style.width = ta.clientWidth + "px";
  }
  function lineAt(){ return ta.value.slice(0, ta.selectionStart).split("\n").length - 1; }
  function show(li){ cur = li; paint(p, ta.value, li); mark(); }
  ta.addEventListener("scroll", mark);
  if (window.ResizeObserver) new ResizeObserver(mark).observe(ta);
  function go(li){
    var starts = 0, ls = ta.value.split("\n");
    for (var i = 0; i < li; i++) starts += ls[i].length + 1;
    ta.focus(); ta.setSelectionRange(starts, starts); show(li);
  }
  ta.addEventListener("click", function(){ show(lineAt()); });
  ta.addEventListener("keyup", function(e){ if (/^(Arrow|Page|Home|End|Enter)/.test(e.key)) show(lineAt()); });
  ta.addEventListener("input", function(){ if (cur >= 0) show(lineAt()); else show(-1); });
  p.querySelector(".cx-prev").addEventListener("click", function(){ var r = paint(p, ta.value, cur), i = r.indexOf(cur); if (i > 0) go(r[i - 1]); });
  p.querySelector(".cx-next").addEventListener("click", function(){ var r = paint(p, ta.value, cur), i = r.indexOf(cur); if (cur < 0 && r.length) go(r[0]); else if (i < r.length - 1) go(r[i + 1]); });
  p.querySelector(".cx-all").addEventListener("click", function(){ show(-1); });
  // a "Show a solution" button changes the box without an input event
  var card = ta.closest(".step-card, .console, .lab");
  if (card) card.addEventListener("click", function(e){ if (e.target.closest("button") && !p.contains(e.target)) setTimeout(function(){ show(cur >= 0 ? Math.min(cur, ta.value.split("\n").length - 1) : -1); }, 0); });
  show(-1);
}

// read-only SQL boxes built by Monday's widgets
function attachSQL(div){
  if (div.dataset.cx) return; div.dataset.cx = "1";
  var p = wrap(div), cur = -1, raw = "", busy = false;
  function rewrap(){
    if (busy) return;
    var f = div.firstElementChild;
    if (f && f.classList.contains("cx-l")) return;
    raw = div.textContent; if (!raw.trim()) return;
    busy = true;
    div.innerHTML = div.innerHTML.split("\n").map(function(h, i){
      return '<span class="cx-l' + (i === cur ? " cx-sel" : "") + '" data-k="' + i + '" tabindex="0" role="button">' + (h || "&#8203;") + "</span>"; }).join("");
    busy = false;
    paint(p, raw, cur >= raw.split("\n").length ? -1 : cur);
  }
  function show(li){
    cur = li; paint(p, raw, li);
    div.querySelectorAll(".cx-l").forEach(function(s){ s.classList.toggle("cx-sel", +s.dataset.k === li); });
  }
  div.addEventListener("click", function(e){ var s = e.target.closest(".cx-l"); if (s) show(cur === +s.dataset.k ? -1 : +s.dataset.k); });
  div.addEventListener("keydown", function(e){ var s = e.target.closest(".cx-l"); if (s && (e.key === "Enter" || e.key === " ")){ e.preventDefault(); show(+s.dataset.k); } });
  p.querySelector(".cx-prev").addEventListener("click", function(){ var r = paint(p, raw, cur), i = r.indexOf(cur); if (i > 0) show(r[i - 1]); });
  p.querySelector(".cx-next").addEventListener("click", function(){ var r = paint(p, raw, cur), i = r.indexOf(cur); if (cur < 0 && r.length) show(r[0]); else if (i < r.length - 1) show(r[i + 1]); });
  p.querySelector(".cx-all").addEventListener("click", function(){ show(-1); });
  new MutationObserver(rewrap).observe(div, {childList:true});
  rewrap(); paint(p, raw, -1);
}

function scan(){
  document.querySelectorAll(".step-card textarea:not([data-cx]), #sqlIn:not([data-cx])").forEach(attachTA);
  document.querySelectorAll(".sql:not([data-cx])").forEach(attachSQL);
}
scan();
var pend = false;
new MutationObserver(function(){ if (pend) return; pend = true; setTimeout(function(){ pend = false; scan(); }, 50); })
  .observe(document.body, {childList:true, subtree:true});
window.cxExplain = explain;   // for testing in the console
})();
/*cxl-js-end*/</script>"""

s = re.sub(r"/\*cxl-css-start\*/.*?/\*cxl-css-end\*/", "", s, flags=re.S)
s = re.sub(r"\n?<script>/\*cxl-js-start\*/.*?/\*cxl-js-end\*/</script>", "", s, flags=re.S)
k = s.index("</style>"); s = s[:k] + CSS + s[k:]
k = s.rindex("</script>") + len("</script>"); s = s[:k] + "\n" + JS + s[k:]
open(P, "w", encoding="utf-8").write(s)
print("live explainer added; bytes:", len(s.encode()))
