(function(){
"use strict";
const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = s => document.querySelector(s), $$ = s => Array.from(document.querySelectorAll(s));
const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const store = { get(k,d){ try{ const v = localStorage.getItem(k); return v===null?d:JSON.parse(v);}catch(e){return d;} }, set(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} } };
const f2 = v => (+v).toFixed(2), f1 = v => (+v).toFixed(1);
const NUMCOLS = new Set(["applicants","bad","bad_rate","value","n"]);
const SVGNS = "http://www.w3.org/2000/svg";

function table(el, cols, rows, opt = {}){
  let h = '<table class="dt">' + (opt.caption ? `<caption>${esc(opt.caption)}</caption>` : "") + "<thead><tr>";
  cols.forEach(c => { h += `<th class="${NUMCOLS.has(c)?"num":""}">${esc(c)}</th>`; });
  h += "</tr></thead><tbody>";
  rows.forEach((r,i) => { h += `<tr data-i="${i}">`;
    cols.forEach(c => { const v = r[c]; h += `<td data-col="${esc(c)}" class="${typeof v==="number"?"num":""}">${v===null||v===undefined?"":esc(v)}</td>`; });
    h += "</tr>"; });
  el.innerHTML = h + "</tbody></table>";
  return el.querySelector("table");
}
function download(name, text, type){
  try { const blob = new Blob([text], {type: type || "text/plain"}); const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
    setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); }, 500); return true; } catch(e){ return false; }
}
function el(tag, attrs, parent){ const e = document.createElementNS(SVGNS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function txt(parent, x, y, s, attrs = {}){ const t = el("text", Object.assign({x, y}, attrs), parent); t.textContent = s; return t; }
/* seeded random numbers, so every class sees the same first splits */
function mulberry32(a){ return function(){ a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const mean = a => a.reduce((s,x)=>s+x,0) / a.length;
function shuffleIdx(n, rnd){ const ix = Array.from({length:n}, (_,i)=>i); for (let i = n-1; i > 0; i--){ const j = Math.floor(rnd()*(i+1)); [ix[i], ix[j]] = [ix[j], ix[i]]; } return ix; }
/* ordinary least squares with an intercept: solve (X'X) b = X'y by Gaussian elimination */
function olsFit(rows, y){
  const k = rows[0].length + 1, A = Array.from({length:k}, ()=>new Array(k).fill(0)), b = new Array(k).fill(0);
  rows.forEach((r,i)=>{ const x = [1, ...r]; for (let p = 0; p < k; p++){ b[p] += x[p]*y[i]; for (let q = 0; q < k; q++) A[p][q] += x[p]*x[q]; } });
  for (let c = 0; c < k; c++){ let piv = c; for (let r = c+1; r < k; r++) if (Math.abs(A[r][c]) > Math.abs(A[piv][c])) piv = r;
    [A[c], A[piv]] = [A[piv], A[c]]; [b[c], b[piv]] = [b[piv], b[c]];
    for (let r = 0; r < k; r++){ if (r === c) continue; const f = A[r][c] / A[c][c]; for (let q = c; q < k; q++) A[r][q] -= f*A[c][q]; b[r] -= f*b[c]; } }
  return b.map((v,i)=>v/A[i][i]);
}
const olsPred = (coef, r) => coef[0] + r.reduce((s,x,j)=>s + x*coef[j+1], 0);
const rmse = (y, p) => Math.sqrt(mean(y.map((v,i)=>(v-p[i])**2)));
const mae = (y, p) => mean(y.map((v,i)=>Math.abs(v-p[i])));

/* ---------------- days, nav and class timer ---------------- */
const DAYS = ["mon","tue","wed","notes"]; let curDay = "mon"; const nav = $("#nav"); let plan = [];
const SHORT = {s1:"Vocabulary",s2:"ŷ or β̂",s3:"Coefficients",s4:"R², RMSE",s5:"Overfitting",s6:"Train/test",s7:"Tree",s8:"Policy, exit",
  t1:"Set up",t2:"Look, split",t3:"OLS",t4:"Predict",t5:"Tree",t6:"Depth curve",t7:"Splits",t8:"Compare",
  w1:"Brief",w2:"EDA",w3:"Dashboard",w4:"Findings",w5:"Peer check",w6:"Submit"};
const timers = Object.assign({mon:0,tue:0,wed:0,notes:0}, store.get("w05-timers", {})); let tStart = null, tInt = null;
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
function stopTimer(){ if (tStart){ timers[curDay] += (Date.now()-tStart)/1000; tStart = null; clearInterval(tInt); store.set("w05-timers", timers); } $("#tStart").textContent = "Start"; }
$("#tStart").addEventListener("click", () => { if (tStart) stopTimer(); else { tStart = Date.now(); tInt = setInterval(tick, 1000); $("#tStart").textContent = "Pause"; } tick(); });
$("#tReset").addEventListener("click", () => { stopTimer(); timers[curDay] = 0; store.set("w05-timers", timers); tick(); });
function showDay(d, scrollId){
  if (d !== curDay) stopTimer(); curDay = d;
  $$(".day").forEach(x=>x.hidden = x.dataset.day !== d);
  $$(".days a").forEach(a=>a.setAttribute("aria-selected", a.dataset.day===d));
  $$(".daycard").forEach(a=>a.setAttribute("aria-current", a.dataset.day===d));
  buildNav(); tick();
  if (scrollId){ const e = document.getElementById(scrollId); if (e) e.scrollIntoView(); }
}
function route(){ const h = location.hash.slice(1);
  if (DAYS.includes(h)) return showDay(h, h);
  const e = h && document.getElementById(h); const day = e && e.closest(".day");
  if (day) return showDay(day.dataset.day, h);
  showDay(curDay); }
window.addEventListener("hashchange", route);

/* ---------------- the NFHS-5 data used by several stations ---------------- */
const NF = W5.nf;                       // {cols:[7 features], lab:{col:label}, X:[[...]], y:[...], names:[[state, district]]}
const NDIST = NF.y.length, NTEST = Math.ceil(0.25 * NDIST);

/* ---------------- hero: one line, read two ways ---------------- */
(function hero(){
  const svg = $("#heroPlot"), j = NF.cols.indexOf("women_low_bmi_pct");
  const xs = NF.X.map(r=>r[j]), ys = NF.y;
  const c = olsFit(xs.map(v=>[v]), ys);
  const X = v => 40 + 360 * v / 42, Y = v => 220 - 200 * (v - 10) / 55;
  el("line", {x1:40, y1:220, x2:400, y2:220, stroke:"#9aa3ab"}, svg); el("line", {x1:40, y1:20, x2:40, y2:220, stroke:"#9aa3ab"}, svg);
  [0,10,20,30,40].forEach(v=>txt(svg, X(v), 236, v, {"text-anchor":"middle"}));
  [20,40,60].forEach(v=>txt(svg, 34, Y(v)+4, v, {"text-anchor":"end"}));
  txt(svg, 400, 248, "women with low BMI (%)", {"text-anchor":"end"}); txt(svg, 44, 16, "stunted (%)");
  const dots = xs.map((v,i)=>el("circle", {cx:X(v), cy:220, r:2.6, fill:"#2747a8", opacity:0}, svg));
  const line = el("line", {x1:X(2), y1:Y(c[0]+c[1]*2), x2:X(2), y2:Y(c[0]+c[1]*2), stroke:"#c1272d", "stroke-width":2.5}, svg);
  const mk = el("circle", {cx:X(25), cy:220, r:6, fill:"#f0a500", stroke:"#1d2328", opacity:0}, svg);
  const guide = el("line", {x1:X(25), y1:220, x2:X(25), y2:220, stroke:"#f0a500", "stroke-dasharray":"4 3", "stroke-width":1.5, opacity:0}, svg);
  const yhat = c[0] + c[1]*25;
  const CAP = [
    "341 districts: women with low BMI (%) and child stunting (%)",
    `Fit the line by OLS: stunting = ${f1(c[0])} + ${f2(c[1])} × low BMI`,
    `β̂ reading: districts with 1 pp more underweight women have ${f2(c[1])} pp more stunting, on average. An association, not an effect.`,
    `ŷ reading: a new district with 25% underweight women → predicted stunting ${f1(yhat)}%.`];
  const finalDots = () => dots.forEach((d,i)=>{ d.setAttribute("cy", Y(ys[i])); d.setAttribute("opacity", .55); });
  if (reduce){ finalDots(); line.setAttribute("x2", X(40)); line.setAttribute("y2", Y(c[0]+c[1]*40)); $("#heroCap").textContent = CAP[1]; return; }
  (async function loop(){
    while (true){
      $("#heroCap").textContent = CAP[0]; mk.setAttribute("opacity", 0); guide.setAttribute("opacity", 0);
      line.setAttribute("x2", X(2)); line.setAttribute("y2", Y(c[0]+c[1]*2));
      dots.forEach(d=>{ d.setAttribute("cy", 220); d.setAttribute("opacity", 0); }); await wait(300);
      for (let i = 0; i < dots.length; i += 12){ for (let k = i; k < Math.min(i+12, dots.length); k++){ dots[k].setAttribute("cy", Y(ys[k])); dots[k].setAttribute("opacity", .55); } await wait(45); }
      await wait(1400); $("#heroCap").textContent = CAP[1];
      for (let s = 0; s <= 20; s++){ const v = 2 + 38*s/20; line.setAttribute("x2", X(v)); line.setAttribute("y2", Y(c[0]+c[1]*v)); await wait(40); }
      await wait(2200); $("#heroCap").textContent = CAP[2]; await wait(4200);
      $("#heroCap").textContent = CAP[3]; mk.setAttribute("opacity", 1); guide.setAttribute("opacity", 1);
      mk.setAttribute("cy", Y(yhat)); guide.setAttribute("y2", Y(yhat)); await wait(4200);
    }
  })();
})();

/* ---------------- station 1: label the table ---------------- */
const VOC = [ {id:"B1", income:28, emi:52, age:29, amount:1.2, def:"yes"}, {id:"B2", income:45, emi:25, age:41, amount:3.0, def:"no"},
  {id:"B3", income:35, emi:48, age:33, amount:2.0, def:"yes"}, {id:"B4", income:60, emi:30, age:45, amount:4.5, def:"no"},
  {id:"B5", income:22, emi:20, age:26, amount:1.0, def:"no"} ];
const VNEW = {id:"New", income:50, emi:44, age:38, amount:null, def:null};
const VCOLS = [["id","applicant"],["income","income (Rs '000/month)"],["emi","EMIs (% of income)"],["age","age"],["amount","loan (Rs lakh)"],["def","defaulted?"]];
let vocTgt = "default", vocState = 0;
function vocDraw(){
  const tgt = vocTgt === "default" ? "def" : "amount";
  const role = c => c === "id" ? "" : c === tgt ? "target" : (vocTgt === "amount" && c === "def") ? "unknown" : "feature";
  let h = '<table class="dt voc"><thead><tr>' + VCOLS.map(([c,l])=>`<th class="${role(c)}">${esc(l)}<span class="role">${role(c)==="target"?"target y":role(c)==="feature"?"feature x":role(c)==="unknown"?"not known at application":""}</span></th>`).join("") + "</tr></thead><tbody>";
  VOC.forEach((r,i)=>{ h += `<tr class="${vocState>=1?"trained":""}" style="--d:${i*0.18}s">` + VCOLS.map(([c])=>`<td class="${role(c)}">${esc(r[c])}</td>`).join("") + "</tr>"; });
  const pv = vocPred();
  h += `<tr class="newrow">` + VCOLS.map(([c])=>{ let v = VNEW[c];
    if (c === tgt) v = vocState >= 2 ? `ŷ = ${pv}` : "?"; else if (c === "amount") v = 2.5; else if (v === null) v = "?";
    return `<td class="${role(c)} ${c===tgt&&vocState>=2?"fresh-y":""}">${esc(v)}</td>`; }).join("") + "</tr>";
  $("#vocT").innerHTML = h + "</tbody></table>";
}
function vocRule(){ // classification: the best single cut on EMI share; regression: OLS of amount on income
  if (vocTgt === "default"){ const s = VOC.map(r=>r.emi).sort((a,b)=>a-b); let best = null;
    for (let i = 0; i < s.length-1; i++){ const t = (s[i]+s[i+1])/2; const acc = VOC.filter(r=>(r.emi>t) === (r.def==="yes")).length; if (!best || acc > best.acc) best = {t, acc}; }
    return best; }
  return {c: olsFit(VOC.map(r=>[r.income]), VOC.map(r=>r.amount))};
}
function vocPred(){ const R = vocRule(); return vocTgt === "default" ? (VNEW.emi > R.t ? "yes" : "no") : `${f2(R.c[0] + R.c[1]*VNEW.income)} lakh`; }
$$("[data-tgt]").forEach(b=>b.addEventListener("click",()=>{ vocTgt = b.dataset.tgt; vocState = 0; $$("[data-tgt]").forEach(x=>x.setAttribute("aria-pressed", x===b)); vocDraw();
  $("#vocMsg").innerHTML = vocTgt === "default" ? "<b>Classification:</b> the target is a category (yes or no). Features: income, EMIs, age, loan amount. Press Train."
    : "<b>Regression:</b> the target is a number (loan amount). 'Defaulted?' is <b>not</b> a feature: it is only known after the loan, so using it would be leakage. Press Train."; }));
$("#vocTrain").addEventListener("click",()=>{ vocState = 1; vocDraw(); const R = vocRule();
  $("#vocMsg").innerHTML = vocTgt === "default" ? `<b>Training</b> on the 5 past borrowers finds a rule: <b>EMIs above ${R.t}% of income → default</b>. It classifies ${R.acc} of 5 training rows correctly.`
    : `<b>Training</b> fits a line by OLS on the 5 past borrowers: <b>loan = ${f2(R.c[0])} + ${f2(R.c[1])} × income</b> (Rs lakh, income in Rs '000).`; });
$("#vocPredict").addEventListener("click",()=>{ if (vocState < 1){ $("#vocMsg").textContent = "Train first: a model must learn from past cases before it can predict."; return; }
  vocState = 2; vocDraw(); $("#vocMsg").innerHTML = `<b>Prediction</b> for the new applicant: ŷ = ${vocPred()}. The model applies what it learnt; it has never seen this person's outcome.`; });
$("#vocReset").addEventListener("click",()=>{ vocState = 0; vocDraw(); $("#vocMsg").textContent = "Pick a target, then press Train."; });
vocDraw();

/* ---------------- station 2: prediction or causation? ---------------- */
const SORT = [
  {q:"Which loan applicants are most likely to default in the next year?", a:"y", w:"Ranking new applicants by risk: judged by prediction error."},
  {q:"Does access to microcredit raise household business profits?", a:"b", w:"The effect of a change: randomised evaluations answer it."},
  {q:"What will the wheat yield in each Punjab district be this year?", a:"y", w:"A forecast for new data: a ŷ problem."},
  {q:"Did the rural jobs guarantee (MGNREGA) raise agricultural wages?", a:"b", w:"The effect of a programme on wages: a causal question."},
  {q:"Which districts are likely to have the highest child stunting where no survey has been done yet?", a:"y", w:"Filling in unknown values from known features: prediction."},
  {q:"Would raising the minimum wage reduce employment in small firms?", a:"b", w:"A 'what if we changed x' question: β̂."},
  {q:"Which firms on a bank's books are likely to go bankrupt within a year?", a:"y", w:"An early-warning list: prediction."},
  {q:"Do conditional cash transfers to girls increase school enrolment?", a:"b", w:"The effect of a transfer: causal."},
  {q:"What will next month's CPI inflation be?", a:"y", w:"A forecast: judged by how close it comes."},
  {q:"How much does an extra year of schooling raise a worker's wage?", a:"b", w:"The return to schooling is a causal effect, as in the Mincer equation."}
];
let sortAns = store.get("w05-sort", {});
function sortDraw(){
  $("#sortQ").innerHTML = SORT.map((s,i)=>{ const a = sortAns[i]; const st = a ? (a===s.a?"ok":"no") : "";
    return `<div class="sortcard ${st}"><div>${esc(s.q)}</div><div class="row"><button class="btn small" data-s="${i}" data-v="y" aria-pressed="${a==="y"}">ŷ prediction</button><button class="btn small" data-s="${i}" data-v="b" aria-pressed="${a==="b"}">β̂ causal effect</button></div>${a?`<div class="why">${a===s.a?"Right. ":"Not quite. "}${esc(s.w)}</div>`:""}</div>`; }).join("");
  $$("#sortQ [data-s]").forEach(b=>b.addEventListener("click",()=>{ sortAns[b.dataset.s] = b.dataset.v; store.set("w05-sort", sortAns); sortDraw(); }));
  $("#sortN").textContent = `${SORT.filter((s,i)=>sortAns[i]===s.a).length} / ${SORT.length}`;
}
$("#sortReset").addEventListener("click",()=>{ sortAns = {}; store.set("w05-sort", sortAns); sortDraw(); });
sortDraw();

/* ---------------- station 3: resample the districts ---------------- */
const BOOT = [{c:"clean_fuel_pct", lo:-0.05, hi:0.05}, {c:"electricity_pct", lo:-0.6, hi:0.6}, {c:"women_low_bmi_pct", lo:-0.6, hi:0.6}];
let bootRnd = mulberry32(11), bootFits = [], bootBusy = false;
function bootAxes(){ const svg = $("#bootPlot"); svg.innerHTML = "";
  const rowsY = [30, 80, 130, 190];
  BOOT.forEach((b,i)=>{ const y = rowsY[i]; el("line", {x1:200, y1:y, x2:700, y2:y, stroke:"#d9dde1"}, svg);
    const zx = 200 + 500*(0-b.lo)/(b.hi-b.lo); el("line", {x1:zx, y1:y-14, x2:zx, y2:y+14, stroke:"#c1272d", "stroke-dasharray":"3 3"}, svg);
    txt(svg, 192, y+4, `coef. on ${NF.lab[b.c]}`, {"text-anchor":"end"}); txt(svg, 200, y+26, b.lo); txt(svg, 700, y+26, b.hi, {"text-anchor":"end"}); txt(svg, zx, y+26, "0", {"text-anchor":"middle"}); });
  const y = rowsY[3]; el("line", {x1:200, y1:y, x2:700, y2:y, stroke:"#d9dde1"}, svg);
  txt(svg, 192, y+4, "test RMSE (pp)", {"text-anchor":"end"}); [4,5,6,7,8].forEach(v=>txt(svg, 200 + 500*(v-4)/4, y+26, v, {"text-anchor":"middle"}));
  return rowsY; }
let bootRows = bootAxes();
function bootOnce(){
  const ix = shuffleIdx(NDIST, bootRnd), te = ix.slice(0, NTEST), tr = ix.slice(NTEST);
  const c = olsFit(tr.map(i=>NF.X[i]), tr.map(i=>NF.y[i]));
  const e = rmse(te.map(i=>NF.y[i]), te.map(i=>olsPred(c, NF.X[i])));
  const fit = {coef: BOOT.map(b=>c[NF.cols.indexOf(b.c)+1]), e}; bootFits.push(fit);
  const svg = $("#bootPlot");
  BOOT.forEach((b,i)=>{ const v = Math.max(b.lo, Math.min(b.hi, fit.coef[i])); const d = el("circle", {cx:200 + 500*(v-b.lo)/(b.hi-b.lo), cy:bootRows[i], r:0, fill: fit.coef[i] < 0 ? "#2747a8" : "#c1272d", opacity:.75}, svg);
    requestAnimationFrame(()=>d.setAttribute("r", 5)); });
  const ev = Math.max(4, Math.min(8, e)); const d = el("circle", {cx:200 + 500*(ev-4)/4, cy:bootRows[3], r:0, fill:"#0d7568", opacity:.75}, svg); requestAnimationFrame(()=>d.setAttribute("r", 5));
  const flips = BOOT.map((b,i)=>{ const v = bootFits.map(f=>f.coef[i]); return Math.min(...v) < 0 && Math.max(...v) > 0; });
  const es = bootFits.map(f=>f.e);
  $("#bootN").textContent = `${bootFits.length} fit${bootFits.length>1?"s":""}`;
  $("#bootMsg").innerHTML = `Test RMSE so far: ${f2(Math.min(...es))} to ${f2(Math.max(...es))} pp, a narrow band. ` +
    BOOT.map((b,i)=>`${NF.lab[b.c].replace(/^./, ch=>ch.toUpperCase())}: ${flips[i] ? "<b>has changed sign</b>" : "same sign every time"}`).join("; ") + ". Blue dots are negative coefficients, red positive.";
}
$("#bootOne").addEventListener("click", bootOnce);
$("#bootMany").addEventListener("click", async ()=>{ if (bootBusy) return; bootBusy = true; for (let k = 0; k < 20; k++){ bootOnce(); await wait(120); } bootBusy = false; });
$("#bootReset").addEventListener("click",()=>{ bootRnd = mulberry32(11); bootFits = []; bootRows = bootAxes(); $("#bootN").textContent = "0 fits"; $("#bootMsg").textContent = "Press Resample. Each fit adds a dot per coefficient, and its test RMSE on the other 25%."; });
const R = W5.sims.rct;
table($("#rctT"), ["quantity","value"], [{quantity:"households", value:R.n.toLocaleString("en-IN")}, {quantity:"true effect on monthly profit (simulated)", value:`Rs ${R.true_effect}`},
  {quantity:"estimated effect β̂ (standard error)", value:`Rs ${R.beta} (${R.se})`}, {quantity:"R² of profit on the treatment dummy", value:R.r2}]);

/* ---------------- station 4: fit on training districts, predict test districts ---------------- */
const lrSel = $("#lrX"); NF.cols.forEach(c=>{ const o = document.createElement("option"); o.value = c; o.textContent = NF.lab[c]; lrSel.appendChild(o); });
lrSel.value = "women_low_bmi_pct";
let lrRnd = mulberry32(42), lrIdx = shuffleIdx(NDIST, lrRnd), lrRes = false;
const LX0 = 60, LX1 = 700, LY0 = 270, LY1 = 20;
function lrDraw(){
  const j = NF.cols.indexOf(lrSel.value), xs = NF.X.map(r=>r[j]), ys = NF.y;
  const lo = Math.floor(Math.min(...xs)/5)*5, hi = Math.ceil(Math.max(...xs)/5)*5;
  const X = v => LX0 + (LX1-LX0)*(v-lo)/(hi-lo), Y = v => LY0 - (LY0-LY1)*(v-10)/55;
  const te = new Set(lrIdx.slice(0, NTEST)), trI = lrIdx.slice(NTEST), teI = lrIdx.slice(0, NTEST);
  const c = olsFit(trI.map(i=>[xs[i]]), trI.map(i=>ys[i])), p = v => c[0] + c[1]*v;
  const svg = $("#lrPlot");
  if (!svg.dataset.init){ svg.innerHTML = ""; svg.dataset.init = 1;
    el("g", {id:"lrAx"}, svg); el("g", {id:"lrResG"}, svg);
    NF.y.forEach((v,i)=>{ el("circle", {cx:LX0, cy:Y(v), r:3.4, "data-i":i}, svg); });
    el("line", {id:"lrLine", stroke:"#1d2328", "stroke-width":2.5}, svg); }
  const ax = $("#lrAx"); ax.innerHTML = "";
  el("line", {x1:LX0, y1:LY0, x2:LX1, y2:LY0, stroke:"#9aa3ab"}, ax); el("line", {x1:LX0, y1:LY1, x2:LX0, y2:LY0, stroke:"#9aa3ab"}, ax);
  for (let v = lo; v <= hi; v += (hi-lo) > 40 ? 10 : 5) txt(ax, X(v), LY0+16, v, {"text-anchor":"middle"});
  [20,30,40,50,60].forEach(v=>txt(ax, LX0-6, Y(v)+4, v, {"text-anchor":"end"}));
  txt(ax, LX1, 296, NF.lab[lrSel.value] + " (%)", {"text-anchor":"end"}); txt(ax, LX0+4, 14, "children under 5 stunted (%)");
  $$("#lrPlot circle").forEach(cc=>{ const i = +cc.dataset.i; cc.setAttribute("cx", X(xs[i])); cc.setAttribute("cy", Y(ys[i]));
    cc.setAttribute("fill", te.has(i) ? "#e8792b" : "#2747a8"); cc.setAttribute("opacity", te.has(i) ? .95 : .45); });
  const ln = $("#lrLine"); ln.setAttribute("x1", X(lo)); ln.setAttribute("y1", Y(p(lo))); ln.setAttribute("x2", X(hi)); ln.setAttribute("y2", Y(p(hi)));
  const rg = $("#lrResG"); rg.innerHTML = "";
  if (lrRes) teI.forEach(i=>el("line", {x1:X(xs[i]), y1:Y(ys[i]), x2:X(xs[i]), y2:Y(p(xs[i])), stroke:"#e8792b", "stroke-width":1.2, opacity:.8, class:"grow"}, rg));
  const ytr = trI.map(i=>ys[i]), ptr = trI.map(i=>p(xs[i])), yte = teI.map(i=>ys[i]), pte = teI.map(i=>p(xs[i]));
  const m = mean(ytr), r2 = 1 - ytr.reduce((s,v,k)=>s+(v-ptr[k])**2,0) / ytr.reduce((s,v)=>s+(v-m)**2,0);
  const stat = (v, l, cls="") => `<div class="stat ${cls}"><b>${v}</b><span>${l}</span></div>`;
  $("#lrStats").innerHTML = stat(f2(r2), "R² on training districts (in-sample)") + stat(f2(rmse(ytr, ptr)), "RMSE, training (pp)") +
    stat(f2(rmse(yte, pte)), "RMSE, test (pp)", "good") + stat(f2(mae(yte, pte)), "MAE, test (pp)", "good") + stat(f2(rmse(yte, yte.map(()=>m))), "baseline RMSE, test (pp)", "bad");
}
lrSel.addEventListener("change", lrDraw);
$("#lrSplit").addEventListener("click",()=>{ lrIdx = shuffleIdx(NDIST, lrRnd); lrDraw(); });
$("#lrRes").addEventListener("click",()=>{ lrRes = !lrRes; $("#lrRes").setAttribute("aria-pressed", lrRes); lrDraw(); });
lrDraw();

/* ---------------- station 5: overfitting slider ---------------- */
const P = W5.sims.poly; let polyTest = false, polyBusy = false;
const PX = v => 40 + 345*(v-450)/1100, PY = v => 225 - 200*(v-0)/4;
function polyDraw(){
  const d = +$("#polyD").value; $("#polyDo").textContent = d; const F = P.fits[d];
  const svg = $("#polyPlot");
  if (!svg.dataset.init){ svg.dataset.init = 1; svg.innerHTML = "";
    const cp = el("clipPath", {id:"polyClip"}, el("defs", {}, svg)); el("rect", {x:40, y:20, width:350, height:210}, cp);
    el("line", {x1:40, y1:225, x2:390, y2:225, stroke:"#9aa3ab"}, svg); el("line", {x1:40, y1:20, x2:40, y2:225, stroke:"#9aa3ab"}, svg);
    [500,750,1000,1250,1500].forEach(v=>txt(svg, PX(v), 241, v, {"text-anchor":"middle"})); [0,1,2,3,4].forEach(v=>txt(svg, 34, PY(v)+4, v, {"text-anchor":"end"}));
    txt(svg, 390, 256, "monsoon rainfall (mm)", {"text-anchor":"end"}); txt(svg, 44, 14, "yield (tonnes per hectare)");
    el("path", {id:"polyCurve", fill:"none", stroke:"#c1272d", "stroke-width":2.5, "clip-path":"url(#polyClip)"}, svg);
    P.x_te.forEach((x,i)=>el("circle", {cx:PX(x), cy:PY(P.y_te[i]), r:3, fill:"#e8792b", class:"pte", opacity:0}, svg));
    P.x_tr.forEach((x,i)=>el("circle", {cx:PX(x), cy:PY(P.y_tr[i]), r:4.5, fill:"#2747a8"}, svg)); }
  $("#polyCurve").setAttribute("d", P.grid.map((x,i)=>`${i?"L":"M"}${PX(x).toFixed(1)},${PY(Math.max(-1, Math.min(5, F.curve[i]))).toFixed(1)}`).join(""));
  $$("#polyPlot .pte").forEach(c=>c.setAttribute("opacity", polyTest ? .8 : 0));
  const e = $("#polyErr"); e.innerHTML = "";
  const EX = v => 50 + 330*v/12, EY = v => 215 - 190*Math.min(v, 1)/1;
  el("line", {x1:50, y1:215, x2:380, y2:215, stroke:"#9aa3ab"}, e); el("line", {x1:50, y1:25, x2:50, y2:215, stroke:"#9aa3ab"}, e);
  [0,2,4,6,8,10,12].forEach(v=>txt(e, EX(v), 231, v, {"text-anchor":"middle"})); [0,0.25,0.5,0.75,1].forEach(v=>txt(e, 44, EY(v)+4, v, {"text-anchor":"end"}));
  txt(e, 380, 250, "polynomial degree (flexibility)", {"text-anchor":"end"}); txt(e, 54, 16, "RMSE (t/ha); values above 1 drawn at the top");
  const upto = P.fits.slice(0, d+1);
  const path = (k, col) => { el("path", {d: upto.map((f,i)=>`${i?"L":"M"}${EX(f.deg)},${EY(f[k])}`).join(""), fill:"none", stroke:col, "stroke-width":2.2}, e);
    upto.forEach(f=>el("circle", {cx:EX(f.deg), cy:EY(f[k]), r: f.deg===d?5:3, fill:col}, e)); };
  path("rmse_tr", "#2747a8"); path("rmse_te", "#e8792b");
  txt(e, 300, 40, "● training", {fill:"#2747a8"}); txt(e, 300, 56, "● test", {fill:"#e8792b"});
  const best = P.fits.reduce((a,b)=>b.rmse_te < a.rmse_te ? b : a);
  const verdict = d <= 1 ? "<b>Underfitting</b>: too simple to follow the inverted U, so both errors are high."
    : F.rmse_te <= best.rmse_te * 1.03 ? "<b>About right</b>: the curve follows the pattern, not the noise. Test error is near its lowest."
    : F.rmse_te > 1 ? "<b>Severe overfitting</b>: the curve passes close to every training farm and swings wildly between and beyond them."
    : "<b>Overfitting</b>: training error keeps falling, but test error has started to rise.";
  $("#polyMsg").innerHTML = `Degree ${d}: training RMSE ${F.rmse_tr.toFixed(3)} t/ha, test RMSE ${F.rmse_te.toFixed(3)} t/ha. ${verdict} The noise in the simulation has SD ${P.noise_sd}, the smallest test error any model could hope for on average.`;
}
$("#polyD").addEventListener("input", polyDraw);
$("#polyTest").addEventListener("click",()=>{ polyTest = !polyTest; $("#polyTest").setAttribute("aria-pressed", polyTest); polyDraw(); });
$("#polyPlay").addEventListener("click", async ()=>{ if (polyBusy) return; polyBusy = true; for (let d = 0; d <= 12; d++){ $("#polyD").value = d; polyDraw(); await wait(900); } polyBusy = false; });
polyDraw();

/* ---------------- station 6: split shuffler ---------------- */
let shufRnd = mulberry32(7), shufE = [], shufBusy = false;
$("#shufGrid").innerHTML = Array.from({length:NDIST}, (_,i)=>`<i data-i="${i}"></i>`).join("");
const shufCells = $$("#shufGrid i");
function shufAxes(){ const s = $("#shufPlot"); s.innerHTML = ""; el("line", {x1:30, y1:150, x2:380, y2:150, stroke:"#9aa3ab"}, s);
  [4,5,6,7,8].forEach(v=>txt(s, 30 + 350*(v-4)/4, 168, v, {"text-anchor":"middle"})); txt(s, 380, 190, "test RMSE (pp)", {"text-anchor":"end"});
  const lab = W5.key; const a = 30 + 350*(lab.split_lin_min-4)/4, b = 30 + 350*(lab.split_lin_max-4)/4;
  el("rect", {x:a, y:20, width:b-a, height:10, fill:"#e3e8f6"}, s); txt(s, (a+b)/2, 44, `lab, 20 seeds: ${lab.split_lin_min} to ${lab.split_lin_max}`, {"text-anchor":"middle"}); }
shufAxes();
function shufOnce(){
  const ix = shuffleIdx(NDIST, shufRnd), te = ix.slice(0, NTEST), tr = ix.slice(NTEST), tset = new Set(te);
  shufCells.forEach((c,i)=>c.classList.toggle("te", tset.has(i)));
  const c = olsFit(tr.map(i=>NF.X[i]), tr.map(i=>NF.y[i])); const e = rmse(te.map(i=>NF.y[i]), te.map(i=>olsPred(c, NF.X[i]))); shufE.push(e);
  const x = 30 + 350*(Math.max(4, Math.min(8, e))-4)/4, stack = shufE.filter(v=>Math.abs(v-e) < 0.06).length;
  const d = el("circle", {cx:x, cy:60, r:5, fill:"#e8792b", opacity:.85, class:"drop"}, $("#shufPlot")); requestAnimationFrame(()=>d.setAttribute("cy", 150 - 9*stack));
  $("#shufN").textContent = `${shufE.length} split${shufE.length>1?"s":""}`;
  $("#shufMsg").innerHTML = `This split: test RMSE <b>${f2(e)} pp</b>. So far: ${f2(Math.min(...shufE))} to ${f2(Math.max(...shufE))} pp, mean ${f2(mean(shufE))}. Same model, same data: only the choice of test districts changed. That is why we fix the seed, compare models on the same split, and later average over folds.`;
}
$("#shufOne").addEventListener("click", shufOnce);
$("#shufMany").addEventListener("click", async ()=>{ if (shufBusy) return; shufBusy = true; for (let k = 0; k < 30; k++){ shufOnce(); await wait(160); } shufBusy = false; });
$("#shufReset").addEventListener("click",()=>{ shufRnd = mulberry32(7); shufE = []; shufAxes(); shufCells.forEach(c=>c.classList.remove("te")); $("#shufN").textContent = "0 splits"; $("#shufMsg").textContent = "Press Shuffle."; });

/* ---------------- station 7: grow a tree ---------------- */
const L = W5.sims.loans, NODES = L.nodes;
const TX = v => 45 + 340*(v-10)/110, TY = v => 265 - 245*(v-10)/62;
const INTERNAL = NODES.filter(n=>n.feature);            // in growing order (scikit-learn numbers nodes depth first)
const FLAB = {income_k:"income (Rs '000)", emi_pct:"EMI share (%)"};
let treeStep = 0;
function region(id){ // bounds of a node's region in the plot
  let b = {x0:10, x1:120, y0:10, y1:72}; const path = []; let cur = id;
  const parent = i => NODES.find(n=>n.left===i || n.right===i);
  while (cur !== 0){ const p = parent(cur); path.unshift({p, left: p.left===cur}); cur = p.id; }
  path.forEach(({p,left})=>{ if (p.feature === "income_k"){ if (left) b.x1 = p.threshold; else b.x0 = p.threshold; } else { if (left) b.y1 = p.threshold; else b.y0 = p.threshold; } });
  return b; }
function treeDraw(newPt){
  const svg = $("#treePlot"); svg.innerHTML = "";
  el("line", {x1:45, y1:265, x2:385, y2:265, stroke:"#9aa3ab"}, svg); el("line", {x1:45, y1:20, x2:45, y2:265, stroke:"#9aa3ab"}, svg);
  [20,40,60,80,100,120].forEach(v=>txt(svg, TX(v), 281, v, {"text-anchor":"middle"})); [10,30,50,70].forEach(v=>txt(svg, 39, TY(v)+4, v, {"text-anchor":"end"}));
  txt(svg, 385, 296, "monthly income (Rs '000)", {"text-anchor":"end"}); txt(svg, 49, 14, "existing EMIs (% of income)");
  const shown = new Set(INTERNAL.slice(0, treeStep).map(n=>n.id));
  const leaves = NODES.filter(n=>{ const p = NODES.find(m=>m.left===n.id || m.right===n.id); return n.id===0 ? treeStep===0 : p && shown.has(p.id) && !(n.feature && shown.has(n.id)); });
  leaves.forEach(n=>{ const b = region(n.id); const share = n.n_default/n.n;
    el("rect", {x:TX(b.x0), y:TY(b.y1), width:TX(b.x1)-TX(b.x0), height:TY(b.y0)-TY(b.y1), fill: share > .5 ? "#fbe3e4" : "#e5eefb", opacity:.9, class:"region"}, svg); });
  INTERNAL.slice(0, treeStep).forEach(n=>{ const b = region(n.id);
    const ln = n.feature === "income_k" ? el("line", {x1:TX(n.threshold), y1:TY(b.y0), x2:TX(n.threshold), y2:TY(b.y1)}, svg) : el("line", {x1:TX(b.x0), y1:TY(n.threshold), x2:TX(b.x1), y2:TY(n.threshold)}, svg);
    ln.setAttribute("stroke", "#1d2328"); ln.setAttribute("stroke-width", 2.5); ln.setAttribute("class", "splitline"); });
  L.rows.forEach(r=>{ el("circle", {cx:TX(r.income_k), cy:TY(r.emi_pct), r:6, fill: r.default ? "#c1272d" : "#2747a8", stroke:"#fff", "stroke-width":1.5}, svg); txt(svg, TX(r.income_k)+8, TY(r.emi_pct)+4, r.applicant, {"font-size":"9px"}); });
  if (newPt){ el("circle", {cx:TX(newPt.income_k), cy:TY(newPt.emi_pct), r:9, fill:"#f0a500", stroke:"#1d2328", "stroke-width":2, class:"newpt"}, svg); txt(svg, TX(newPt.income_k)+12, TY(newPt.emi_pct)+4, "new", {"font-weight":"700"}); }
  // the tree as nested boxes
  const box = (id, depth, path) => { const n = NODES[id]; const open = n.feature && shown.has(id); const share = n.n_default/n.n;
    const lab = `<div class="tnode ${open?"":"leaf"} ${path && path.includes(id)?"onpath":""}"><b>${open ? `${FLAB[n.feature]} ≤ ${n.threshold}?` : (id===0 ? "All applicants" : `Leaf: predict ${share > .5 ? "<span class=\"bad\">default</span>" : "<span class=\"good\">no default</span>"}`)}</b><span>${n.n} applicants, ${n.n_default} defaulted · Gini ${n.gini.toFixed(3)}</span></div>`;
    return open ? `<div class="tbranch">${lab}<div class="tkids"><div><i>yes</i>${box(n.left, depth+1, path)}</div><div><i>no</i>${box(n.right, depth+1, path)}</div></div></div>` : lab; };
  let path = null;
  if (newPt){ path = [0]; let cur = NODES[0]; while (cur.feature && shown.has(cur.id)){ cur = NODES[newPt[cur.feature] <= cur.threshold ? cur.left : cur.right]; path.push(cur.id); } }
  $("#treeView").innerHTML = box(0, 0, path);
  return path;
}
function giniAfter(n){ const l = NODES[n.left], r = NODES[n.right]; return (l.n*l.gini + r.n*r.gini)/n.n; }
$("#treeGrow").addEventListener("click",()=>{ if (treeStep >= INTERNAL.length){ $("#treeMsg").innerHTML = `The tree is grown to depth 2. It classifies ${Math.round(L.train_acc*16)} of 16 training applicants correctly. Growing further would chase single applicants: overfitting.`; return; }
  const n = INTERNAL[treeStep]; treeStep++; treeDraw();
  $("#treeMsg").innerHTML = `Split ${treeStep}: <b>${FLAB[n.feature]} ≤ ${n.threshold}</b>. Of all possible cut-offs on both features, this one lowers Gini impurity most: from ${n.gini.toFixed(3)} to a weighted ${giniAfter(n).toFixed(3)}.`; });
$("#treePredict").addEventListener("click",()=>{ if (!treeStep){ $("#treeMsg").textContent = "Grow at least one split first."; return; }
  const np = {income_k:40, emi_pct:55}; const path = treeDraw(np); const leaf = NODES[path[path.length-1]];
  $("#treeMsg").innerHTML = `New applicant: income Rs 40,000, EMIs 55% of income. The tree sends her down ${path.length-1} question${path.length>2?"s":""} to a leaf where ${leaf.n_default} of ${leaf.n} past applicants defaulted, so it predicts <b>${leaf.n_default/leaf.n > .5 ? "default" : "no default"}</b>. A prediction from patterns, not a reason.`; });
$("#treeReset").addEventListener("click",()=>{ treeStep = 0; treeDraw(); $("#treeMsg").textContent = "Root: all 16 applicants in one group."; });
treeDraw();

/* ---------------- quizzes ---------------- */
function quiz(qel, qs, key, onChange){
  const saved = store.get(key, {a:[], locked:false}); const answers = qs.map((_,i)=>(saved.a[i] === undefined || saved.a[i] === null) ? null : saved.a[i]);
  qel.innerHTML = "";
  qs.forEach((qq,i)=>{ const d = document.createElement("div"); d.className = "q-card";
    d.innerHTML = `<div><b>${i+1}.</b> ${esc(qq.q)}</div><div class="opts">${qq.o.map((o,j)=>`<button class="opt" data-j="${j}">${esc(o)}</button>`).join("")}</div><div class="why"></div>`;
    d.querySelectorAll(".opt").forEach(b=>b.addEventListener("click",()=>{ if (qel.classList.contains("quizlock")) return; answers[i] = +b.dataset.j;
      d.querySelectorAll(".opt").forEach(x=>x.classList.toggle("right", x===b)); store.set(key, {a:answers, locked:false}); onChange(answers, false); }));
    if (answers[i] !== null) d.querySelectorAll(".opt")[answers[i]].classList.add("right");
    qel.appendChild(d); });
  return {answers, saved};
}
function mark(qel, qs, answers){ qel.classList.add("quizlock");
  qel.querySelectorAll(".q-card").forEach((d,i)=>{ const opts = d.querySelectorAll(".opt"); opts.forEach(x=>x.classList.remove("right","wrong"));
    opts[qs[i].a].classList.add("right"); if (answers[i] !== null && answers[i] !== qs[i].a) opts[answers[i]].classList.add("wrong");
    d.querySelector(".why").textContent = (answers[i] === qs[i].a ? "Correct. " : "Not quite. ") + qs[i].w; });
  return answers.filter((a,i)=>a===qs[i].a).length; }
const EXIT = [
  {q:"A bank wants to know which new applicants are likely to default. This is…", o:["A β̂ problem","A ŷ problem","Neither","Both, equally"], a:1, w:"It needs good predictions for new cases, judged by prediction error."},
  {q:"A model has training R² of 0.95 but a test RMSE worse than the baseline. What is happening?", o:["Overfitting","Underfitting","A coding error, always","The baseline is wrong"], a:0, w:"It fits the training data closely but predicts new data badly."},
  {q:"Errors on four test districts are −3, 4, −2 and 5 pp. What is the MAE?", o:["3.67","13.5","3.5","1.0"], a:2, w:"MAE = (3 + 4 + 2 + 5) / 4 = 3.5. (RMSE would be √13.5 = 3.67.)"},
  {q:"You try ten tree depths and report the lowest test error. What is wrong?", o:["Nothing","Trees cannot have ten depths","You should report the highest error","The test set was used to choose the model, so the error is too optimistic"], a:3, w:"Touch the test set once. Choices are made on training data, for example with cross-validation."},
  {q:"A randomised trial finds a precise effect of microcredit on profits, but R² = 0.004. Conclusion?", o:["The effect is measured well; the treatment explains little of the variation in profits","The estimate is useless","The trial failed","Add more features to raise R²"], a:0, w:"A causal estimate is judged by its design and standard error, not by R²."}
];
const ex = quiz($("#exitQ"), EXIT, "w05-exit", ans=>{ const n = ans.filter(a=>a!==null).length;
  if (n === EXIT.length){ const s = mark($("#exitQ"), EXIT, ans); store.set("w05-exit", {a:ans, locked:true});
    $("#exitScore").className = s>=4 ? "msg good" : "msg bad"; $("#exitScore").textContent = `${s} of 5 correct.` + (s>=4 ? " Ready for Tuesday's lab." : " Revisit Stations 4 to 6 before the lab."); }
  else $("#exitScore").textContent = `${n} of 5 answered.`; });
if (ex.saved.locked){ const s = mark($("#exitQ"), EXIT, ex.answers); $("#exitScore").className = s>=4 ? "msg good" : "msg bad"; $("#exitScore").textContent = `${s} of 5 correct.`; }

/* ---------------- Tuesday: copy buttons, written comparison ---------------- */
$$("button.copy").forEach(b=>b.addEventListener("click",()=>{ const pre = b.closest(".step-card, .tcode").querySelector("pre.code"); const t = pre.textContent;
  const done = () => { b.textContent = "Copied"; setTimeout(()=>{ b.textContent = "Copy code"; }, 1500); };
  try { navigator.clipboard.writeText(t).then(done, ()=>{ const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = "Press Ctrl+C"; }); }
  catch(e){ b.textContent = "Select and copy by hand"; } }));
$$("#tueDone input").forEach(cb=>{ cb.checked = !!store.get("w05-"+cb.id, false); cb.addEventListener("change",()=>store.set("w05-"+cb.id, cb.checked)); });
const wc = store.get("w05-wc", {});
$$("#t8 textarea[data-k]").forEach(t=>{ t.value = wc[t.dataset.k] || ""; t.addEventListener("input",()=>{ wc[t.dataset.k] = t.value; store.set("w05-wc", wc); $("#wcNote").textContent = "Saved in this browser."; }); });
$("#wcDl").addEventListener("click",()=>{ const md = `# Week 5 Lab L1: written comparison\n\n## 1. Which model predicts better?\n\n${(wc.wc1||"").trim()}\n\n## 2. Which comes closer to a policy question?\n\n${(wc.wc2||"").trim()}\n\n## 3. What can neither model tell us?\n\n${(wc.wc3||"").trim()}\n`;
  $("#wcNote").textContent = download("week05_written_comparison.md", md, "text/markdown") ? "Downloaded." : "Download blocked: copy the boxes by hand."; });
$("#wcAns").innerHTML = W5.wcAnswer;
$("#wcEx").addEventListener("click",()=>{ const a = $("#wcAns"); a.hidden = !a.hidden; $("#wcEx").setAttribute("aria-pressed", !a.hidden); $("#wcEx").textContent = a.hidden ? "Show the model answer" : "Hide the model answer"; });

/* ---------------- Wednesday: brief, explorer, checklists ---------------- */
$("#crisp").innerHTML = ["Business understanding","Data understanding","Data preparation","Modelling","Evaluation","Deployment"].map((p,i)=>`<span class="${i===1?"on":""}">${i+1} ${p}</span>`).join("<i>→</i>");
const GC = W5.gc; let gcCol = "checking_status";
$("#gcBtns").innerHTML = Object.keys(GC).map(k=>`<button class="btn small" data-gc="${k}" aria-pressed="${k===gcCol}">${esc(GC[k].label)}</button>`).join("");
function gcDraw(){ const T = GC[gcCol], W = v => (100*v/0.8).toFixed(1) + "%";
  $("#gcBars").innerHTML = `<div class="rb-line" style="left:calc(var(--lab) + (100% - var(--lab)) * ${0.3/0.8})"><span>30% overall</span></div>` + T.rows.map(r=>`<div class="rb ${r.applicants<30?"small":""}"><span class="rb-l">${esc(r.cat)} <em>n = ${r.applicants}</em></span><span class="rb-t"><span class="rb-b" style="width:0" data-w="${W(r.bad_rate)}"></span><span class="rb-ci" style="left:${W(r.ci_low)};width:${(100*(r.ci_high-r.ci_low)/0.8).toFixed(1)}%"></span><span class="rb-v">${(100*r.bad_rate).toFixed(1)}%</span></span></div>`).join("");
  requestAnimationFrame(()=>$$("#gcBars .rb-b").forEach(b=>b.style.width = b.dataset.w));
  const s = T.rows.slice().sort((a,b)=>b.bad_rate-a.bad_rate), small = T.rows.filter(r=>r.applicants<30);
  $("#gcMsg").innerHTML = `Highest: <b>${esc(s[0].cat)}</b> ${(100*s[0].bad_rate).toFixed(1)}% (n = ${s[0].applicants}). Lowest: <b>${esc(s[s.length-1].cat)}</b> ${(100*s[s.length-1].bad_rate).toFixed(1)}% (n = ${s[s.length-1].applicants}). The black bar is the 95% interval. ` +
    (small.length ? `Faded rows have fewer than 30 applicants (${small.map(r=>esc(r.cat)).join(", ")}): their intervals are too wide to support a finding.` : "Every group has at least 30 applicants.") + " These are associations among loans the bank approved.";
}
$$("[data-gc]").forEach(b=>b.addEventListener("click",()=>{ gcCol = b.dataset.gc; $$("[data-gc]").forEach(x=>x.setAttribute("aria-pressed", x===b)); gcDraw(); }));
gcDraw();
function checklist(ul, items, key, msg){ const st = store.get(key, {});
  ul.innerHTML = items.map((t,i)=>`<li><input type="checkbox" id="${key}-${i}"> <label for="${key}-${i}">${esc(t)}</label></li>`).join("");
  const upd = () => { if (!msg) return; const n = items.filter((_,i)=>st[i]).length; msg.className = n===items.length ? "msg good" : "msg info"; msg.textContent = `${n} of ${items.length} done.` + (n===items.length ? " Ready to submit M2." : ""); };
  ul.querySelectorAll("input").forEach((cb,i)=>{ cb.checked = !!st[i]; cb.addEventListener("change",()=>{ st[i] = cb.checked; store.set(key, st); upd(); }); }); upd(); }
checklist($("#edaCheck"), W5.eda, "w05-eda");
checklist($("#dashCheck"), W5.dash, "w05-dash");
checklist($("#m2Check"), W5.m2check, "w05-m2", $("#m2Msg"));

/* causal or descriptive? */
const CD = [
  {q:"Applicants with a negative checking balance defaulted on 49% of loans (n = 274).", a:"d"},
  {q:"A negative checking balance causes default.", a:"c"},
  {q:"Longer loans lead to more defaults.", a:"c"},
  {q:"Default was higher among loans of 37–72 months (52%, n = 87) than among loans of up to a year (21%, n = 359).", a:"d"},
  {q:"Districts with more schooled women had lower stunting, on average.", a:"d"},
  {q:"Women's schooling reduces stunting by 0.06 pp per point.", a:"c"},
  {q:"The impact of savings on default is large.", a:"c"},
  {q:"The top 10% of customers brought 61% of revenue in 2010–11.", a:"d"}
];
let cdAns = store.get("w05-cd", {});
function cdDraw(){ $("#cdQ").innerHTML = CD.map((s,i)=>{ const a = cdAns[i]; const st = a ? (a===s.a?"ok":"no") : "";
    return `<div class="sortcard ${st}"><div>"${esc(s.q)}"</div><div class="row"><button class="btn small" data-c="${i}" data-v="c" aria-pressed="${a==="c"}">causal claim</button><button class="btn small" data-c="${i}" data-v="d" aria-pressed="${a==="d"}">descriptive</button></div>${a?`<div class="why">${a===s.a?"Right.":"Not quite."} ${s.a==="c"?"A causal verb ('causes', 'leads to', 'reduces', 'impact') claims an effect that observational data cannot show.":"It reports what was observed, with a comparison, and claims no effect."}</div>`:""}</div>`; }).join("");
  $$("#cdQ [data-c]").forEach(b=>b.addEventListener("click",()=>{ cdAns[b.dataset.c] = b.dataset.v; store.set("w05-cd", cdAns); cdDraw(); }));
  $("#cdN").textContent = `${CD.filter((s,i)=>cdAns[i]===s.a).length} / ${CD.length}`; }
$("#cdReset").addEventListener("click",()=>{ cdAns = {}; store.set("w05-cd", cdAns); cdDraw(); });
cdDraw();

/* three findings */
const FD = W5.findings; const fd = store.get("w05-fd", {});
const FPARTS = [["see","What we see (number and n)"],["cmp","Compared with what"],["so","So what for the decision"],["cav","Caveat"]];
$("#fdForm").innerHTML = FD.map((f,i)=>`<div class="buitem fd"><div class="lab-title">Finding ${i+1}</div>` + FPARTS.map(([k,l])=>`<label class="f" for="fd-${i}-${k}"><b>${l}</b></label><textarea id="fd-${i}-${k}" data-k="${i}-${k}"></textarea>`).join("") + `<div class="buex"><b>Track A example:</b> <b>${esc(f.title)}</b> ${esc(f.text)}</div></div>`).join("");
$$("#fdForm textarea").forEach(t=>{ t.value = fd[t.dataset.k] || ""; t.addEventListener("input",()=>{ fd[t.dataset.k] = t.value; store.set("w05-fd", fd); $("#fdNote").textContent = "Saved in this browser."; }); });
$("#fdEx").addEventListener("click",()=>{ const on = !$("#fdForm").classList.contains("showex"); $("#fdForm").classList.toggle("showex", on); $("#fdEx").setAttribute("aria-pressed", on); $("#fdEx").textContent = on ? "Hide the Track A example" : "Show the Track A example"; });
$("#fdDl").addEventListener("click",()=>{ let md = "# M2 findings\n\n";
  FD.forEach((_,i)=>{ md += `## Finding ${i+1}\n\n` + FPARTS.map(([k,l])=>`**${l}.** ${(fd[i+"-"+k]||"").trim() || "(to do)"}`).join("\n\n") + "\n\n"; });
  $("#fdNote").textContent = download("findings.md", md, "text/markdown") ? "Downloaded findings.md." : "Download blocked: copy the boxes by hand."; });

/* peer rubric */
const RUB = W5.rubric; const rub = store.get("w05-rub", {});
function rubDraw(){ const lv = ["3 · Strong","2 · Adequate","1 · Weak"];
  $("#m2Rubric").innerHTML = '<table class="dt rubric"><thead><tr><th>criterion</th>' + lv.map(l=>`<th>${l}</th>`).join("") + "</tr></thead><tbody>" +
    RUB.map((r,i)=>`<tr><td><b>${esc(r.criterion)}</b></td>` + lv.map((l,j)=>`<td class="pick ${rub[i]===3-j?"on":""}" data-r="${i}" data-v="${3-j}" tabindex="0">${esc(r[l])}</td>`).join("") + "</tr>").join("") + "</tbody></table>";
  $$("#m2Rubric td.pick").forEach(td=>{ const go = ()=>{ rub[td.dataset.r] = +td.dataset.v; store.set("w05-rub", rub); rubDraw(); };
    td.addEventListener("click", go); td.addEventListener("keydown", e=>{ if (e.key==="Enter"||e.key===" "){ e.preventDefault(); go(); } }); });
  const n = RUB.filter((_,i)=>rub[i]).length, tot = RUB.reduce((s,_,i)=>s+(rub[i]||0),0);
  $("#rubMsg").className = n===RUB.length ? "msg good" : "msg info";
  $("#rubMsg").textContent = n===RUB.length ? `Score: ${tot} of ${3*RUB.length}. Tell the team the one row where they scored lowest, and how to fix it.` : `${n} of ${RUB.length} rows scored. Click one level in each row.`; }
rubDraw();

/* ---------------- Teach mode, reveal, keyboard, materials ---------------- */
let setPoints = function(block, n){ const lis = block.querySelectorAll(".points li"); block.dataset.shown = n;
  lis.forEach((li,i)=>li.classList.toggle("pending", i >= n));
  const b = block.querySelector(".nextpt"); if (b) b.textContent = n >= lis.length ? "All points shown" : `Next point (${n} of ${lis.length})`; };
const _setPoints = setPoints;
setPoints = function(block, n){ const before = +block.dataset.shown || 0; _setPoints(block, n);
  if (n > before && n < 99){ const li = block.querySelectorAll(".points li")[n-1]; if (li){ li.classList.remove("fresh-pt"); void li.offsetWidth; li.classList.add("fresh-pt"); } } };
function teachOn(on){ document.body.classList.toggle("teaching", on); $("#teachBtn").setAttribute("aria-pressed", on); store.set("w05-teach", on);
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
teachOn(!!store.get("w05-teach", false));
["mon","tue","wed"].forEach(d=>{ const head = $(`.day[data-day="${d}"] .dayhead`); if (!head) return;
  const box = document.createElement("div"); box.className = "mats";
  box.innerHTML = `<div class="lab-title">Your materials for this day (saved in this browser)</div><ul></ul>
    <form><input type="text" placeholder="Title, e.g. Slides for Monday" aria-label="Material title"><input type="text" placeholder="https://…" aria-label="Material link"><button class="btn small" type="submit">Add</button></form>`;
  head.appendChild(box); const key = "w05-mats-"+d;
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
