(function(){
"use strict";
const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = s => document.querySelector(s), $$ = s => Array.from(document.querySelectorAll(s));
const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const store = { get(k,d){ try{ const v = localStorage.getItem(k); return v===null?d:JSON.parse(v);}catch(e){return d;} }, set(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} } };
const fmt0 = v => Math.round(v).toLocaleString("en-IN");
const NUMCOLS = new Set(["n","mean","median","sd","households","value","rows","rows_affected","mpce","z","monthly_cons_rs","hh_size","head_age","land_acres"]);

function table(el, cols, rows, opt = {}){
  let h = '<table class="dt">' + (opt.caption ? `<caption>${esc(opt.caption)}</caption>` : "") + "<thead><tr>";
  cols.forEach(c => { h += `<th class="${NUMCOLS.has(c)?"num":""}">${esc(c)}</th>`; });
  h += "</tr></thead><tbody>";
  rows.forEach((r,i) => { h += `<tr data-i="${i}">`;
    cols.forEach(c => { const v = r[c]; const isNull = v === null || v === undefined || (typeof v === "number" && isNaN(v));
      h += `<td data-col="${esc(c)}" class="${typeof v==="number"?"num":""} ${isNull?"null":""}">${isNull?"NaN":esc(v)}</td>`; });
    h += "</tr>"; });
  el.innerHTML = h + "</tbody></table>";
  return el.querySelector("table");
}
function download(name, text, type){
  try { const blob = new Blob([text], {type: type || "text/plain"}); const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
    setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); }, 500); return true; } catch(e){ return false; }
}
/* seeded random numbers, so every class sees the same simulated households */
function mulberry32(a){ return function(){ a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function normal(rnd){ let u = 0, v = 0; while (u === 0) u = rnd(); v = rnd(); return Math.sqrt(-2*Math.log(u)) * Math.cos(2*Math.PI*v); }
const mean = a => a.reduce((s,x)=>s+x,0) / a.length;
const sd = a => { const m = mean(a); return Math.sqrt(a.reduce((s,x)=>s+(x-m)*(x-m),0) / (a.length-1)); };
function quantile(a, q){ const s = a.slice().sort((x,y)=>x-y); const h = (s.length-1)*q, lo = Math.floor(h); return lo+1 < s.length ? s[lo] + (h-lo)*(s[lo+1]-s[lo]) : s[lo]; }
const median = a => quantile(a, .5);

/* ---------------- days, nav and class timer ---------------- */
const DAYS = ["mon","tue","wed","notes"]; let curDay = "mon"; const nav = $("#nav"); let plan = [];
const SHORT = {s1:"Quality",s2:"MCAR/MAR/MNAR",s3:"Imputation",s4:"Codes, outliers",s5:"Units, labels",s6:"Features",s7:"Log",s8:"Exit ticket",
  t0:"Quiz 1",t1:"Load",t2:"Inspect",t3:"Duplicates",t4:"Text, codes, units",t5:"Outliers",t6:"Missing, dates",t7:"Features, save",
  w1:"Brief",w2:"Team",w3:"Business page",w4:"First extract",w5:"Dictionary",w6:"M1 check"};
const timers = Object.assign({mon:0,tue:0,wed:0,notes:0}, store.get("w03-timers", {})); let tStart = null, tInt = null;
function buildNav(){ nav.innerHTML = ""; plan = []; let acc = 0;
  $$(`.day[data-day="${curDay}"] section.station`).forEach((s,i)=>{ const a = document.createElement("a"); a.href = "#"+s.id; a.dataset.s = s.id;
    a.textContent = SHORT[s.id] ? (i+1)+" "+SHORT[s.id] : s.querySelector("h2").textContent.replace(/^(\d+)\.\s*/, "$1 ").slice(0, 30); nav.appendChild(a);
    const m = +s.dataset.min; if (m>0){ plan.push({id:s.id, from:acc, to:acc+m}); acc += m; } }); }
function tick(){
  const sec = Math.floor(timers[curDay] + (tStart ? (Date.now()-tStart)/1000 : 0));
  $("#clock").textContent = String(Math.floor(sec/60)).padStart(2,"0")+":"+String(sec%60).padStart(2,"0");
  const min = sec/60; const cur = plan.find(p=>min>=p.from && min<p.to);
  if (tStart) $$("#nav a").forEach(a=>a.classList.toggle("now", !!cur && a.dataset.s===cur.id));
  $$(`.day[data-day="${curDay}"] .lessonplan tbody tr`).forEach((r,i,all)=>{ const nxt = all[i+1]; r.classList.toggle("now", sec>0 && min >= +r.dataset.from && (!nxt || min < +nxt.dataset.from)); });
}
function stopTimer(){ if (tStart){ timers[curDay] += (Date.now()-tStart)/1000; tStart = null; clearInterval(tInt); store.set("w03-timers", timers); } $("#tStart").textContent = "Start"; }
$("#tStart").addEventListener("click", () => { if (tStart) stopTimer(); else { tStart = Date.now(); tInt = setInterval(tick, 1000); $("#tStart").textContent = "Pause"; } tick(); });
$("#tReset").addEventListener("click", () => { stopTimer(); timers[curDay] = 0; store.set("w03-timers", timers); tick(); });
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

/* ---------------- hero: a messy table cleaned one problem at a time ---------------- */
const HCOLS = ["hh_id","state","sector","hh_size","monthly_cons_rs","head_age"];
const HERO0 = [["HH1135","Tamil Nadu ","R","five","12,450",210],["HH1030","bihar","Rural","6","17.9",75],["HH1008","Maharastra","rural","3","17390",56],
  ["HH1008","Maharashtra","Rural","3","17390",56],["HH1024","MAHARASHTRA","U","4","-99",54]];
const HSTEPS = [
  {cap:"1. Strip spaces and fix the case of state names", f:r=>{ r[1] = r[1].trim().toLowerCase().replace(/\b\w/g,c=>c.toUpperCase()); }, cols:[1]},
  {cap:"2. Map spellings: Maharastra → Maharashtra", f:r=>{ if (r[1]==="Maharastra") r[1]="Maharashtra"; }, cols:[1]},
  {cap:"3. Sector codes: R → Rural, U → Urban", f:r=>{ r[2] = r[2].trim().toLowerCase()[0]==="r" ? "Rural" : "Urban"; }, cols:[2]},
  {cap:"4. Text to numbers: five → 5, '12,450' → 12450", f:r=>{ r[3] = r[3]==="five" ? 5 : +r[3]; r[4] = +String(r[4]).replace(/,/g,""); }, cols:[3,4]},
  {cap:"5. Codes to missing: -99 → NaN", f:r=>{ if (r[4]===-99) r[4]=null; }, cols:[4]},
  {cap:"6. Units: 17.9 is Rs thousand → 17,900", f:r=>{ if (r[4]!==null && r[4]<500) r[4]=Math.round(r[4]*1000); }, cols:[4]},
  {cap:"7. Impossible age: 210 → NaN", f:r=>{ if (r[5]>100) r[5]=null; }, cols:[5]},
  {cap:"8. Duplicates: HH1008 appears twice → keep one", dedupe:true}
];
function heroDraw(rows, changed){ const el = $("#heroT");
  let h = '<table class="dt"><thead><tr>' + HCOLS.map(c=>`<th>${c}</th>`).join("") + "</tr></thead><tbody>";
  rows.forEach((r,i)=>{ h += `<tr class="${r.gone?"out":""}">` + r.map((v,j)=>`<td class="${changed && changed.has(i+":"+j)?"hl":""} ${v===null?"null":""}">${v===null?"NaN":esc(typeof v==="string"?v.replace(/ $/,"␣"):v)}</td>`).join("") + "</tr>"; });
  el.innerHTML = h + "</tbody></table>"; }
(async function heroLoop(){
  let rows = HERO0.map(r=>r.slice()); heroDraw(rows);
  if (reduce) return;
  while (true){
    await wait(2200);
    for (const st of HSTEPS){
      $("#heroCap").textContent = st.cap; const ch = new Set();
      if (st.dedupe){ rows[3].gone = true; heroDraw(rows); await wait(1500); rows = rows.filter(r=>!r.gone); heroDraw(rows); }
      else { rows.forEach((r,i)=>{ const before = JSON.stringify(r); st.f(r); st.cols.forEach(j=>{ if (JSON.stringify(r)!==before) ch.add(i+":"+j); }); }); heroDraw(rows, ch); }
      await wait(1700);
    }
    $("#heroCap").textContent = "Clean: 4 households, every change logged"; await wait(2600);
    rows = HERO0.map(r=>r.slice()); $("#heroCap").textContent = "Raw survey rows, as they arrive"; heroDraw(rows);
  }
})();

/* ---------------- station 1: spot the problem ---------------- */
const SCOLS = ["hh_id","state","sector","hh_size","monthly_cons_rs","head_age","land_acres","survey_date"];
const SPOT = [
  ["HH1101","Kerala","Urban","4","24310","52","0.0","2022-09-14"],
  ["HH1102","Maharastra","Rural","5","15870","47","1.2","2022-10-02"],
  ["HH1103","Bihar","Rural","6","11240","210","0.0","2023-01-19"],
  ["HH1104","Uttar Pradesh","Rural","3","-99","38","2.5","2023-02-07"],
  ["HH1105","West Bengal","Rural","5","17.9","61","0.8","2023-03-11"],
  ["HH1106","Tamil Nadu","U","4","29860","44","0.0","2023-03-28"],
  ["HH1107","Bihar","Rural","five","9650","55","9999","2023-04-16"],
  ["HH1108","Kerala","Urban","3","","41","0.0","2023-05-03"],
  ["HH1109","Maharashtra","Urban","4","33120","50","0.0","2011-08-14"],
  ["HH1105","West Bengal","Rural","5","17.9","61","0.8","2023-03-11"]
];
const SPOTP = {"1:1":["consistency","'Maharastra' is a misspelling, so Maharashtra splits into two states."],
  "2:5":["validity","A household head aged 210 is impossible."],
  "3:4":["completeness","-99 is a code for 'not reported', not a number."],
  "4:4":["accuracy","Rs 17.9 a month for five people: this was typed in Rs thousand (Rs 17,900)."],
  "5:2":["consistency","'U' should be 'Urban', the label used everywhere else."],
  "6:3":["validity","'five' is text in a numeric column, so the whole column becomes text."],
  "6:6":["validity","9999 acres is a 'don't know' code, not land."],
  "7:4":["completeness","The consumption cell is blank."],
  "8:7":["timeliness","An interview dated 2011 in a 2022–23 survey: an old record or a wrong date."],
  "9:0":["uniqueness","HH1105 appears twice: the last row repeats row 5."]};
const DIMS = ["accuracy","completeness","consistency","timeliness","validity","uniqueness"];
let spotFound = new Set();
function spotInit(){ spotFound = new Set();
  table($("#spotT"), SCOLS, SPOT.map(r=>Object.fromEntries(SCOLS.map((c,j)=>[c, r[j]]))));
  $$("#spotT tbody tr").forEach((tr,i)=>tr.querySelectorAll("td").forEach((td,j)=>{ td.dataset.k = i+":"+j; if (td.textContent==="NaN") td.textContent = ""; }));
  $("#spotDims").innerHTML = DIMS.map(d=>`<span data-d="${d}">${d}</span>`).join("");
  $("#spotN").textContent = "0 / 10"; $("#spotMsg").className = "msg info"; $("#spotMsg").textContent = "Click a cell."; }
function spotHit(k, quiet){ const p = SPOTP[k]; const td = $(`#spotT td[data-k="${k}"]`);
  if (!p){ if (!quiet){ $("#spotMsg").className = "msg info"; $("#spotMsg").textContent = "That cell looks fine. Keep looking."; } return; }
  td.classList.add("found"); spotFound.add(k); $(`#spotDims span[data-d="${p[0]}"]`).classList.add("on");
  $("#spotN").textContent = `${spotFound.size} / 10`;
  if (!quiet){ $("#spotMsg").className = "msg good"; $("#spotMsg").innerHTML = `<b>${esc(p[0])}</b>: ${esc(p[1])}`; } }
$("#spotT").addEventListener("click", e=>{ const td = e.target.closest("td"); if (td) spotHit(td.dataset.k); });
$("#spotShow").addEventListener("click", ()=>{ Object.keys(SPOTP).forEach(k=>spotHit(k, true)); $("#spotMsg").className = "msg info"; $("#spotMsg").textContent = "All ten shown. All six dimensions are broken somewhere in ten rows."; });
$("#spotReset").addEventListener("click", spotInit);
spotInit();

/* ---------------- simulated households for stations 2 and 3 ---------------- */
const SIM = (function(){ const rnd = mulberry32(2026), out = [];
  for (let i=0;i<200;i++){ const urban = rnd() < .35; const v = Math.round((urban ? 26000 : 15000) * Math.exp(.5*normal(rnd)) / 10) * 10;
    out.push({urban, v, u: rnd(), jit: rnd()}); }
  const order = out.map((h,i)=>i).sort((a,b)=>out[a].v-out[b].v); order.forEach((idx,r)=>out[idx].rank = (r+.5)/out.length);
  return out; })();
function missProb(h, mech, p){
  if (mech === "MCAR") return p;
  if (mech === "MAR"){ const pr = p / (.35*2.5 + .65); return h.urban ? 2.5*pr : pr; }
  if (mech === "MNAR") return Math.min(1, 2*p*h.rank);
  return 0; }
const isMissing = (h, mech, p) => h.u < missProb(h, mech, p);

/* ---------------- station 2: mechanism simulator ---------------- */
const MX = v => 30 + 660 * (Math.log(v) - Math.log(3000)) / (Math.log(150000) - Math.log(3000));
let mech = "none";
(function mechInit(){ const svg = $("#mechPlot"); let h = "";
  h += '<text x="6" y="64">Rural</text><text x="6" y="144">Urban</text>';
  [5000,10000,20000,50000,100000].forEach(t=>{ h += `<line x1="${MX(t)}" x2="${MX(t)}" y1="20" y2="178" stroke="#e3e8ec"/><text x="${MX(t)}" y="194" text-anchor="middle">${t>=100000?"1 lakh":(t/1000)+"k"}</text>`; });
  SIM.forEach((d,i)=>{ const y = (d.urban ? 140 : 60) + (d.jit-.5)*44; h += `<circle data-i="${i}" cx="${MX(d.v).toFixed(1)}" cy="${y.toFixed(1)}" r="4" style="fill:${d.urban?"#2747a8":"#0d7568"};opacity:.75"/>`; });
  h += '<g id="mTrue" class="mvg"><line x1="0" x2="0" y1="14" y2="182" stroke="#13202a" stroke-dasharray="4 3"/><text x="4" y="14">true mean</text></g>';
  h += '<g id="mObs" class="mvg"><line x1="0" x2="0" y1="22" y2="182" stroke="#b42318" stroke-width="2"/><text x="4" y="30" style="fill:#b42318">observed mean</text></g>';
  svg.innerHTML = h; })();
const MECH_TXT = {none:"Every household answered. The observed mean is the true mean.",
  MCAR:"Missing completely at random: every household has the same chance of being missing. The observed mean stays close to the truth; you only lose precision.",
  MAR:"Missing at random given sector: urban households refuse 2.5 times as often. The overall observed mean is too low, but within each sector it is close to the truth, so group-wise fixes work.",
  MNAR:"Missing not at random: the higher the spending, the more likely the refusal. The observed mean is far too low, and nothing in the data can fix it."};
function mechDraw(){ const p = +$("#mechP").value/100; $("#mechPo").textContent = Math.round(p*100)+"%";
  const obs = [], obsR = [], obsU = [];
  SIM.forEach((d,i)=>{ const m = isMissing(d, mech, p); const c = $(`#mechPlot circle[data-i="${i}"]`);
    c.style.opacity = m ? .12 : .75; c.setAttribute("r", m ? 3 : 4); if (!m){ obs.push(d.v); (d.urban?obsU:obsR).push(d.v); } });
  const all = SIM.map(d=>d.v), tm = mean(all), om = mean(obs);
  const tR = mean(SIM.filter(d=>!d.urban).map(d=>d.v)), tU = mean(SIM.filter(d=>d.urban).map(d=>d.v));
  $("#mTrue").style.transform = `translateX(${MX(tm)}px)`; $("#mObs").style.transform = `translateX(${MX(om)}px)`;
  const bias = 100*(om-tm)/tm;
  $("#mechStats").innerHTML = `<div class="stat"><span>True mean (all 200)</span><b>Rs ${fmt0(tm)}</b></div>`+
    `<div class="stat ${Math.abs(bias)>5?"bad":"good"}"><span>Observed mean (${obs.length} answered)</span><b>Rs ${fmt0(om)}</b></div>`+
    `<div class="stat ${Math.abs(bias)>5?"bad":"good"}"><span>Bias of the observed mean</span><b>${bias>=0?"+":""}${bias.toFixed(1)}%</b></div>`+
    `<div class="stat"><span>Rural: true vs observed</span><b>${fmt0(tR)} · ${obsR.length?fmt0(mean(obsR)):"–"}</b></div>`+
    `<div class="stat"><span>Urban: true vs observed</span><b>${fmt0(tU)} · ${obsU.length?fmt0(mean(obsU)):"–"}</b></div>`;
  $("#mechText").textContent = MECH_TXT[mech]; }
$$("[data-mech]").forEach(b=>b.addEventListener("click",()=>{ mech = b.dataset.mech; $$("[data-mech]").forEach(x=>x.setAttribute("aria-pressed", x===b)); mechDraw(); }));
$("#mechP").addEventListener("input", mechDraw);
$("#mTrue").style.transition = $("#mObs").style.transition = "transform .7s cubic-bezier(.2,.8,.2,1)";
mechDraw();

/* ---------------- station 3: imputation playground ---------------- */
const IBINS = 20, IW = 4000;
let imp = "truth";
(function(){ $("#impHist").innerHTML = Array.from({length:IBINS},()=>'<div class="bin"><div class="seg obs"></div><div class="seg imp"></div></div>').join("");
  $("#impAxis").innerHTML = ["0","20k","40k","60k","80k+"].map(t=>`<span>${t}</span>`).join(""); })();
function impDraw(){ const p = +$("#impP").value/100, m = $("#impM").value; $("#impPo").textContent = Math.round(p*100)+"%";
  const miss = SIM.map(d=>isMissing(d, m, p)); const obsV = SIM.filter((d,i)=>!miss[i]).map(d=>d.v);
  const medR = median(SIM.filter((d,i)=>!miss[i] && !d.urban).map(d=>d.v)), medU = median(SIM.filter((d,i)=>!miss[i] && d.urban).map(d=>d.v));
  let vals = []; // {v, imp}
  if (imp === "truth") vals = SIM.map(d=>({v:d.v, imp:false}));
  else if (imp === "drop") vals = obsV.map(v=>({v, imp:false}));
  else { const fill = imp==="mean" ? mean(obsV) : imp==="median" ? median(obsV) : null;
    vals = SIM.map((d,i)=>miss[i] ? {v: fill!==null ? fill : (d.urban?medU:medR), imp:true} : {v:d.v, imp:false}); }
  const cO = new Array(IBINS).fill(0), cI = new Array(IBINS).fill(0);
  vals.forEach(x=>{ const b = Math.min(IBINS-1, Math.floor(x.v/IW)); (x.imp?cI:cO)[b]++; });
  const mx = Math.max(10, ...cO.map((c,i)=>c+cI[i]));
  $$("#impHist .bin").forEach((bin,i)=>{ bin.querySelector(".obs").style.height = (100*cO[i]/mx)+"%"; bin.querySelector(".imp").style.height = (100*cI[i]/mx)+"%";
    bin.title = `Rs ${i*IW/1000}k–${(i+1)*IW/1000}k: ${cO[i]} observed, ${cI[i]} filled`; });
  const tv = SIM.map(d=>d.v), v = vals.map(x=>x.v);
  const row = (name, a) => ({method:name, n:a.length, mean:fmt0(mean(a)), median:fmt0(median(a)), sd:fmt0(sd(a)), "SD vs truth":(100*(sd(a)/sd(tv)-1)).toFixed(1)+"%"});
  const names = {truth:"Truth (no gaps)", drop:"Drop missing", mean:"Mean imputation", median:"Median imputation", group:"Group median (sector)"};
  table($("#impStats"), ["method","n","mean","median","sd","SD vs truth"], imp==="truth" ? [row("Truth (no gaps)", tv)] : [row("Truth (no gaps)", tv), row(names[imp], v)]);
  $("#impStats").querySelectorAll("tbody tr:last-child td").forEach(td=>td.classList.add("hl")); }
$$("[data-imp]").forEach(b=>b.addEventListener("click",()=>{ imp = b.dataset.imp; $$("[data-imp]").forEach(x=>x.setAttribute("aria-pressed", x===b)); impDraw(); }));
$("#impP").addEventListener("input", impDraw); $("#impM").addEventListener("change", impDraw);
impDraw();

/* ---------------- station 4: outlier detector on the lab's MPCE ---------------- */
const OUT = W3.mpce; // [{id, v, sector, land, edu, size, cons}]
let outLog = false, outZ = false;
function outDraw(){ const k = +$("#outK").value; $("#outKo").textContent = k.toFixed(1);
  const val = d => outLog ? Math.log(d.v) : d.v;
  const xs = OUT.map(val); const q1 = quantile(xs,.25), q3 = quantile(xs,.75), iqr = q3-q1, up = q3 + k*iqr, lo = q1 - k*iqr;
  const raw = OUT.map(d=>d.v), m = mean(raw), s = sd(raw);
  const lo_ = outLog ? Math.log(800) : 0, hi_ = outLog ? Math.log(300000) : 250000;
  const X = x => 20 + 680 * (x - lo_) / (hi_ - lo_);
  const svg = $("#outPlot");
  if (!svg.dataset.ready){ let h = ""; OUT.forEach((d,i)=>{ h += `<circle data-i="${i}" cx="20" cy="${(30 + (i*37 % 80)).toFixed(0)}" r="3.5" style="fill:#2747a8;opacity:.7"/>`; });
    h += '<g id="fenceU"><line x1="0" x2="0" y1="12" y2="118" stroke="#b42318" stroke-width="2"/><text x="4" y="12" style="fill:#b42318">upper fence</text></g>';
    h += '<g id="axisO"></g>'; svg.innerHTML = h; svg.dataset.ready = 1; $("#fenceU").style.transition = "transform .6s cubic-bezier(.2,.8,.2,1)"; }
  let nIqr = 0, nZ = 0;
  OUT.forEach((d,i)=>{ const c = svg.querySelector(`circle[data-i="${i}"]`); const x = val(d); const f = x > up || x < lo; const z = Math.abs((d.v-m)/s) > 3;
    if (f) nIqr++; if (z) nZ++;
    c.setAttribute("cx", X(Math.min(x, hi_)).toFixed(1)); c.style.fill = f ? "#b42318" : "#2747a8"; c.setAttribute("r", (outZ && z) ? 7 : 3.5);
    c.style.stroke = (outZ && z) ? "#a86400" : "none"; c.style.strokeWidth = 2; c.style.opacity = f ? .95 : .55; });
  $("#fenceU").style.transform = `translateX(${X(Math.min(up, hi_)).toFixed(1)}px)`;
  const ticks = outLog ? [1000,3000,10000,30000,100000,300000] : [0,50000,100000,150000,200000,250000];
  $("#axisO").innerHTML = ticks.map(t=>{ const x = X(outLog ? Math.log(t) : t); return `<line x1="${x}" x2="${x}" y1="118" y2="124" stroke="#4b5b66"/><text x="${x}" y="138" text-anchor="${x>660?"end":"middle"}">${t>=100000?(t/100000)+" lakh":(t/1000)+"k"}</text>`; }).join("");
  const fenceRs = outLog ? Math.exp(up) : up;
  $("#outMsg").innerHTML = `${outLog?"log MPCE":"MPCE"}: Q1 = ${outLog?q1.toFixed(2):"Rs "+fmt0(q1)}, Q3 = ${outLog?q3.toFixed(2):"Rs "+fmt0(q3)}, upper fence = ${outLog?up.toFixed(2)+" (Rs "+fmt0(fenceRs)+")":"Rs "+fmt0(up)}. <b>${nIqr}</b> of ${OUT.length} households flagged by the IQR rule` + (outZ ? `; <b>${nZ}</b> have |z| &gt; 3 (ringed).` : ".");
}
const TWO = OUT.filter(d=>d.id==="HH1004"||d.id==="HH1048").map(d=>({hh_id:d.id, sector:d.sector, hh_size:d.size, monthly_cons_rs:fmt0(d.cons), mpce:fmt0(d.v), education:d.edu, land_acres:d.land}));
table($("#outT"), ["hh_id","sector","hh_size","monthly_cons_rs","mpce","education","land_acres"], TWO);
const DEC = {HH1004:"<b>Error.</b> Rural, landless, illiterate head, five members, Rs 11.8 lakh a month: nothing else in the row supports it. Probably two extra zeros (Rs 11,800). Set to missing and log it.",
  HH1048:"<b>Genuine.</b> Urban Pune, graduate head, 25 acres, four members. A very rich household: keep it, and use medians or logs so it does not dominate."};
$$("[data-dec]").forEach(b=>b.addEventListener("click",()=>{ $("#outDec").innerHTML = DEC[b.dataset.dec]; }));
$("#outK").addEventListener("input", outDraw);
$("#outLog").addEventListener("click",()=>{ outLog = !outLog; $("#outLog").setAttribute("aria-pressed", outLog); outDraw(); });
$("#outZ").addEventListener("click",()=>{ outZ = !outZ; $("#outZ").setAttribute("aria-pressed", outZ); outDraw(); });
outDraw();

/* ---------------- station 5: fix it ---------------- */
const FIX0 = [["HH01","Kerala","21500"],["HH02","kerala ","18,200"],["HH03","Kerela","16.4"],["HH04","Bihar","9800"],["HH05"," bihar","Rs 11200"],
  ["HH06","Bihar","8.9"],["HH07","Maharastra","24300"],["HH07","Maharashtra","24300"],["HH09","MAHARASHTRA","31,000"],["HH04","Bihar","9800"]];
let fixRows, fixDone;
const show = v => typeof v === "string" ? `'${v.replace(/ /g,"␣")}'` : fmt0(v);
function fixDraw(changed){ const live = fixRows.filter(r=>!r.gone);
  let h = '<table class="dt"><thead><tr><th>hh_id</th><th>state</th><th class="num">monthly_cons_rs</th></tr></thead><tbody>';
  fixRows.forEach((r,i)=>{ h += `<tr class="${r.gone?"gone":""}"><td>${r.id}</td><td class="${changed&&changed.has(i+":s")?"chg hl":""}">${esc(show(r.s))}</td><td class="num ${changed&&changed.has(i+":c")?"chg hl":""}">${esc(show(r.c))}</td></tr>`; });
  $("#fixT").innerHTML = h + "</tbody></table>";
  const vc = {}; live.forEach(r=>{ const k = show(r.s); vc[k] = (vc[k]||0) + 1; });
  const ks = Object.keys(vc).sort((a,b)=>vc[b]-vc[a]); const known = ["'Kerala'","'Bihar'","'Maharashtra'"];
  $("#fixVC").innerHTML = ks.map(k=>`<div class="vr ${known.includes(k)?"":"bad"}"><span>${esc(k)}</span><div class="vb" style="width:${100*vc[k]/4}%"></div><span>${vc[k]}</span></div>`).join("") + `<div class="note">${ks.length} labels for 3 states · ${live.length} rows</div>`; }
function fixInit(){ fixRows = FIX0.map(r=>({id:r[0], s:r[1], c:r[2]})); fixDone = new Set(); $$("[data-fix]").forEach(b=>b.classList.remove("primary")); fixDraw();
  $("#fixMsg").className = "msg info"; $("#fixMsg").textContent = "Ten rows as they arrive. Press step 1."; }
const FIXF = [
  ["Strip spaces and title case: 'kerala ', ' bihar' and 'MAHARASHTRA' are fixed. 'Kerela' and 'Maharastra' remain.", r=>{ const n = r.s.trim().toLowerCase().replace(/\b\w/g,c=>c.toUpperCase()); if (n!==r.s){ r.s = n; return "s"; } }],
  ["A dictionary maps the remaining spellings: Kerela → Kerala, Maharastra → Maharashtra.", r=>{ const m = {Kerela:"Kerala", Maharastra:"Maharashtra"}; if (m[r.s]){ r.s = m[r.s]; return "s"; } }],
  ["Remove 'Rs' and commas, then convert: every consumption value is now a number.", r=>{ if (typeof r.c === "string"){ r.c = +r.c.replace("Rs","").replace(/,/g,"").trim(); return "c"; } }],
  ["Values below Rs 500 for a whole household were typed in Rs thousand: 16.4 → 16,400 and 8.9 → 8,900.", r=>{ if (typeof r.c === "number" && r.c < 500){ r.c = Math.round(r.c*1000); return "c"; } }],
  ["Exact duplicates removed: HH04 (a plain copy) and HH07 (a copy that became identical only after its state was fixed). 8 households remain.", null]
];
function dedupe(){ const seen = new Set(); let n = 0; fixRows.forEach(r=>{ if (r.gone) return; const k = r.id+"|"+r.s+"|"+r.c; if (seen.has(k)){ r.gone = true; n++; } else seen.add(k); }); return n; }
$$("[data-fix]").forEach(b=>b.addEventListener("click",()=>{ const i = +b.dataset.fix;
  const need = [...Array(i).keys()].filter(j=>!fixDone.has(j));
  if (need.length){ $("#fixMsg").className = "msg bad"; $("#fixMsg").textContent = `Do step ${need[0]+1} first: the order matters.`; return; }
  const ch = new Set();
  if (FIXF[i][1]) fixRows.forEach((r,k)=>{ if (r.gone) return; const c = FIXF[i][1](r); if (c) ch.add(k+":"+c); }); else dedupe();
  fixDone.add(i); b.classList.add("primary"); fixDraw(ch); $("#fixMsg").className = "msg good"; $("#fixMsg").textContent = FIXF[i][0]; }));
$("#fixWrong").addEventListener("click",()=>{ fixInit(); const n = dedupe(); fixDraw();
  $("#fixMsg").className = "msg bad"; $("#fixMsg").textContent = `Deduplicating first removes only ${n} row (the plain copy of HH04). The two HH07 rows differ in spelling, so both survive and are counted twice. Standardise first, then deduplicate.`; });
$("#fixReset").addEventListener("click", fixInit);
fixInit();

/* ---------------- station 6: feature lab on the 300 clean households ---------------- */
const HH = W3.hh; // {cons:[], size:[], q:[], edu:[]}
const FB = 24;
const FEAT = {
  total:{get:i=>HH.cons[i], lo:0, hi:96000, lab:["0","24k","48k","72k","96k+"], name:"household consumption (Rs a month)"},
  mpce:{get:i=>HH.cons[i]/HH.size[i], lo:0, hi:24000, lab:["0","6k","12k","18k","24k+"], name:"MPCE (Rs per person a month)"},
  log:{get:i=>Math.log(HH.cons[i]/HH.size[i]), lo:6.5, hi:12.5, lab:["6.5","8","9.5","11","12.5"], name:"log MPCE"}
};
let feat = "total", featQ = false;
(function(){ $("#featHist").innerHTML = Array.from({length:FB},()=>'<div class="bin">' + [0,1,2,3,4].map(q=>`<div class="seg q${q}"></div>`).join("") + "</div>").join(""); })();
function featDraw(){ const F = FEAT[feat]; const cnt = Array.from({length:FB},()=>[0,0,0,0,0]);
  HH.cons.forEach((_,i)=>{ const x = F.get(i); const b = Math.max(0, Math.min(FB-1, Math.floor(FB*(x-F.lo)/(F.hi-F.lo)))); cnt[b][HH.q[i]]++; });
  const mx = Math.max(...cnt.map(c=>c.reduce((s,x)=>s+x,0)));
  $$("#featHist .bin").forEach((bin,b)=>{ const tot = cnt[b].reduce((s,x)=>s+x,0);
    bin.querySelectorAll(".seg").forEach((seg,q)=>{ seg.style.height = (featQ ? 100*cnt[b][q]/mx : (q===2 ? 100*tot/mx : 0)) + "%"; seg.style.background = featQ ? "" : "#3f63c2"; }); });
  $("#featAxis").innerHTML = F.lab.map(t=>`<span>${t}</span>`).join("");
  const sk = W3.skew[feat];
  $("#featMsg").innerHTML = `${F.name}: skewness <b>${sk.toFixed(2)}</b>. ` + (feat==="total" ? "Bigger households spend more in total, so this mixes living standards with household size." :
    feat==="mpce" ? "Per person, households of different sizes are comparable, but the long right tail remains (the rich Pune household is off the chart)." :
    "The log pulls in the right tail: the distribution is close to bell-shaped, and the rich household is no longer far away.") +
    (featQ ? " Colours: quintiles Q1 (lightest, poorest) to Q5 (darkest, richest), each 60 households." : ""); }
$$("[data-feat]").forEach(b=>b.addEventListener("click",()=>{ feat = b.dataset.feat; $$("[data-feat]").forEach(x=>x.setAttribute("aria-pressed", x===b)); featDraw(); }));
$("#featQ").addEventListener("click",()=>{ featQ = !featQ; $("#featQ").setAttribute("aria-pressed", featQ); featDraw(); });
featDraw();
const EDU_LEVELS = ["Graduate+","Higher secondary","Illiterate","Not reported","Primary","Secondary"];
let dumDrop = true;
function dumDraw(){ const lv = dumDrop ? EDU_LEVELS.slice(1) : EDU_LEVELS; const rows = [];
  const pick = []; EDU_LEVELS.forEach(e=>{ const i = HH.edu.indexOf(e); if (i>=0) pick.push(i); });
  pick.forEach(i=>{ const r = {head_education: HH.edu[i]}; lv.forEach(l=>{ r["edu_"+l] = HH.edu[i]===l ? 1 : 0; }); rows.push(r); });
  table($("#dumT"), ["head_education", ...lv.map(l=>"edu_"+l)], rows);
  if (dumDrop) $("#dumT").insertAdjacentHTML("beforeend", '<p class="note" style="padding:6px 10px">Graduate+ has all zeros: it is the base category.</p>'); }
$("#dumDrop").addEventListener("click",()=>{ dumDrop = !dumDrop; $("#dumDrop").setAttribute("aria-pressed", dumDrop); $("#dumDrop").textContent = dumDrop ? "drop_first=True" : "drop_first=False (dummy trap)"; dumDraw(); });
dumDraw();
table($("#quintT"), W3.quint.cols, W3.quint.rows);

/* ---------------- station 7: replay the real cleaning log ---------------- */
const LOG = W3.log; // [{step, column, problem, action, rows_affected, rows_after}]
function logInit(){ table($("#logT"), ["step","column","problem","action","rows_affected"], LOG); $$("#logT tbody tr").forEach(tr=>tr.classList.add("wait")); $("#logRows").textContent = W3.rows_raw; }
let logBusy = false;
$("#logPlay").addEventListener("click", async ()=>{ if (logBusy) return; logBusy = true; logInit(); const trs = $$("#logT tbody tr");
  for (let i=0;i<trs.length;i++){ trs.forEach(t=>t.classList.remove("now")); trs[i].classList.remove("wait"); trs[i].classList.add("now");
    $("#logRows").textContent = LOG[i].rows_after; $("#logMsg").textContent = `Step ${LOG[i].step}: ${LOG[i].action} (${LOG[i].rows_affected} rows).`; await wait(700); }
  trs.forEach(t=>t.classList.remove("now")); $("#logMsg").className = "msg good";
  $("#logMsg").textContent = `${LOG.length} logged changes take the file from ${W3.rows_raw} rows to ${W3.rows_clean} households. Rerun the code and you get the same file.`; logBusy = false; });
$("#logSwap").addEventListener("click",()=>{ $("#logMsg").className = "msg bad";
  $("#logMsg").innerHTML = `If the units step runs before the codes step, the ${W3.swap.n} consumption codes -99 are below Rs 500, so they are multiplied by 1,000 and become <b>Rs -99,000</b> each. Mean household consumption would be Rs ${fmt0(W3.swap.wrong_mean)} instead of Rs ${fmt0(W3.swap.clean_mean)}.`; });
logInit();

/* ---------------- quizzes ---------------- */
function quiz(el, qs, key, onChange){
  const saved = store.get(key, {a:[], locked:false}); const answers = qs.map((_,i)=>(saved.a[i] === undefined || saved.a[i] === null) ? null : saved.a[i]);
  el.innerHTML = "";
  qs.forEach((qq,i)=>{ const d = document.createElement("div"); d.className = "q-card";
    d.innerHTML = `<div><b>${i+1}.</b> ${esc(qq.q)}</div><div class="opts">${qq.o.map((o,j)=>`<button class="opt" data-j="${j}">${esc(o)}</button>`).join("")}</div><div class="why"></div>`;
    d.querySelectorAll(".opt").forEach(b=>b.addEventListener("click",()=>{ if (el.classList.contains("quizlock")) return; answers[i] = +b.dataset.j;
      d.querySelectorAll(".opt").forEach(x=>x.classList.toggle("right", x===b)); store.set(key, {a:answers, locked:false}); onChange(answers, false); }));
    if (answers[i] !== null) d.querySelectorAll(".opt")[answers[i]].classList.add("right");
    el.appendChild(d); });
  return {answers, saved};
}
function mark(el, qs, answers){ el.classList.add("quizlock");
  el.querySelectorAll(".q-card").forEach((d,i)=>{ const opts = d.querySelectorAll(".opt"); opts.forEach(x=>x.classList.remove("right","wrong"));
    opts[qs[i].a].classList.add("right"); if (answers[i] !== null && answers[i] !== qs[i].a) opts[answers[i]].classList.add("wrong");
    d.querySelector(".why").textContent = (answers[i] === qs[i].a ? "Correct. " : "Not quite. ") + qs[i].w; });
  return answers.filter((a,i)=>a===qs[i].a).length; }
const EXIT = [
  {q:"You fill 20 missing consumption values with the mean. What happens to the standard deviation?", o:["It rises","It falls","It stays the same","It becomes zero"], a:1, w:"The filled values sit exactly at the mean: they add to the count but not to the spread."},
  {q:"Q1 = 20 and Q3 = 40. Where is the upper IQR fence with k = 1.5?", o:["40","60","70","80"], a:2, w:"IQR = 20, so the fence is 40 + 1.5 × 20 = 70."},
  {q:"A household head's age is recorded as -99. What should you do first?", o:["Delete the household","Replace -99 with missing","Take the absolute value, 99","Replace it with the mean age"], a:1, w:"-99 is a 'not reported' code. Make it missing, then decide how to handle missing ages."},
  {q:"Consumption is missing more often for urban households, and sector is recorded. This is…", o:["MCAR","MAR","MNAR","Not a missing-data problem"], a:1, w:"Missingness depends on an observed variable (sector): missing at random given sector."},
  {q:"Why do economists often use log MPCE instead of MPCE?", o:["Logs remove all outliers","MPCE is right-skewed; logs make it closer to symmetric and read as % changes","Logs make every value positive","Logs are required by pandas"], a:1, w:"Logs pull in the long right tail and turn differences into approximate percentage differences."}
];
const ex = quiz($("#exitQ"), EXIT, "w03-exit", ans=>{ const n = ans.filter(a=>a!==null).length;
  if (n === EXIT.length){ const s = mark($("#exitQ"), EXIT, ans); store.set("w03-exit", {a:ans, locked:true});
    $("#exitScore").className = s>=4 ? "msg good" : "msg bad"; $("#exitScore").textContent = `${s} of 5 correct.` + (s>=4 ? " You are ready for Tuesday's lab." : " Revisit Stations 3 and 4 before the lab."); }
  else $("#exitScore").textContent = `${n} of 5 answered.`; });
if (ex.saved.locked){ const s = mark($("#exitQ"), EXIT, ex.answers); $("#exitScore").className = s>=4 ? "msg good" : "msg bad"; $("#exitScore").textContent = `${s} of 5 correct.`; }

const QUIZ1 = [
  {q:"Which statement about a primary key is true?", o:["It may repeat if the rows differ elsewhere","It must be unique and never NULL","It must be a number","Every table needs two of them"], a:1, w:"A primary key identifies each row: unique and never NULL. Text keys such as 'L101' are fine."},
  {q:"loans.borrower_id REFERENCES borrowers(borrower_id). What does the DBMS refuse?", o:["A borrower with no loan","A loan for a borrower who does not exist","Two loans for one borrower","A loan with NULL rate"], a:1, w:"Referential integrity: a foreign key must match an existing primary key, so an orphan loan is refused."},
  {q:"You want purposes whose average loan is above ₹3 lakh. Which clause tests the average?", o:["WHERE","HAVING","ORDER BY","FROM"], a:1, w:"Averages exist only after GROUP BY; HAVING filters groups, WHERE filters rows."},
  {q:"A LEFT JOIN from borrowers to loans returns a borrower with NULL in loan_id. Why?", o:["The query has an error","The borrower has no loan","The loan was deleted","The amount is zero"], a:1, w:"A LEFT JOIN keeps every borrower and fills the loan columns with NULL when nothing matches."},
  {q:"In ETL, converting all amounts to rupees and standardising state names happens in which step?", o:["Extract","Transform","Load","Query"], a:1, w:"Transform cleans and conforms the data between extracting it from sources and loading it into the warehouse."},
  {q:"In a star schema for retail sales, which column belongs in the fact table?", o:["store_city","product_category","sales_amount","month_name"], a:2, w:"Facts are the numeric measures being analysed; city, category and month describe them and live in dimension tables."},
  {q:"Going from monthly sales by district to yearly sales by state is…", o:["Drill-down","Roll-up","Slice","Pivot"], a:1, w:"Roll-up aggregates to a coarser level of a hierarchy (month → year, district → state)."},
  {q:"Fixing year = 2023 to look at one layer of the sales cube is…", o:["Slice","Dice","Drill-down","Roll-up"], a:0, w:"A slice fixes one dimension at a single value. A dice selects ranges on two or more dimensions."}
];
let quizState = quiz($("#quizQ"), QUIZ1, "w03-quiz1", ans=>{ $("#quizScore").className = "msg info"; $("#quizScore").textContent = `${ans.filter(a=>a!==null).length} of 8 answered.`; });
function quizSubmit(){ const ans = quizState.answers; const n = ans.filter(a=>a!==null).length;
  if (n < QUIZ1.length && !confirm(`${QUIZ1.length-n} question(s) unanswered. Submit anyway?`)) return;
  const s = mark($("#quizQ"), QUIZ1, ans); store.set("w03-quiz1", {a:ans, locked:true});
  $("#quizScore").className = s>=6 ? "msg good" : "msg bad"; $("#quizScore").textContent = `Score: ${s} of 8. ` + (s>=6 ? "Well done." : "Revise Week 1 (keys, HAVING, joins) and Week 2 (ETL, star schema, OLAP)."); }
$("#quizSubmit").addEventListener("click", quizSubmit);
$("#quizReset").addEventListener("click",()=>{ if (!confirm("Clear your quiz answers in this browser?")) return; store.set("w03-quiz1", {a:[], locked:false}); $("#quizQ").classList.remove("quizlock");
  quizState = quiz($("#quizQ"), QUIZ1, "w03-quiz1", ans=>{ $("#quizScore").textContent = `${ans.filter(a=>a!==null).length} of 8 answered.`; }); $("#quizScore").className = "msg info"; $("#quizScore").textContent = "Answer all eight, then press Submit."; });
if (quizState.saved.locked){ const s = mark($("#quizQ"), QUIZ1, quizState.answers); $("#quizScore").className = "msg info"; $("#quizScore").textContent = `Submitted earlier: ${s} of 8.`; }
let qcInt = null;
$("#quizStart").addEventListener("click",()=>{ const end = Date.now() + 600000; clearInterval(qcInt);
  qcInt = setInterval(()=>{ const left = Math.max(0, Math.round((end-Date.now())/1000)); $("#quizClock").textContent = String(Math.floor(left/60)).padStart(2,"0")+":"+String(left%60).padStart(2,"0");
    if (!left){ clearInterval(qcInt); $("#quizClock").textContent = "Time"; } }, 250); });

/* ---------------- Tuesday: copy buttons ---------------- */
$$("button.copy").forEach(b=>b.addEventListener("click",()=>{ const pre = b.closest(".step-card").querySelector("pre.code"); const txt = pre.textContent;
  const done = () => { b.textContent = "Copied"; setTimeout(()=>{ b.textContent = "Copy code"; }, 1500); };
  try { navigator.clipboard.writeText(txt).then(done, ()=>{ const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = "Press Ctrl+C"; }); }
  catch(e){ b.textContent = "Select and copy by hand"; } }));
$$("#tueDone input").forEach(cb=>{ cb.checked = !!store.get("w03-"+cb.id, false); cb.addEventListener("change",()=>store.set("w03-"+cb.id, cb.checked)); });

/* ---------------- Wednesday: tracks, team, business page ---------------- */
$("#crisp").innerHTML = ["Business understanding","Data understanding","Data preparation","Modelling","Evaluation","Deployment"].map((p,i)=>`<span class="${i===0?"on":""}">${i+1} ${p}</span>`).join("<i>→</i>");
$("#trackCards").innerHTML = W3.tracks.map(t=>`<button class="trackcard" data-t="${t.k}" aria-pressed="false"><span class="tl">${t.k}</span><b>${esc(t.name)}</b><span>${esc(t.data)}</span></button>`).join("");
$$(".trackcard").forEach(b=>b.addEventListener("click",()=>{ const t = W3.tracks.find(x=>x.k===b.dataset.t); $$(".trackcard").forEach(x=>x.setAttribute("aria-pressed", x===b));
  $("#trackMsg").innerHTML = `<b>Track ${t.k}, ${esc(t.name)}.</b> Unit: ${esc(t.unit)}. Example decision: ${esc(t.decision)} <span class="note">${esc(t.note)}</span>`; }));
const team = store.get("w03-team", {});
$$("#teamForm [data-k]").forEach(inp=>{ inp.value = team[inp.dataset.k] || ""; inp.addEventListener("input",()=>{ team[inp.dataset.k] = inp.value; store.set("w03-team", team); }); });
const bu = store.get("w03-bu", {});
$("#buForm").innerHTML = W3.bu.map(f=>`<div class="buitem"><label class="f" for="bu-${f.k}"><b>${esc(f.label)}</b> <span>${esc(f.hint)}</span></label><textarea id="bu-${f.k}" data-k="${f.k}"></textarea><div class="buex"><b>Track C example:</b> ${esc(f.ex)}</div></div>`).join("");
$$("#buForm textarea").forEach(t=>{ t.value = bu[t.dataset.k] || ""; t.addEventListener("input",()=>{ bu[t.dataset.k] = t.value; store.set("w03-bu", bu); $("#buNote").textContent = "Saved in this browser."; }); });
$("#buEx").addEventListener("click",()=>{ const on = !$("#buForm").classList.contains("showex"); $("#buForm").classList.toggle("showex", on); $("#buEx").setAttribute("aria-pressed", on); $("#buEx").textContent = on ? "Hide the Track C example" : "Show the Track C example"; });
$("#buDl").addEventListener("click",()=>{ const tm = store.get("w03-team", {});
  let md = `# M1 Business understanding: ${tm.team || "<team name>"}\n\nTrack: ${tm.track || "?"} · Lead: ${tm.lead||""} · Data: ${tm.data||""} · Writer: ${tm.writer||""} · Checker: ${tm.checker||""}\n\n`;
  W3.bu.forEach(f=>{ md += `## ${f.label}\n\n${(bu[f.k]||"").trim() || "(to do)"}\n\n`; });
  $("#buNote").textContent = download("business_understanding.md", md, "text/markdown") ? "Downloaded business_understanding.md." : "Download blocked: copy the boxes by hand."; });

/* ---------------- Wednesday: SQL on NFHS-5 ---------------- */
const NF_SCHEMA = "CREATE TABLE nfhs_long(\n  state      TEXT,   -- as in the file, e.g. 'Andaman and Nicobar Island'\n  state_code TEXT,   -- two letters\n  district   TEXT,   -- unique only together with state\n  indicator  TEXT,   -- full fact-sheet wording, starting with its number, e.g. '73. Children under 5 years who are stunted ...'\n  nfhs5      REAL,   -- 2019-21 value; NULL if not shown\n  nfhs4      REAL,   -- 2015-16 value; NULL if none\n  note5      TEXT);  -- NULL, 'Based on 25-49 unweighted cases' or 'Percentage not shown; ...'\n-- This page holds 15 of the 104 indicators: numbers " + Object.keys(W3.nf.ind).join(", ") + ".";
$("#nfSchema").textContent = NF_SCHEMA;
const NFQ = W3.nfq; // [{t, sql, expect}]
$("#nfPresets").innerHTML = NFQ.map((q,i)=>`<button class="btn small" data-nq="${i}">${esc(q.t)}</button>`).join("");
$$("[data-nq]").forEach(b=>b.addEventListener("click",()=>{ $("#nfSql").value = NFQ[+b.dataset.nq].sql; $("#nfMsg").innerHTML = `<div class="msg info">${esc(NFQ[+b.dataset.nq].expect)} Press Run.</div>`; $("#nfOut").innerHTML = ""; }));
$("#nfSql").value = store.get("w03-nfsql", NFQ[0].sql);
$("#nfSql").addEventListener("input",()=>store.set("w03-nfsql", $("#nfSql").value));
let db = null;
(function loadEngine(){
  const s = document.createElement("script");
  s.src = "https://cdn.jsdelivr.net/npm/sql.js@1.8.0/dist/sql-asm.js";
  s.onload = () => { window.initSqlJs({}).then(SQL => { db = new SQL.Database();
      db.exec("CREATE TABLE nfhs_long(state TEXT, state_code TEXT, district TEXT, indicator TEXT, nfhs5 REAL, nfhs4 REAL, note5 TEXT);");
      const NOTE = [null, "Based on 25-49 unweighted cases", "Percentage not shown; based on fewer than 25 unweighted cases"];
      const st = db.prepare("INSERT INTO nfhs_long VALUES (?,?,?,?,?,?,?)"); db.exec("BEGIN");
      W3.nf.d.forEach((d,i)=>{ Object.keys(W3.nf.ind).forEach(k=>{ st.run([d[0], d[1], d[2], W3.nf.ind[k], W3.nf.v5[k][i], W3.nf.v4[k][i], NOTE[+W3.nf.n5[k][i]]]); }); });
      db.exec("COMMIT"); st.free();
      const n = db.exec("SELECT COUNT(*) FROM nfhs_long")[0].values[0][0];
      $("#engine").textContent = `SQLite is ready: nfhs_long has ${n.toLocaleString("en-IN")} rows (341 districts × 15 indicators).`; })
    .catch(() => { $("#engine").textContent = "SQLite could not start. Use the Python script instead."; }); };
  s.onerror = () => { $("#engine").textContent = "SQLite could not load (offline?). Run track_c_nfhs_first_extract.py in Jupyter instead."; };
  document.head.appendChild(s);
})();
$("#nfRun").addEventListener("click",()=>{ if (!db){ $("#nfMsg").innerHTML = '<div class="msg info">SQLite is still loading.</div>'; return; }
  try { const res = db.exec($("#nfSql").value); if (!res.length){ $("#nfOut").innerHTML = ""; $("#nfMsg").innerHTML = '<div class="msg info">The statement ran. It returned no rows.</div>'; return; }
    const last = res[res.length-1]; const rows = last.values.map(v=>Object.fromEntries(last.columns.map((c,i)=>[c, typeof v[i]==="number" ? +v[i].toFixed(2) : v[i]])));
    table($("#nfOut"), last.columns, rows); $("#nfMsg").innerHTML = `<div class="msg good">${rows.length} rows, ${last.columns.length} columns.</div>`; }
  catch(e){ $("#nfMsg").innerHTML = `<div class="msg bad">SQLite error: ${esc(e.message)}. Check table and column names, quotes around text, and commas.</div>`; } });

/* ---------------- Wednesday: data dictionary and M1 checklist ---------------- */
const DDC = ["variable","description","unit","type","range","missing","source","notes"];
const DD0 = [{variable:"stunted_pct", description:"Children under 5 years who are stunted (height-for-age)", unit:"% of children under 5", type:"numeric", range:"0–100 (observed 15.5–59.0)", missing:"0 of 341", source:"NFHS-5 district fact sheets, CC BY 4.0", notes:"survey estimate with sampling error"}];
let dd = store.get("w03-dd", DD0);
function ddDraw(){ $("#ddTable tbody").innerHTML = dd.map((r,i)=>"<tr>" + DDC.map(c=>`<td><input type="text" data-r="${i}" data-c="${c}" value="${esc(r[c]||"")}" aria-label="${c}, row ${i+1}"></td>`).join("") + `<td><button class="btn small" data-del="${i}" aria-label="Delete row ${i+1}">×</button></td></tr>`).join("");
  $$("#ddTable input").forEach(inp=>inp.addEventListener("input",()=>{ dd[+inp.dataset.r][inp.dataset.c] = inp.value; store.set("w03-dd", dd); }));
  $$("#ddTable [data-del]").forEach(b=>b.addEventListener("click",()=>{ dd.splice(+b.dataset.del,1); store.set("w03-dd", dd); ddDraw(); }));
  $("#ddNote").textContent = `${dd.length} variable(s) described. M1 needs at least 8.`; }
$("#ddAdd").addEventListener("click",()=>{ dd.push({}); store.set("w03-dd", dd); ddDraw(); const ins = $$("#ddTable tbody tr:last-child input"); if (ins[0]) ins[0].focus(); });
$("#ddDl").addEventListener("click",()=>{ const q = v => `"${String(v||"").replace(/"/g,'""')}"`;
  const csv = DDC.join(",") + "\n" + dd.map(r=>DDC.map(c=>q(r[c])).join(",")).join("\n") + "\n";
  $("#ddNote").textContent = download("data_dictionary.csv", csv, "text/csv") ? "Downloaded data_dictionary.csv." : "Download blocked."; });
ddDraw();
const M1C = W3.m1check; const m1 = store.get("w03-m1", {});
$("#m1Check").innerHTML = M1C.map((t,i)=>`<li><input type="checkbox" id="m1-${i}"> <label for="m1-${i}">${esc(t)}</label></li>`).join("");
function m1Msg(){ const n = M1C.filter((_,i)=>m1[i]).length; $("#m1Msg").className = n===M1C.length ? "msg good" : "msg info"; $("#m1Msg").textContent = `${n} of ${M1C.length} done.` + (n===M1C.length ? " Ready to submit M1." : ""); }
$$("#m1Check input").forEach((cb,i)=>{ cb.checked = !!m1[i]; cb.addEventListener("change",()=>{ m1[i] = cb.checked; store.set("w03-m1", m1); m1Msg(); }); });
m1Msg();
table($("#m1Rubric"), W3.rubric.cols, W3.rubric.rows);
$$("#m1Rubric td").forEach(td=>{ td.style.whiteSpace = "normal"; });

/* ---------------- Teach mode, reveal, keyboard, materials ---------------- */
let setPoints = function(block, n){ const lis = block.querySelectorAll(".points li"); block.dataset.shown = n;
  lis.forEach((li,i)=>li.classList.toggle("pending", i >= n));
  const b = block.querySelector(".nextpt"); if (b) b.textContent = n >= lis.length ? "All points shown" : `Next point (${n} of ${lis.length})`; };
const _setPoints = setPoints;
setPoints = function(block, n){ const before = +block.dataset.shown || 0; _setPoints(block, n);
  if (n > before && n < 99){ const li = block.querySelectorAll(".points li")[n-1]; if (li){ li.classList.remove("fresh-pt"); void li.offsetWidth; li.classList.add("fresh-pt"); } } };
function teachOn(on){ document.body.classList.toggle("teaching", on); $("#teachBtn").setAttribute("aria-pressed", on); store.set("w03-teach", on);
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
teachOn(!!store.get("w03-teach", false));
["mon","tue","wed"].forEach(d=>{ const head = $(`.day[data-day="${d}"] .dayhead`); if (!head) return;
  const box = document.createElement("div"); box.className = "mats";
  box.innerHTML = `<div class="lab-title">Your materials for this day (saved in this browser)</div><ul></ul>
    <form><input type="text" placeholder="Title, e.g. Slides for Monday" aria-label="Material title"><input type="text" placeholder="https://…" aria-label="Material link"><button class="btn small" type="submit">Add</button></form>`;
  head.appendChild(box); const key = "w03-mats-"+d;
  const draw = () => { const items = store.get(key, []);
    box.querySelector("ul").innerHTML = items.length ? items.map((m,i)=>`<li><a href="${esc(m.u)}" target="_blank" rel="noopener">${esc(m.t)}</a><button class="btn small" data-x="${i}" type="button" aria-label="Remove ${esc(m.t)}">Remove</button></li>`).join("") : '<li class="note">Add links to slides, videos, readings or LMS pages you use with this session.</li>';
    box.querySelectorAll("[data-x]").forEach(b=>b.addEventListener("click",()=>{ const it = store.get(key, []); it.splice(+b.dataset.x,1); store.set(key,it); draw(); })); };
  box.querySelector("form").addEventListener("submit", e=>{ e.preventDefault(); const [t,u] = box.querySelectorAll("input");
    const url = u.value.trim(); if (!/^https?:\/\//i.test(url)){ u.value = ""; u.placeholder = "Start the link with https://"; u.focus(); return; }
    const it = store.get(key, []); it.push({t: t.value.trim() || url, u: url}); store.set(key, it); t.value = ""; u.value = ""; draw(); });
  draw(); });

/* ---------------- entrance animation, keyword sweep, nav follows scroll ---------------- */
if (!reduce && "IntersectionObserver" in window){
  const io = new IntersectionObserver(es=>es.forEach(en=>{ if (en.isIntersecting){ en.target.classList.add("enter","sweep"); io.unobserve(en.target); } }), {threshold:.12});
  $$("section.station").forEach(sec=>io.observe(sec));
}
function navFollow(){ if (tStart) return; const ss = $$(`.day[data-day="${curDay}"] section.station`); let cur = null;
  ss.forEach(x=>{ if (x.getBoundingClientRect().top < window.innerHeight*0.4) cur = x; });
  $$("#nav a").forEach(a=>{ const on = !!cur && a.dataset.s === cur.id; a.classList.toggle("now", on); if (on) { const n = $("#nav"); n.scrollLeft = (a.getBoundingClientRect().left - n.getBoundingClientRect().left) + n.scrollLeft - n.clientWidth/2 + a.clientWidth/2; } }); }
let navT = null; window.addEventListener("scroll", ()=>{ clearTimeout(navT); navT = setTimeout(navFollow, 80); }, {passive:true});
window.addEventListener("hashchange", ()=>setTimeout(navFollow, 120));

route();
setTimeout(navFollow, 150);
})();
