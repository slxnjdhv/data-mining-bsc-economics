(function(){
"use strict";
const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = s => document.querySelector(s), $$ = s => Array.from(document.querySelectorAll(s));
const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const store = { get(k,d){ try{ const v = localStorage.getItem(k); return v===null?d:JSON.parse(v);}catch(e){return d;} }, set(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} } };
const DATA = /*@DATA@*/null;
const f2 = v => (Math.round(v*100)/100).toFixed(2);
const fmtIN = v => Number(v).toLocaleString("en-IN", {minimumFractionDigits:2, maximumFractionDigits:2});
const MONTHN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const REGIONS = ["East","North","South","West"];
const GEO = DATA.geo, CATS = DATA.cats, FACT = DATA.fact;
const STATES = [...new Set(GEO.map(g=>g[1]))].sort();

function tableHTML(cols, rows, opt = {}){
  let h = '<table class="dt"><thead><tr>' + cols.map(c=>`<th class="${opt.numcols && opt.numcols.includes(c)?"num":""}">${esc(c)}</th>`).join("") + "</tr></thead><tbody>";
  const dec = cols.map((c,j)=>rows.some(r=>typeof r[j]==="number" && !Number.isInteger(r[j])));   // a column with any decimals shows 2 decimals throughout
  rows.forEach(r=>{ h += "<tr>" + r.map((v,j)=>{ const isN = typeof v === "number"; const isNull = v === null || v === undefined;
    return `<td class="${isN?"num":""} ${isNull?"null":""}">${isNull?"NULL":esc(isN && dec[j] ? f2(v) : v)}</td>`; }).join("") + "</tr>"; });
  return h + "</tbody></table>";
}
function hlSql(s){
  return esc(s).replace(/'[^']*'/g, m=>`<span class="str">${m}</span>`)
    .replace(/\b(SELECT|FROM|WHERE|GROUP BY|ORDER BY|LIMIT|JOIN|ON|AND|OR|AS|IN|SUM|ROUND|CASE|WHEN|THEN|END|UNION ALL|DESC|ASC)\b/g, m=>`<span class="kw">${m}</span>`);
}
/* sum of sales over fact rows that pass a filter, grouped by a key */
function agg(keep, key){ const m = new Map(); FACT.forEach(f=>{ if (!keep(f)) return; const k = key(f); m.set(k, (m.get(k)||0) + f[3]); }); return m; }
const TOTAL = FACT.reduce((a,f)=>a+f[3], 0);

/* ---------------- SQLite (sql.js) with the star schema ---------------- */
let db = null; const waiters = [];
function withDb(fn){ if (db) fn(db); else waiters.push(fn); }
function starSQL(){
  let s = `CREATE TABLE dim_date(date_key INTEGER PRIMARY KEY, year INTEGER, quarter TEXT, month_num INTEGER, month_name TEXT);
CREATE TABLE dim_product(product_key INTEGER PRIMARY KEY, category TEXT UNIQUE NOT NULL);
CREATE TABLE dim_geography(geo_key INTEGER PRIMARY KEY, district TEXT UNIQUE NOT NULL, state TEXT NOT NULL, region TEXT NOT NULL);
CREATE TABLE fact_sales(date_key INTEGER NOT NULL, product_key INTEGER NOT NULL, geo_key INTEGER NOT NULL, sales_lakh REAL NOT NULL, PRIMARY KEY(date_key, product_key, geo_key));\n`;
  const q = v => `'${String(v).replace(/'/g,"''")}'`;
  DATA.months.forEach((m,i)=>{ s += `INSERT INTO dim_date VALUES(${m.replace("-","")},2025,'Q${Math.floor(i/3)+1}',${i+1},'${MONTHN[i]}');\n`; });
  CATS.forEach((c,i)=>{ s += `INSERT INTO dim_product VALUES(${i+1},${q(c)});\n`; });
  GEO.forEach((g,i)=>{ s += `INSERT INTO dim_geography VALUES(${i+1},${q(g[0])},${q(g[1])},${q(g[2])});\n`; });
  s += "INSERT INTO fact_sales VALUES" + FACT.map(f=>`(${DATA.months[f[1]].replace("-","")},${f[2]+1},${f[0]+1},${f[3]})`).join(",") + ";";
  return s;
}
(function loadEngine(){
  const s = document.createElement("script");
  s.src = "https://cdn.jsdelivr.net/npm/sql.js@1.8.0/dist/sql-asm.js";
  s.onload = () => { window.initSqlJs({}).then(SQL => { db = new SQL.Database(); db.exec(starSQL());
      $("#sqlStatus").textContent = "SQLite is ready: the star schema has " + FACT.length + " fact rows."; waiters.splice(0).forEach(f=>f(db)); })
    .catch(() => { $("#sqlStatus").textContent = "SQLite could not start. Open the expected outputs instead."; }); };
  s.onerror = () => { $("#sqlStatus").textContent = "SQLite could not load (offline?). Use step3_olap_sql.py on the lab PC, or open the expected outputs."; };
  document.head.appendChild(s);
})();

/* ---------------- days, nav and class timer ---------------- */
const DAYS = ["mon","tue","wed","notes"]; let curDay = "mon"; const nav = $("#nav"); let plan = [];
const SHORT = {s1:"OLTP/OLAP",s2:"Warehouse",s3:"ETL",s4:"Star schema",s5:"OLAP cube",s6:"India",s7:"Exit ticket",
  t1:"Set up",t2:"Roll-up",t3:"Slice & dice",t4:"ETL",t5:"SQL",t6:"Hand in",
  w1:"Data mining",w2:"History",w3:"Insult?",w4:"KDD/CRISP-DM",w5:"Sorting",w6:"Credit case",w7:"Exit ticket"};
const timers = Object.assign({mon:0,tue:0,wed:0}, store.get("w2-timers", {})); let tStart = null, tInt = null;
function buildNav(){ nav.innerHTML = ""; plan = []; let acc = 0;
  $$(`.day[data-day="${curDay}"] section.station`).forEach((s,i)=>{ const a = document.createElement("a"); a.href = "#"+s.id; a.dataset.s = s.id;
    a.textContent = SHORT[s.id] ? (i+1)+" "+SHORT[s.id] : s.querySelector("h2").textContent.replace(/^(\d+)\.\s*/, "$1 ").slice(0, 30); nav.appendChild(a);
    const m = +s.dataset.min; if (m>0){ plan.push({id:s.id, from:acc, to:acc+m}); acc += m; } }); }
function tick(){
  const sec = Math.floor((timers[curDay]||0) + (tStart ? (Date.now()-tStart)/1000 : 0));
  $("#clock").textContent = String(Math.floor(sec/60)).padStart(2,"0")+":"+String(sec%60).padStart(2,"0");
  const min = sec/60; const cur = plan.find(p=>min>=p.from && min<p.to);
  if (tStart) $$("#nav a").forEach(a=>a.classList.toggle("now", !!cur && a.dataset.s===cur.id));
}
function stopTimer(){ if (tStart){ timers[curDay] = (timers[curDay]||0) + (Date.now()-tStart)/1000; tStart = null; clearInterval(tInt); store.set("w2-timers", timers); } $("#tStart").textContent = "Start"; }
$("#tStart").addEventListener("click", () => { if (tStart) stopTimer(); else { tStart = Date.now(); tInt = setInterval(tick, 1000); $("#tStart").textContent = "Pause"; } tick(); });
$("#tReset").addEventListener("click", () => { stopTimer(); timers[curDay] = 0; store.set("w2-timers", timers); tick(); });
function showDay(d, scrollId){
  if (d !== curDay) stopTimer(); curDay = d;
  $$(".day").forEach(x=>x.hidden = x.dataset.day !== d);
  $$(".days a").forEach(a=>a.setAttribute("aria-selected", a.dataset.day===d));
  $$(".daycard").forEach(a=>a.setAttribute("aria-current", a.dataset.day===d));
  buildNav(); tick();
  if (scrollId){ const el = document.getElementById(scrollId); if (el) el.scrollIntoView(); }
}
function route(){ const h = location.hash.slice(1);
  if (DAYS.includes(h)) return showDay(h, h);
  const el = h && document.getElementById(h); const day = el && el.closest(".day");
  if (day) return showDay(day.dataset.day, h);
  showDay(curDay); }
window.addEventListener("hashchange", route);

/* ---------------- hero ticker ---------------- */
const regionTot = agg(()=>true, f=>GEO[f[0]][2]);
const octState = agg(f=>f[1]===9, f=>GEO[f[0]][1]);
const diceTot = agg(f=>["Maharashtra","Tamil Nadu"].includes(GEO[f[0]][1]) && CATS[f[2]]==="Electronics", f=>GEO[f[0]][1]);
const HERO = [
  {sql:"SELECT g.region, SUM(f.sales_lakh)\nFROM fact_sales f JOIN dim_geography g\n  ON g.geo_key = f.geo_key\nGROUP BY g.region;  -- roll-up", cols:["region","sales_lakh"], rows:REGIONS.map(r=>[r, f2(regionTot.get(r))])},
  {sql:"SELECT g.state, SUM(f.sales_lakh) ...\nWHERE d.month_name = 'Oct'  -- slice\nGROUP BY g.state\nORDER BY 2 DESC LIMIT 3;", cols:["state","sales_lakh"], rows:[...octState.entries()].sort((a,b)=>b[1]-a[1]).slice(0,3).map(e=>[e[0], f2(e[1])])},
  {sql:"SELECT g.state, SUM(f.sales_lakh) ...\nWHERE g.state IN ('Maharashtra','Tamil Nadu')\n  AND p.category = 'Electronics'  -- dice\nGROUP BY g.state;", cols:["state","sales_lakh"], rows:[...diceTot.entries()].sort().map(e=>[e[0], f2(e[1])])}
];
function heroShow(h, typed){ $("#heroQ").innerHTML = hlSql(typed) + (typed.length < h.sql.length ? '<span class="caret"></span>' : ""); }
function heroRows(h){ $("#heroH").innerHTML = "<tr>"+h.cols.map(c=>`<th>${esc(c)}</th>`).join("")+"</tr>"; $("#heroB").innerHTML = ""; return h.rows; }
(async function heroLoop(){
  let i = 0; const h0 = HERO[0]; heroShow(h0, h0.sql); heroRows(h0).forEach(r=>{$("#heroB").insertAdjacentHTML("beforeend","<tr>"+r.map(v=>`<td>${esc(v)}</td>`).join("")+"</tr>");});
  if (reduce) return;
  while (true){
    await wait(4200); i = (i+1) % HERO.length; const h = HERO[i];
    $("#heroH").innerHTML=""; $("#heroB").innerHTML="";
    for (let k=1;k<=h.sql.length;k+=2){ heroShow(h, h.sql.slice(0,k)); await wait(24); }
    heroShow(h, h.sql); const rows = heroRows(h);
    for (const r of rows){ await wait(160); $("#heroB").insertAdjacentHTML("beforeend",'<tr class="in">'+r.map(v=>`<td>${esc(v)}</td>`).join("")+"</tr>"); }
  }
})();

/* ---------------- shared: multiple-choice cards ---------------- */
function quiz(el, qs, onDone){
  const answers = new Array(qs.length).fill(null);
  qs.forEach((qq,i)=>{ const d=document.createElement("div"); d.className="q-card";
    d.innerHTML=`<div><b>${i+1}.</b> ${esc(qq.q)}</div><div class="opts">${qq.o.map((o,j)=>`<button class="opt" data-j="${j}">${esc(o)}</button>`).join("")}</div><div class="why"></div>`;
    d.querySelectorAll(".opt").forEach(b=>b.addEventListener("click",()=>{ const j=+b.dataset.j; answers[i]=j;
      d.querySelectorAll(".opt").forEach(x=>x.classList.remove("right","wrong"));
      b.classList.add(j===qq.a?"right":"wrong"); d.querySelector(".why").textContent=(j===qq.a?"Correct. ":"Not quite. ")+qq.w;
      if (onDone) onDone(answers); }));
    el.appendChild(d); });
}
function chooser(el, items, options){
  items.forEach(it=>{ const d = document.createElement("div"); d.className = "wl";
    d.innerHTML = `<p>${esc(it.q)}</p><div class="row">${options.map(o=>`<button class="opt" data-o="${esc(o)}">${esc(o)}</button>`).join("")}</div><div class="why"></div>`;
    d.querySelectorAll(".opt").forEach(b=>b.addEventListener("click",()=>{ d.querySelectorAll(".opt").forEach(x=>x.classList.remove("right","wrong"));
      const ok = b.dataset.o === it.a; b.classList.add(ok?"right":"wrong");
      d.querySelector(".why").textContent = (ok?"Yes. ":"No: "+it.a+". ") + it.w; }));
    el.appendChild(d); });
}

/* ---------------- Monday 1: OLTP vs OLAP ---------------- */
const TILL = [["Pune","Grocery","Atta 10 kg",0.0049],["Pune","Electronics","Mixer grinder",0.0389],["Pune","Apparel","Kurta",0.0129],["Pune","Home & Kitchen","Pressure cooker",0.0219],["Pune","Grocery","Cooking oil 5 L",0.0081]];
let billNo = 30411; const bills = [];
function drawBills(){ $("#oltpT").innerHTML = tableHTML(["bill_no","time","store","item","amount_lakh"], bills.slice(-5).reverse()); const tr = $("#oltpT tbody tr"); if (tr) tr.classList.add("fresh"); }
$("#oltpGo").addEventListener("click", ()=>{ const t = TILL[bills.length % TILL.length]; const now = new Date();
  bills.push([billNo++, now.toTimeString().slice(0,8), t[0], t[2], t[3]]); drawBills();
  $("#oltpMsg").textContent = `INSERT one row. ${bills.length} bill${bills.length>1?"s":""} written; each touched 1 row in milliseconds.`; });
drawBills();
const DOTS = 288; $("#olapDots").innerHTML = "<i></i>".repeat(DOTS);
$("#olapGo").addEventListener("click", async ()=>{ const ds = $$("#olapDots i"); ds.forEach(d=>d.classList.remove("on")); $("#olapOut").innerHTML = "";
  for (let i=0;i<DOTS;i+=6){ for (let j=i;j<i+6;j++) ds[j].classList.add("on"); await wait(12); }
  $("#olapOut").innerHTML = tableHTML(["region","sales_lakh"], REGIONS.map(r=>[r, +f2(regionTot.get(r))]));
  $$("#olapOut tbody tr").forEach((tr,i)=>{ tr.classList.add("in"); tr.style.animationDelay = (i*90)+"ms"; });
  $("#olapMsg").textContent = `Read all ${FACT.length} fact rows (each dot is 4 rows) and returned 4 totals.`; });
chooser($("#wlQuiz"), [
  {q:"Paying a kirana shop ₹240 by UPI", a:"OLTP", w:"One transaction, a few rows, done in seconds."},
  {q:"NPCI's table of UPI volumes by month since 2016", a:"OLAP", w:"It sums crores of transactions by month."},
  {q:"An ATM withdrawal updating your balance", a:"OLTP", w:"It changes one account's current value."},
  {q:"RBI analyst comparing credit growth by bank group over ten years", a:"OLAP", w:"A long time series, grouped and compared."},
  {q:"Booking one train ticket on IRCTC", a:"OLTP", w:"One booking; the seat must not be sold twice."},
  {q:"A chain's category-wise Diwali sales against last year", a:"OLAP", w:"Totals by category and period, with history."}
], ["OLTP","OLAP"]);

/* ---------------- Monday 2: Inmon's four properties ---------------- */
const PROP = {
  subject:{t:"Subject-oriented: the operational systems are built around applications (billing, stock, payroll, loyalty). The warehouse keeps what the business analyses, organised by subject: here, Sales.",
    L:[["Billing: bill_no, item, amount, time",""],["Stock: item, shelf, quantity",""],["Payroll: staff, salary",""],["Loyalty app: phone, points",""]],
    R:[["Subject: Sales","grp"],["sales by district","good"],["sales by month","good"],["sales by category","good"],["Left out: payroll, shelf positions","grp"],["salary","dim"],["shelf","dim"]]},
  integrated:{t:"Integrated: three systems spell and measure things three ways. The warehouse uses one spelling, one unit and one date format. These spellings are from Tuesday's raw files.",
    L:[["Maharastra","bad"],["MAHARASHTRA","bad"],["U.P.","bad"],["Orissa","bad"],["TN","bad"],["Rs '000","bad"],["rupees: 27,20,000","bad"],["01/10/2025","bad"],["Oct-25","bad"]],
    R:[["Maharashtra","good"],["Uttar Pradesh","good"],["Odisha","good"],["Tamil Nadu","good"],["Rs lakh","good"],["27.20 lakh","good"],["202510","good"]]},
  time:{t:"Time-variant: the till system keeps today's price and overwrites it. The warehouse keeps one dated row per month, so you can measure change: the basis of any price index or growth rate.",
    L:[["Atta 10 kg: price ₹455 (today)",""],["was ₹430 (overwritten)","strike"],["was ₹420 (overwritten)","strike"]],
    R:[["2025-08 · Atta · ₹420",""],["2025-09 · Atta · ₹430",""],["2025-10 · Atta · ₹455","good"],["growth Aug→Oct: +8.3%","good"]]},
  nonvol:{t:"Non-volatile: operational data is updated all day. The warehouse is loaded on a schedule (say, monthly) and then only read. New loads add rows; old rows are never edited, so last year's report gives the same numbers next year.",
    L:[["UPDATE stock SET qty = qty - 1",""],["UPDATE customer SET phone = …",""],["DELETE FROM cart …",""]],
    R:[["load 2025-09: +96 rows","good"],["load 2025-10: +96 rows","good"],["SELECT … (read only)",""],["UPDATE: not allowed","strike"]]}
};
async function showProp(k){ const p = PROP[k];
  $$("[data-prop]").forEach(b=>b.setAttribute("aria-pressed", b.dataset.prop===k)); $("#propText").textContent = p.t;
  const tag = ([v,c]) => c==="grp" ? `<span class="grp">${esc(v)}</span>` : `<span class="tag ${c}">${esc(v)}</span>`;
  $("#propL").innerHTML = ""; $("#propR").innerHTML = "";
  for (const x of p.L){ $("#propL").insertAdjacentHTML("beforeend", tag(x)); await wait(110); }
  await wait(350);
  for (const x of p.R){ $("#propR").insertAdjacentHTML("beforeend", tag(x)); await wait(140); }
}
$$("[data-prop]").forEach(b=>b.addEventListener("click",()=>showProp(b.dataset.prop)));

/* ---------------- Monday 3: ETL pipeline ---------------- */
const ETL = DATA.etl;
const STATE_FIX = {"MAHARASHTRA":"Maharashtra","Maharastra":"Maharashtra","Gujrat":"Gujarat","U.P.":"Uttar Pradesh","UP":"Uttar Pradesh","Tamilnadu":"Tamil Nadu","TN":"Tamil Nadu","karnataka":"Karnataka","W. Bengal":"West Bengal","WB":"West Bengal","Orissa":"Odisha"};
const DIST_FIX = {"Bangalore Urban":"Bengaluru Urban"};
const CAT_FIX = {"grocery":"Grocery","apparel":"Apparel","electronics":"Electronics","home & kitchen":"Home & Kitchen","home and kitchen":"Home & Kitchen"};
const SCOL = ["source","date","state","district","category","sales"];
let stage = [], stepNo = 0, loaded = [];
const ETLSTEPS = [
  {n:"Drop summary rows", hi:r=>/total/i.test(r.date)?["date"]:[], go:r=>{ if (/total/i.test(r.date)) r.gone = true; },
   msg:"The East export ends with a Grand Total row. Loaded as data, it would double the East's sales. Rule: drop any row whose period contains 'Total'."},
  {n:"Dates → YYYYMM", hi:()=>["date"], go:r=>{ const d = r.date; let y, m;
     if (r.source==="pos_northwest"){ const p = d.split("/"); y = p[2]; m = p[1]; }
     else if (r.source==="pos_south"){ [y, m] = d.split("-"); }
     else { m = String(MONTHN.indexOf(d.slice(0,3))+1).padStart(2,"0"); y = "20"+d.slice(4); }
     r.date = y + m; },
   msg:"Three date formats (01/10/2025, 2025-10, Oct-25) become one integer key: 202510 means October 2025."},
  {n:"Units → Rs lakh", hi:()=>["sales"], go:r=>{ const v = r.sales;
     r.sales = r.source==="pos_northwest" ? f2(+v/100) : r.source==="pos_east" ? f2(+v.replace(/,/g,"")/100000) : f2(+v); },
   msg:"North-West reports Rs thousand (÷100), East reports rupees with Indian digit grouping like 27,20,000 (remove commas, ÷1,00,000), South is already in lakh."},
  {n:"Spaces and spellings", hi:r=>["state","district","category"].filter(c=>r[c]!==r[c].trim() || STATE_FIX[r[c].trim()] || DIST_FIX[r[c].trim()] || CAT_FIX[r[c].trim()]),
   go:r=>{ ["state","district","category"].forEach(c=>{ let v = r[c].trim(); v = STATE_FIX[v] || DIST_FIX[v] || CAT_FIX[v] || v; r[c] = v; }); },
   msg:"Trim spaces, then fix spellings with lookup tables written once in code: Maharastra → Maharashtra, U.P. → Uttar Pradesh, Orissa → Odisha, TN → Tamil Nadu, Bangalore Urban → Bengaluru Urban, lower-case categories → proper names."},
  {n:"Remove duplicates", hi:(r,i)=>isDup(i)?["district","category"]:[], go:(r,i)=>{ if (isDup(i)) r.gone = true; },
   msg:"The same district, month and category twice is a duplicate (the South upload was retried). Keep the first, drop the rest. This must come after the spelling fix."},
  {n:"Check", hi:()=>[], go:()=>{}, msg:"Checks before loading: no missing values, every state known, sales positive, one row per district × month × category. All pass."}
];
function isDup(i){ const r = stage[i]; if (r.gone) return false; const k = r.date+"|"+r.district+"|"+r.category;
  return stage.slice(0,i).some(x=>!x.gone && x.date+"|"+x.district+"|"+x.category===k); }
function drawSources(){ $("#etlSrc").innerHTML = Object.entries(ETL.sources).map(([k,s])=>`<div class="src" data-src="${k}"><h4>${k}.csv</h4><pre>${esc([s.header, ...s.lines].join("\n"))}</pre></div>`).join(""); }
function drawStage(hiCols){
  if (!stage.length){ $("#etlStage").innerHTML = '<div class="msg info">Empty. Press Extract.</div>'; return; }
  let h = '<table class="dt"><thead><tr>' + SCOL.map(c=>`<th>${c}</th>`).join("") + "</tr></thead><tbody>";
  stage.forEach((r,i)=>{ const hc = hiCols ? hiCols(r,i) : [];
    h += `<tr class="${r.gone?"gone":""}">` + SCOL.map(c=>`<td class="${hc.includes(c)?"fixme":""} ${r.fixed && r.fixed.includes(c)?"fixed":""}">${esc(r[c]).replace(/^ | $/g,"&middot;")}</td>`).join("") + "</tr>"; });
  $("#etlStage").innerHTML = h + "</tbody></table>";
}
function drawFact(){
  if (!loaded.length){ $("#etlFact").innerHTML = '<div class="msg info">Nothing loaded yet.</div>'; return; }
  $("#etlFact").innerHTML = tableHTML(["date_key","product_key","geo_key","sales_lakh","matches warehouse"], loaded);
  $$("#etlFact tbody tr").forEach((tr,i)=>{ tr.classList.add("loadin"); tr.style.animationDelay = (i*80)+"ms"; });
}
$("#etlLog").innerHTML = tableHTML(["source","fix","rows"], DATA.etllog);
function etlButtons(){ $("#etlSteps").innerHTML = ETLSTEPS.map((s,i)=>`<span class="step ${i+1<stepNo?"done":""} ${i+1===stepNo?"on":""}">${i+1} ${esc(s.n)}</span>`).join(""); }
function pipe(ph){ $$("#etlPipe span").forEach(s=>s.classList.toggle("on", s.dataset.ph===ph)); }
function etlReset(){ stage = []; stepNo = 0; loaded = []; drawSources(); drawStage(); drawFact(); etlButtons(); pipe("");
  $("#etlNext").textContent = "Extract"; $("#etlNext").disabled = false; $("#etlMsg").textContent = "Press Extract to copy the rows into the staging area."; }
let etlBusy = false;
async function etlNext(){
  if (etlBusy) return; etlBusy = true;
  if (stepNo === 0){ pipe("e"); $$(".src").forEach(s=>s.classList.add("sent"));
    stage = []; drawStage();
    for (const r of ETL.sample){ stage.push(Object.assign({}, r, {fixed:[]})); drawStage(); const rows = $$("#etlStage tbody tr"); rows[rows.length-1].classList.add("loadin"); await wait(120); }
    $("#etlMsg").textContent = "Extract: the rows are copied exactly as they arrived, every value as text. Nothing is fixed yet. Spot the problems.";
    stepNo = 1; $("#etlNext").textContent = "Transform 1: " + ETLSTEPS[0].n;
  } else if (stepNo <= ETLSTEPS.length){ pipe("t"); const st = ETLSTEPS[stepNo-1];
    const hi = stage.map((r,i)=>r.gone?[]:st.hi(r,i));
    drawStage((r,i)=>hi[i]); $("#etlMsg").textContent = st.msg; await wait(1100);
    stage.forEach((r,i)=>{ if (!r.gone){ st.go(r,i); r.fixed = hi[i]; } }); drawStage();
    stepNo++; $("#etlNext").textContent = stepNo <= ETLSTEPS.length ? `Transform ${stepNo}: ${ETLSTEPS[stepNo-1].n}` : "Load";
  } else if (stepNo === ETLSTEPS.length + 1){ pipe("l");
    loaded = [];
    for (const r of stage.filter(x=>!x.gone)){
      const g = GEO.findIndex(x=>x[0]===r.district), c = CATS.indexOf(r.category), m = DATA.months.indexOf(r.date.slice(0,4)+"-"+r.date.slice(4));
      const f = FACT.find(x=>x[0]===g && x[1]===m && x[2]===c);
      loaded.push([+r.date, c+1, g+1, +r.sales, f && Math.abs(f[3] - +r.sales) < 0.005 ? "yes" : "no"]);
    }
    stage = []; drawStage(); drawFact();
    $("#etlMsg").textContent = `Load: ${loaded.length} clean rows written to fact_sales. Text has become surrogate keys (geo_key, product_key) and one measure. Every row matches the warehouse built in Tuesday's lab.`;
    stepNo++; $("#etlNext").textContent = "Done"; $("#etlNext").disabled = true;
  }
  etlButtons(); etlBusy = false;
}
$("#etlNext").addEventListener("click", etlNext);
$("#etlPlay").addEventListener("click", async ()=>{ if (stepNo > ETLSTEPS.length + 1) etlReset(); while (stepNo <= ETLSTEPS.length + 1){ await etlNext(); await wait(500); } });
$("#etlReset").addEventListener("click", etlReset);
etlReset();

/* ---------------- Monday 4: schema builder ---------------- */
const SB = [
  ["sales_lakh","fact_sales","the number you add up: a measure"],["units_sold","fact_sales","a count you add up: a measure"],["discount_lakh","fact_sales","rupees of discount, added up: a measure"],
  ["month_name","dim_date","describes when"],["quarter","dim_date","describes when; months roll up to quarters"],["year","dim_date","describes when; quarters roll up to years"],
  ["category","dim_product","describes what was sold"],["brand","dim_product","describes what was sold"],
  ["district","dim_geography","describes where"],["state","dim_geography","describes where; districts roll up to states"],["region","dim_geography","describes where; states roll up to regions"]
];
let sbPick = null; const sbAt = {};
function sbDraw(){
  $("#sbPool").innerHTML = SB.filter(c=>!sbAt[c[0]]).map(c=>`<span class="chip2" draggable="true" data-c="${c[0]}" tabindex="0" role="button" aria-pressed="${sbPick===c[0]}">${c[0]}</span>`).join("") || '<span class="note">All columns placed. Press Check.</span>';
  $$("#sbBoxes .sbox").forEach(b=>{ b.querySelector(".sbin").innerHTML = SB.filter(c=>sbAt[c[0]]===b.dataset.box).map(c=>`<span class="chip2" draggable="true" data-c="${c[0]}" tabindex="0" role="button" aria-pressed="${sbPick===c[0]}">${c[0]}</span>`).join(""); });
  $$("#sbBoxes .sbox").forEach(b=>b.classList.toggle("target", !!sbPick));
  $$("#sbPool .chip2, #sbBoxes .chip2").forEach(ch=>{
    ch.addEventListener("click", e=>{ e.stopPropagation(); sbPick = sbPick===ch.dataset.c ? null : ch.dataset.c; sbDraw(); });
    ch.addEventListener("keydown", e=>{ if (e.key==="Enter"||e.key===" "){ e.preventDefault(); ch.click(); } });
    ch.addEventListener("dragstart", e=>{ e.dataTransfer.setData("text/plain", ch.dataset.c); }); });
}
$$("#sbBoxes .sbox").forEach(b=>{
  b.addEventListener("click", ()=>{ if (!sbPick) return; sbAt[sbPick] = b.dataset.box; sbPick = null; sbDraw(); $("#sbMsg").textContent = `${Object.keys(sbAt).length} of ${SB.length} placed.`; });
  b.addEventListener("dragover", e=>e.preventDefault());
  b.addEventListener("drop", e=>{ e.preventDefault(); const c = e.dataTransfer.getData("text/plain"); if (c){ sbAt[c] = b.dataset.box; sbPick = null; sbDraw(); } }); });
$("#sbCheck").addEventListener("click", ()=>{ let right = 0; const wrong = [];
  SB.forEach(([c,box,why])=>{ const el = $(`#sbBoxes .chip2[data-c="${c}"]`); if (!el) return;
    if (sbAt[c]===box){ right++; el.classList.add("right"); } else { el.classList.add("wrong"); wrong.push(`${c} belongs in ${box}: ${why}`); } });
  $("#sbScore").textContent = `${right} / ${SB.length}`;
  const placed = Object.keys(sbAt).length;
  $("#sbMsg").className = "msg " + (right===SB.length ? "good" : "bad");
  $("#sbMsg").innerHTML = right===SB.length ? "All correct. Numbers you add up are facts; the when, what and where are dimensions. The diagram below adds the surrogate keys that join them." :
    (placed < SB.length ? `${SB.length-placed} still to place. ` : "") + wrong.map(esc).join("<br>");
  if (right===SB.length) drawSchema(snow); });
$("#sbShow").addEventListener("click", ()=>{ SB.forEach(c=>sbAt[c[0]]=c[1]); sbPick = null; sbDraw(); $("#sbCheck").click(); });
$("#sbReset").addEventListener("click", ()=>{ Object.keys(sbAt).forEach(k=>delete sbAt[k]); sbPick = null; sbDraw(); $("#sbScore").textContent = ""; $("#sbMsg").className = "msg info"; $("#sbMsg").textContent = "Pick a column chip, then a table."; });
sbDraw();
let snow = false;
function drawSchema(sf){
  const T = sf ? {
    dim_date:{x:10,y:20,w:150,f:["date_key PK","year","quarter","month_num","month_name"]},
    fact_sales:{x:285,y:20,w:150,f:["date_key FK","product_key FK","geo_key FK","sales_lakh"],fact:1},
    dim_product:{x:560,y:20,w:150,f:["product_key PK","category"]},
    dim_geography:{x:285,y:180,w:150,f:["geo_key PK","district","state_key FK"]},
    dim_state:{x:460,y:180,w:130,f:["state_key PK","state","region_key FK"]},
    dim_region:{x:610,y:180,w:100,f:["region_key PK","region"]}} : {
    dim_date:{x:10,y:20,w:150,f:["date_key PK","year","quarter","month_num","month_name"]},
    fact_sales:{x:285,y:20,w:150,f:["date_key FK","product_key FK","geo_key FK","sales_lakh"],fact:1},
    dim_product:{x:560,y:20,w:150,f:["product_key PK","category"]},
    dim_geography:{x:560,y:150,w:150,f:["geo_key PK","district","state","region"]}};
  const H = t => 24 + 16*t.f.length;
  const mid = (t, side) => side==="r" ? [t.x+t.w, t.y+H(t)/2] : side==="l" ? [t.x, t.y+H(t)/2] : side==="b" ? [t.x+t.w/2, t.y+H(t)] : [t.x+t.w/2, t.y];
  const L = sf ? [["dim_date","r","fact_sales","l"],["dim_product","l","fact_sales","r"],["fact_sales","b","dim_geography","t"],["dim_geography","r","dim_state","l"],["dim_state","r","dim_region","l"]]
               : [["dim_date","r","fact_sales","l"],["dim_product","l","fact_sales","r"],["dim_geography","l","fact_sales","r"]];
  let s = "";
  L.forEach(([a,sa,b,sb],i)=>{ const p = mid(T[a],sa), q = mid(T[b],sb); s += `<path class="ln" style="animation-delay:${.3+i*.15}s" d="M${p[0]},${p[1]} C${(p[0]+q[0])/2},${p[1]} ${(p[0]+q[0])/2},${q[1]} ${q[0]},${q[1]}"/>`; });
  Object.entries(T).forEach(([n,t],i)=>{ s += `<g class="tb ${t.fact?"f":""}" style="animation-delay:${i*.08}s"><rect x="${t.x}" y="${t.y}" width="${t.w}" height="${H(t)}" rx="6"/><text class="h" x="${t.x+8}" y="${t.y+16}">${n}</text>` +
    t.f.map((f,j)=>`<text class="${/K$/.test(f)?"k":""}" x="${t.x+8}" y="${t.y+36+16*j}">${esc(f)}</text>`).join("") + "</g>"; });
  $("#schemaSvg").innerHTML = s;
  $("#snowNote").textContent = sf ? "Snowflake: dim_geography is normalised into district → state → region tables. Less repetition, but a query by region now needs three joins instead of one."
                                  : "Star schema: each dimension is one flat table joined to the fact table by a surrogate key. 'West' is repeated on 7 district rows, and that is fine: queries need one join per dimension.";
}
$("#snowBtn").addEventListener("click", ()=>{ snow = !snow; $("#snowBtn").setAttribute("aria-pressed", snow); $("#snowBtn").textContent = snow ? "Show as star" : "Show as snowflake"; drawSchema(snow); });
drawSchema(false);
quiz($("#grainQ"), [{q:"One row of fact_sales is…", o:["one bill at one till","one district, one month, one product category","one state in one year","one product category"], a:1, w:`24 districts × 12 months × 4 categories = ${FACT.length} rows. The grain is the unit of observation; every measure in the row must be at that grain.`}]);

/* ---------------- Monday 5: OLAP cube explorer ---------------- */
const LV = {geo:["region","state","district"], time:["year","quarter","month"], prod:["all products","category"]};
const DIMNAME = {geo:"Geography", time:"Time", prod:"Product"};
const cube = {rows:"geo", cols:"prod", lv:{geo:0, time:0, prod:1}, slice:"", states:new Set(STATES), cats:new Set(CATS)};
function memberOf(f, dim){ const l = cube.lv[dim];
  if (dim==="geo") return l===0 ? GEO[f[0]][2] : l===1 ? GEO[f[0]][1] : GEO[f[0]][0];
  if (dim==="time") return l===0 ? "2025" : l===1 ? "Q"+(Math.floor(f[1]/3)+1) : MONTHN[f[1]];
  return l===0 ? "All products" : CATS[f[2]]; }
function orderOf(dim){ const l = cube.lv[dim];
  if (dim==="geo") return l===0 ? REGIONS : l===1 ? STATES : GEO.map(g=>g[0]);
  if (dim==="time") return l===0 ? ["2025"] : l===1 ? ["Q1","Q2","Q3","Q4"] : MONTHN;
  return l===0 ? ["All products"] : CATS; }
function passes(f){
  if (cube.slice){ if (cube.slice[0]==="Q"){ if ("Q"+(Math.floor(f[1]/3)+1) !== cube.slice) return false; } else if (MONTHN[f[1]] !== cube.slice) return false; }
  return cube.states.has(GEO[f[0]][1]) && cube.cats.has(CATS[f[2]]); }
let prevCells = new Map();
function cubeSqlText(){
  const col = {geo:["g.region","g.state","g.district"], time:["'2025'","d.quarter","d.month_name"], prod:["'All products'","p.category"]};
  const sel = [col[cube.rows][cube.lv[cube.rows]], col[cube.cols][cube.lv[cube.cols]]];
  const w = [];
  if (cube.slice) w.push(cube.slice[0]==="Q" ? `d.quarter = '${cube.slice}'` : `d.month_name = '${cube.slice}'`);
  if (cube.states.size < STATES.length) w.push(`g.state IN (${[...cube.states].map(s=>"'"+s+"'").join(", ")})`);
  if (cube.cats.size < CATS.length) w.push(`p.category IN (${[...cube.cats].map(s=>"'"+s+"'").join(", ")})`);
  const grp = sel.filter(s=>!s.startsWith("'"));
  return `SELECT ${sel.join(", ")}, SUM(f.sales_lakh)\nFROM fact_sales f JOIN dim_geography g ON g.geo_key = f.geo_key\n  JOIN dim_product p ON p.product_key = f.product_key JOIN dim_date d ON d.date_key = f.date_key` +
    (w.length ? `\nWHERE ${w.join("\n  AND ")}` : "") + (grp.length ? `\nGROUP BY ${grp.join(", ")}` : "") + ";";
}
function drawCube(){
  const R = cube.rows, C = cube.cols;
  const cells = agg(passes, f=>memberOf(f,R)+"|"+memberOf(f,C));
  const rowsM = orderOf(R).filter(m=>[...cells.keys()].some(k=>k.split("|")[0]===m));
  const colsM = orderOf(C).filter(m=>[...cells.keys()].some(k=>k.split("|")[1]===m));
  let h = `<table class="dt"><thead><tr><th>${esc(LV[R][cube.lv[R]])} \\ ${esc(LV[C][cube.lv[C]])}</th>` + colsM.map(c=>`<th class="num">${esc(c)}</th>`).join("") + '<th class="num">Total</th></tr></thead><tbody>';
  const colTot = colsM.map(()=>0); let grand = 0;
  rowsM.forEach((r,i)=>{ let rt = 0; h += `<tr class="in" style="animation-delay:${Math.min(i,20)*25}ms"><td>${esc(r)}</td>`;
    colsM.forEach((c,j)=>{ const v = cells.get(r+"|"+c) || 0; rt += v; colTot[j] += v; const k = r+"|"+c; const old = prevCells.get(k);
      h += `<td class="num ${old!==undefined && Math.abs(old-v)>0.005?"chg":""}" data-k="${esc(k)}" data-v="${v}" data-old="${old===undefined?"":old}">${fmtIN(v)}</td>`; });
    grand += rt; h += `<td class="num tot">${fmtIN(rt)}</td></tr>`; });
  h += '<tr class="tot"><td>Total</td>' + colTot.map(v=>`<td class="num">${fmtIN(v)}</td>`).join("") + `<td class="num">${fmtIN(grand)}</td></tr></tbody></table>`;
  $("#cubeT").innerHTML = h;
  // count-up animation for cells whose value changed
  if (!reduce) $$("#cubeT td[data-old]").forEach(td=>{ if (td.dataset.old==="") return; const a = +td.dataset.old, b = +td.dataset.v; if (Math.abs(a-b)<0.005) return;
    const t0 = performance.now(); const step = t=>{ const p = Math.min(1,(t-t0)/500); td.textContent = fmtIN(a+(b-a)*p); if (p<1) requestAnimationFrame(step); }; requestAnimationFrame(step); });
  setTimeout(()=>$$("#cubeT td.chg").forEach(td=>td.classList.remove("chg")), 900);
  prevCells = cells;
  $("#cubeSql").innerHTML = hlSql(cubeSqlText());
  ["geo","time","prod"].forEach(d=>{ $("#lvl-"+d).innerHTML = LV[d].map((l,i)=>`<span class="${i===cube.lv[d]?"on":""}">${l}</span>`).join(" ▸ "); });
  $$("[data-dim][data-op]").forEach(b=>{ const d = b.dataset.dim, l = cube.lv[d]; b.disabled = b.dataset.op==="up" ? l===0 : l===LV[d].length-1; });
  $("#rowsSel").value = R; $("#colsSel").value = C;
  drawCubeSvg();
  lastInfo = {rows:rowsM.length, cols:colsM.length, grand};
  return lastInfo;
}
let lastInfo = {rows:0, cols:0, grand:0};
function drawCubeSvg(){
  const s = 22, a = s*0.866, b = s*0.5, ox = 160, oy = 112, g = 0.1;
  const P = (X,Y,Z) => [ox + (X - Z)*a, oy + (X + Z)*b - Y*s];
  const pts = arr => arr.map(p=>P(...p).map(v=>v.toFixed(1)).join(",")).join(" ");
  const qSel = q => !cube.slice ? true : cube.slice[0]==="Q" ? +cube.slice[1]===q+1 : Math.floor(MONTHN.indexOf(cube.slice)/3)===q;
  const rSel = r => GEO.some(x=>x[2]===REGIONS[r] && cube.states.has(x[1]));
  const cSel = c => cube.cats.has(CATS[c]);
  const cubes = [];
  for (let x=0;x<4;x++) for (let z=0;z<4;z++) for (let y=0;y<4;y++) cubes.push([x,y,z]);
  cubes.sort((p,q)=>(p[0]+p[2])-(q[0]+q[2]) || p[1]-q[1]);
  let h = "";
  cubes.forEach(([x,y,z])=>{ const on = rSel(x) && cSel(y) && qSel(z);
    const x0=x+g, x1=x+1-g, y0=y+g, y1=y+1-g, z0=z+g, z1=z+1-g;
    const col = on ? ["#6f8ee8","#2747a8","#3f61cc"] : ["#eef1f7","#d5dbe7","#e1e6f0"];
    const op = on ? 1 : .55;
    h += `<polygon points="${pts([[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]])}" fill="${col[0]}" opacity="${op}"/>`;
    h += `<polygon points="${pts([[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[x1,y0,z1]])}" fill="${col[1]}" opacity="${op}"/>`;
    h += `<polygon points="${pts([[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]])}" fill="${col[2]}" opacity="${op}"/>`; });
  REGIONS.forEach((r,i)=>{ const p = P(i+0.5,0,4); h += `<text x="${(p[0]-4).toFixed(1)}" y="${(p[1]+14).toFixed(1)}" font-weight="700">${r[0]}</text>`; });
  { const p = P(2,0,4); h += `<text x="${(p[0]-110).toFixed(1)}" y="${(p[1]+44).toFixed(1)}">regions: E N S W</text>`; }
  ["Q1","Q2","Q3","Q4"].forEach((q,i)=>{ const p = P(4.3,0,i+0.5); h += `<text x="${p[0]-2}" y="${p[1]+10}">${q}</text>`; });
  CATS.forEach((c,i)=>{ const p = P(0,i+0.5,4); h += `<text x="${p[0]-6}" y="${p[1]+3}" text-anchor="end">${c.replace("Home & Kitchen","Home")}</text>`; });
  $("#cubeSvg").innerHTML = h;
}
function cubeSay(t){ $("#cubeMsg").textContent = t; }
$$("[data-dim][data-op]").forEach(b=>b.addEventListener("click",()=>{ const d = b.dataset.dim, up = b.dataset.op==="up"; const from = LV[d][cube.lv[d]];
  const before = lastInfo; cube.lv[d] += up ? -1 : 1; const after = drawCube();
  const onTable = d===cube.rows || d===cube.cols;
  cubeSay(`${up?"Roll-up":"Drill-down"} on ${DIMNAME[d].toLowerCase()}: ${from} → ${LV[d][cube.lv[d]]}. ` +
    (onTable ? `The table went from ${before.rows*before.cols} to ${after.rows*after.cols} cells; the total stays ${fmtIN(after.grand)}.` : `${DIMNAME[d]} is not on the table, so the cells do not change: put it on Rows or Columns to see the effect.`)); }));
function setAxis(which, val){ const other = which==="rows" ? "cols" : "rows";
  if (cube[other]===val) cube[other] = cube[which]; cube[which] = val; const r = drawCube();
  cubeSay(`Rows: ${DIMNAME[cube.rows]}, columns: ${DIMNAME[cube.cols]}. The third dimension is added up over (or sliced). ${r.rows} × ${r.cols} cells.`); }
$("#rowsSel").addEventListener("change", e=>setAxis("rows", e.target.value));
$("#colsSel").addEventListener("change", e=>setAxis("cols", e.target.value));
$("#pivotBtn").addEventListener("click", ()=>{ [cube.rows, cube.cols] = [cube.cols, cube.rows]; prevCells = new Map(); const r = drawCube();
  cubeSay(`Pivot: rows and columns swapped. Now ${r.rows} rows × ${r.cols} columns. Same numbers, turned on their side; the total is still ${fmtIN(r.grand)}.`); });
$("#sliceSel").innerHTML = '<option value="">all of 2025</option>' + ["Q1","Q2","Q3","Q4"].map(q=>`<option>${q}</option>`).join("") + MONTHN.map(m=>`<option value="${m}">${m} 2025</option>`).join("");
$("#sliceSel").addEventListener("change", e=>{ cube.slice = e.target.value; const r = drawCube();
  cubeSay(cube.slice ? `Slice: time fixed at ${cube.slice}${cube.slice[0]==="Q"?"":" 2025"}. Only that layer of the cube is kept: total ${fmtIN(r.grand)} out of ${fmtIN(TOTAL)}.` : "Slice removed: all of 2025."); });
function diceChips(el, all, set, label){
  el.innerHTML = `<span class="note">${label}:</span>` + all.map(v=>`<button class="dchip" data-v="${esc(v)}" aria-pressed="${set.has(v)}">${esc(v)}</button>`).join("");
  el.querySelectorAll(".dchip").forEach(b=>b.addEventListener("click",()=>{ const v = b.dataset.v;
    if (set.has(v)){ if (set.size===1) return; set.delete(v); } else set.add(v);
    b.setAttribute("aria-pressed", set.has(v)); const r = drawCube();
    const diced = cube.states.size < STATES.length || cube.cats.size < CATS.length;
    cubeSay(diced ? `Dice: ${cube.states.size} of ${STATES.length} states × ${cube.cats.size} of ${CATS.length} categories. A sub-cube with total ${fmtIN(r.grand)}.` : "No dice: every state and category is in."); })); }
function cubeReset(){ Object.assign(cube, {rows:"geo", cols:"prod", lv:{geo:0,time:0,prod:1}, slice:""}); cube.states = new Set(STATES); cube.cats = new Set(CATS);
  $("#sliceSel").value = ""; diceChips($("#diceStates"), STATES, cube.states, "States"); diceChips($("#diceCats"), CATS, cube.cats, "Categories"); prevCells = new Map(); drawCube();
  cubeSay("Start: geography at region level on the rows, product categories on the columns, all of 2025."); }
$("#cubeReset").addEventListener("click", cubeReset);
cubeReset();

/* ---------------- Monday 6: India ---------------- */
const INDIA = [
  {n:"A retail chain", t:"Sources: store tills, the online shop, the stock system (OLTP). Fact: sales and units, by bill or by day. Dimensions: store (district, state, region), product (item, brand, category), date (day, month, festival week). Typical question: which districts drove the fall in electronics sales this quarter? Operations: drill down on geography, slice on quarter."},
  {n:"RBI DBIE", t:"The RBI's Database on Indian Economy is a public web portal of time series built from banks' and other returns. Facts: credit, deposits, prices, exchange rates. Dimensions: time (week, month, quarter, year), bank group, state, sector. Typical question: credit to MSMEs by bank group, quarter by quarter since 2015. Operations: dice (bank groups × sector), roll-up from quarters to years."},
  {n:"GSTN", t:"The Goods and Services Tax Network runs the IT system behind GST, in force since 1 July 2017. Filing a return or an e-invoice is a transaction (OLTP). Studying collections and compliance by state, sector and month is analysis on copies of that data (OLAP). Typical question: which states' collections grew fastest after a rate change? Operations: slice on months, drill down from all-India to states."}
];
$("#indiaCards").innerHTML = INDIA.map((c,i)=>`<button class="btn" data-ic="${i}" aria-pressed="${i===0}">${esc(c.n)}</button>`).join("");
$$("[data-ic]").forEach(b=>b.addEventListener("click",()=>{ $$("[data-ic]").forEach(x=>x.setAttribute("aria-pressed", x===b)); $("#indiaText").textContent = INDIA[+b.dataset.ic].t; }));
$("#indiaText").textContent = INDIA[0].t;
chooser($("#opQuiz"), [
  {q:"All-India GST collections fell this month. The analyst opens the state-wise figures to find where.", a:"Drill-down", w:"From a total to its parts: national → state."},
  {q:"District retail sales are added up to one all-India figure for the year.", a:"Roll-up", w:"Up the hierarchy: district → state → region → India."},
  {q:"Only March 2025, the last month of the financial year 2024-25.", a:"Slice", w:"One dimension (time) fixed at one value."},
  {q:"Credit to agriculture and MSMEs, for public and private sector banks only.", a:"Dice", w:"A sub-block: two sectors × two bank groups."},
  {q:"Turn the table so that states run across the top and years down the side.", a:"Pivot", w:"Rows and columns swap; numbers unchanged."}
], ["Roll-up","Drill-down","Slice","Dice","Pivot"]);

/* ---------------- Monday 7: exit ticket ---------------- */
const EXIT = [
  {q:"Which of these is an OLAP query?", o:["Insert today's bill 30412","Update a customer's phone number","Total 2025 sales by state and category","Check one account's balance"], a:2, w:"It reads many rows and adds them up by groups."},
  {q:"The warehouse keeps every month's price instead of only today's. Which property is this?", o:["Subject-oriented","Integrated","Time-variant","Non-volatile"], a:2, w:"History is kept with a time stamp on every row."},
  {q:"Where does sales_lakh belong in a star schema?", o:["dim_date","dim_geography","fact_sales","dim_product"], a:2, w:"It is a measure: a number you add up."},
  {q:"The grain of Saathi Bazaar's fact_sales is…", o:["one bill","one district × month × category","one state × year","one category"], a:1, w:"Each row is one district, one month, one category."},
  {q:"Going from state totals to district totals is…", o:["Roll-up","Drill-down","Slice","Pivot"], a:1, w:"Down the geography hierarchy, to finer detail."},
  {q:"Removing a 'Grand Total' row and converting rupees to lakh happens in…", o:["Extract","Transform","Load","OLAP"], a:1, w:"Transform is where data is cleaned and made consistent."}
];
quiz($("#exitQ"), EXIT, ans=>{ const n=ans.filter(a=>a!==null).length, s=ans.filter((a,i)=>a===EXIT[i].a).length;
  $("#exitScore").className = n===EXIT.length ? (s>=5?"msg good":"msg bad") : "msg info";
  $("#exitScore").textContent = n===EXIT.length ? `${s} of 6 correct.` + (s>=5?" You are ready for Tuesday's lab.":" Revisit Stations 3 to 5 and try the cube again.") : `${n} of 6 answered.`; });

/* ---------------- Tuesday: SQL steps ---------------- */
const QT = {q1:"Q1 · Roll-up to region (the star join)", q2:"Q2 · State rows, region subtotals and a grand total (UNION ALL)", q3:"Q3 · Drill-down: districts of the West", q4:"Q4 · Slice: October 2025", q5:"Q5 · Dice: two states × two categories × quarters", q6:"Q6 · Pivot: a region × category cross-tab"};
Object.keys(QT).forEach((k,i)=>{ const c = document.createElement("div"); c.className = "step-card"; const sql = DATA.sql[k]; const ex = DATA.expect[k];
  c.innerHTML = `<div class="sh"><span class="n">Step ${i+1}</span><h3>${esc(QT[k])}</h3></div>
    <textarea spellcheck="false" aria-label="SQL for ${k}" style="min-height:${Math.min(330, 40 + 18*sql.split("\n").length)}px">${esc(sql)}</textarea>
    <div class="row"><button class="btn primary" data-run>Run</button><button class="btn" data-orig>Restore the query</button><span class="note" data-n></span></div>
    <div class="tbl-wrap" data-out hidden></div>
    <details class="expect"><summary>Expected output and explanation</summary><div class="tbl-wrap">${tableHTML(ex.cols, ex.rows)}</div><p>${DATA.explain[k]}</p></details>`;
  const ta = c.querySelector("textarea"), out = c.querySelector("[data-out]"), note = c.querySelector("[data-n]");
  c.querySelector("[data-run]").addEventListener("click",()=>{ if (!db){ note.textContent = "SQLite is still loading."; return; }
    try { const r = db.exec(ta.value); const last = r[r.length-1]; out.hidden = false;
      out.innerHTML = last ? tableHTML(last.columns, last.values) : '<div class="msg info">No rows.</div>'; note.textContent = last ? `${last.values.length} rows.` : "";
      c.classList.add("ok"); }
    catch(e){ out.hidden = false; out.innerHTML = `<div class="msg bad">SQLite says: ${esc(e.message)}. Check table and column names, quotes and commas.</div>`; c.classList.remove("ok"); } });
  c.querySelector("[data-orig]").addEventListener("click",()=>{ ta.value = sql; });
  $("#sqlSteps").appendChild(c); });
$$("#tueDone input, #wedDone input").forEach(cb=>{ cb.checked = !!store.get("w2-"+cb.id, false); cb.addEventListener("change",()=>store.set("w2-"+cb.id, cb.checked)); });

/* ---------------- Wednesday 1: which task ---------------- */
chooser($("#taskQuiz"), [
  {q:"Predict whether a farmer will repay a Kisan Credit Card loan", a:"Classification", w:"The outcome is a class: repays or defaults."},
  {q:"Forecast next month's petrol sales in Kerala, in kilolitres", a:"Regression", w:"The outcome is a number."},
  {q:"Group 700 districts by NFHS-5 health indicators, with no outcome variable", a:"Clustering", w:"No outcome: find groups of similar districts."},
  {q:"Customers who buy atta also tend to buy cooking oil", a:"Association", w:"A rule about items that go together."},
  {q:"Flag GST invoices that look unlike a firm's usual pattern", a:"Anomaly", w:"Find the unusual cases."},
  {q:"Estimate a household's monthly spending from the assets it owns", a:"Regression", w:"The outcome is a number in rupees."}
], ["Classification","Regression","Clustering","Association","Anomaly"]);

/* ---------------- Wednesday 2: timeline ---------------- */
const TL = [
  ["st","1962","John W. Tukey","'The Future of Data Analysis' (Annals of Mathematical Statistics) argues that analysing data is a science of its own, not just a branch of mathematical statistics."],
  ["st","1977","John W. Tukey","<i>Exploratory Data Analysis</i>: look at the data first, with box plots and stem-and-leaf displays, before fitting any model. Module 2 starts here."],
  ["st","1978","Edward E. Leamer","<i>Specification Searches</i>: studies how researchers search over many regression models, and what the search does to the evidence they report."],
  ["st","1983","Michael C. Lovell; Edward E. Leamer","Lovell's 'Data Mining' (Review of Economics and Statistics) shows that picking the best regressors from many candidates makes reported significance misleading. Leamer's 'Let's Take the Con Out of Econometrics' (American Economic Review) asks for results that survive other reasonable specifications."],
  ["cs","1989","Gregory Piatetsky-Shapiro","Organises the first workshop on Knowledge Discovery in Databases (KDD). Computer scientists start to search data on purpose."],
  ["cs","1993","Agrawal, Imieliński and Swami","A method for mining association rules from large databases of sales transactions: the start of market-basket analysis (Week 12)."],
  ["cs","1996","Fayyad, Piatetsky-Shapiro and Smyth","'From Data Mining to Knowledge Discovery in Databases' (AI Magazine) defines KDD as a process and data mining as one step in it."],
  ["cs","1996–2000","CRISP-DM consortium","Companies including SPSS, NCR and Daimler-Benz write a standard, industry-neutral process for data mining projects. CRISP-DM 1.0 is published in 2000."],
  ["ml","2001","Leo Breiman","'Statistical Modeling: The Two Cultures' (Statistical Science) contrasts fitting a data model with judging algorithms by how well they predict."],
  ["ml","2014","Hal R. Varian","'Big Data: New Tricks for Econometrics' (Journal of Economic Perspectives) introduces machine learning tools such as trees and cross-validation to economists."],
  ["ml","2017","Sendhil Mullainathan and Jann Spiess","'Machine Learning: An Applied Econometric Approach' (Journal of Economic Perspectives): machine learning is built for prediction (ŷ), not for estimating effects (β̂ (beta-hat)). Use it where prediction is the task."],
  ["ml","2018","Susan Athey","'The Impact of Machine Learning on Economics' (a chapter in the NBER volume <i>The Economics of Artificial Intelligence</i>, published 2019): machine learning will change economics most when combined with causal inference."]
];
$("#tl").innerHTML = TL.map(t=>`<li class="${t[0]}"><span class="yr">${t[1]}</span><span class="who">${esc(t[2])}</span><p>${t[3]}</p></li>`).join("");
let tlRun = 0;
$("#tlPlay").addEventListener("click", async ()=>{ const me = ++tlRun; const li = $$("#tl li"); li.forEach(x=>x.classList.add("wait"));
  for (const x of li){ if (me !== tlRun) return; x.classList.remove("wait"); await wait(900); } });
$("#tlReset").addEventListener("click", ()=>{ tlRun++; $$("#tl li").forEach(x=>x.classList.remove("wait")); });

/* ---------------- Wednesday 3: specification search ---------------- */
function randn(){ let u = 0, v = 0; while (u===0) u = Math.random(); while (v===0) v = Math.random(); return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v); }
function betacf(a,b,x){ const MAXIT = 200, EPS = 3e-12, FPMIN = 1e-300; let qab=a+b, qap=a+1, qam=a-1, c=1, d=1-qab*x/qap; if (Math.abs(d)<FPMIN) d=FPMIN; d=1/d; let h=d;
  for (let m=1;m<=MAXIT;m++){ const m2=2*m; let aa=m*(b-m)*x/((qam+m2)*(a+m2)); d=1+aa*d; if (Math.abs(d)<FPMIN) d=FPMIN; c=1+aa/c; if (Math.abs(c)<FPMIN) c=FPMIN; d=1/d; h*=d*c;
    aa=-(a+m)*(qab+m)*x/((a+m2)*(qap+m2)); d=1+aa*d; if (Math.abs(d)<FPMIN) d=FPMIN; c=1+aa/c; if (Math.abs(c)<FPMIN) c=FPMIN; d=1/d; const del=d*c; h*=del; if (Math.abs(del-1)<EPS) break; } return h; }
function lgamma(z){ const g = [76.18009172947146,-86.50532032941677,24.01409824083091,-1.231739572450155,0.1208650973866179e-2,-0.5395239384953e-5];
  let x = z, y = z, t = x + 5.5; t -= (x + 0.5)*Math.log(t); let s = 1.000000000190015; for (let j=0;j<6;j++) s += g[j]/++y; return -t + Math.log(2.5066282746310005*s/x); }
function ibeta(a,b,x){ if (x<=0) return 0; if (x>=1) return 1; const bt = Math.exp(lgamma(a+b)-lgamma(a)-lgamma(b)+a*Math.log(x)+b*Math.log(1-x));
  return x < (a+1)/(a+b+2) ? bt*betacf(a,b,x)/a : 1 - bt*betacf(b,a,1-x)/b; }
const pT = (t, df) => ibeta(df/2, 0.5, df/(df+t*t));   // two-sided p-value of a t statistic
const NOBS = 50;
function searchOnce(k){ const y = Array.from({length:NOBS}, randn); const my = y.reduce((a,b)=>a+b)/NOBS; const ps = [];
  for (let j=0;j<k;j++){ const x = Array.from({length:NOBS}, randn); const mx = x.reduce((a,b)=>a+b)/NOBS; let sxy=0, sxx=0, syy=0;
    for (let i=0;i<NOBS;i++){ const dx=x[i]-mx, dy=y[i]-my; sxy+=dx*dy; sxx+=dx*dx; syy+=dy*dy; }
    const r = sxy/Math.sqrt(sxx*syy); const t = r*Math.sqrt((NOBS-2)/(1-r*r)); ps.push(pT(t, NOBS-2)); } return ps; }
let ssN = 0, ssHit = 0;
function ssTally(){ const k = +$("#ssK").value; const th = 100*(1-Math.pow(0.95,k));
  $("#ssTally").innerHTML = `<div>Searches so far: <b>${ssN}</b> · found "p &lt; 0.05": <b>${ssHit}</b></div><div class="big">${ssN?(100*ssHit/ssN).toFixed(1):"–"}%</div><div class="meter"><i style="width:${ssN?100*ssHit/ssN:0}%"></i></div><div class="note">Theory for k = ${k}: 1 − 0.95<sup>${k}</sup> = ${th.toFixed(1)}%. A single planned test: 5%.</div>`; }
function ssDraw(ps){ const W = 720, H = 200, pad = 28, k = ps.length, bw = Math.max(3, (W-2*pad)/k - 3), maxL = 3;
  const yOf = p => H - pad - Math.min(maxL, -Math.log10(Math.max(p,1e-3)))/maxL*(H-2*pad);
  const line = yOf(0.05); const best = ps.indexOf(Math.min(...ps));
  let h = `<line x1="${pad}" x2="${W-pad}" y1="${line}" y2="${line}" stroke="#b42318" stroke-dasharray="5 4"/><text x="${W-pad-60}" y="${line-5}" fill="#b42318">p = 0.05</text>`;
  h += `<text x="${pad}" y="14">taller bar = smaller p-value · above the red line looks "significant"</text><line x1="${pad}" x2="${W-pad}" y1="${H-pad}" y2="${H-pad}" stroke="#d3dcdf"/>`;
  ps.forEach((p,i)=>{ const x = pad + i*((W-2*pad)/k) + 1.5, y = yOf(p); const sig = p < 0.05;
    h += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${(H-pad-y).toFixed(1)}" rx="2" fill="${sig?"#b42318":i===best?"#a86400":"#2747a8"}" opacity="${sig||i===best?1:.55}"/>`;
    if (k<=25) h += `<text x="${(x+bw/2).toFixed(1)}" y="${H-pad+13}" text-anchor="middle">x${i+1}</text>`; });
  $("#ssBars").innerHTML = h;
  const sig = ps.filter(p=>p<0.05).length;
  $("#ssMsg").className = "msg " + (sig ? "bad" : "info");
  $("#ssMsg").textContent = sig ? `"Found it": x${best+1} has p = ${ps[best].toFixed(3)}. ${sig} of ${k} noise variables look significant. Written up alone, this is a false discovery.` :
    `Nothing below 0.05 this time: the best is x${best+1} with p = ${ps[best].toFixed(3)}. Search again.`; }
$("#ssK").addEventListener("input", ()=>{ $("#ssKo").textContent = $("#ssK").value; ssN = 0; ssHit = 0; ssTally(); });
$("#ssOne").addEventListener("click", ()=>{ const ps = searchOnce(+$("#ssK").value); ssDraw(ps); ssN++; if (Math.min(...ps) < 0.05) ssHit++; ssTally(); });
$("#ssMany").addEventListener("click", async ()=>{ const k = +$("#ssK").value; let last = null;
  for (let b=0;b<10;b++){ for (let i=0;i<50;i++){ last = searchOnce(k); ssN++; if (Math.min(...last) < 0.05) ssHit++; } ssTally(); await wait(60); }
  ssDraw(last); });
$("#ssReset").addEventListener("click", ()=>{ ssN = 0; ssHit = 0; ssTally(); });
ssTally(); ssDraw(searchOnce(20)); ssN = 0; ssHit = 0; ssTally();

/* ---------------- Wednesday 4: CRISP-DM wheel ---------------- */
const PH = [
  {n:"Business understanding", s:["Business","understanding"], t:"Tasks: determine the business objectives, assess the situation (resources, risks, costs), set the data mining goals, write a project plan. Credit example: what counts as a default, what a wrong decision costs, what success looks like."},
  {n:"Data understanding", s:["Data","understanding"], t:"Tasks: collect the initial data, describe it, explore it, verify its quality. Credit example: 1,000 past loans, 70% good; the bad-loan rate by checking-account status; which columns are odd or missing."},
  {n:"Data preparation", s:["Data","preparation"], t:"Tasks: select, clean, construct (new variables), integrate (join tables) and format the data. Usually the longest phase. Monday's ETL is data preparation."},
  {n:"Modelling", s:["Modelling"], t:"Tasks: select a technique, design the test (a training and test split), build the model, assess it technically (accuracy on the test set). Credit example: logistic regression and a decision tree in Weeks 7 and 8."},
  {n:"Evaluation", s:["Evaluation"], t:"Tasks: evaluate the results against the business goal, review the process, decide the next step (deploy, iterate or stop). Credit example: does the score lower the cost of mistakes compared with the current rule, and is it fair?"},
  {n:"Deployment", s:["Deployment"], t:"Tasks: plan deployment, plan monitoring and maintenance, write the final report, review the project. Credit example: the score on the loan officer's screen, a monthly drift report, a note for branch managers."}
];
const KDD = [["Selection",[1]],["Preprocessing",[2]],["Transformation",[2]],["Data mining",[3]],["Interpretation / evaluation",[4]]];
const CX = 180, CY = 180, RO = 168, RI = 72;
const polar = (r, ang) => [CX + r*Math.cos(ang), CY + r*Math.sin(ang)];
function drawWheel(){
  let h = "";
  PH.forEach((p,i)=>{ const a0 = -Math.PI/2 + i*Math.PI/3 + 0.012, a1 = a0 + Math.PI/3 - 0.024;
    const [x0,y0] = polar(RO,a0), [x1,y1] = polar(RO,a1), [x2,y2] = polar(RI,a1), [x3,y3] = polar(RI,a0);
    const am = (a0+a1)/2, [tx,ty] = polar((RO+RI)/2, am);
    h += `<g class="ph" data-i="${i}" tabindex="0" role="button" aria-label="${p.n}"><path d="M${x0},${y0} A${RO},${RO} 0 0 1 ${x1},${y1} L${x2},${y2} A${RI},${RI} 0 0 0 ${x3},${y3} Z"/>` +
      p.s.map((w,j)=>`<text x="${tx.toFixed(1)}" y="${(ty + (j - (p.s.length-1)/2)*14 + 4).toFixed(1)}" text-anchor="middle">${w}</text>`).join("") + "</g>"; });
  h += `<circle class="core" cx="${CX}" cy="${CY}" r="${RI-8}"/><text class="coretext" x="${CX}" y="${CY+5}" text-anchor="middle">Data</text>`;
  const arc = (i,j,r) => { const a = -Math.PI/2 + (i+0.5)*Math.PI/3, b = -Math.PI/2 + (j+0.5)*Math.PI/3; const [x0,y0] = polar(r,a), [x1,y1] = polar(r,b); return `M${x0.toFixed(1)},${y0.toFixed(1)} Q${CX},${CY} ${x1.toFixed(1)},${y1.toFixed(1)}`; };
  h += `<path class="back" d="${arc(1,0,RI-12)}"/><path class="back" d="${arc(3,2,RI-12)}"/><path class="back" d="${arc(4,0,RI-12)}"/>`;
  h += `<circle class="token" id="wtok" r="7" cx="${CX}" cy="${CY-RO-0}" opacity="0"/>`;
  $("#wheel").innerHTML = h;
  $$("#wheel .ph").forEach(g=>{ const go = ()=>wheelPick(+g.dataset.i); g.addEventListener("click", go); g.addEventListener("keydown", e=>{ if (e.key==="Enter"||e.key===" "){ e.preventDefault(); go(); } }); });
}
function wheelPick(i, extra){ $$("#wheel .ph").forEach(g=>g.classList.toggle("on", +g.dataset.i===i)); $("#wheelText").textContent = (extra ? extra + " " : "") + PH[i].n + ". " + PH[i].t; }
drawWheel();
$("#kdd").innerHTML = KDD.map((k,i)=>`<span data-k="${i}" tabindex="0">${i+1}. ${k[0]}</span>`).join(" → ");
$$("#kdd span").forEach(s=>{ const on = ()=>{ $$("#wheel .ph").forEach(g=>g.classList.toggle("kdd", KDD[+s.dataset.k][1].includes(+g.dataset.i))); $("#wheelText").textContent = `KDD's "${KDD[+s.dataset.k][0]}" sits in CRISP-DM's ${KDD[+s.dataset.k][1].map(i=>PH[i].n).join(" and ")}. Business understanding and deployment have no KDD step of their own.`; };
  const off = ()=>$$("#wheel .ph").forEach(g=>g.classList.remove("kdd"));
  s.addEventListener("mouseenter", on); s.addEventListener("focus", on); s.addEventListener("mouseleave", off); s.addEventListener("blur", off); });
const ROUND = [[0,""],[1,""],[0,"Back to business understanding: the data cannot answer the question as first asked, so the question is sharpened."],[1,""],[2,""],[3,""],[2,"Back to data preparation: the model needs a variable that has not been built yet."],[3,""],[4,""],[5,"Deployment, and the cycle starts again with new questions from the users."]];
let wRun = 0;
$("#wheelPlay").addEventListener("click", async ()=>{ const me = ++wRun; const tok = $("#wtok"); tok.setAttribute("opacity", 1);
  for (const [i, extra] of ROUND){ if (me !== wRun) return; const a = -Math.PI/2 + (i+0.5)*Math.PI/3; const [x,y] = polar(RO+0, a);
    const x0 = +tok.getAttribute("cx"), y0 = +tok.getAttribute("cy"); const t0 = performance.now();
    await new Promise(res=>{ const step = t=>{ const p = reduce ? 1 : Math.min(1,(t-t0)/600); tok.setAttribute("cx", x0+(x-x0)*p); tok.setAttribute("cy", y0+(y-y0)*p); if (p<1) requestAnimationFrame(step); else res(); }; requestAnimationFrame(step); });
    wheelPick(i, extra); await wait(extra ? 2600 : 1500); } });

/* ---------------- Wednesday 5: sorting activity ---------------- */
const SPH = ["Business understanding","Data understanding","Data preparation","Modelling","Evaluation","Deployment"];
const CARDS = DATA.cards; let sPick = null; const sAt = {};
function sortDraw(){
  const card = c => `<button class="card" draggable="true" data-c="${c[0]}" aria-pressed="${sPick===c[0]}"><span class="no">${c[0]}</span>${esc(c[1])}</button>`;
  $("#sortPool").innerHTML = CARDS.filter(c=>!sAt[c[0]]).map(card).join("") || '<span class="note">All cards placed. Press Check.</span>';
  $("#sortBoard").innerHTML = SPH.map(p=>`<div class="sortcol ${sPick?"target":""}" data-p="${p}"><h4>${p}</h4>${CARDS.filter(c=>sAt[c[0]]===p).map(card).join("")}</div>`).join("");
  $$("#sortPool .card, #sortBoard .card").forEach(b=>{ b.addEventListener("click", e=>{ e.stopPropagation(); sPick = sPick===+b.dataset.c ? null : +b.dataset.c; sortDraw(); });
    b.addEventListener("dragstart", e=>e.dataTransfer.setData("text/plain", b.dataset.c)); });
  $$("#sortBoard .sortcol").forEach(col=>{ col.addEventListener("click", ()=>{ if (sPick===null) return; sAt[sPick] = col.dataset.p; sPick = null; sortDraw(); });
    col.addEventListener("dragover", e=>e.preventDefault());
    col.addEventListener("drop", e=>{ e.preventDefault(); const c = +e.dataTransfer.getData("text/plain"); if (c){ sAt[c] = col.dataset.p; sPick = null; sortDraw(); } }); });
}
$("#sortCheck").addEventListener("click", ()=>{ let right = 0; CARDS.forEach(c=>{ const el = $(`#sortBoard .card[data-c="${c[0]}"]`); if (!el) return; const ok = sAt[c[0]]===c[2]; if (ok) right++; el.classList.add(ok?"right":"wrong");
    el.title = ok ? `CRISP-DM task: ${c[3]}` : `Belongs in ${c[2]} (${c[3]})`; });
  $("#sortScore").textContent = `${right} / ${CARDS.length}`; const placed = Object.keys(sAt).length;
  $("#sortMsg").className = "msg " + (right===CARDS.length ? "good" : "info");
  $("#sortMsg").textContent = right===CARDS.length ? "All 18 in the right phase." : `${right} right${placed<CARDS.length?`, ${CARDS.length-placed} not placed yet`:""}. Red cards are in the wrong phase: hover one for a hint, move it, and check again.`; });
$("#sortShow").addEventListener("click", ()=>{ CARDS.forEach(c=>sAt[c[0]]=c[2]); sPick = null; sortDraw(); $("#sortCheck").click(); });
$("#sortReset").addEventListener("click", ()=>{ Object.keys(sAt).forEach(k=>delete sAt[k]); sPick = null; sortDraw(); $("#sortScore").textContent = ""; $("#sortMsg").className = "msg info"; $("#sortMsg").textContent = "Pick a card, then a phase."; });
sortDraw();

/* ---------------- Wednesday 6: credit-scoring case ---------------- */
const V = DATA.vals;
const CS = [
  {h:"1 · Business understanding", li:["Objective: approve more good borrowers and fewer bad ones than the current rule of thumb.","What counts as 'bad': the dataset labels each past loan good or bad; a real bank would define it, for example 90 days past due.",`Cost of mistakes (from the dataset's documentation): approving a bad applicant costs 5, rejecting a good one costs 1.`,"Data mining goal: a score that ranks applicants by risk, judged by the total cost of mistakes on new applicants."], q:"Why fix the cost of mistakes before seeing any data?"},
  {h:"2 · Data understanding", li:[`${V.n_appl} past applicants, 20 attributes (checking account, duration, credit history, purpose, amount, savings, employment, age, ...).`,`Outcome: ${V.n_good} good (${V.good_pct}%), ${V.n_bad} bad (${V.bad_pct}%).`,`Bad-loan rate by checking-account status: ${V.bad_A11}% if overdrawn (A11), ${V.bad_A14}% with no checking account (A14).`,`Median duration: ${V.dur_bad} months for bad loans, ${V.dur_good} for good ones.`], q:"Is checking-account status a cause of default?"},
  {h:"3 · Data preparation", li:["Codes like A11 to A14 become dummy variables; amounts stay in Deutsche Mark.","Check for impossible values (age under 18, negative amounts) and duplicates.","Decide which columns may be used at all: attribute 9 combines personal status and sex, attribute 20 is foreign-worker status."], q:"Which columns would you refuse to use, and why?"},
  {h:"4 · Modelling", li:["Split the 1,000 loans into a training set and a test set before fitting anything.","Fit a logistic regression and a decision tree on the training set (Weeks 7 and 8).","Assess them on the test set: accuracy, and the cost of mistakes under the 5:1 matrix."], q:"Why can't the test set be used to choose the tree's depth?"},
  {h:"5 · Evaluation", li:[`Benchmarks from the cost matrix: approve everyone costs ${V.cost_approve}; reject everyone costs ${V.cost_reject}.`,"Accuracy is not the goal: 'approve everyone' is already 70% accurate.","Does the score beat the bank's current rule on cost? Is it fair across groups? If not, go back to business understanding or data preparation."], q:"Reject-everyone has the lower cost. Why is it still a bad policy?"},
  {h:"6 · Deployment", li:["Show the score and its main reasons on the loan officer's screen; the officer still decides.","Monitor monthly: if the share of bad loans among approved applicants drifts up, retrain.","Write a one-page note for branch managers; review the project after six months."], q:"What could make a good model go bad a year after deployment?"}
];
const CSA = ["Because the cost decides what 'a good model' means. Fixed after looking at results, it can be bent to flatter whichever model you like.",
  "No. It is a pattern: an overdrawn account is a sign of other things about the applicant (income, spending). For deciding loans a reliable sign is enough; for policy you would need a causal design.",
  "Sex and marital status, and foreign-worker status, risk unfair or unlawful discrimination even if they predict well. Many lenders exclude them, and you should check that other columns are not standing in for them.",
  "If you choose the depth by looking at test-set results, the test set becomes part of the search (Station 3) and no longer measures performance on new data. Use a validation split or cross-validation.",
  "Because the cost matrix leaves out the profit on good loans. A bank that lends to no one has no business. The goal must be written in full.",
  "The world changes: incomes, interest rates, the kind of people who apply. A model trained on old loans can drift. That is why deployment includes monitoring."];
$("#csSteps").innerHTML = CS.map((c,i)=>`<span class="step" data-i="${i}" tabindex="0" role="button">${esc(c.h)}</span>`).join("");
function csShow(i){ $$("#csSteps .step").forEach((s,j)=>{ s.classList.toggle("on", j===i); s.classList.toggle("done", j<i); });
  const c = CS[i]; $("#csText").classList.remove("in"); void $("#csText").offsetWidth; $("#csText").classList.add("in");
  $("#csText").innerHTML = `<h3>${esc(c.h)}</h3><ul>${c.li.map(l=>`<li>${esc(l)}</li>`).join("")}</ul><div class="q"><b>Ask:</b> ${esc(c.q)} <button class="btn small" id="csAns">Show the answer</button><span id="csA" hidden> ${esc(CSA[i])}</span></div>` +
    `<div class="row">${i>0?'<button class="btn small" id="csPrev">Previous phase</button>':""}${i<CS.length-1?'<button class="btn small primary" id="csNext">Next phase</button>':""}</div>`;
  $("#csAns").addEventListener("click", ()=>{ $("#csA").hidden = !$("#csA").hidden; });
  if (i>0) $("#csPrev").addEventListener("click", ()=>csShow(i-1)); if (i<CS.length-1) $("#csNext").addEventListener("click", ()=>csShow(i+1)); }
$$("#csSteps .step").forEach(s=>{ s.addEventListener("click", ()=>csShow(+s.dataset.i)); s.addEventListener("keydown", e=>{ if (e.key==="Enter"){ csShow(+s.dataset.i); } }); });
csShow(0);

/* ---------------- Wednesday 7: exit ticket ---------------- */
const EXITW = [
  {q:"Fayyad, Piatetsky-Shapiro and Smyth (1996) describe data mining as…", o:["the whole KDD process","one step in the KDD process","a type of database","a significance test"], a:1, w:"KDD is the whole process; data mining is the step that finds patterns."},
  {q:"Which CRISP-DM phase comes first?", o:["Data understanding","Modelling","Business understanding","Data preparation"], a:2, w:"Every project starts from the business or policy question."},
  {q:"Lovell (1983) warned that…", o:["computers are too slow for econometrics","choosing the best of many regressors makes reported significance misleading","data warehouses are not needed","clustering cannot be used in economics"], a:1, w:"That is the specification-search problem."},
  {q:"You try 20 unrelated noise variables at the 5% level. Roughly how likely is at least one 'significant' result?", o:["5%","20%","64%","100%"], a:2, w:"1 − 0.95^20 ≈ 0.64."},
  {q:"'Check whether the model meets the business goal before anyone uses it' belongs to…", o:["Modelling","Evaluation","Deployment","Data preparation"], a:1, w:"Evaluation judges the model against the business goal; modelling judges it technically."}
];
quiz($("#exitW"), EXITW, ans=>{ const n=ans.filter(a=>a!==null).length, s=ans.filter((a,i)=>a===EXITW[i].a).length;
  $("#exitWScore").className = n===EXITW.length ? (s>=4?"msg good":"msg bad") : "msg info";
  $("#exitWScore").textContent = n===EXITW.length ? `${s} of 5 correct.` + (s>=4?" Well done.":" Revisit Stations 3 and 4.") : `${n} of 5 answered.`; });

/* ---------------- Teach mode, reveal, keyboard, materials ---------------- */
let setPoints = function(block, n){ const lis = block.querySelectorAll(".points li"); block.dataset.shown = n;
  lis.forEach((li,i)=>li.classList.toggle("pending", i >= n));
  const b = block.querySelector(".nextpt"); if (b) b.textContent = n >= lis.length ? "All points shown" : `Next point (${n} of ${lis.length})`; };
function teachOn(on){ document.body.classList.toggle("teaching", on); $("#teachBtn").setAttribute("aria-pressed", on); store.set("w2-teach", on);
  $$(".teach").forEach(t=>setPoints(t, on ? 1 : 99)); }
$$(".teach").forEach(t=>{ const nb = t.querySelector(".nextpt");
  nb.addEventListener("click",()=>setPoints(t, Math.min(+t.dataset.shown + 1, t.querySelectorAll(".points li").length)));
  const rv = t.querySelector(".reveal"), ans = t.querySelector(".ans");
  rv.addEventListener("click",()=>{ ans.hidden = !ans.hidden; rv.textContent = ans.hidden ? "Show the answer" : "Hide the answer"; }); });
$("#teachBtn").addEventListener("click",()=>teachOn(!document.body.classList.contains("teaching")));
function curStation(){ const ss = $$(`.day[data-day="${curDay}"] section.station`); let cur = ss[0];
  ss.forEach(s=>{ if (s.getBoundingClientRect().top < window.innerHeight*0.35) cur = s; }); return {ss, cur}; }
document.addEventListener("keydown", e=>{
  if (!document.body.classList.contains("teaching")) return;
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.altKey || e.ctrlKey || e.metaKey) return;
  const {ss, cur} = curStation(); const i = ss.indexOf(cur);
  if (e.key === "ArrowRight" || e.key === "PageDown"){
    e.preventDefault(); const t = cur && cur.querySelector(".teach");
    if (t && +t.dataset.shown < t.querySelectorAll(".points li").length) setPoints(t, +t.dataset.shown + 1);
    else if (ss[i+1]) ss[i+1].scrollIntoView({behavior: reduce ? "auto" : "smooth"});
  } else if (e.key === "ArrowLeft" || e.key === "PageUp"){
    e.preventDefault(); if (ss[i-1]) ss[i-1].scrollIntoView({behavior: reduce ? "auto" : "smooth"});
  } else if (e.key === "a" || e.key === "A"){ const rv = cur && cur.querySelector(".reveal"); if (rv) rv.click(); }
});
teachOn(!!store.get("w2-teach", false));
["mon","tue","wed"].forEach(d=>{ const head = $(`.day[data-day="${d}"] .dayhead`); if (!head) return;
  const box = document.createElement("div"); box.className = "mats";
  box.innerHTML = `<div class="lab-title">Your materials for this day (saved in this browser)</div><ul></ul>
    <form><input type="text" placeholder="Title, e.g. Slides for Monday" aria-label="Material title"><input type="text" placeholder="https://…" aria-label="Material link"><button class="btn small" type="submit">Add</button></form>`;
  head.appendChild(box); const key = "w2-mats-"+d;
  const draw = () => { const items = store.get(key, []);
    box.querySelector("ul").innerHTML = items.length ? items.map((m,i)=>`<li><a href="${esc(m.u)}" target="_blank" rel="noopener">${esc(m.t)}</a><button class="btn small" data-x="${i}" type="button" aria-label="Remove ${esc(m.t)}">Remove</button></li>`).join("") : '<li class="note">Add links to slides, videos, readings or LMS pages you use with this session.</li>';
    box.querySelectorAll("[data-x]").forEach(b=>b.addEventListener("click",()=>{ const it = store.get(key, []); it.splice(+b.dataset.x,1); store.set(key,it); draw(); })); };
  box.querySelector("form").addEventListener("submit", e=>{ e.preventDefault(); const [t,u] = box.querySelectorAll("input");
    const url = u.value.trim(); if (!/^https?:\/\//i.test(url)){ u.value = ""; u.placeholder = "Start the link with https://"; u.focus(); return; }
    const it = store.get(key, []); it.push({t: t.value.trim() || url, u: url}); store.set(key, it); t.value = ""; u.value = ""; draw(); });
  draw(); });

/* ---------------- entrance animation, keyword sweep, lesson plan follows timer ---------------- */
if (!reduce && "IntersectionObserver" in window){
  const io = new IntersectionObserver(es=>es.forEach(en=>{ if (en.isIntersecting){ en.target.classList.add("enter","sweep"); io.unobserve(en.target); } }), {threshold:.12});
  $$("section.station").forEach(sec=>io.observe(sec));
}
const _setPoints = setPoints;
setPoints = function(block, n){ const before = +block.dataset.shown || 0; _setPoints(block, n);
  if (n > before && n < 99){ const li = block.querySelectorAll(".points li")[n-1]; if (li){ li.classList.remove("fresh-pt"); void li.offsetWidth; li.classList.add("fresh-pt"); } } };
setInterval(()=>{ if (curDay === "notes") return; const t = $("#clock").textContent.split(":"); const m = +t[0] + (+t[1])/60;
  const rows = $$(`.day[data-day="${curDay}"] .lessonplan tbody tr`); let cur = null; rows.forEach(r=>{ if (m >= +r.dataset.from) cur = r; }); rows.forEach(r=>r.classList.toggle("now", r===cur && m>0)); }, 1000);

/* navFollow: when the class timer is not running, the bar highlights the station on screen */
function navFollow(){ if (tStart) return; const ss = $$(`.day[data-day="${curDay}"] section.station`); let cur = null;
  ss.forEach(x=>{ if (x.getBoundingClientRect().top < window.innerHeight*0.4) cur = x; });
  $$("#nav a").forEach(a=>{ const on = !!cur && a.dataset.s === cur.id; a.classList.toggle("now", on); if (on) { const n = $("#nav"); n.scrollLeft = (a.getBoundingClientRect().left - n.getBoundingClientRect().left) + n.scrollLeft - n.clientWidth/2 + a.clientWidth/2; } }); }
let navT = null; window.addEventListener("scroll", ()=>{ clearTimeout(navT); navT = setTimeout(navFollow, 80); }, {passive:true});
window.addEventListener("hashchange", ()=>setTimeout(navFollow, 120));

route();
setTimeout(navFollow, 150);
})();
