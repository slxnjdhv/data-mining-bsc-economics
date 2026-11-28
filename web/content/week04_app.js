(function(){
"use strict";
const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = s => document.querySelector(s), $$ = s => Array.from(document.querySelectorAll(s));
const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const store = { get(k,d){ try{ const v = localStorage.getItem(k); return v===null?d:JSON.parse(v);}catch(e){return d;} }, set(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} } };
const fmt = (v, d=1) => (v===null||v===undefined||isNaN(v)) ? "–" : Number(v).toLocaleString("en-GB", {minimumFractionDigits:d, maximumFractionDigits:d});
const fmt0 = v => Math.round(v).toLocaleString("en-GB");
const NUMCOLS = new Set(["n","mean","median","sd","r","rows","value","workers","wage","districts","rows before","rows removed","rows after","GBP removed","mean of x","mean of y","variance of x","variance of y","correlation r","share of graduates","average wage"]);
const BLUE = "#2747a8", GREY = "#b8c2cc", RED = "#b42318", INK2 = "#4b5b66";

function table(el, cols, rows){
  let h = '<table class="dt"><thead><tr>';
  cols.forEach(c => { h += `<th class="${NUMCOLS.has(c)?"num":""}">${esc(c)}</th>`; });
  h += "</tr></thead><tbody>";
  rows.forEach((r,i) => { h += `<tr data-i="${i}">`;
    cols.forEach(c => { const v = r[c]; const isNull = v === null || v === undefined || (typeof v === "number" && isNaN(v));
      h += `<td class="${typeof v==="number"?"num":""} ${isNull?"null":""}">${isNull?"":esc(typeof v==="number"?v.toLocaleString("en-GB"):v)}</td>`; });
    h += "</tr>"; });
  el.innerHTML = h + "</tbody></table>";
  return el.querySelector("table");
}
function download(name, text, type){
  try { const blob = new Blob([text], {type: type || "text/plain"}); const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
    setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); }, 500); return true; } catch(e){ return false; }
}
const mean = a => a.reduce((s,x)=>s+x,0) / a.length;
const sd = a => { const m = mean(a); return Math.sqrt(a.reduce((s,x)=>s+(x-m)*(x-m),0) / (a.length-1)); };
function quantile(a, q){ const s = a.slice().sort((x,y)=>x-y); const h = (s.length-1)*q, lo = Math.floor(h); return lo+1 < s.length ? s[lo] + (h-lo)*(s[lo+1]-s[lo]) : s[lo]; }
function skew(a){ const n = a.length, m = mean(a), s = sd(a); return n/((n-1)*(n-2)) * a.reduce((t,x)=>t+Math.pow((x-m)/s,3),0); }   // same formula as pandas .skew()
function corr(x, y){ const mx = mean(x), my = mean(y); let sxy = 0, sxx = 0, syy = 0; x.forEach((v,i)=>{ sxy += (v-mx)*(y[i]-my); sxx += (v-mx)*(v-mx); syy += (y[i]-my)*(y[i]-my); }); return sxy/Math.sqrt(sxx*syy); }
function ols(x, y){ const mx = mean(x), my = mean(y); let sxy = 0, sxx = 0; x.forEach((v,i)=>{ sxy += (v-mx)*(y[i]-my); sxx += (v-mx)*(v-mx); }); const b = sxy/sxx; return {a: my - b*mx, b}; }
function niceTicks(lo, hi, n){ const span = hi - lo, step0 = span / n, mag = Math.pow(10, Math.floor(Math.log10(step0))), f = step0/mag;
  const step = (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * mag; const t = []; for (let v = Math.ceil(lo/step)*step; v <= hi + 1e-9; v += step) t.push(+v.toFixed(10)); return t; }

/* ---------------- days, nav and class timer ---------------- */
const DAYS = ["mon","tue","wed","notes"]; let curDay = "mon"; const nav = $("#nav"); let plan = [];
const SHORT = {s1:"EDA",s2:"Distributions",s3:"Relationships",s4:"Groups, Simpson",s5:"Chart choice",s6:"Misleading",s7:"Dashboards",s8:"Storytelling",s9:"Exit ticket",
  t1:"Load, reshape",t2:"One variable",t3:"Two variables",t4:"Groups",t5:"Findings",t6:"Dashboard",t7:"Calc, export",
  w1:"Brief",w2:"What to clean",w3:"Worked example",w4:"Starter code",w5:"Cleaning log",w6:"Checks"};
const timers = Object.assign({mon:0,tue:0,wed:0,notes:0}, store.get("w04-timers", {})); let tStart = null, tInt = null;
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
function stopTimer(){ if (tStart){ timers[curDay] += (Date.now()-tStart)/1000; tStart = null; clearInterval(tInt); store.set("w04-timers", timers); } $("#tStart").textContent = "Start"; }
$("#tStart").addEventListener("click", () => { if (tStart) stopTimer(); else { tStart = Date.now(); tInt = setInterval(tick, 1000); $("#tStart").textContent = "Pause"; } tick(); });
$("#tReset").addEventListener("click", () => { stopTimer(); timers[curDay] = 0; store.set("w04-timers", timers); tick(); });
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

/* ---------------- the real district data ---------------- */
const NF = W4.nf;   // {cols, label, unit, state[], district[], v:{col:[...]}}
const N = NF.state.length;

/* ---------------- hero: one dataset, three questions, three charts ---------------- */
function heroHist(){ const v = NF.v.stunted_pct, lo = 15, hi = 60, nb = 18, w = (hi-lo)/nb, c = new Array(nb).fill(0);
  v.forEach(x=>{ c[Math.min(nb-1, Math.floor((x-lo)/w))]++; }); const mx = Math.max(...c);
  let h = `<line x1="30" x2="430" y1="210" y2="210" stroke="${INK2}"/>`;
  c.forEach((k,i)=>{ const x = 30 + i*400/nb, bh = 180*k/mx; h += `<rect class="grow" style="animation-delay:${i*40}ms" x="${x+1}" y="${210-bh}" width="${400/nb-2}" height="${bh}" fill="${(lo+i*w)>=40?RED:BLUE}"/>`; });
  [20,30,40,50,60].forEach(t=>{ const x = 30 + (t-lo)/(hi-lo)*400; h += `<text x="${x}" y="226" text-anchor="middle">${t}%</text>`; });
  return h + `<text x="30" y="16">districts per bin · red: 40% or more stunted</text>`; }
function heroScatter(){ const x = NF.v.women_school10_pct, y = NF.v.stunted_pct, f = ols(x, y);
  const X = v => 30 + (v-10)/80*400, Y = v => 210 - (v-10)/55*190; let h = `<line x1="30" x2="430" y1="210" y2="210" stroke="${INK2}"/>`;
  x.forEach((v,i)=>{ h += `<circle class="slide" style="animation-delay:${(i%40)*12}ms" cx="${X(v).toFixed(1)}" cy="${Y(y[i]).toFixed(1)}" r="2.6" fill="${BLUE}" fill-opacity=".55"/>`; });
  h += `<line class="draw" x1="${X(12)}" y1="${Y(f.a+f.b*12)}" x2="${X(88)}" y2="${Y(f.a+f.b*88)}" stroke="${RED}" stroke-width="2.5"/>`;
  return h + `<text x="30" y="16">x: women with 10+ years of schooling (%) · y: stunted (%) · r = ${corr(x,y).toFixed(2)}</text>`; }
function heroBars(){ const by = {}; NF.state.forEach((s,i)=>{ (by[s] = by[s] || []).push(NF.v.stunted_pct[i]); });
  const rows = Object.entries(by).map(([s,a])=>[s, mean(a)]).sort((a,b)=>b[1]-a[1]).slice(0,8); let h = "";
  rows.forEach(([s,m],i)=>{ const w = m/45*270; h += `<text x="140" y="${36+i*23}" text-anchor="end">${esc(s)}</text><rect class="growx" style="animation-delay:${i*80}ms" x="146" y="${24+i*23}" width="${w}" height="16" fill="${i<2?BLUE:GREY}"/><text x="${150+w}" y="${36+i*23}">${m.toFixed(1)}</text>`; });
  return h + `<text x="30" y="14">mean stunting (%), the eight highest states</text>`; }
const HERO = [["Question: how is stunting spread across 341 districts?", heroHist], ["Question: does it move with women's schooling?", heroScatter], ["Question: which states should a drive start in?", heroBars]];
(async function heroLoop(){ let i = 0;
  while (true){ $("#heroCap").textContent = HERO[i][0]; $("#heroSvg").innerHTML = HERO[i][1](); if (reduce) return; await wait(4200); i = (i+1) % HERO.length; } })();

/* ---------------- station 1: workflow ---------------- */
const FLOW = W4.flow;
$("#flow").innerHTML = FLOW.map((f,i)=>`<button class="step" data-f="${i}">${i+1} ${esc(f.t)}</button>`).join("<i>→</i>");
function flowShow(i){ $$("#flow .step").forEach((b,j)=>{ b.classList.toggle("on", j===i); b.classList.toggle("done", j<i); });
  const f = FLOW[i]; $("#flowCard").innerHTML = `<div class="fq"><b>${esc(f.q)}</b></div><div>${f.html}</div>`; $("#flowCard").classList.remove("fresh"); void $("#flowCard").offsetWidth; $("#flowCard").classList.add("fresh"); }
$$("#flow .step").forEach(b=>b.addEventListener("click",()=>flowShow(+b.dataset.f)));
let flowBusy = false;
$("#flowPlay").addEventListener("click", async ()=>{ if (flowBusy) return; flowBusy = true; for (let i=0;i<FLOW.length;i++){ flowShow(i); await wait(2600); } flowBusy = false; });
flowShow(0);

/* ---------------- station 2: distribution explorer ---------------- */
$("#distVar").innerHTML = NF.cols.map(c=>`<option value="${c}">${esc(NF.label[c])}</option>`).join("");
let dView = "hist", dLog = false;
function distDraw(){ const c = $("#distVar").value, raw = NF.v[c].filter(v=>v!==null), nb = +$("#distBins").value; $("#distBo").textContent = nb;
  const canLog = c === "oop_delivery_rs"; if (!canLog && dLog){ dLog = false; } $("#distLog").setAttribute("aria-pressed", dLog); $("#distLog").disabled = !canLog;
  const tr = v => dLog ? Math.log10(v) : v, vals = raw.map(tr), lo0 = Math.min(...vals), hi0 = Math.max(...vals), pad = (hi0-lo0)*.03, lo = lo0-pad, hi = hi0+pad;
  const X = v => 40 + (v-lo)/(hi-lo)*660; let h = `<line x1="40" x2="700" y1="222" y2="222" stroke="${INK2}"/>`;
  const ticks = dLog ? [500,1000,2000,5000,10000,20000].filter(t=>tr(t)>=lo && tr(t)<=hi) : niceTicks(lo, hi, 7);
  ticks.forEach(t=>{ const x = X(tr(t)); h += `<line x1="${x}" x2="${x}" y1="222" y2="227" stroke="${INK2}"/><text x="${x}" y="241" text-anchor="middle">${t.toLocaleString("en-GB")}</text>`; });
  h += `<text x="700" y="256" text-anchor="end">${esc(NF.unit[c])}${dLog?" · log scale":""}</text>`;
  if (dView === "hist"){ const w = (hi-lo)/nb, cnt = new Array(nb).fill(0); vals.forEach(v=>{ cnt[Math.min(nb-1, Math.floor((v-lo)/w))]++; }); const mx = Math.max(...cnt);
    cnt.forEach((k,i)=>{ const bh = 190*k/mx; h += `<rect class="grow" style="animation-delay:${i*15}ms" x="${X(lo+i*w)+1}" y="${222-bh}" width="${Math.max(1, 660/nb-2)}" height="${bh}" fill="${BLUE}" fill-opacity=".8"><title>${k} districts</title></rect>`; });
    h += `<text x="40" y="18">districts per bin (tallest bin: ${mx})</text>`; }
  if (dView === "dens"){ const s = sd(vals), bw = 1.06*s*Math.pow(vals.length, -0.2), pts = [];
    for (let k=0;k<=160;k++){ const x = lo + (hi-lo)*k/160; let d = 0; vals.forEach(v=>{ const z = (x-v)/bw; d += Math.exp(-.5*z*z); }); pts.push([x, d/(vals.length*bw*Math.sqrt(2*Math.PI))]); }
    const my = Math.max(...pts.map(p=>p[1])); const path = pts.map((p,k)=>`${k?"L":"M"}${X(p[0]).toFixed(1)},${(222-190*p[1]/my).toFixed(1)}`).join("");
    h += `<path class="draw" d="${path}L${X(hi)},222L${X(lo)},222Z" fill="${BLUE}" fill-opacity=".18" stroke="${BLUE}" stroke-width="2"/><text x="40" y="18">density (smoothed histogram, bandwidth ${dLog?bw.toFixed(2):fmt(bw)})</text>`; }
  if (dView === "box"){ const q1 = quantile(vals,.25), q2 = quantile(vals,.5), q3 = quantile(vals,.75), iqr = q3-q1;
    const wl = Math.min(...vals.filter(v=>v>=q1-1.5*iqr)), wh = Math.max(...vals.filter(v=>v<=q3+1.5*iqr));
    vals.forEach((v,i)=>{ const out = v<wl || v>wh; h += `<circle class="slide" cx="${X(v).toFixed(1)}" cy="${(150 + ((i*37)%50)).toFixed(0)}" r="${out?3.5:2.2}" fill="${out?RED:BLUE}" fill-opacity="${out?.9:.35}"/>`; });
    h += `<line x1="${X(wl)}" x2="${X(q1)}" y1="90" y2="90" stroke="${INK2}"/><line x1="${X(q3)}" x2="${X(wh)}" y1="90" y2="90" stroke="${INK2}"/>`;
    h += `<rect class="growx" x="${X(q1)}" y="65" width="${X(q3)-X(q1)}" height="50" fill="${GREY}" fill-opacity=".6" stroke="${INK2}"/><line x1="${X(q2)}" x2="${X(q2)}" y1="65" y2="115" stroke="${BLUE}" stroke-width="3"/>`;
    h += `<text x="${X(q1)}" y="58" text-anchor="middle">Q1</text><text x="${X(q2)}" y="58" text-anchor="middle">median</text><text x="${X(q3)}" y="58" text-anchor="middle">Q3</text><text x="40" y="18">box: middle half of districts · dots: every district · red dots: beyond 1.5 × IQR</text>`; }
  if (dView !== "box"){ const m = tr(mean(raw)), md = tr(quantile(raw,.5));
    h += `<line x1="${X(md)}" x2="${X(md)}" y1="26" y2="222" stroke="${BLUE}" stroke-width="2"/><text x="${X(md)+4}" y="36" fill="${BLUE}">median</text>`;
    h += `<line x1="${X(m)}" x2="${X(m)}" y1="44" y2="222" stroke="${RED}" stroke-width="2" stroke-dasharray="5 3"/><text x="${X(m)+4}" y="54" fill="${RED}">mean</text>`; }
  $("#distSvg").innerHTML = h;
  const u = c === "oop_delivery_rs" ? (v=>"Rs "+fmt0(v)) : (v=>fmt(v)+"%"), sk = skew(raw);
  $("#distStats").innerHTML = `<div class="stat"><span>Districts</span><b>${raw.length}</b></div><div class="stat"><span>Mean</span><b>${u(mean(raw))}</b></div><div class="stat"><span>Median</span><b>${u(quantile(raw,.5))}</b></div><div class="stat"><span>SD</span><b>${u(sd(raw))}</b></div><div class="stat ${Math.abs(sk)>1?"bad":""}"><span>Skewness${dLog?" (of the log: "+skew(vals).toFixed(2)+")":""}</span><b>${sk.toFixed(2)}</b></div>`;
  $("#distMsg").innerHTML = (W4.distNote[c] || "") + (canLog ? (dLog ? " On the log scale equal distances are equal ratios; no district's value changed." : " Press <b>Log scale</b>.") : "");
}
$("#distVar").addEventListener("change", distDraw); $("#distBins").addEventListener("input", distDraw);
$$("[data-dv]").forEach(b=>b.addEventListener("click",()=>{ dView = b.dataset.dv; $$("[data-dv]").forEach(x=>x.setAttribute("aria-pressed", x===b)); distDraw(); }));
$("#distLog").addEventListener("click",()=>{ dLog = !dLog; distDraw(); });
distDraw();

/* ---------------- station 3: Anscombe's quartet ---------------- */
const ANS = W4.ans; // [{x:[], y:[]}] x4
const AX = v => 40 + (v-2)/(20-2)*360, AY = v => 270 - (v-2)/(14-2)*250;
(function(){ let h = `<line x1="40" x2="400" y1="270" y2="270" stroke="${INK2}"/><line x1="40" x2="40" y1="20" y2="270" stroke="${INK2}"/>`;
  [4,8,12,16,20].forEach(t=>{ h += `<text x="${AX(t)}" y="288" text-anchor="middle">${t}</text>`; }); [4,8,12].forEach(t=>{ h += `<text x="34" y="${AY(t)+4}" text-anchor="end">${t}</text>`; });
  h += `<line x1="${AX(3)}" y1="${AY(4.5)}" x2="${AX(20)}" y2="${AY(13)}" stroke="${RED}" stroke-width="2"/><text x="${AX(15.5)}" y="${AY(13)}" fill="${RED}">y = 3 + 0.5x</text>`;
  for (let i=0;i<11;i++) h += `<circle class="ans" data-i="${i}" cx="${AX(ANS[0].x[i])}" cy="${AY(ANS[0].y[i])}" r="6" fill="${BLUE}" fill-opacity=".8"/>`;
  $("#ansSvg").innerHTML = h; })();
const ANS_TXT = ["I: a noisy straight line. The line and r describe it well.", "II: a smooth curve. A straight line is the wrong model, yet r is still 0.816.",
  "III: a perfect line except one outlier, which pulls the slope and lowers r.", "IV: x is 8 for ten points; one point at x = 19 creates the whole correlation."];
function ansShow(k){ const d = ANS[k]; $$("[data-ans]").forEach(b=>b.setAttribute("aria-pressed", +b.dataset.ans===k));
  $$("#ansSvg circle.ans").forEach((c,i)=>{ c.setAttribute("cx", AX(d.x[i]).toFixed(1)); c.setAttribute("cy", AY(d.y[i]).toFixed(1)); });
  const f = ols(d.x, d.y); const v = a => { const m = mean(a); return a.reduce((s,x)=>s+(x-m)*(x-m),0)/(a.length-1); };
  table($("#ansStats"), ["statistic","value"], [{statistic:"mean of x", value:mean(d.x).toFixed(2)}, {statistic:"mean of y", value:mean(d.y).toFixed(2)},
    {statistic:"variance of x", value:v(d.x).toFixed(2)}, {statistic:"variance of y", value:v(d.y).toFixed(2)}, {statistic:"correlation r", value:corr(d.x,d.y).toFixed(3)},
    {statistic:"regression line", value:`y = ${f.a.toFixed(2)} + ${f.b.toFixed(3)}x`}]);
  $("#ansStats").querySelectorAll("td").forEach(td=>{ td.classList.remove("hl"); void td.offsetWidth; td.classList.add("pulse"); });
  $("#ansMsg").textContent = "Data set " + ANS_TXT[k]; }
$$("[data-ans]").forEach(b=>b.addEventListener("click",()=>{ ansStop(); ansShow(+b.dataset.ans); }));
let ansInt = null;
function ansStop(){ clearInterval(ansInt); ansInt = null; $("#ansPlay").textContent = "Play"; }
$("#ansPlay").addEventListener("click",()=>{ if (ansInt) return ansStop(); let k = +($("[data-ans][aria-pressed='true']").dataset.ans); $("#ansPlay").textContent = "Pause";
  ansInt = setInterval(()=>{ k = (k+1)%4; ansShow(k); }, reduce ? 3000 : 2400); });
ansShow(0);

/* ---------------- station 4: Simpson's paradox ---------------- */
const SP = W4.simp; // rows [{state, group, workers, wage}]
let simpView = "agg", simpMix = false;
function simpDraw(){ const Y = v => 230 - v/1100*200; let h = `<line x1="40" x2="410" y1="230" y2="230" stroke="${INK2}"/>`;
  [0,250,500,750,1000].forEach(t=>{ h += `<text x="34" y="${Y(t)+4}" text-anchor="end">${t}</text><line x1="40" x2="410" y1="${Y(t)}" y2="${Y(t)}" stroke="#e3e8ec"/>`; });
  const st = ["State A","State B"], col = {"State A":BLUE, "State B":GREY};
  const agg = st.map(s=>{ const r = SP.filter(x=>x.state===s); const w = r.reduce((t,x)=>t+x.workers,0); return {s, wage: r.reduce((t,x)=>t+x.workers*x.wage,0)/w, workers:w, grad: r.find(x=>x.group==="Graduate").workers/w}; });
  if (simpView === "agg"){ agg.forEach((a,i)=>{ const x = 90 + i*170; h += `<rect class="grow" x="${x}" y="${Y(a.wage)}" width="110" height="${230-Y(a.wage)}" fill="${col[a.s]}"/><text x="${x+55}" y="${Y(a.wage)-6}" text-anchor="middle">Rs ${fmt0(a.wage)}</text><text x="${x+55}" y="248" text-anchor="middle">${a.s}</text>`;
      if (simpMix) h += `<text x="${x+55}" y="${Y(a.wage)+18}" text-anchor="middle" fill="#fff">${Math.round(100*a.grad)}% graduates</text>`; });
    $("#simpMsg").innerHTML = "All workers together: <b>State B pays more</b> (Rs 779 against Rs 520). Now press <b>By education</b>."; }
  else { ["No degree","Graduate"].forEach((g,gi)=>{ st.forEach((s,si)=>{ const r = SP.find(x=>x.state===s && x.group===g), x = 60 + gi*180 + si*72, w = simpMix ? 20 + 50*r.workers/800 : 64;
      h += `<rect class="grow" x="${x + (64-w)/2}" y="${Y(r.wage)}" width="${w}" height="${230-Y(r.wage)}" fill="${col[s]}"/><text x="${x+32}" y="${Y(r.wage)-6}" text-anchor="middle">${r.wage}</text>`; });
      h += `<text x="${60+gi*180+68}" y="248" text-anchor="middle">${g}</text>`; });
    h += `<rect x="300" y="14" width="10" height="10" fill="${BLUE}"/><text x="314" y="23">State A</text><rect x="360" y="14" width="10" height="10" fill="${GREY}"/><text x="374" y="23">State B</text>`;
    $("#simpMsg").innerHTML = "Within each education group <b>State A pays more</b>. The total reverses because 70% of B's workers are graduates against 20% of A's." + (simpMix ? " Bar width shows the number of workers." : " Press <b>Show the worker mix</b>."); }
  $("#simpSvg").innerHTML = h;
  table($("#simpT"), ["state","group","workers","wage"], SP.map(r=>({state:r.state, group:r.group, workers:r.workers, wage:r.wage})).concat(agg.map(a=>({state:a.s, group:"all workers", workers:a.workers, wage:Math.round(a.wage)}))));
  $$("#simpT tbody tr").forEach((tr,i)=>tr.classList.toggle("hlrow", simpView==="agg" ? i>=4 : i<4)); }
$$("[data-simp]").forEach(b=>b.addEventListener("click",()=>{ simpView = b.dataset.simp; $$("[data-simp]").forEach(x=>x.setAttribute("aria-pressed", x===b)); simpDraw(); }));
$("#simpMix").addEventListener("click",()=>{ simpMix = !simpMix; $("#simpMix").setAttribute("aria-pressed", simpMix); simpDraw(); });
simpDraw();
$("#simpReal").innerHTML = `<div class="stat"><span>All 341 districts</span><b>r = ${W4.key.r.toFixed(2)}</b></div><div class="stat"><span>Between 21 state averages</span><b>r = ${W4.key.r_between.toFixed(2)}</b></div><div class="stat"><span>Within states (state means removed)</span><b>r = ${W4.key.r_within.toFixed(2)}</b></div><div class="stat good"><span>Verdict</span><b style="font-size:1rem">No reversal; weaker within states</b></div>`;

/* ---------------- station 5: chart chooser ---------------- */
const CHARTS = ["Histogram or box plot","Sorted bar chart","Scatter plot","Line chart","Stacked bar (or pie with 2–4 slices)","Table"];
const CHOOSE = [
  {q:"How is out-of-pocket spending per delivery spread across the 340 districts?", a:0, w:"One numeric variable: its distribution. A histogram (on a log scale here) or a box plot."},
  {q:"Which of the 21 states has the highest average stunting?", a:1, w:"Comparing one number across groups: bars sorted from high to low, axis from 0."},
  {q:"Is child anaemia higher where sanitation is lower?", a:2, w:"Two numeric variables across districts: a scatter plot (r = −0.51 in NFHS-5 Phase 1)."},
  {q:"Did the online retailer's monthly revenue rise before Christmas in 2010 and 2011?", a:3, w:"Change over time: a line chart of monthly revenue shows the November peaks."},
  {q:"What share of the retailer's clean revenue comes from the UK and from all other countries?", a:4, w:"Part of a whole with two parts: one stacked bar, or a pie with two slices."},
  {q:"The district officer needs the exact stunting, wasting and anaemia values for her 12 districts.", a:5, w:"Exact values for a few units: a table. A chart would make her read numbers off an axis."}];
const chooseAns = store.get("w04-choose", {});
function chooseDraw(){ $("#chooseQ").innerHTML = CHOOSE.map((c,i)=>`<div class="q-card"><div><b>${i+1}.</b> ${esc(c.q)}</div><div class="opts optgrid">${CHARTS.map((o,j)=>`<button class="opt ${chooseAns[i]===undefined?"":(j===c.a?"right":(j===chooseAns[i]?"wrong":""))}" data-q="${i}" data-j="${j}">${esc(o)}</button>`).join("")}</div><div class="why">${chooseAns[i]===undefined?"":(chooseAns[i]===c.a?"Correct. ":"Not quite. ")+esc(c.w)}</div></div>`).join("");
  $$("#chooseQ .opt").forEach(b=>b.addEventListener("click",()=>{ const i = +b.dataset.q; if (chooseAns[i]!==undefined) return; chooseAns[i] = +b.dataset.j; store.set("w04-choose", chooseAns); chooseDraw(); }));
  const n = Object.keys(chooseAns).length, s = CHOOSE.filter((c,i)=>chooseAns[i]===c.a).length;
  $("#chooseScore").className = n===CHOOSE.length ? (s>=5?"msg good":"msg bad") : "msg info"; $("#chooseScore").textContent = n===CHOOSE.length ? `${s} of ${CHOOSE.length} correct.` : `${n} of ${CHOOSE.length} answered.`; }
chooseDraw();

/* ---------------- station 6: misleading charts ---------------- */
let mis = "trunc", truncBase = 20, dualMax = null, dualIndex = false, pieMode = "3d";
const TR = W4.trunc, MO = W4.monthly, CO = W4.countries;
function misDraw(){ const svg = $("#misSvg"); let h = "";
  if (mis === "trunc"){ $("#misTitle").textContent = "Mean stunting in four states (%) · real NFHS-5";
    const st = Object.keys(TR.states), Y = v => 240 - (v-truncBase)/(46-truncBase)*210;
    h += `<line x1="70" x2="690" y1="240" y2="240" stroke="${INK2}"/>`; niceTicks(truncBase, 46, 5).forEach(t=>{ h += `<text x="62" y="${Y(t)+4}" text-anchor="end">${t}</text><line x1="70" x2="690" y1="${Y(t)}" y2="${Y(t)}" stroke="#e3e8ec"/>`; });
    st.forEach((s,i)=>{ const v = TR.states[s], x = 110 + i*145; h += `<rect class="mvbar" x="${x}" y="${Y(v)}" width="90" height="${240-Y(v)}" fill="${s==="Bihar"?RED:s==="Kerala"?BLUE:GREY}"/><text x="${x+45}" y="${Y(v)-6}" text-anchor="middle">${v}</text><text x="${x+45}" y="258" text-anchor="middle">${s}</text>`; });
    const drawn = (TR.states.Bihar-truncBase)/(TR.states.Kerala-truncBase), real = TR.states.Bihar/TR.states.Kerala;
    $("#misMsg").className = truncBase>0 ? "msg bad" : "msg good";
    $("#misMsg").innerHTML = truncBase>0 ? `The axis starts at <b>${truncBase}</b>. Bihar's bar is drawn <b>${drawn.toFixed(1)} times</b> as long as Kerala's, but the real ratio is <b>${real.toFixed(2)}</b>.` : `Fixed: the axis starts at 0, so bar lengths are proportional to the values. Bihar is ${real.toFixed(2)} times Kerala: serious, but not ${((TR.states.Bihar-TR.base)/(TR.states.Kerala-TR.base)).toFixed(1)} times.`; }
  if (mis === "dual"){ $("#misTitle").textContent = "Online Retail II, clean data: monthly revenue and active customers · real";
    const n = MO.month.length, X = i => 70 + i*(600/(n-1)), rmax = Math.max(...MO.rev)*1.05, cm = Math.max(...MO.cust);
    if (dualMax === null) dualMax = Math.round(cm*2.2);
    h += `<line x1="70" x2="670" y1="240" y2="240" stroke="${INK2}"/>`;
    if (!dualIndex){ const Y1 = v => 240 - v/rmax*210, Y2 = v => 240 - v/dualMax*210;
      niceTicks(0, rmax, 5).forEach(t=>{ h += `<text x="62" y="${Y1(t)+4}" text-anchor="end" fill="${BLUE}">${fmt0(t)}</text>`; });
      niceTicks(0, dualMax, 5).forEach(t=>{ h += `<text x="678" y="${Y2(t)+4}" fill="${RED}">${fmt0(t)}</text>`; });
      h += `<path class="draw" d="${MO.rev.map((v,i)=>`${i?"L":"M"}${X(i)},${Y1(v).toFixed(1)}`).join("")}" fill="none" stroke="${BLUE}" stroke-width="2.5"/>`;
      h += `<path class="draw" d="${MO.cust.map((v,i)=>`${i?"L":"M"}${X(i)},${Y2(v).toFixed(1)}`).join("")}" fill="none" stroke="${RED}" stroke-width="2.5"/>`;
      h += `<text x="70" y="18" fill="${BLUE}">left: revenue (GBP thousand)</text><text x="670" y="18" text-anchor="end" fill="${RED}">right: customers who bought that month</text>`;
      $("#misMsg").className = "msg bad"; $("#misMsg").innerHTML = "Move the slider: the right axis alone decides whether the red line sits above, below or on top of the blue one. Any 'crossing' is the author's choice, not a fact. Press <b>Index both to 100</b>."; }
    else { const r0 = MO.rev[0], c0 = MO.cust[0], ri = MO.rev.map(v=>100*v/r0), ci = MO.cust.map(v=>100*v/c0), mx = Math.max(...ri, ...ci)*1.05, Y = v => 240 - v/mx*210;
      niceTicks(0, mx, 5).forEach(t=>{ h += `<text x="62" y="${Y(t)+4}" text-anchor="end">${t}</text><line x1="70" x2="670" y1="${Y(t)}" y2="${Y(t)}" stroke="#e3e8ec"/>`; });
      h += `<path class="draw" d="${ri.map((v,i)=>`${i?"L":"M"}${X(i)},${Y(v).toFixed(1)}`).join("")}" fill="none" stroke="${BLUE}" stroke-width="2.5"/><path class="draw" d="${ci.map((v,i)=>`${i?"L":"M"}${X(i)},${Y(v).toFixed(1)}`).join("")}" fill="none" stroke="${RED}" stroke-width="2.5"/>`;
      h += `<text x="70" y="18">both series indexed: ${esc(MO.month[0])} = 100 · <tspan fill="${BLUE}">revenue</tspan> · <tspan fill="${RED}">customers</tspan></text>`;
      $("#misMsg").className = "msg good"; $("#misMsg").innerHTML = "Fixed: one axis, both series as an index (first month = 100). Now the comparison is honest: both rise towards each November; revenue swings more than the number of customers."; }
    [0, 6, 12, 18, 24].filter(i=>i<n).forEach(i=>{ h += `<text x="${X(i)}" y="258" text-anchor="middle">${esc(MO.month[i])}</text>`; }); }
  if (mis === "pie"){ $("#misTitle").textContent = "Online Retail II, clean sales outside the UK: share of revenue by country · real";
    const tot = CO.reduce((s,c)=>s+c.v,0), cols = ["#2747a8","#6f8fd8","#a86400","#0d7568","#b42318","#9aa6b2"];
    if (pieMode === "bar"){ CO.slice().sort((a,b)=>b.v-a.v).forEach((c,i)=>{ const w = c.v/tot*100*9; h += `<text x="170" y="${40+i*36}" text-anchor="end">${esc(c.k)}</text><rect class="growx" x="178" y="${26+i*36}" width="${w}" height="22" fill="${i===0?BLUE:GREY}"/><text x="${184+w}" y="${42+i*36}">${(100*c.v/tot).toFixed(1)}%</text>`; });
      $("#misMsg").className = "msg good"; $("#misMsg").innerHTML = "Fixed: a sorted bar chart. Lengths on one axis are easy to compare, and the labels give the exact shares."; }
    else { const cx = 300, cy = 120, rx = 210, ry = pieMode==="3d" ? 80 : 110, depth = pieMode==="3d" ? 34 : 0, start = -0.35*Math.PI; let a0 = start; const sl = [];
      CO.forEach((c,i)=>{ const a1 = a0 + 2*Math.PI*c.v/tot; sl.push({c, a0, a1, col: cols[i]}); a0 = a1; });
      const P = (a, dy=0) => [(cx + rx*Math.cos(a)).toFixed(1), (cy + ry*Math.sin(a) + dy).toFixed(1)];
      if (depth) sl.forEach(s=>{   // side wall: only the part of each slice that faces the viewer (angles 0 to pi)
        [[s.a0,s.a1],[s.a0-2*Math.PI,s.a1-2*Math.PI],[s.a0+2*Math.PI,s.a1+2*Math.PI]].forEach(([a,b])=>{ const l = Math.max(a,0), u = Math.min(b,Math.PI); if (u>l){ let d = `M${P(l).join(",")}`; for (let t=0;t<=20;t++){ d += `L${P(l+(u-l)*t/20).join(",")}`; } for (let t=20;t>=0;t--){ d += `L${P(l+(u-l)*t/20, depth).join(",")}`; } h += `<path d="${d}Z" fill="${s.col}" style="filter:brightness(.7)"/>`; } }); });
      sl.forEach(s=>{ let d = `M${cx},${cy}L${P(s.a0).join(",")}`; for (let t=1;t<=30;t++) d += `L${P(s.a0+(s.a1-s.a0)*t/30).join(",")}`; h += `<path class="slice" d="${d}Z" fill="${s.col}" stroke="#fff"/>`;
        const am = (s.a0+s.a1)/2, lx = cx + (rx+30)*Math.cos(am), ly = cy + (ry+22)*Math.sin(am) + (Math.sin(am)>0?depth:0); h += `<text x="${lx.toFixed(0)}" y="${ly.toFixed(0)}" text-anchor="${Math.cos(am)>0?"start":"end"}">${esc(s.c.k)}</text>`; });
      $("#misMsg").className = pieMode==="3d" ? "msg bad" : "msg info";
      $("#misMsg").innerHTML = pieMode==="3d" ? "Which country is second largest? The tilt squashes the slices at the back and the side wall adds area to the slices at the front. Try <b>Flat pie</b>, then <b>Sorted bar</b>." : "Flat is better, but the eye still compares angles badly: are the middle slices equal? Try <b>Sorted bar</b>."; } }
  svg.innerHTML = h; }
function misCtl(){ const c = $("#misCtl");
  if (mis === "trunc"){ c.innerHTML = `<label class="f">axis starts at <output id="tbO">${truncBase}</output><input type="range" id="tbR" min="0" max="23" step="1" value="${truncBase}"></label><button class="btn primary" id="tb0">Start the axis at 0</button>`;
    $("#tbR").addEventListener("input",()=>{ truncBase = +$("#tbR").value; $("#tbO").textContent = truncBase; misDraw(); });
    $("#tb0").addEventListener("click",()=>{ truncBase = 0; $("#tbR").value = 0; $("#tbO").textContent = 0; misDraw(); }); }
  if (mis === "dual"){ const cm = Math.max(...MO.cust); if (dualMax === null) dualMax = Math.round(cm*2.2);
    c.innerHTML = `<label class="f">right-axis maximum <output id="dmO">${dualMax}</output><input type="range" id="dmR" min="${Math.round(cm*1.02)}" max="${Math.round(cm*4)}" step="10" value="${dualMax}"></label><button class="btn ${dualIndex?"":"primary"}" id="dmI" aria-pressed="${dualIndex}">Index both to 100</button>`;
    $("#dmR").addEventListener("input",()=>{ dualMax = +$("#dmR").value; $("#dmO").textContent = dualMax; dualIndex = false; $("#dmI").setAttribute("aria-pressed", false); misDraw(); });
    $("#dmI").addEventListener("click",()=>{ dualIndex = !dualIndex; $("#dmI").setAttribute("aria-pressed", dualIndex); misDraw(); }); }
  if (mis === "pie"){ c.innerHTML = ["3d","flat","bar"].map(m=>`<button class="btn" data-pm="${m}" aria-pressed="${pieMode===m}">${{"3d":"3-D pie","flat":"Flat pie","bar":"Sorted bar"}[m]}</button>`).join("");
    $$("[data-pm]").forEach(b=>b.addEventListener("click",()=>{ pieMode = b.dataset.pm; $$("[data-pm]").forEach(x=>x.setAttribute("aria-pressed", x===b)); misDraw(); })); } }
$$("[data-mis]").forEach(b=>b.addEventListener("click",()=>{ mis = b.dataset.mis; $$("[data-mis]").forEach(x=>x.setAttribute("aria-pressed", x===b)); misCtl(); misDraw(); }));
misCtl(); misDraw();

/* ---------------- station 7: dashboard layout builder ---------------- */
const SLOTS = [{k:"K", name:"top strip"}, {k:"L", name:"left column"}, {k:"M1", name:"middle, top"}, {k:"M2", name:"middle, bottom"}, {k:"R", name:"right column"}];
const COMPS = [{k:"kpi", t:"KPI tiles (4 numbers)", good:true}, {k:"bar", t:"State bar chart, sorted", good:true}, {k:"scatter", t:"Scatter + regression line", good:true},
  {k:"hist", t:"Distribution (histogram)", good:true}, {k:"table", t:"Ranked table: top 10 districts", good:true}, {k:"pie3d", t:"3-D pie of 21 states", good:false},
  {k:"cloud", t:"Word cloud of district names", good:false}, {k:"gauge", t:"Speedometer gauge", good:false}, {k:"rainbow", t:"Line chart, 21 colours", good:false}];
let db = store.get("w04-dash", {slots:{}, title:"", colour:false}), dbSel = null;
const PAL = ["#2747a8","#a86400","#0d7568","#b42318","#7a3fb0","#c2185b","#00838f","#558b2f"];
function icon(k){ const hl = db.colour, c = i => hl ? (i===0?BLUE:GREY) : PAL[i%PAL.length]; let s = "";
  if (k==="kpi") s = [0,1,2,3].map(i=>`<rect x="${4+i*49}" y="6" width="44" height="30" rx="3" fill="#eef2fc"/><text x="${10+i*49}" y="27" style="font-size:13px;font-weight:700;fill:${i===2?RED:BLUE}">${["341","33.8","80","−.55"][i]}</text>`).join("");
  if (k==="bar") s = [0,1,2,3,4,5].map(i=>`<rect x="6" y="${4+i*7}" width="${90-i*12}" height="5" fill="${c(i<2?0:i)}"/>`).join("");
  if (k==="scatter") s = Array.from({length:22},(_,i)=>`<circle cx="${8+i*8}" cy="${8+((i*13)%14)+i*.9}" r="2" fill="${hl?BLUE:PAL[i%8]}"/>`).join("") + `<line x1="6" y1="8" x2="180" y2="34" stroke="${RED}" stroke-width="1.5"/>`;
  if (k==="hist") s = [3,6,10,14,12,8,5,3,2,1].map((v,i)=>`<rect x="${6+i*17}" y="${40-v*2.6}" width="15" height="${v*2.6}" fill="${hl?GREY:PAL[i%8]}"/>`).join("");
  if (k==="table") s = [0,1,2,3,4].map(i=>`<rect x="6" y="${4+i*7}" width="170" height="6" fill="${i===0?"#d9dee3":"#f3f5f7"}"/>`).join("");
  if (k==="pie3d") s = `<ellipse cx="60" cy="24" rx="44" ry="14" fill="${PAL[0]}"/><path d="M60,24L104,24A44,14 0 0,1 60,38Z" fill="${PAL[1]}"/><path d="M60,24L60,38A44,14 0 0,1 18,28Z" fill="${PAL[2]}"/>`;
  if (k==="cloud") s = `<text x="8" y="20" style="font-size:15px;fill:${PAL[3]}">Patna</text><text x="70" y="30" style="font-size:10px;fill:${PAL[0]}">Dahod</text><text x="120" y="18" style="font-size:12px;fill:${PAL[2]}">Yadgir</text>`;
  if (k==="gauge") s = `<path d="M30,38A40,40 0 0,1 110,38" fill="none" stroke="${PAL[2]}" stroke-width="8"/><line x1="70" y1="38" x2="92" y2="16" stroke="${RED}" stroke-width="2"/>`;
  if (k==="rainbow") s = [0,1,2,3,4,5,6].map(i=>`<polyline points="6,${10+i*4} 60,${20+((i*7)%12)} 120,${8+((i*5)%20)} 180,${14+i*3}" fill="none" stroke="${PAL[i]}" stroke-width="1.5"/>`).join("");
  return `<svg viewBox="0 0 190 44" class="mini">${s}</svg>`; }
function dbDraw(){ $("#dboard").innerHTML = SLOTS.map(s=>{ const ck = db.slots[s.k], c = COMPS.find(x=>x.k===ck);
    return `<button class="slot slot-${s.k} ${dbSel===s.k?"sel":""} ${c?"filled":""} ${c&&!c.good?"junk":""}" data-slot="${s.k}"><span class="sl">${esc(s.name)}</span>${c ? icon(c.k) + `<span class="ct">${esc(c.t)}</span>` : '<span class="ct note">empty: click, then pick a component</span>'}</button>`; }).join("");
  $$("#dboard .slot").forEach(b=>b.addEventListener("click",()=>{ dbSel = dbSel===b.dataset.slot ? null : b.dataset.slot; dbDraw(); }));
  $("#dbPool").innerHTML = COMPS.map(c=>`<button class="lc comp ${Object.values(db.slots).includes(c.k)?"used":""}" data-c="${c.k}">${esc(c.t)}</button>`).join("");
  $$("#dbPool .comp").forEach(b=>b.addEventListener("click",()=>{ const slot = dbSel || (SLOTS.find(s=>!db.slots[s.k])||{}).k; if (!slot) return;
    db.slots[slot] = b.dataset.c; dbSel = null; store.set("w04-dash", db); dbDraw(); }));
  $("#dbColour").textContent = db.colour ? "Colour: one highlight, rest grey" : "Colour: every category its own colour"; $("#dbColour").setAttribute("aria-pressed", db.colour);
  const used = Object.values(db.slots), checks = [
    [db.title.trim().length >= 12, "The title states the decision (one dashboard, one decision)"],
    [db.slots.K === "kpi", "KPI tiles sit in the top strip, read first"],
    [SLOTS.every(s=>db.slots[s.k]), "Every slot is used: 4–6 elements, no empty space"],
    [used.length>0 && used.every(k=>COMPS.find(c=>c.k===k).good), "No chart junk: no 3-D pie, word cloud, gauge or rainbow lines"],
    [used.length>0 && new Set(used).size === used.length, "Each component appears once"],
    [db.colour, "Colour for meaning: one highlight colour, the rest grey"]];
  $("#dbChecks").innerHTML = checks.map(([ok,t])=>`<li class="${ok?"pass":"fail"}"><span class="ic">${ok?"✓":"✗"}</span>${esc(t)}</li>`).join("") +
    `<li class="${checks.every(c=>c[0])?"pass":""}"><span class="ic">${checks.filter(c=>c[0]).length}</span>of 6 rules met${checks.every(c=>c[0])?": ready to show the decision maker":""}</li>`; }
$("#dbTitle").value = db.title; $("#dbTitle").addEventListener("input",()=>{ db.title = $("#dbTitle").value; store.set("w04-dash", db); dbDraw(); });
$("#dbColour").addEventListener("click",()=>{ db.colour = !db.colour; store.set("w04-dash", db); dbDraw(); });
$("#dbModel").addEventListener("click",()=>{ db = {slots:{K:"kpi", L:"bar", M1:"scatter", M2:"hist", R:"table"}, title:"Where should a nutrition drive start?", colour:true}; $("#dbTitle").value = db.title; store.set("w04-dash", db); dbDraw(); });
$("#dbClear").addEventListener("click",()=>{ db = {slots:{}, title:"", colour:false}; $("#dbTitle").value = ""; store.set("w04-dash", db); dbDraw(); });
dbDraw();

/* ---------------- station 8: storytelling ---------------- */
const B40 = W4.by40; // [[state, n], ...] sorted
const TITLES = [
  {t:"Districts with 40% or more stunting, by state, NFHS-5 Phase 1", kind:"describe"},
  {t:`${B40[0][1]} of the ${W4.key.n40} worst-off districts are in ${B40[0][0]}: start the nutrition drive there`, kind:"sowhat"},
  {t:`${B40[0][0]}'s low schooling causes its child-stunting crisis`, kind:"cause"}];
const AUD = {minister:"For a minister, lead with the decision and its scale: how many districts, where, and what the drive would cost. Add the caution that these are Phase 1 survey estimates.",
  collector:"For a district collector, the story is her district's position: is it among the 80, and what is the gap to the state median? Show her district highlighted in the ranked table.",
  public:"For a newspaper reader, plain words and one number: 'in 80 of 341 districts surveyed, at least two in five young children are too short for their age'. Say which states were not surveyed."};
let aud = "minister", titlePick = null;
function storyDraw(){ const hl = titlePick === 1, tt = titlePick===null ? "(choose a title)" : TITLES[titlePick].t;
  const cut = tt.length > 52 ? tt.lastIndexOf(" ", 52) : tt.length;   // wrap the title onto two lines
  let h = `<text x="10" y="14" style="font-weight:600;fill:#13202a">${esc(tt.slice(0,cut))}</text><text x="10" y="28" style="font-weight:600;fill:#13202a">${esc(tt.slice(cut).trim())}</text>`;
  const mx = B40[0][1]; B40.slice(0,9).forEach(([s,n],i)=>{ const w = n/mx*250; h += `<text x="140" y="${50+i*26}" text-anchor="end">${esc(s)}</text><rect class="growx" style="animation-delay:${i*50}ms" x="146" y="${38+i*26}" width="${w}" height="17" fill="${hl ? (i===0?BLUE:GREY) : PAL[i%PAL.length]}"/><text x="${152+w}" y="${51+i*26}">${n}</text>`; });
  h += `<text x="146" y="292">districts with 40%+ of under-5s stunted</text>`;
  $("#storySvg").innerHTML = h;
  $("#storyOpts").innerHTML = TITLES.map((t,i)=>`<button class="opt ${titlePick===i?(t.kind==="sowhat"?"right":"wrong"):""}" data-ti="${i}">${esc(t.t)}</button>`).join("");
  $$("[data-ti]").forEach(b=>b.addEventListener("click",()=>{ titlePick = +b.dataset.ti; storyDraw(); }));
  const fb = titlePick===null ? "Choose a title." : TITLES[titlePick].kind==="describe" ? "Accurate but it only describes the chart: the reader must find the point alone." :
    TITLES[titlePick].kind==="cause" ? "Overclaims: the data show an association between district averages, not a cause, and the chart is not even about schooling." :
    "States the so-what and the action. The chart now uses colour for meaning: the one state that matters in blue, the rest grey.";
  $("#storyMsg").className = titlePick===null ? "msg info" : TITLES[titlePick].kind==="sowhat" ? "msg good" : "msg bad";
  $("#storyMsg").innerHTML = esc(fb) + `<br><b>Audience:</b> ${esc(AUD[aud])}`; }
$$("[data-aud]").forEach(b=>b.addEventListener("click",()=>{ aud = b.dataset.aud; $$("[data-aud]").forEach(x=>x.setAttribute("aria-pressed", x===b)); storyDraw(); }));
storyDraw();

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
  {q:"A variable has mean Rs 4,214 and median Rs 3,671. Its distribution is most likely…", o:["Symmetric","Right-skewed (long tail of high values)","Left-skewed","Uniform"], a:1, w:"A few very high values pull the mean above the median: a long right tail."},
  {q:"Across districts, r = −0.55 between women's schooling and stunting. Which sentence is correct?", o:["Schooling women causes less stunting","Districts with more schooled women tend to have less stunting","Every district with high schooling has low stunting","The correlation proves sanitation does not matter"], a:1, w:"r describes an association across districts; it says nothing about cause, and not every district follows the line."},
  {q:"State A pays more than State B in every education group but less overall. This is…", o:["A data error","Simpson's paradox: B has more graduates","Proof that State B is fairer","A truncated axis"], a:1, w:"Different worker mixes make the totals reverse: Simpson's paradox."},
  {q:"A bar chart's y-axis starts at 20 instead of 0. What goes wrong?", o:["Nothing","Bar lengths no longer match the values, so differences look bigger","The labels become wrong","Only line charts are affected"], a:1, w:"Bars encode length from the axis; starting at 20 exaggerates differences."},
  {q:"Which is the best first element on a dashboard for one decision?", o:["A 3-D pie of all categories","A few KPI tiles with labels and units","A word cloud","A table of every row"], a:1, w:"KPI tiles at the top give the numbers the decision maker needs first."}];
const ex = quiz($("#exitQ"), EXIT, "w04-exit", ans=>{ const n = ans.filter(a=>a!==null).length;
  if (n === EXIT.length){ const s = mark($("#exitQ"), EXIT, ans); store.set("w04-exit", {a:ans, locked:true});
    $("#exitScore").className = s>=4 ? "msg good" : "msg bad"; $("#exitScore").textContent = `${s} of 5 correct.` + (s>=4 ? " Ready for Tuesday's lab." : " Revisit Stations 3, 4 and 6 before the lab."); }
  else $("#exitScore").textContent = `${n} of 5 answered.`; });
if (ex.saved.locked){ const s = mark($("#exitQ"), EXIT, ex.answers); $("#exitScore").className = s>=4 ? "msg good" : "msg bad"; $("#exitScore").textContent = `${s} of 5 correct.`; }

/* ---------------- Tuesday: copy buttons, scatter explorer, Calc steps ---------------- */
$$("button.copy").forEach(b=>b.addEventListener("click",()=>{ const pre = b.closest(".step-card").querySelector("pre.code"); const txt = pre.textContent;
  const done = () => { b.textContent = "Copied"; setTimeout(()=>{ b.textContent = "Copy code"; }, 1500); };
  try { navigator.clipboard.writeText(txt).then(done, ()=>{ const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = "Press Ctrl+C"; }); }
  catch(e){ b.textContent = "Select and copy by hand"; } }));
$$("#tueDone input").forEach(cb=>{ cb.checked = !!store.get("w04-"+cb.id, false); cb.addEventListener("change",()=>store.set("w04-"+cb.id, cb.checked)); });
["scX","scY"].forEach((id,k)=>{ $("#"+id).innerHTML = NF.cols.map(c=>`<option value="${c}">${esc(NF.label[c])}</option>`).join(""); $("#"+id).value = k ? "stunted_pct" : "women_school10_pct"; });
let scLine = true;
(function(){ let h = '<g id="scAxis"></g>'; for (let i=0;i<N;i++) h += `<circle class="sc" data-i="${i}" cx="60" cy="280" r="3.2" fill="${BLUE}" fill-opacity=".5"><title>${esc(NF.district[i])}, ${esc(NF.state[i])}</title></circle>`;
  $("#scSvg").innerHTML = h + `<line id="scL" x1="0" y1="0" x2="0" y2="0" stroke="${RED}" stroke-width="2.5"/>`; })();
function scDraw(){ const cx = $("#scX").value, cy = $("#scY").value, xs = NF.v[cx], ys = NF.v[cy];
  const ok = xs.map((v,i)=>v!==null && ys[i]!==null), x = xs.filter((v,i)=>ok[i]), y = ys.filter((v,i)=>ok[i]);
  const xl = Math.min(...x), xh = Math.max(...x), yl = Math.min(...y), yh = Math.max(...y), px = (xh-xl)*.04, py = (yh-yl)*.06;
  const X = v => 60 + (v-xl+px)/(xh-xl+2*px)*640, Y = v => 280 - (v-yl+py)/(yh-yl+2*py)*260;
  let ax = `<line x1="60" x2="700" y1="280" y2="280" stroke="${INK2}"/><line x1="60" x2="60" y1="14" y2="280" stroke="${INK2}"/>`;
  niceTicks(xl, xh, 6).forEach(t=>{ ax += `<text x="${X(t)}" y="296" text-anchor="middle">${t.toLocaleString("en-GB")}</text>`; });
  niceTicks(yl, yh, 5).forEach(t=>{ ax += `<text x="54" y="${Y(t)+4}" text-anchor="end">${t.toLocaleString("en-GB")}</text><line x1="60" x2="700" y1="${Y(t)}" y2="${Y(t)}" stroke="#eef1f4"/>`; });
  ax += `<text x="700" y="314" text-anchor="end">${esc(NF.label[cx])}</text><text x="64" y="12">${esc(NF.label[cy])}</text>`; $("#scAxis").innerHTML = ax;
  $$("#scSvg circle.sc").forEach((c,i)=>{ if (!ok[i]){ c.style.opacity = 0; return; } c.style.opacity = 1; c.setAttribute("cx", X(xs[i]).toFixed(1)); c.setAttribute("cy", Y(ys[i]).toFixed(1)); });
  const f = ols(x, y), r = corr(x, y), L = $("#scL");
  L.setAttribute("x1", X(xl)); L.setAttribute("y1", Y(f.a+f.b*xl)); L.setAttribute("x2", X(xh)); L.setAttribute("y2", Y(f.a+f.b*xh)); L.style.opacity = scLine && cx!==cy ? 1 : 0;
  const s = Math.abs(r) >= .5 ? "a moderate to strong" : Math.abs(r) >= .3 ? "a moderate" : Math.abs(r) >= .1 ? "a weak" : "almost no";
  $("#scMsg").innerHTML = cx===cy ? "Choose two different indicators." : `${x.length} districts · r = <b>${r.toFixed(2)}</b>, ${s} ${r<0?"negative":"positive"} association · slope ${f.b.toFixed(3)} (y units per x unit). Read it as "districts with higher x tend to have ${r<0?"lower":"higher"} y", <b>not</b> as a cause: income, state and services differ too.`; }
$("#scX").addEventListener("change", scDraw); $("#scY").addEventListener("change", scDraw);
$("#scLine").addEventListener("click",()=>{ scLine = !scLine; $("#scLine").setAttribute("aria-pressed", scLine); scDraw(); });
scDraw();
$("#calcSteps").innerHTML = W4.calc.map(s=>`<li>${s}</li>`).join("");
$("#stCode").textContent = W4.streamlit;

/* ---------------- Wednesday: CRISP-DM, tracks, worked example ---------------- */
$("#crisp").innerHTML = ["Business understanding","Data understanding","Data preparation","Modelling","Evaluation","Deployment"].map((p,i)=>`<span class="${i===2?"on":i<2?"done":""}">${i+1} ${p}</span>`).join("<i>→</i>");
$("#trackCards").innerHTML = W4.tracks.map(t=>`<button class="trackcard" data-t="${t.k}" aria-pressed="false"><span class="tl">${t.k}</span><b>${esc(t.name)}</b><span>${esc(t.data)}</span></button>`).join("");
$$(".trackcard").forEach(b=>b.addEventListener("click",()=>{ const t = W4.tracks.find(x=>x.k===b.dataset.t); $$(".trackcard").forEach(x=>x.setAttribute("aria-pressed", x===b));
  $("#trackDetail").innerHTML = `<div class="msg info" style="margin-bottom:8px"><b>Track ${t.k}, ${esc(t.name)}.</b> ${esc(t.note)}</div>`; const tw = document.createElement("div"); tw.className = "tbl-wrap"; $("#trackDetail").appendChild(tw);
  table(tw, ["problem","count in this week's run","typical rule"], t.problems.map(p=>({"problem":p[0], "count in this week's run":p[1], "typical rule":p[2]})));
  tw.querySelectorAll("td").forEach(td=>{ td.style.whiteSpace = "normal"; }); }));
const WF = W4.log, WFR = W4.key.b_raw;
function wfDraw(upto){ const bars = [{l:"raw", v:WFR}].concat(WF.map(s=>({l:"step "+s.step, v:s.rows_after}))), Y = v => 220 - v/(WFR*1.08)*200; let h = `<line x1="50" x2="700" y1="220" y2="220" stroke="${INK2}"/>`;
  bars.forEach((b,i)=>{ const x = 60 + i*92, on = i <= upto, v = on ? b.v : (i? bars[i-1].v : b.v), cust = i === bars.length-1;
    h += `<rect class="mvbar" x="${x}" y="${Y(on?b.v:WFR)}" width="70" height="${220-Y(on?b.v:WFR)}" fill="${!on?"#eef1f4":i===0?GREY:cust?"#0d7568":BLUE}"/>`;
    if (on) h += `<text x="${x+35}" y="${Y(b.v)-6}" text-anchor="middle">${(b.v/1000).toFixed(0)}k</text>`;
    h += `<text x="${x+35}" y="238" text-anchor="middle">${b.l}</text>`; });
  h += `<text x="60" y="256">blue: clean sales file · green: customer file (step 9)</text>`; $("#wfSvg").innerHTML = h; }
let wfBusy = false;
$("#wfPlay").addEventListener("click", async ()=>{ if (wfBusy) return; wfBusy = true; wfDraw(0); $("#wfRows").textContent = fmt0(WFR); $("#wfMsg").className = "msg info"; await wait(700);
  for (let i=0;i<WF.length;i++){ const s = WF[i]; wfDraw(i+1); $("#wfRows").textContent = fmt0(s.rows_after);
    $$("#wfLog tbody tr").forEach((tr,j)=>tr.classList.toggle("hlrow", j===i));
    $("#wfMsg").innerHTML = `<b>Step ${s.step}:</b> ${esc(s.problem)}. ${esc(s.action)}: <b>${fmt0(s.rows_removed)}</b> lines, worth GBP ${fmt0(s.value_removed_gbp)}.`; await wait(2300); }
  $$("#wfLog tbody tr").forEach(tr=>tr.classList.remove("hlrow")); $("#wfMsg").className = "msg good";
  $("#wfMsg").innerHTML = `Done: ${fmt0(W4.key.b_sales)} clean sales lines (GBP ${W4.key.b_rev_sales} million) and ${fmt0(W4.key.b_cust_lines)} lines from ${fmt0(W4.key.b_customers)} customers. Every row and every pound reconciles with the raw file.`; wfBusy = false; });
wfDraw(0); $("#wfRows").textContent = fmt0(WFR);
table($("#wfLog"), ["step","rows before","rows removed","rows after","GBP removed"], WF.map(s=>({step:s.step, "rows before":s.rows_before, "rows removed":s.rows_removed, "rows after":s.rows_after, "GBP removed":s.value_removed_gbp})));
table($("#wfBA"), W4.ba.cols, W4.ba.rows);

/* ---------------- Wednesday: cleaning-log editor ---------------- */
const LC = ["step","cols","problem","rule","before","removed","after","reason"];
const LOG0 = [{step:"4", cols:"all", problem:"exact duplicate lines; sheets overlap 1–9 Dec 2010", rule:"drop_duplicates on all 8 columns", before:"1067371", removed:"34335", after:"1033036", reason:"1,088 invoices appear in both sheets"}];
let lg = store.get("w04-log", LOG0);
const num = v => { const x = +String(v||"").replace(/,/g,""); return String(v||"").trim()==="" || isNaN(x) ? null : x; };
function logCheck(i){ const r = lg[i], b = num(r.before), m = num(r.removed), a = num(r.after); if (b===null || m===null || a===null) return ["", "fill the counts"];
  if (b - m !== a) return ["bad", `${fmt0(b)} − ${fmt0(m)} ≠ ${fmt0(a)}`];
  if (i>0 && num(lg[i-1].after)!==null && num(lg[i-1].after) !== b) return ["bad", "rows before ≠ previous rows after"];
  return ["good", "reconciles"]; }
function logDraw(){ $("#logTable tbody").innerHTML = lg.map((r,i)=>{ const [c,t] = logCheck(i); return "<tr>" + LC.map(k=>`<td><input type="text" data-r="${i}" data-c="${k}" value="${esc(r[k]||"")}" aria-label="${k}, row ${i+1}"></td>`).join("") + `<td class="chk ${c}">${esc(t)}</td><td><button class="btn small" data-del="${i}" aria-label="Delete row ${i+1}">×</button></td></tr>`; }).join("");
  $$("#logTable input").forEach(inp=>inp.addEventListener("change",()=>{ lg[+inp.dataset.r][inp.dataset.c] = inp.value; store.set("w04-log", lg); logDraw(); }));
  $$("#logTable [data-del]").forEach(b=>b.addEventListener("click",()=>{ lg.splice(+b.dataset.del,1); store.set("w04-log", lg); logDraw(); }));
  const bad = lg.filter((_,i)=>logCheck(i)[0]==="bad").length; $("#logNote").textContent = `${lg.length} step(s) logged · ${bad ? bad+" do not reconcile" : "all counts reconcile"}.`; }
$("#logAdd").addEventListener("click",()=>{ const prev = lg.length ? lg[lg.length-1] : null; lg.push({step: String(lg.length ? (+prev.step||lg.length)+1 : 1), before: prev ? (prev.after||"") : ""}); store.set("w04-log", lg); logDraw(); const ins = $$("#logTable tbody tr:last-child input"); if (ins[1]) ins[1].focus(); });
$("#logDl").addEventListener("click",()=>{ const q = v => `"${String(v||"").replace(/"/g,'""')}"`; const head = ["step","columns","problem_found","rule_applied","rows_before","rows_removed","rows_after","evidence_and_reason"];
  const csv = head.join(",") + "\n" + lg.map(r=>LC.map(c=>q(r[c])).join(",")).join("\n") + "\n";
  $("#logNote").textContent = download("cleaning_log.csv", csv, "text/csv") ? "Downloaded cleaning_log.csv." : "Download blocked."; });
logDraw();
const P2C = W4.p2checks; const p2 = store.get("w04-p2", {});
$("#p2Checks").innerHTML = P2C.map((t,i)=>`<li><input type="checkbox" id="p2-${i}"> <label for="p2-${i}">${esc(t)}</label></li>`).join("");
function p2Msg(){ const n = P2C.filter((_,i)=>p2[i]).length; $("#p2Msg").className = n===P2C.length ? "msg good" : "msg info"; $("#p2Msg").textContent = `${n} of ${P2C.length} checks done.` + (n===P2C.length ? " Ready to commit." : ""); }
$$("#p2Checks input").forEach((cb,i)=>{ cb.checked = !!p2[i]; cb.addEventListener("change",()=>{ p2[i] = cb.checked; store.set("w04-p2", p2); p2Msg(); }); });
p2Msg();
table($("#p2Rubric"), W4.rubric.cols, W4.rubric.rows);
$$("#p2Rubric td").forEach(td=>{ td.style.whiteSpace = "normal"; });

/* ---------------- Teach mode, reveal, keyboard, materials ---------------- */
let setPoints = function(block, n){ const lis = block.querySelectorAll(".points li"); block.dataset.shown = n;
  lis.forEach((li,i)=>li.classList.toggle("pending", i >= n));
  const b = block.querySelector(".nextpt"); if (b) b.textContent = n >= lis.length ? "All points shown" : `Next point (${n} of ${lis.length})`; };
const _setPoints = setPoints;
setPoints = function(block, n){ const before = +block.dataset.shown || 0; _setPoints(block, n);
  if (n > before && n < 99){ const li = block.querySelectorAll(".points li")[n-1]; if (li){ li.classList.remove("fresh-pt"); void li.offsetWidth; li.classList.add("fresh-pt"); } } };
function teachOn(on){ document.body.classList.toggle("teaching", on); $("#teachBtn").setAttribute("aria-pressed", on); store.set("w04-teach", on);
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
teachOn(!!store.get("w04-teach", false));
["mon","tue","wed"].forEach(d=>{ const head = $(`.day[data-day="${d}"] .dayhead`); if (!head) return;
  const box = document.createElement("div"); box.className = "mats";
  box.innerHTML = `<div class="lab-title">Your materials for this day (saved in this browser)</div><ul></ul>
    <form><input type="text" placeholder="Title, e.g. Slides for Monday" aria-label="Material title"><input type="text" placeholder="https://…" aria-label="Material link"><button class="btn small" type="submit">Add</button></form>`;
  head.appendChild(box); const key = "w04-mats-"+d;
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
