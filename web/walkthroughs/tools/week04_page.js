{
const D = {{DATA}};
const RM = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
const NS = 'http://www.w3.org/2000/svg';
const C = {blue:'#2747a8', grey:'#b8c2cc', red:'#b42318', ink:'#13202a', ink2:'#4b5b66', line:'#d3dcdf', mark:'#ffe680',
           soft:'#e3e9fb', sunk:'#f3f5f7', green:'#1d7a3a', pk:'#a86400', fk:'#0d7568', tile:'#eef2fc'};

/* ---------- tiny helpers ---------- */
function S(tag, at, p){ const e = document.createElementNS(NS, tag); if (at) for (const k in at) e.setAttribute(k, at[k]); if (p) p.appendChild(e); return e; }
function T(p, x, y, s, at){ const e = S('text', Object.assign({x: x, y: y}, at || {}), p); e.textContent = s; return e; }
function H(tag, cls, p, html){ const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (p) p.appendChild(e); return e; }
const lin = (d0, d1, r0, r1) => v => r0 + (v - d0) * (r1 - r0) / (d1 - d0);
const trf = (x, y, s) => 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
function place(e, x, y, s){ e._x = x; e._y = y; e._s = (s == null ? 1 : s); e.style.transform = trf(x, y, e._s); return e; }
function hide(e){ e.style.opacity = 0; e._o = 0; return e; }
function G0(e, axis){ e.style.transformBox = 'fill-box'; e.style.transformOrigin = axis === 'x' ? '0% 50%' : '50% 100%'; e.style.transform = axis === 'x' ? 'scaleX(0)' : 'scaleY(0)'; return e; }
function D0(e){ e.setAttribute('pathLength', '1'); e.style.strokeDasharray = '1'; e.style.strokeDashoffset = '1'; return e; }
function rng(seed){ let s = seed; return function(){ s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function f1(v){ return Number(v).toFixed(1); }
function rs(v){ return Number(v).toLocaleString('en-IN', {maximumFractionDigits: 0}); }
function rect(p, x, y, w, h, at){ return S('rect', Object.assign({x: x, y: y, width: w, height: h}, at || {}), p); }
function path(p, d, at){ return S('path', Object.assign({d: d, fill: 'none'}, at || {}), p); }
function axisX(g, sx, y, ticks, label, x0, x1){
  path(g, 'M' + x0 + ' ' + y + 'H' + x1, {class: 'axl'});
  ticks.forEach(t => { const X = sx(t[0]); path(g, 'M' + X + ' ' + y + 'v5', {class: 'axl'}); T(g, X, y + 19, t[1], {class: 'tk', 'text-anchor': 'middle'}); });
  if (label) T(g, (x0 + x1) / 2, y + 38, label, {class: 'axt', 'text-anchor': 'middle'});
}
function axisY(g, sy, x, ticks, label, y0, y1){
  path(g, 'M' + x + ' ' + y0 + 'V' + y1, {class: 'axl'});
  ticks.forEach(t => { const Y = sy(t[0]); path(g, 'M' + x + ' ' + Y + 'h-5', {class: 'axl'}); T(g, x - 8, Y + 4, t[1], {class: 'tk', 'text-anchor': 'end'}); });
  if (label){ const cx = x - 42, cy = (y0 + y1) / 2; T(g, cx, cy, label, {class: 'axt', 'text-anchor': 'middle', transform: 'rotate(-90 ' + cx + ' ' + cy + ')'}); }
}
/* RdBu_r colour scale for correlations */
const RDBU = [[-1,'#053061'],[-.75,'#2166ac'],[-.5,'#4393c3'],[-.25,'#92c5de'],[0,'#f7f7f7'],[.25,'#f4a582'],[.5,'#d6604d'],[.75,'#b2182b'],[1,'#67001f']];
function rdbu(v){
  for (let i = 0; i < RDBU.length - 1; i++){
    const a = RDBU[i], b = RDBU[i + 1];
    if (v <= b[0]){ const t = (v - a[0]) / (b[0] - a[0]); const ca = hex(a[1]), cb = hex(b[1]);
      return 'rgb(' + ca.map((c, k) => Math.round(c + t * (cb[k] - c))).join(',') + ')'; }
  }
  return RDBU[RDBU.length - 1][1];
}
function hex(h){ return [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16)); }

/* ---------- the player: Play/Pause, Step, Replay, 0.5x ---------- */
class Player {
  constructor(fig, def){
    this.fig = fig; this.def = def;
    this.stage = fig.querySelector('.stage').firstElementChild;
    this.caps = Array.from(fig.querySelectorAll('.caps li'));
    this.rate = 1; this.gen = 0; this.all = []; this.cur = []; this.paused = []; this.mode = 'idle'; this.instant = RM;
    this.bPlay = fig.querySelector('.b-play'); this.bStep = fig.querySelector('.b-step');
    this.bReplay = fig.querySelector('.b-replay'); this.bSpeed = fig.querySelector('.b-speed');
    this.bPlay.addEventListener('click', () => this.play());
    this.bStep.addEventListener('click', () => this.step());
    this.bReplay.addEventListener('click', () => this.replay());
    this.bSpeed.addEventListener('click', () => this.speed());
    const self = this;
    this.api = {
      A: (el, kf, o) => self.A(el, kf, o),
      mv: (el, x, y, o, s) => { const s0 = el._s == null ? 1 : el._s, s1 = (s == null ? s0 : s);
        const a = self.A(el, [{transform: trf(el._x, el._y, s0)}, {transform: trf(x, y, s1)}], o); el._x = x; el._y = y; el._s = s1; return a; },
      fade: (el, to, o) => { const from = (el._o == null ? 1 : el._o); el._o = to; return self.A(el, [{opacity: from}, {opacity: to}], o); },
      grow: (el, o) => self.A(el, [{transform: el.style.transform}, {transform: 'scale(1)'}], o),
      draw: (el, o) => self.A(el, [{strokeDashoffset: 1}, {strokeDashoffset: 0}], o),
      paint: (el, from, to, o) => self.A(el, [{fill: from}, {fill: to}], o),
      slide: (el, o) => { el._o = 1; return self.A(el, [{opacity: 0, transform: 'translateX(-24px)'}, {opacity: 1, transform: 'translateX(0)'}], o); }
    };
    this.reset();
    if (RM){ this.mode = 'playing'; this.runNext(); }
  }
  A(el, kf, o){
    o = o || {};
    const a = el.animate(kf, {duration: o.d == null ? 600 : o.d, delay: o.delay || 0, easing: o.e || 'ease-in-out', fill: 'both'});
    a.playbackRate = this.rate; this.all.push(a); this.cur.push(a);
    if (this.instant) a.finish();
    return a;
  }
  reset(){
    this.gen++;
    for (const a of this.all){ try { a.cancel(); } catch (e) {} }
    this.all = []; this.cur = []; this.paused = [];
    this.stage.innerHTML = '';
    this.idx = 0;
    this.beats = this.def(this.stage, this.fig) || [];
    this.caps.forEach(li => li.classList.remove('on', 'done'));
    this.mode = 'idle'; this.ui();
  }
  async runNext(){
    if (this.idx >= this.beats.length){ this.mode = 'done'; this.ui(); return; }
    const g = this.gen, i = this.idx++;
    this.caps.forEach((li, j) => { li.classList.toggle('on', j === i); li.classList.toggle('done', j < i); });
    this.cur = [];
    this.beats[i](this.api);
    const list = this.cur.slice();
    this.ui();
    try { await Promise.all(list.map(a => a.finished)); } catch (e) { return; }
    if (g !== this.gen) return;
    if (this.idx >= this.beats.length){ this.mode = 'done'; this.ui(); return; }
    if (this.mode === 'playing'){
      if (!this.instant) await new Promise(r => setTimeout(r, 500 / this.rate));
      if (g !== this.gen) return;
      if (this.mode !== 'playing'){ this.ui(); return; }
      this.runNext();
    } else { this.mode = 'between'; this.ui(); }
  }
  play(){
    if (this.mode === 'playing'){
      this.paused = this.cur.filter(a => a.playState === 'running');
      this.paused.forEach(a => a.pause()); this.mode = 'paused'; this.ui(); return;
    }
    if (this.mode === 'done'){ this.replay(); return; }
    if (this.mode === 'paused' && this.paused.length){
      this.mode = 'playing'; this.paused.forEach(a => a.play()); this.paused = []; this.ui(); return;
    }
    this.mode = 'playing'; this.ui(); this.runNext();
  }
  step(){
    if (this.mode === 'done') return;
    if (this.cur.some(a => a.playState !== 'finished')){
      this.mode = 'stepping'; this.paused = [];
      this.cur.forEach(a => { try { a.finish(); } catch (e) {} }); this.ui(); return;
    }
    this.mode = 'stepping'; this.ui(); this.runNext();
  }
  replay(){
    this.reset();
    if (RM) return;                                  /* reduced motion: start from the empty picture; use Step */
    this.mode = 'playing'; this.ui(); this.runNext();
  }
  speed(){
    this.rate = this.rate === 1 ? 0.5 : 1;
    for (const a of this.all){ try { if (a.updatePlaybackRate) a.updatePlaybackRate(this.rate); else a.playbackRate = this.rate; } catch (e) {} }
    this.ui();
  }
  ui(){
    this.bPlay.textContent = this.mode === 'playing' ? '❚❚ Pause' : (this.mode === 'done' ? '▶ Play again' : (this.mode === 'paused' ? '▶ Resume' : '▶ Play'));
    this.bStep.disabled = this.mode === 'done';
    this.bSpeed.setAttribute('aria-pressed', this.rate === 0.5 ? 'true' : 'false');
    this.bSpeed.textContent = this.rate === 0.5 ? '0.5× speed: on' : '0.5× speed';
  }
}

/* ---------- shared pieces ---------- */
const n = D.stunt.length;
const top5oop = D.oop.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(p => p[1]);
const STC = ['#2747a8', '#b42318', '#0d7568', '#a86400', '#7b3fa0', '#d6336c', '#4b5b66', '#1d7a3a'];

/* the dashboard drawn in a 640 x 360 box; returns its parts so a player can reveal them */
function dashParts(g){
  const P = {};
  P.title = hide(S('g', {}, g));
  T(P.title, 10, 22, 'Child stunting in NFHS-5 Phase 1 districts: where should a nutrition drive start?', {class: 'dt1'});
  T(P.title, 10, 40, 'So what: ' + D.n40 + ' districts have 40% or more of children stunted; ' + D.by40.Bihar + ' of them are in Bihar and ' + D.by40.Gujarat + ' in Gujarat.', {class: 'dt2'});
  const k = [[String(D.n), 'districts · ' + D.nStates + ' states/UTs'], [f1(D.med) + '%', 'median district stunted'], [String(D.n40), 'districts with 40%+ stunted'], [String(D.r), 'r: schooling vs stunting']];
  P.kpis = k.map((kk, i) => { const t = hide(S('g', {}, g)); const x = 10 + i * 157;
    rect(t, x, 52, 148, 44, {fill: C.tile, rx: 3}); T(t, x + 8, 78, kk[0], {class: 'kbig', fill: i === 2 ? C.red : C.blue}); T(t, x + 8, 91, kk[1], {class: 'ksm'}); return t; });
  P.bars = hide(S('g', {}, g));
  T(P.bars, 10, 112, 'Mean stunting by state (%)', {class: 'ptl'});
  const bw = lin(0, 45, 0, 72);
  D.smNames.forEach((s, i) => { const y = 120 + i * 10;
    T(P.bars, 92, y + 7, s, {class: 'tt', 'text-anchor': 'end'});
    G0(rect(P.bars, 95, y, bw(D.smVals[i]), 7.5, {fill: D.smVals[i] > D.med ? C.blue : C.grey}), 'x'); });
  path(P.bars, 'M' + (95 + bw(D.med)) + ' 118V332', {stroke: C.red, 'stroke-dasharray': '3 2'});
  P.sc = hide(S('g', {}, g));
  T(P.sc, 190, 112, 'Schooling and stunting: r = ' + D.r, {class: 'ptl'});
  rect(P.sc, 190, 118, 230, 92, {fill: 'none', stroke: C.line});
  P.scX = lin(10, 90, 192, 418); P.scY = lin(10, 62, 208, 120);
  P.dotsG = S('g', {}, P.sc);
  P.scLine = path(P.sc, 'M' + P.scX(12) + ' ' + P.scY(D.intercept + D.slope * 12) + 'L' + P.scX(88) + ' ' + P.scY(D.intercept + D.slope * 88), {stroke: C.red, 'stroke-width': 2});
  P.hist = hide(S('g', {}, g));
  T(P.hist, 190, 226, 'Distribution across districts', {class: 'ptl'});
  const hx = lin(14, 60, 192, 418), hy = lin(0, 38, 0, 92);
  D.counts.forEach((c, i) => { G0(rect(P.hist, hx(D.edges[i]) + .5, 328 - hy(c), hx(D.edges[i + 1]) - hx(D.edges[i]) - 1, hy(c), {fill: C.grey}), 'y'); });
  path(P.hist, 'M' + hx(40) + ' 236V328', {stroke: C.red, 'stroke-width': 2});
  T(P.hist, hx(40) - 4, 246, '40% or more: ' + D.n40 + ' districts', {class: 'tiny', fill: C.red, 'text-anchor': 'end'});
  path(P.hist, 'M190 328H420', {class: 'axl'});
  P.table = hide(S('g', {}, g));
  T(P.table, 436, 112, 'Ten districts with the highest stunting', {class: 'ptl'});
  rect(P.table, 436, 118, 196, 18, {fill: C.sunk});
  T(P.table, 440, 131, 'district', {class: 'tt b'}); T(P.table, 552, 131, 'state', {class: 'tt b'}); T(P.table, 628, 131, 'stunted %', {class: 'tt b', 'text-anchor': 'end'});
  P.rows = D.t10.map((r, i) => { const t = hide(S('g', {}, P.table)); const y = 150 + i * 18.5;
    T(t, 440, y, r[0], {class: 'tt'}); T(t, 552, y, r[1].replace('Andhra Pradesh', 'Andhra Pr.'), {class: 'tt'}); T(t, 628, y, f1(r[2]), {class: 'tt b', 'text-anchor': 'end'});
    path(t, 'M436 ' + (y + 5) + 'H632', {stroke: C.line}); return t; });
  P.src = hide(T(g, 10, 352, 'Data: NFHS-5 district fact sheets (IIPS/MoHFW), compiled by Pratap Vardhan, CC BY 4.0. Phase 1 districts only.', {class: 'tiny', fill: C.ink2}));
  return P;
}
function revealBars(A, P, delay){ Array.from(P.bars.querySelectorAll('rect')).forEach((r, i) => A.grow(r, {d: 350, delay: (delay || 0) + i * 45})); }
function revealHist(A, P, delay){ Array.from(P.hist.querySelectorAll('rect')).forEach((r, i) => A.grow(r, {d: 300, delay: (delay || 0) + i * 50})); }

const PICS = {};

/* ---------- HERO: histogram -> scatter -> dashboard ---------- */
PICS.hero = function(svg){
  const r = rng(7), X0 = 76, X1 = 770, Y0 = 318;
  const sxH = lin(14, 60, X0, X1);
  const gH = hide(S('g', {}, svg));
  axisX(gH, sxH, Y0, [[20, '20%'], [30, '30%'], [40, '40%'], [50, '50%'], [60, '60%']], 'children under 5 who are stunted (%)', X0, X1);
  const sxS = lin(10, 90, X0, X1), syS = lin(10, 62, Y0, 34);
  const gS = hide(S('g', {}, svg));
  axisX(gS, sxS, Y0, [[20, '20'], [40, '40'], [60, '60'], [80, '80']], "women with 10+ years of schooling (%)", X0, X1);
  axisY(gS, syS, X0, [[20, '20'], [30, '30'], [40, '40'], [50, '50'], [60, '60']], 'stunted (%)', Y0, 34);
  const bins = D.edges.length - 1, e0 = D.edges[0], e1 = D.edges[bins];
  const fillc = new Array(bins).fill(0), Hp = [];
  for (let i = 0; i < n; i++){
    const b = Math.min(bins - 1, Math.floor((D.stunt[i] - e0) / (e1 - e0) * bins)); const k = fillc[b]++;
    Hp.push([sxH((D.edges[b] + D.edges[b + 1]) / 2) + ((k % 3) - 1) * 10, Y0 - 7 - Math.floor(k / 3) * 10]);
  }
  const xm = sxH(D.med), gM = hide(S('g', {}, svg));
  path(gM, 'M' + xm + ' ' + Y0 + 'V' + (Y0 - 165), {stroke: C.red, 'stroke-width': 2.5, 'stroke-dasharray': '7 5'});
  T(gM, xm + 8, Y0 - 152, 'median ' + f1(D.med) + '%', {class: 'lab', fill: C.red});
  const ln = D0(path(svg, 'M' + sxS(12) + ' ' + syS(D.intercept + D.slope * 12) + 'L' + sxS(88) + ' ' + syS(D.intercept + D.slope * 88), {stroke: C.red, 'stroke-width': 3.5}));
  const rl = hide(T(svg, sxS(66), syS(D.intercept + D.slope * 66) - 22, 'r = ' + D.r, {class: 'lab big', fill: C.red}));
  /* dashboard sits in a scaled group */
  const sc = 1.05, ox = (800 - 640 * sc) / 2;
  const gD = S('g', {transform: 'translate(' + ox + ' 0) scale(' + sc + ')'}, svg);
  const P = dashParts(gD); hide(P.scLine);
  const gd = S('g', {}, svg), dots = [];
  for (let i = 0; i < n; i++){
    const c = S('circle', {r: 4, cx: 0, cy: 0, fill: C.blue, 'fill-opacity': .72}, gd);
    place(c, Hp[i][0] + (r() - .5) * 40, -30 - r() * 80, 1); dots.push(c);
  }
  return [
    A => { A.fade(gH, 1, {d: 400});
      dots.forEach((c, i) => A.mv(c, Hp[i][0], Hp[i][1], {d: 900, delay: 150 + (Hp[i][0] - X0) * 1.6 + (Y0 - Hp[i][1]) * 3 + r() * 300, e: 'cubic-bezier(.5,0,.8,1)'}));
      A.fade(gM, 1, {d: 500, delay: 2900}); },
    A => { A.fade(gH, 0, {d: 400}); A.fade(gM, 0, {d: 400}); A.fade(gS, 1, {d: 600, delay: 200});
      dots.forEach((c, i) => A.mv(c, sxS(D.school[i]), syS(D.stunt[i]), {d: 1300, delay: r() * 800}));
      A.draw(ln, {d: 900, delay: 2200}); A.fade(rl, 1, {d: 400, delay: 2900}); },
    A => { A.fade(gS, 0, {d: 400}); A.fade(ln, 0, {d: 400}); A.fade(rl, 0, {d: 300});
      dots.forEach((c, i) => A.mv(c, ox + sc * P.scX(D.school[i]), sc * P.scY(D.stunt[i]), {d: 1200, delay: 200 + r() * 500}, .42));
      A.fade(P.sc, 1, {d: 500, delay: 1400}); A.fade(P.scLine, 1, {d: 400, delay: 1900});
      A.fade(P.title, 1, {d: 500, delay: 1600});
      P.kpis.forEach((t, i) => A.fade(t, 1, {d: 400, delay: 2000 + i * 200}));
      A.fade(P.bars, 1, {d: 300, delay: 2800}); revealBars(A, P, 2800);
      A.fade(P.hist, 1, {d: 300, delay: 3400}); revealHist(A, P, 3400);
      A.fade(P.table, 1, {d: 300, delay: 3900}); P.rows.forEach((t, i) => A.fade(t, 1, {d: 300, delay: 4000 + i * 90}));
      A.fade(P.src, 1, {d: 400, delay: 4900}); }
  ];
};

/* ---------- WORDS ---------- */
function tableGrid(g, x, y, widths, rows, opt){
  /* rows: array of arrays of strings; returns array of row groups */
  opt = opt || {};
  const rh = opt.rh || 30, out = [];
  rows.forEach((row, i) => {
    const rg = S('g', {}, g); let cx = x;
    rect(rg, x, y + i * rh, widths.reduce((a, b) => a + b, 0), rh, {fill: i === 0 && opt.header !== false ? C.sunk : '#fff', stroke: C.line});
    row.forEach((cell, j) => { if (cell !== null) T(rg, cx + 7, y + i * rh + rh / 2 + 5, cell, {class: (i === 0 && opt.header !== false ? 'cellh' : 'cell')}); cx += widths[j]; });
    out.push(rg);
  });
  return out;
}

PICS.w_df = function(svg){
  const W = [34, 170, 100, 150, 100];
  const rows = [['', 'District', 'stunted_pct', 'women_school10_pct', 'oop_delivery_rs']].concat(D.head4.map((r, i) => [String(i), r[0], f1(r[1]), f1(r[2]), f1(r[3])]));
  const gs = tableGrid(S('g', {}, svg), 3, 20, W, rows);
  gs.forEach((g, i) => { if (i) place(g, -40, 0); hide(g); });
  const idx = hide(S('g', {}, svg)); rect(idx, 3, 50, 34, 120, {fill: C.mark, 'fill-opacity': .55});
  T(idx, 20, 190, 'index', {class: 'ann', 'text-anchor': 'middle'});
  const colh = hide(S('g', {}, svg)); rect(colh, 37, 20, 520, 30, {fill: 'none', stroke: C.blue, 'stroke-width': 2.5});
  return [
    A => { A.fade(gs[0], 1); A.fade(colh, 1, {delay: 300}); },
    A => { A.fade(colh, 0, {d: 300}); gs.slice(1).forEach((g, i) => { A.fade(g, 1, {d: 400, delay: i * 350}); A.mv(g, 0, 0, {d: 500, delay: i * 350}); }); },
    A => { A.fade(idx, 1); }
  ];
};

PICS.w_long = function(svg){
  const pv = D.pv.slice(0, 6);
  T(svg, 8, 16, 'long', {class: 'ann b'}); T(svg, 298, 16, 'wide', {class: 'ann b'});
  const lg = S('g', {}, svg), wg = S('g', {}, svg);
  const LW = [176, 40, 64], LX = 4, LY = 24, RH = 28;
  const lrows = tableGrid(lg, LX, LY, LW, [['District', 'num', 'value']].concat(pv.map(p => [p.d, String(p.n), null])), {rh: RH});
  lrows.forEach(hide);
  const WW = [162, 50, 50, 62], WX = 296;
  const dists = [pv[0].d, pv[3].d];
  const wrows = tableGrid(wg, WX, LY, WW, [['District', '73', '15', '39']].concat(dists.map(d => [d, null, null, null])), {rh: RH});
  hide(wg);
  const hl = hide(S('g', {}, svg)); rect(hl, WX, LY + RH, 324, RH * 2, {fill: C.mark});
  const cols = {73: 1, 15: 2, 39: 3};
  const vals = pv.map((p, i) => { const t = T(svg, 0, 0, f1(p.v), {class: 'cell', 'text-anchor': 'middle'});
    place(t, LX + LW[0] + LW[1] + LW[2] / 2, LY + (i + 1) * RH + RH / 2 + 5); hide(t); return t; });
  const target = pv.map(p => { const j = cols[p.n]; let x = WX; for (let k = 0; k < j; k++) x += WW[k]; return [x + WW[j] / 2, LY + (dists.indexOf(p.d) + 1) * RH + RH / 2 + 5]; });
  return [
    A => { lrows.forEach((g, i) => A.fade(g, 1, {d: 300, delay: i * 120})); vals.forEach((t, i) => A.fade(t, 1, {d: 300, delay: 120 + i * 120})); A.fade(wg, 1, {d: 400, delay: 900}); },
    A => { vals.forEach((t, i) => { A.mv(t, target[i][0], target[i][1], {d: 700, delay: i * 450}); A.paint(t, C.ink, C.blue, {d: 300, delay: i * 450}); }); },
    A => { A.fade(hl, .45); }
  ];
};

PICS.w_col = function(svg){
  const W = [170, 100, 150];
  const rows = [['District', 'stunted_pct', 'women_school10_pct']].concat(D.head4.map(r => [r[0], null, f1(r[2])]));
  const hl = hide(rect(svg, 178, 20, 100, 150, {fill: C.mark, 'fill-opacity': .6}));
  const tg = hide(S('g', {}, svg)); tableGrid(tg, 8, 20, W, rows);
  Array.from(tg.querySelectorAll('rect')).forEach(r => r.setAttribute('fill-opacity', .6));
  const vals = D.head4.map((r, i) => { const t = T(svg, 0, 0, f1(r[1]), {class: 'cell', 'text-anchor': 'middle'}); place(t, 228, 20 + (i + 1) * 30 + 20); hide(t); return t; });
  const lab = hide(S('g', {}, svg)); T(lab, 495, 38, 'df["stunted_pct"]', {class: 'tiny mono b', 'text-anchor': 'middle'}); T(lab, 495, 190, 'one column (a Series)', {class: 'tiny', 'text-anchor': 'middle'});
  rect(lab, 455, 46, 80, 126, {fill: 'none', stroke: C.blue, 'stroke-width': 2, rx: 4});
  return [
    A => { A.fade(tg, 1); vals.forEach(t => A.fade(t, 1)); },
    A => { A.fade(hl, 1); },
    A => { A.fade(lab, 1, {d: 400}); vals.forEach((t, i) => A.mv(t, 495, 74 + i * 28, {d: 700, delay: 200 + i * 200})); }
  ];
};

PICS.w_group = function(svg){
  const SC = {Goa: C.pk, Ladakh: C.fk, Sikkim: C.blue};
  const order = [0, 4, 2, 5, 1, 3, 6, 7];
  const box = {Goa: [20, 2], Ladakh: [150, 2], Sikkim: [290, 4]};
  const cnt = {Goa: 0, Ladakh: 0, Sikkim: 0};
  T(svg, 12, 22, 'districts (colour = state), value = stunting %', {class: 'ann'});
  const gb = hide(S('g', {}, svg));
  Object.keys(box).forEach(s => { const b = box[s]; rect(gb, b[0], 92, b[1] * 58 + 10, 86, {fill: '#fff', stroke: SC[s], 'stroke-width': 2, rx: 6}); T(gb, b[0] + 6, 87, s, {class: 'ann b', fill: SC[s]}); });
  const chips = order.map((k, pos) => { const d = D.small[k]; const g = S('g', {}, svg);
    rect(g, 0, 0, 50, 30, {rx: 6, fill: SC[d[0]]}); T(g, 25, 20, f1(d[2]), {class: 'chip', 'text-anchor': 'middle'});
    place(g, 14 + pos * 62, 34); hide(g); const b = box[d[0]]; const j = cnt[d[0]]++; g._tx = b[0] + 8 + j * 58; return g; });
  const means = Object.keys(box).map(s => { const b = box[s]; const t = T(svg, b[0] + (b[1] * 58 + 10) / 2, 162, 'mean ' + f1(D.smallMeans[s]), {class: 'ann b', 'text-anchor': 'middle', fill: SC[s]}); return hide(t); });
  return [
    A => { chips.forEach((g, i) => A.fade(g, 1, {d: 300, delay: i * 120})); },
    A => { A.fade(gb, 1, {d: 300}); chips.forEach((g, i) => A.mv(g, g._tx, 104, {d: 800, delay: 200 + i * 150})); },
    A => { chips.forEach(g => A.fade(g, .35, {d: 400})); means.forEach((t, i) => A.fade(t, 1, {d: 400, delay: 300 + i * 300})); }
  ];
};

PICS.w_desc = function(svg){
  const col = hide(S('g', {}, svg));
  rect(col, 14, 14, 116, 200, {fill: '#fff', stroke: C.line}); rect(col, 14, 14, 116, 26, {fill: C.sunk, stroke: C.line});
  T(col, 22, 32, 'stunted_pct', {class: 'cellh'});
  D.stunt.slice(0, 6).forEach((v, i) => T(col, 72, 60 + i * 22, f1(v), {class: 'cell', 'text-anchor': 'middle'}));
  T(col, 72, 192, '⋮', {class: 'cell', 'text-anchor': 'middle'}); T(col, 72, 208, D.n + ' values', {class: 'tiny', 'text-anchor': 'middle'});
  const arr = hide(S('g', {}, svg)); path(arr, 'M140 114H230', {stroke: C.ink2, 'stroke-width': 2, 'marker-end': 'url(#arrowW)'});
  T(arr, 185, 104, '.describe()', {class: 'ann mono', 'text-anchor': 'middle'});
  const defs = S('defs', {}, svg); const m = S('marker', {id: 'arrowW', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto'}, defs); path(m, 'M0 0L10 5L0 10z', {fill: C.ink2});
  const sm = D.summary;
  const rows = [['count', f1(sm.count)], ['mean', String(sm.mean)], ['std', String(sm.std)], ['min', f1(sm.min)], ['25%', f1(D.q1)], ['50% (median)', f1(sm.median)], ['75%', f1(D.q3)], ['max', f1(sm.max)]];
  const card = S('g', {}, svg);
  const rg = rows.map((r, i) => { const g = hide(S('g', {}, card)); rect(g, 250, 14 + i * 25, 290, 25, {fill: '#fff', stroke: C.line});
    T(g, 260, 31 + i * 25, r[0], {class: 'cell'}); T(g, 530, 31 + i * 25, r[1], {class: 'cell b', 'text-anchor': 'end'}); return g; });
  const hl = hide(S('g', {}, svg)); rect(hl, 250, 39, 290, 25, {fill: 'none', stroke: C.red, 'stroke-width': 2.5}); rect(hl, 250, 139, 290, 25, {fill: 'none', stroke: C.red, 'stroke-width': 2.5});
  return [
    A => { A.fade(col, 1); A.fade(arr, 1, {delay: 400}); },
    A => { rg.forEach((g, i) => A.fade(g, 1, {d: 300, delay: i * 250})); },
    A => { A.fade(hl, 1); }
  ];
};

PICS.w_fig = function(svg){
  const fg = hide(S('g', {}, svg)); rect(fg, 8, 14, 544, 176, {fill: '#fff', stroke: C.ink2, 'stroke-width': 2, 'stroke-dasharray': '6 4', rx: 4});
  T(fg, 16, 32, 'fig  (figsize=(12, 3.6) inches)', {class: 'ann mono'});
  const axs = [0, 1, 2].map(i => { const g = hide(S('g', {}, svg)); rect(g, 22 + i * 178, 44, 160, 132, {fill: C.sunk, stroke: C.line}); T(g, 30 + i * 178, 62, 'ax[' + i + ']', {class: 'ann mono b'}); return g; });
  const art = [0, 1, 2].map(() => hide(S('g', {}, svg)));
  const hx = lin(0, 20, 36, 170), hy = lin(0, 38, 0, 90);
  D.counts.forEach((c, i) => rect(art[0], hx(i), 170 - hy(c), 6, hy(c), {fill: C.blue}));
  path(art[1], 'M214 170 C 250 168, 262 80, 290 78 S 330 160, 350 168', {stroke: C.blue, 'stroke-width': 3, fill: C.soft});
  path(art[2], 'M400 120H520', {stroke: C.ink2, 'stroke-width': 2}); rect(art[2], 440, 105, 40, 30, {fill: C.grey, stroke: C.ink2}); path(art[2], 'M458 105V135', {stroke: C.ink, 'stroke-width': 2.5});
  return [
    A => { A.fade(fg, 1); },
    A => { axs.forEach((g, i) => A.fade(g, 1, {d: 400, delay: i * 300})); },
    A => { art.forEach((g, i) => A.fade(g, 1, {d: 500, delay: i * 400})); }
  ];
};

PICS.w_save = function(svg){
  function card(p){ const g = S('g', {}, p); rect(g, 0, 0, 200, 140, {fill: '#fff', stroke: C.ink2, 'stroke-width': 2, rx: 4});
    const hx = lin(0, 20, 14, 186), hy = lin(0, 38, 0, 100); D.counts.forEach((c, i) => rect(g, hx(i), 126 - hy(c), 7, hy(c), {fill: C.blue})); return g; }
  const c1 = card(svg); place(c1, 30, 30); hide(c1);
  const fold = hide(S('g', {}, svg));
  path(fold, 'M390 80h40l10 12h80v86h-130z', {fill: '#fbefd9', stroke: C.pk, 'stroke-width': 2});
  T(fold, 455, 166, 'outputs/', {class: 'ann b mono', 'text-anchor': 'middle'});
  const c2 = card(svg); place(c2, 30, 30); hide(c2);
  const file = hide(T(svg, 455, 198, 'chart1_stunting_distribution.png', {class: 'tiny mono', 'text-anchor': 'middle'}));
  const cl = hide(T(svg, 130, 192, 'plt.close(fig)', {class: 'ann mono', 'text-anchor': 'middle', fill: C.red}));
  return [
    A => { A.fade(c1, 1); A.fade(fold, 1, {delay: 300}); },
    A => { A.fade(c2, 1, {d: 1}); A.mv(c2, 428, 96, {d: 900}, .25); A.fade(file, 1, {delay: 800}); },
    A => { A.fade(c1, .12, {d: 600}); A.fade(cl, 1, {d: 400}); }
  ];
};

/* ---------- chart chooser ---------- */
PICS.chooser = function(svg){
  const Q = [
    ['How are the values spread out?', 'Charts 1–2', 'histogram, box plot', 'hist'],
    ['Do two numbers move together?', 'Chart 3', 'scatter + line', 'scatter'],
    ['Which of many pairs move together?', 'Chart 4', 'heatmap', 'heat'],
    ['How do groups (states) differ?', 'Chart 5', 'box plot per state', 'boxes'],
    ['Where should we act first?', 'Dashboard', 'KPI tiles + ranked table', 'table']];
  const r = rng(3);
  return Q.map((q, i) => {
    const y = 14 + i * 64, g = hide(S('g', {}, svg));
    rect(g, 6, y, 300, 50, {fill: C.soft, rx: 8}); T(g, 18, y + 31, q[0], {class: 'ann b'});
    path(g, 'M312 ' + (y + 25) + 'H352', {stroke: C.ink2, 'stroke-width': 2}); path(g, 'M346 ' + (y + 19) + 'L354 ' + (y + 25) + 'L346 ' + (y + 31), {stroke: C.ink2, 'stroke-width': 2});
    const ic = S('g', {}, g); rect(ic, 362, y, 84, 50, {fill: '#fff', stroke: C.line, rx: 4});
    if (q[3] === 'hist') [6, 14, 24, 32, 26, 16, 8, 4].forEach((h, k) => rect(ic, 370 + k * 9, y + 44 - h, 8, h, {fill: C.blue}));
    if (q[3] === 'scatter'){ for (let k = 0; k < 22; k++){ const xx = r(); S('circle', {cx: 370 + xx * 68, cy: y + 10 + (1 - xx) * 26 + r() * 10, r: 2.2, fill: C.blue}, ic); } path(ic, 'M370 ' + (y + 12) + 'L440 ' + (y + 40), {stroke: C.red, 'stroke-width': 2}); }
    if (q[3] === 'heat'){ for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) rect(ic, 384 + a * 10, y + 5 + b * 10, 10, 10, {fill: rdbu(a === b ? 1 : D.corr[a][b])}); }
    if (q[3] === 'boxes'){ [[10, 30], [24, 44], [16, 36]].forEach((bx, k) => { path(ic, 'M' + (366 + bx[0] - 6) + ' ' + (y + 12 + k * 13) + 'H' + (366 + bx[1] + 18), {stroke: C.ink2}); rect(ic, 366 + bx[0], y + 7 + k * 13, bx[1] - bx[0] + 6, 10, {fill: C.grey, stroke: C.ink2}); }); }
    if (q[3] === 'table'){ rect(ic, 368, y + 6, 72, 10, {fill: C.tile}); T(ic, 372, y + 14, '80', {class: 'tiny b', fill: C.red}); for (let k = 0; k < 3; k++) path(ic, 'M368 ' + (y + 24 + k * 8) + 'H440', {stroke: C.ink2, 'stroke-width': 3}); }
    T(g, 458, y + 22, q[1], {class: 'ann b'}); T(g, 458, y + 41, q[2], {class: 'ann'});
    return A => { A.slide(g, {d: 600}); };
  });
};

/* ---------- STEP 1: tools, folders, colours ---------- */
PICS.s1 = function(svg){
  const tools = [['os', 'files & folders'], ['numpy → np', 'maths'], ['pandas → pd', 'tables'], ['pyplot → plt', 'drawing'], ['seaborn → sns', 'stat charts']];
  T(svg, 10, 20, 'the toolbox (import ... as ...)', {class: 'ann b'});
  const tb = tools.map((t, i) => { const g = S('g', {}, svg); rect(g, 0, 0, 118, 50, {rx: 8, fill: C.soft, stroke: C.blue}); T(g, 59, 22, t[0], {class: 'ann b mono', 'text-anchor': 'middle'}); T(g, 59, 40, t[1], {class: 'tiny', 'text-anchor': 'middle'});
    place(g, 6 + i * 126 - 30, 30); hide(g); g._tx = 6 + i * 126; return g; });
  const fold = hide(S('g', {}, svg));
  T(fold, 10, 112, 'the folders', {class: 'ann b'});
  [['code/', 'the script'], ['data/', 'DATA: the CSV'], ['outputs/', 'OUT: charts, tables']].forEach((f, i) => { const x = 20 + i * 210;
    path(fold, 'M' + x + ' 124h34l8 10h80v56h-122z', {fill: '#fbefd9', stroke: C.pk, 'stroke-width': 2});
    T(fold, x + 61, 160, f[0], {class: 'ann b mono', 'text-anchor': 'middle'}); T(fold, x + 61, 178, f[1], {class: 'tiny', 'text-anchor': 'middle'}); });
  path(fold, 'M168 150H226', {stroke: C.ink2, 'stroke-dasharray': '4 3'}); path(fold, 'M168 150C 300 100, 360 100, 436 140', {stroke: C.ink2, 'stroke-dasharray': '4 3'});
  T(fold, 196, 144, '..', {class: 'ann mono', 'text-anchor': 'middle'});
  const sw = [[C.blue, 'BLUE: look here'], [C.grey, 'GREY: context'], [C.red, 'RED: lines, warnings']].map((s, i) => { const g = hide(S('g', {}, svg)); const x = 10 + i * 212;
    rect(g, x, 212, 32, 32, {fill: s[0], rx: 4}); T(g, x + 40, 233, s[1], {class: 'ann b'}); return g; });
  return [
    A => { tb.forEach((g, i) => { A.fade(g, 1, {d: 300, delay: i * 250}); A.mv(g, g._tx, 30, {d: 500, delay: i * 250}); }); },
    A => { A.fade(fold, 1, {d: 600}); },
    A => { sw.forEach((g, i) => A.fade(g, 1, {d: 400, delay: i * 350})); }
  ];
};

/* ---------- STEP 2: long file, number, filter ---------- */
PICS.s2 = function(svg){
  const KEEP = [73, 15, 10, 9, 81, 39];
  T(svg, 8, 18, 'long: 35,464 rows × 8 columns (8 rows for Nicobar shown)', {class: 'ann b'});
  const head = S('g', {}, svg); rect(head, 4, 28, 632, 24, {fill: C.sunk});
  T(head, 10, 45, 'District', {class: 'cellh'}); T(head, 84, 45, 'Indicator', {class: 'cellh'}); T(head, 630, 45, 'NFHS-5', {class: 'cellh', 'text-anchor': 'end'});
  const numh = hide(T(svg, 548, 45, 'num', {class: 'cellh', 'text-anchor': 'middle', fill: C.blue}));
  const rows = D.nic.map((r, i) => { const y = 54 + i * 28, g = hide(S('g', {}, svg));
    const bg = rect(g, 4, y, 632, 28, {fill: '#fff', stroke: C.line});
    T(g, 10, y + 19, 'Nicobar', {class: 'cell'});
    const t = r.t.length > 58 ? r.t.slice(0, 57) + '…' : r.t;
    T(g, 84, y + 19, t, {class: 'cell small'}); T(g, 630, y + 19, r.v == null ? 'NaN' : f1(r.v), {class: 'cell', 'text-anchor': 'end'});
    g._bg = bg; return g; });
  const chips = D.nic.map((r, i) => { const y = 54 + i * 28; const g = S('g', {}, svg); rect(g, -16, -12, 32, 20, {rx: 5, fill: C.blue}); T(g, 0, 3, String(r.n), {class: 'chip', 'text-anchor': 'middle'});
    place(g, 96, y + 15); hide(g); return g; });
  const keepHl = D.nic.map((r, i) => KEEP.indexOf(r.n) >= 0 ? hide(rect(svg, 4, 54 + i * 28, 632, 28, {fill: 'none', stroke: C.blue, 'stroke-width': 2.5})) : null);
  return [
    A => { rows.forEach((g, i) => A.fade(g, 1, {d: 300, delay: i * 120})); },
    A => { A.fade(numh, 1); chips.forEach((g, i) => { A.fade(g, 1, {d: 200, delay: i * 150}); A.mv(g, 548, g._y, {d: 700, delay: 200 + i * 150}); }); },
    A => { rows.forEach((g, i) => { if (keepHl[i]) A.fade(keepHl[i], 1, {d: 400, delay: 200}); else { A.fade(g, .22, {d: 500}); A.fade(chips[i], .22, {d: 500}); } }); }
  ];
};

/* ---------- STEP 3: pivot long -> wide ---------- */
PICS.s3 = function(svg){
  const LW = [170, 36, 60], LX = 2, LY = 30, RH = 26;
  T(svg, 6, 20, 'long (chosen)', {class: 'ann b'}); T(svg, 290, 20, 'wide (df)', {class: 'ann b'});
  const lrows = tableGrid(S('g', {}, svg), LX, LY, LW, [['District', 'num', 'value']].concat(D.pv.map(p => [p.d, String(p.n), null])), {rh: RH});
  lrows.forEach(hide);
  const WX = 288, WW = [154, 76, 80, 80];
  const wg = hide(S('g', {}, svg));
  const dists = ['Nicobar', 'North & Middle Andaman', 'South Andaman'];
  tableGrid(wg, WX, LY, WW, [['District', 'stunted_pct', 'women_sch…', 'oop_deliv…']].concat(dists.map(d => [d, null, null, null])), {rh: RH});
  const prak = hide(S('g', {}, svg));
  T(prak, WX + 80, LY + 4 * RH + 18, '⋮  (341 rows in all)', {class: 'tiny', 'text-anchor': 'middle'});
  tableGrid(prak, WX, LY + 5 * RH, WW, [[D.missingDistrict[1], '…', '…', null]], {rh: RH, header: false});
  const nan = hide(T(svg, WX + WW[0] + WW[1] + WW[2] + WW[3] / 2, LY + 5 * RH + 18, 'NaN', {class: 'cell b', 'text-anchor': 'middle', fill: C.red}));
  const shape = hide(T(svg, WX, LY + 7 * RH + 4, 'Wide table: (341, 8)', {class: 'ann b mono'}));
  const cols = {73: 1, 15: 2, 39: 3};
  const vals = D.pv.map((p, i) => { const t = T(svg, 0, 0, f1(p.v), {class: 'cell', 'text-anchor': 'middle'}); place(t, LX + LW[0] + LW[1] + LW[2] / 2, LY + (i + 1) * RH + RH / 2 + 5); hide(t);
    const j = cols[p.n]; let x = WX; for (let k = 0; k < j; k++) x += WW[k]; t._tx = x + WW[j] / 2; t._ty = LY + (dists.indexOf(p.d) + 1) * RH + RH / 2 + 5; return t; });
  const hlRow = (i) => rect(svg, LX, LY + (i + 1) * RH, 266, RH, {fill: C.mark});
  const h0 = hide(hlRow(0));
  const fly = (A, t, i, delay) => { A.mv(t, t._tx, t._ty, {d: 800, delay: delay}); A.paint(t, C.ink, C.blue, {d: 300, delay: delay}); };
  return [
    A => { lrows.forEach((g, i) => A.fade(g, 1, {d: 250, delay: i * 90})); vals.forEach((t, i) => A.fade(t, 1, {d: 250, delay: 90 + i * 90})); A.fade(wg, 1, {d: 400, delay: 1000}); },
    A => { A.fade(h0, .45, {d: 300}); fly(A, vals[0], 0, 400); },
    A => { A.fade(h0, 0, {d: 300}); fly(A, vals[1], 1, 0); fly(A, vals[2], 2, 700); },
    A => { for (let i = 3; i < 9; i++) fly(A, vals[i], i, (i - 3) * 420); },
    A => { A.fade(prak, 1, {d: 400}); A.fade(nan, 1, {d: 400, delay: 500}); A.fade(shape, 1, {d: 400, delay: 1000}); }
  ];
};

/* ---------- STEP 4: mean vs median on two strips ---------- */
PICS.s4 = function(svg){
  const r = rng(11);
  const sx = lin(10, 62, 40, 620), so = lin(0, 20000, 40, 620);
  T(svg, 8, 18, 'stunting (%), one dot per district', {class: 'ann b'});
  const a1 = S('g', {}, svg); axisX(a1, sx, 104, [[10, '10'], [20, '20'], [30, '30'], [40, '40'], [50, '50'], [60, '60']], null, 40, 620);
  const d1 = D.stunt.map(v => hide(S('circle', {cx: sx(v), cy: 40 + r() * 54, r: 3, fill: C.blue, 'fill-opacity': .5}, svg)));
  const m1 = hide(S('g', {}, svg));
  path(m1, 'M' + sx(D.med) + ' 30V104', {stroke: C.ink, 'stroke-width': 3}); path(m1, 'M' + sx(D.stuntMean) + ' 30V104', {stroke: C.red, 'stroke-width': 3, 'stroke-dasharray': '5 3'});
  T(m1, sx(D.med) - 6, 140, 'median ' + f1(D.med), {class: 'ann b', 'text-anchor': 'end'}); T(m1, sx(D.stuntMean) + 6, 140, 'mean ' + D.stuntMean, {class: 'ann b', fill: C.red});
  T(svg, 8, 172, 'out-of-pocket spending per delivery (Rs)', {class: 'ann b'});
  const a2 = S('g', {}, svg); axisX(a2, so, 264, [[0, '0'], [5000, '5,000'], [10000, '10,000'], [15000, '15,000'], [20000, '20,000']], null, 40, 620);
  const d2 = D.oop.map(v => hide(S('circle', {cx: so(v), cy: 196 + r() * 60, r: 3, fill: C.blue, 'fill-opacity': .5}, svg)));
  const m2 = hide(S('g', {}, svg));
  path(m2, 'M' + so(D.oopMed) + ' 186V264', {stroke: C.ink, 'stroke-width': 3}); path(m2, 'M' + so(D.oopMean) + ' 186V264', {stroke: C.red, 'stroke-width': 3, 'stroke-dasharray': '5 3'});
  T(m2, so(D.oopMed) - 6, 300, 'median ' + rs(D.oopMed), {class: 'ann b', 'text-anchor': 'end'}); T(m2, so(D.oopMean) + 6, 300, 'mean ' + rs(D.oopMean), {class: 'ann b', fill: C.red});
  const tail = hide(S('g', {}, svg));
  path(tail, 'M' + so(15500) + ' 200C' + so(12000) + ' 176,' + so(7000) + ' 176,' + (so(D.oopMean) + 10) + ' 192', {stroke: C.red, 'stroke-width': 2});
  path(tail, 'M' + (so(D.oopMean) + 10) + ' 192l3 -10m-3 10l10 -3', {stroke: C.red, 'stroke-width': 2});
  T(tail, so(14000), 300, 'the long right tail pulls the mean up (skew ' + D.oopSkew + ')', {class: 'ann', fill: C.red, 'text-anchor': 'middle'});
  return [
    A => { d1.forEach((c, i) => A.fade(c, 1, {d: 300, delay: i * 4})); },
    A => { A.fade(m1, 1); },
    A => { d2.forEach((c, i) => A.fade(c, 1, {d: 300, delay: i * 4})); },
    A => { A.fade(m2, 1); A.fade(tail, 1, {delay: 700}); }
  ];
};

/* ---------- STEP 5: histogram bar by bar, then box plot ---------- */
PICS.s5 = function(svg){
  const sx = lin(14, 60, 50, 620), hy = lin(0, 40, 0, 160), B = 214;
  const ax = S('g', {}, svg); axisX(ax, sx, B, [[20, '20'], [30, '30'], [40, '40'], [50, '50'], [60, '60']], null, 50, 620);
  const edges = hide(S('g', {}, svg));
  D.edges.forEach(e => path(edges, 'M' + sx(e) + ' ' + (B - 4) + 'V' + (B + 4), {stroke: C.blue, 'stroke-width': 2}));
  T(edges, 50, 24, '20 equal bins from ' + f1(D.edges[0]) + ' to ' + f1(D.edges[20]), {class: 'ann b', fill: C.blue});
  const bars = D.counts.map((c, i) => { const g = S('g', {}, svg); const x = sx(D.edges[i]) + 1, w = sx(D.edges[i + 1]) - sx(D.edges[i]) - 2;
    G0(rect(g, x, B - hy(c), w, hy(c), {fill: C.blue}), 'y'); const t = hide(T(g, x + w / 2, B - hy(c) - 4, String(c), {class: 'tiny', 'text-anchor': 'middle'})); g._t = t; return g; });
  const med = hide(S('g', {}, svg)); path(med, 'M' + sx(D.med) + ' ' + B + 'V36', {stroke: C.red, 'stroke-width': 2.5, 'stroke-dasharray': '6 4'});
  T(med, sx(D.med) - 8, 44, 'median ' + f1(D.med) + '%', {class: 'ann b', fill: C.red, 'text-anchor': 'end'});
  const bx = hide(S('g', {}, svg)), by = 272;
  path(bx, 'M' + sx(D.loW) + ' ' + by + 'H' + sx(D.q1) + 'M' + sx(D.q3) + ' ' + by + 'H' + sx(D.hiW), {stroke: C.ink2, 'stroke-width': 2});
  path(bx, 'M' + sx(D.loW) + ' ' + (by - 8) + 'v16M' + sx(D.hiW) + ' ' + (by - 8) + 'v16', {stroke: C.ink2, 'stroke-width': 2});
  rect(bx, sx(D.q1), by - 14, sx(D.q3) - sx(D.q1), 28, {fill: C.grey, stroke: C.ink2, 'stroke-width': 2});
  path(bx, 'M' + sx(D.med) + ' ' + (by - 14) + 'v28', {stroke: C.ink, 'stroke-width': 3});
  D.fliers.forEach(f => S('circle', {cx: sx(f), cy: by, r: 4, fill: 'none', stroke: C.ink2, 'stroke-width': 1.5}, bx));
  T(bx, sx(D.q1), by + 32, 'Q1 ' + f1(D.q1), {class: 'ann', 'text-anchor': 'middle'}); T(bx, sx(D.q3), by + 32, 'Q3 ' + f1(D.q3), {class: 'ann', 'text-anchor': 'middle'});
  T(bx, (sx(D.q1) + sx(D.q3)) / 2, by - 20, 'IQR ' + f1(D.q3 - D.q1), {class: 'ann b', 'text-anchor': 'middle'});
  T(bx, sx(D.fliers[1]), by + 32, 'outliers', {class: 'ann', 'text-anchor': 'middle'});
  T(bx, sx(D.loW), by + 32, 'whisker', {class: 'ann', 'text-anchor': 'middle'});
  return [
    A => { A.fade(edges, 1); },
    A => { bars.forEach((g, i) => { A.grow(g.firstChild, {d: 350, delay: i * 170}); A.fade(g._t, 1, {d: 200, delay: i * 170 + 300}); }); },
    A => { A.fade(med, 1); },
    A => { A.fade(bx, 1, {d: 700}); }
  ];
};

/* ---------- STEP 6: normal scale -> log scale ---------- */
PICS.s6 = function(svg){
  const X0 = 40, X1 = 610, B = 246;
  const sxL = lin(0, 20000, X0, X1);
  const lg = lin(Math.log(400), Math.log(25000), X0, X1), sxG = v => lg(Math.log(v));
  const mn = Math.min.apply(null, D.oop), mx = Math.max.apply(null, D.oop);
  function stacks(fx, edgeOf){ const cnt = {}, pos = [];
    D.oop.forEach(v => { const b = edgeOf(v); const k = cnt[b] = (cnt[b] || 0) + 1; pos.push([b, k - 1]); });
    return pos; }
  const NB = 25;
  const linBin = v => Math.min(NB - 1, Math.floor((v - mn) / (mx - mn) * NB));
  const logBin = v => Math.min(NB - 1, Math.floor((Math.log(v) - Math.log(mn)) / (Math.log(mx) - Math.log(mn)) * NB));
  const pl = stacks(null, linBin), pg = stacks(null, logBin);
  const xyL = pl.map(p => [sxL(mn + (p[0] + .5) * (mx - mn) / NB) + ((p[1] % 3) - 1) * 5.4, B - 5 - Math.floor(p[1] / 3) * 5.6]);
  const xyG = pg.map(p => [sxG(Math.exp(Math.log(mn) + (p[0] + .5) * (Math.log(mx) - Math.log(mn)) / NB)) + ((p[1] % 3) - 1) * 5.4, B - 5 - Math.floor(p[1] / 3) * 5.6]);
  const aL = hide(S('g', {}, svg)); axisX(aL, sxL, B, [[0, '0'], [5000, '5,000'], [10000, '10,000'], [15000, '15,000'], [20000, '20,000']], 'Rs per delivery (normal scale)', X0, X1);
  const aG = hide(S('g', {}, svg)); axisX(aG, sxG, B, [[500, '500'], [1000, '1,000'], [2000, '2,000'], [5000, '5,000'], [10000, '10,000'], [20000, '20,000']], 'Rs per delivery (log scale)', X0, X1);
  const sk1 = hide(T(svg, X1, 24, 'skew ' + D.oopSkew, {class: 'ann b', 'text-anchor': 'end'}));
  const sk2 = hide(T(svg, X1, 24, 'skew of log ' + D.logSkew, {class: 'ann b', 'text-anchor': 'end'}));
  const man = hide(T(svg, sxL(15800), 150, 'Manipur: 5 highest', {class: 'ann b', fill: C.red, 'text-anchor': 'middle'}));
  const dots = D.oop.map((v, i) => { const c = S('circle', {r: 2.5, cx: 0, cy: 0, fill: C.blue, 'fill-opacity': .8}, svg); place(c, xyL[i][0], xyL[i][1]); hide(c); return c; });
  const br = hide(S('g', {}, svg));
  [[1000, 2000], [5000, 10000]].forEach(p => { const a = sxG(p[0]), b = sxG(p[1]);
    path(br, 'M' + a + ' 70v-10H' + b + 'v10', {stroke: C.pk, 'stroke-width': 2.5}); T(br, (a + b) / 2, 52, rs(p[0]) + ' → ' + rs(p[1]) + ' (×2)', {class: 'ann b', fill: C.pk, 'text-anchor': 'middle'}); });
  return [
    A => { A.fade(aL, 1); dots.forEach((c, i) => A.fade(c, 1, {d: 300, delay: (xyL[i][0] - X0) * 2 + (B - xyL[i][1]) * 4})); A.fade(sk1, 1, {delay: 1600}); },
    A => { top5oop.forEach(i => A.paint(dots[i], C.blue, C.red, {d: 500})); A.fade(man, 1, {delay: 300}); },
    A => { A.fade(aL, 0, {d: 400}); A.fade(man, 0, {d: 300}); A.fade(sk1, 0, {d: 300}); A.fade(aG, 1, {d: 500, delay: 300});
      dots.forEach((c, i) => A.mv(c, xyG[i][0], xyG[i][1], {d: 1300, delay: 300 + (i % 40) * 15})); A.fade(sk2, 1, {delay: 1700}); },
    A => { A.fade(br, 1, {d: 600}); }
  ];
};

/* ---------- STEP 7: scatter, line, slope, warning ---------- */
PICS.s7 = function(svg){
  const sx = lin(10, 90, 70, 620), sy = lin(10, 62, 300, 26), fx = v => D.intercept + D.slope * v;
  const ax = S('g', {}, svg);
  axisX(ax, sx, 300, [[20, '20'], [40, '40'], [60, '60'], [80, '80']], "women with 10+ years of schooling (%)", 70, 620);
  axisY(ax, sy, 70, [[20, '20'], [30, '30'], [40, '40'], [50, '50'], [60, '60']], 'stunted (%)', 300, 26);
  const idx = D.school.map((v, i) => i).sort((a, b) => D.school[a] - D.school[b]);
  const dots = D.school.map((v, i) => hide(S('circle', {cx: sx(v), cy: sy(D.stunt[i]), r: 3.6, fill: C.blue, 'fill-opacity': .55}, svg)));
  const ln = D0(path(svg, 'M' + sx(12) + ' ' + sy(fx(12)) + 'L' + sx(88) + ' ' + sy(fx(88)), {stroke: C.red, 'stroke-width': 3.5}));
  const lab = hide(S('g', {}, svg));
  T(lab, 616, 40, 'r = ' + D.r, {class: 'lab big', fill: C.red, 'text-anchor': 'end'});
  T(lab, 616, 62, 'stunted = ' + D.intercept.toFixed(2) + ' + (' + D.slope + ') × schooling', {class: 'ann', 'text-anchor': 'end'});
  const tri = hide(S('g', {}, svg)); const xa = 30, xb = 40;
  path(tri, 'M' + sx(xa) + ' ' + sy(fx(xa)) + 'H' + sx(xb) + 'V' + sy(fx(xb)), {stroke: C.ink, 'stroke-width': 2.5});
  T(tri, (sx(xa) + sx(xb)) / 2, sy(fx(xa)) - 8, '+10', {class: 'ann b', 'text-anchor': 'middle'});
  T(tri, sx(xb) + 6, sy(fx(xb)) + 16, (D.slope * 10).toFixed(1) + ' points', {class: 'ann b'});
  const warn = hide(S('g', {}, svg));
  rect(warn, 330, 86, 286, 88, {fill: '#fbe5e2', stroke: C.red, 'stroke-width': 2, rx: 8});
  T(warn, 344, 110, '⚠ Correlation is not causation', {class: 'ann b', fill: C.red});
  T(warn, 344, 132, 'Richer districts have more schooled women', {class: 'ann'});
  T(warn, 344, 150, 'AND better sanitation, food, health services.', {class: 'ann'});
  T(warn, 344, 168, 'Those common causes move both numbers.', {class: 'ann'});
  return [
    A => { idx.forEach((i, k) => A.fade(dots[i], 1, {d: 250, delay: k * 6})); },
    A => { A.draw(ln, {d: 1000}); A.fade(lab, 1, {delay: 900}); },
    A => { A.fade(tri, 1); },
    A => { dots.forEach(c => A.fade(c, .25, {d: 500})); A.fade(warn, 1, {delay: 300}); }
  ];
};

/* ---------- STEP 8: heatmap cell by cell ---------- */
PICS.s8 = function(svg){
  const names = ['stunted', 'women school 10+', 'clean fuel', 'sanitation', 'child anaemia', 'out-of-pocket Rs'];
  const X = 168, Y = 80, Z = 46;
  names.forEach((s, i) => { T(svg, X - 8, Y + i * Z + 28, s, {class: 'ann', 'text-anchor': 'end'});
    T(svg, X + i * Z + 20, Y - 8, s, {class: 'tiny', transform: 'rotate(-35 ' + (X + i * Z + 20) + ' ' + (Y - 8) + ')'}); });
  const cells = [];
  for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++){
    const v = D.corr[i][j], g = hide(S('g', {}, svg));
    rect(g, X + j * Z, Y + i * Z, Z - 2, Z - 2, {fill: rdbu(v)});
    T(g, X + j * Z + (Z - 2) / 2, Y + i * Z + 27, v.toFixed(2), {class: 'tiny b', 'text-anchor': 'middle', fill: Math.abs(v) > .5 ? '#fff' : C.ink});
    cells.push([i, j, g]);
  }
  const lg = S('defs', {}, svg); const grd = S('linearGradient', {id: 'rdbuG', x1: 0, x2: 0, y1: 1, y2: 0}, lg);
  RDBU.forEach(s => S('stop', {offset: ((s[0] + 1) / 2 * 100) + '%', 'stop-color': s[1]}, grd));
  rect(svg, 452, Y, 14, 6 * Z - 2, {fill: 'url(#rdbuG)'}); T(svg, 470, Y + 10, '+1', {class: 'tiny'}); T(svg, 470, Y + 3 * Z, '0', {class: 'tiny'}); T(svg, 470, Y + 6 * Z - 4, '−1', {class: 'tiny'});
  const ring = (i, j) => hide(rect(svg, X + j * Z - 2, Y + i * Z - 2, Z + 2, Z + 2, {fill: 'none', stroke: C.ink, 'stroke-width': 3.5}));
  const rowR = hide(rect(svg, X - 4, Y - 3, 6 * Z + 4, Z + 2, {fill: 'none', stroke: C.pk, 'stroke-width': 3}));
  const r01 = ring(0, 1), r24 = ring(2, 4), r05 = ring(0, 5);
  const n1 = hide(T(svg, 500, Y + 70, 'strongest', {class: 'ann b'})), n1b = hide(T(svg, 500, Y + 88, 'with stunting:', {class: 'ann'})), n1c = hide(T(svg, 500, Y + 106, 'schooling ' + D.corr[0][1].toFixed(2), {class: 'ann b'}));
  const n2 = hide(T(svg, 500, Y + 180, 'almost none:', {class: 'ann b'})), n2b = hide(T(svg, 500, Y + 198, 'fuel–anaemia', {class: 'ann'})), n2c = hide(T(svg, 500, Y + 216, D.corr[2][4].toFixed(2), {class: 'ann b'}));
  return [
    A => { cells.filter(c => c[0] === c[1]).forEach((c, k) => A.fade(c[2], 1, {d: 300, delay: k * 200})); },
    A => { cells.filter(c => c[0] !== c[1]).forEach((c, k) => A.fade(c[2], 1, {d: 250, delay: k * 70})); },
    A => { A.fade(rowR, 1); A.fade(r01, 1, {delay: 500}); [n1, n1b, n1c].forEach(t => A.fade(t, 1, {delay: 700})); },
    A => { A.fade(r24, 1); [n2, n2b, n2c].forEach(t => A.fade(t, 1, {delay: 200})); A.fade(r05, 1, {delay: 900}); }
  ];
};

/* ---------- STEP 9: groupby state ---------- */
PICS.s9 = function(svg){
  const r = rng(5), sx = lin(12, 62, 170, 625), RY = i => 26 + i * 15.5;
  const ax = S('g', {}, svg); axisX(ax, sx, 360, [[20, '20'], [30, '30'], [40, '40'], [50, '50'], [60, '60']], null, 170, 625);
  const labs = hide(S('g', {}, svg)); D.states.forEach((s, i) => T(labs, 164, RY(i) + 4, s + ' (' + D.stN[i] + ')', {class: 'tiny', 'text-anchor': 'end'}));
  const bihar = hide(rect(svg, 4, RY(0) - 7, 630, 14, {fill: C.mark, 'fill-opacity': .6}));
  const ki = D.states.indexOf('Karnataka');
  const karn = hide(S('g', {}, svg)); rect(karn, 4, RY(ki) - 7, 630, 14, {fill: C.mark, 'fill-opacity': .6});
  const dots = D.stunt.map((v, i) => { const c = S('circle', {r: 2.6, cx: 0, cy: 0, fill: C.blue, 'fill-opacity': .6}, svg); place(c, sx(v), 190 + (r() - .5) * 70); hide(c); return c; });
  const meds = hide(S('g', {}, svg)); D.stMed.forEach((m, i) => path(meds, 'M' + sx(m) + ' ' + (RY(i) - 6) + 'V' + (RY(i) + 6), {stroke: C.ink, 'stroke-width': 3}));
  const red = hide(S('g', {}, svg)); path(red, 'M' + sx(D.med) + ' 14V360', {stroke: C.red, 'stroke-width': 2, 'stroke-dasharray': '6 4'});
  T(red, sx(D.med) + 4, 12, 'all-district median ' + f1(D.med), {class: 'tiny', fill: C.red});
  return [
    A => { dots.forEach((c, i) => A.fade(c, 1, {d: 300, delay: i * 3})); },
    A => { A.fade(labs, 1); dots.forEach((c, i) => A.mv(c, c._x, RY(D.st[i]) + (r() - .5) * 7, {d: 1000, delay: r() * 600})); },
    A => { A.fade(meds, 1); },
    A => { A.fade(red, 1); svg.insertBefore(bihar, svg.firstChild); svg.insertBefore(karn, svg.firstChild); A.fade(bihar, 1, {delay: 500}); A.fade(karn, 1, {delay: 900}); }
  ];
};

/* ---------- STEP 10: pooled vs within vs between ---------- */
PICS.s10 = function(svg, fig){
  const sx = lin(10, 90, 60, 620), sy = lin(10, 62, 330, 20);
  const ax = S('g', {}, svg);
  axisX(ax, sx, 330, [[20, '20'], [40, '40'], [60, '60'], [80, '80']], null, 60, 620);
  axisY(ax, sy, 60, [[20, '20'], [30, '30'], [40, '40'], [50, '50'], [60, '60']], null, 330, 20);
  const big = D.within.map(w => w.s);
  const sidx = D.states.map(s => big.indexOf(s));
  const dots = D.stunt.map((v, i) => hide(S('circle', {cx: sx(D.school[i]), cy: sy(v), r: 3.4, fill: C.grey}, svg)));
  const pool = D0(path(svg, 'M' + sx(12) + ' ' + sy(D.intercept + D.slope * 12) + 'L' + sx(88) + ' ' + sy(D.intercept + D.slope * 88), {stroke: C.red, 'stroke-width': 3.5}));
  const wl = D.within.map((w, k) => D0(path(svg, 'M' + sx(w.x0) + ' ' + sy(w.a + w.b * w.x0) + 'L' + sx(w.x1) + ' ' + sy(w.a + w.b * w.x1), {stroke: STC[k], 'stroke-width': 3.5})));
  const means = D.smx.map((x, i) => hide(S('circle', {cx: sx(x), cy: sy(D.smy[i]), r: 6.5, fill: '#fff', stroke: C.ink, 'stroke-width': 2.5}, svg)));
  const btw = D0(path(svg, 'M' + sx(15) + ' ' + sy(D.bInt + D.bSlope * 15) + 'L' + sx(85) + ' ' + sy(D.bInt + D.bSlope * 85), {stroke: C.ink, 'stroke-width': 3, 'stroke-dasharray': '1'}));
  const l1 = hide(T(svg, 616, 30, 'all districts: r = ' + D.r, {class: 'ann b', fill: C.red, 'text-anchor': 'end'}));
  const l2 = hide(T(svg, 616, 52, 'within states: r = ' + D.rWithin, {class: 'ann b', 'text-anchor': 'end'}));
  const l3 = hide(T(svg, 616, 74, 'between state averages: r = ' + D.rBetween, {class: 'ann b', 'text-anchor': 'end'}));
  const verdict = hide(S('g', {}, svg)); rect(verdict, 300, 250, 316, 54, {fill: '#fff', stroke: C.green, 'stroke-width': 2, rx: 8});
  T(verdict, 312, 272, 'No sign flip, so no Simpson’s paradox.', {class: 'ann b', fill: C.green});
  T(verdict, 312, 292, 'But part of the overall link is between states.', {class: 'ann'});
  const leg = fig.querySelector('.legend');
  if (leg){ leg.innerHTML = ''; D.within.forEach((w, k) => { const s = H('span', '', leg); const sw = H('i', '', s); sw.style.background = STC[k]; s.appendChild(document.createTextNode(w.s + ' (r ' + w.r.toFixed(2) + ')')); }); }
  return [
    A => { dots.forEach((c, i) => A.fade(c, 1, {d: 300, delay: i * 3})); A.draw(pool, {d: 900, delay: 1000}); A.fade(l1, 1, {delay: 1700}); },
    A => { dots.forEach((c, i) => { const k = sidx[D.st[i]]; if (k >= 0) A.paint(c, C.grey, STC[k], {d: 600}); else A.fade(c, .15, {d: 600}); }); A.fade(pool, .35, {d: 600}); },
    A => { wl.forEach((p, k) => A.draw(p, {d: 700, delay: k * 300})); A.fade(l2, 1, {delay: 2400}); },
    A => { dots.forEach(c => A.fade(c, .12, {d: 500})); wl.forEach(p => A.fade(p, .3, {d: 500})); means.forEach((c, i) => A.fade(c, 1, {d: 300, delay: 300 + i * 60})); A.draw(btw, {d: 900, delay: 1700}); A.fade(l3, 1, {delay: 2500}); },
    A => { A.fade(verdict, 1); }
  ];
};

/* ---------- STEP 11: claim + number + so-what (HTML stage) ---------- */
PICS.s11 = function(box){
  const F = [
    ['Stunting is high and varies widely.', 'median ' + f1(D.med) + '%; ' + D.n40 + ' districts at 40% or more', 'Start in Bihar (' + D.by40.Bihar + ') and Gujarat (' + D.by40.Gujarat + ').'],
    ['More schooling for women goes with less stunting.', 'r = ' + D.r + '; ' + Math.abs(D.slope * 10).toFixed(1) + ' points less per 10 points', 'An association, not a cause.'],
    ['Where a district is matters.', 'state medians ' + f1(D.stMed[0]) + '% (' + D.states[0] + ') to ' + f1(D.stMed[D.stMed.length - 1]) + '% (' + D.states[D.states.length - 1] + ')', 'The link is weaker inside states (r = ' + D.rWithin + ').']];
  const rows = F.map((f, i) => { const row = H('div', 'frow', box); H('div', 'fno', row, String(i + 1));
    return ['claim', 'number', 'sowhat'].map((k, j) => { const c = H('div', 'fchip ' + k, row, '<small>' + ['claim', 'number', 'so what / limit'][j] + '</small>' + f[j]); hide(c); return c; }); });
  return rows.map(r => A => { r.forEach((c, j) => A.slide(c, {d: 500, delay: j * 500})); });
};

/* ---------- STEP 12: dashboard panel by panel ---------- */
PICS.s12 = function(svg){
  const P = dashParts(svg);
  const r = rng(9);
  const dts = D.school.map((x, i) => S('circle', {cx: P.scX(x), cy: P.scY(D.stunt[i]), r: 1.7, fill: C.blue, 'fill-opacity': .5}, P.dotsG));
  return [
    A => { A.fade(P.title, 1); },
    A => { P.kpis.forEach((t, i) => A.fade(t, 1, {d: 400, delay: i * 300})); },
    A => { A.fade(P.bars, 1, {d: 200}); revealBars(A, P, 100); },
    A => { A.fade(P.sc, 1); },
    A => { A.fade(P.hist, 1, {d: 200}); revealHist(A, P, 100); },
    A => { A.fade(P.table, 1, {d: 300}); P.rows.forEach((t, i) => A.fade(t, 1, {d: 300, delay: 200 + i * 150})); },
    A => { A.fade(P.src, 1); }
  ];
};

/* ---------- STEP 13: export ---------- */
PICS.s13 = function(svg){
  function fileIcon(g, x, y, name, sub){ path(g, 'M' + x + ' ' + y + 'h176l14 14v66h-190z', {fill: '#fff', stroke: C.fk, 'stroke-width': 2});
    T(g, x + 10, y + 34, name, {class: 'tiny b mono'}); T(g, x + 10, y + 56, sub, {class: 'ann'}); }
  const df = hide(S('g', {}, svg)); rect(df, 10, 70, 120, 120, {fill: C.soft, stroke: C.blue, 'stroke-width': 2, rx: 6});
  T(df, 70, 120, 'df', {class: 'lab big', 'text-anchor': 'middle', fill: C.blue}); T(df, 70, 144, D.n + ' districts', {class: 'ann', 'text-anchor': 'middle'});
  const f1g = hide(S('g', {}, svg)); path(f1g, 'M134 100H176', {stroke: C.ink2, 'stroke-width': 2}); fileIcon(f1g, 182, 50, 'districts_wide_for_calc.csv', D.n + ' rows, one per district');
  const f2g = hide(S('g', {}, svg)); path(f2g, 'M134 160H176', {stroke: C.ink2, 'stroke-width': 2}); T(f2g, 108, 214, 'groupby("State")', {class: 'tiny mono'});
  fileIcon(f2g, 182, 150, 'states_for_calc.csv', D.nStates + ' rows, one per state');
  const calc = hide(S('g', {}, svg)); rect(calc, 380, 20, 254, 260, {fill: '#fff', stroke: C.green, 'stroke-width': 2, rx: 6});
  rect(calc, 380, 20, 254, 26, {fill: C.good || '#1d7a3a'}); T(calc, 392, 38, 'LibreOffice Calc: Dashboard sheet', {class: 'tiny b', fill: '#fff'});
  const F = [['=COUNT(C2:C342)', String(D.n)], ['=MEDIAN(C2:C342)', f1(D.med)], ['=COUNTIF(C2:C342;">=40")', String(D.n40)], ['=CORREL(D2:D342;C2:C342)', String(D.r)]];
  const fr = F.map((f, i) => { const g = hide(S('g', {}, svg)); const y = 62 + i * 52; rect(g, 390, y, 234, 44, {fill: C.sunk, rx: 4});
    T(g, 398, y + 18, f[0], {class: 'tiny mono'}); T(g, 616, y + 37, f[1], {class: 'lab', 'text-anchor': 'end', fill: C.blue}); return g; });
  return [
    A => { A.fade(df, 1); A.fade(f1g, 1, {delay: 500}); },
    A => { A.fade(f2g, 1); },
    A => { A.fade(calc, 1); fr.forEach((g, i) => A.fade(g, 1, {d: 300, delay: 400 + i * 400})); }
  ];
};

/* ---------- start the players ---------- */
document.querySelectorAll('figure.anim').forEach(fig => {
  const def = PICS[fig.getAttribute('data-pic')];
  if (!def) return;
  try { new Player(fig, def); } catch (e) { const p = fig.querySelector('.caps'); if (p) p.insertAdjacentHTML('beforebegin', '<p class="note">This picture could not start in your browser. The numbered captions still explain it.</p>'); }
});

/* ---------- copy buttons ---------- */
document.querySelectorAll('.code .copy').forEach(b => b.addEventListener('click', () => {
  const raw = b.closest('.code').querySelector('.raw').value;
  const done = m => { b.textContent = m; setTimeout(() => { b.textContent = 'Copy'; }, 1800); };
  try {
    navigator.clipboard.writeText(raw).then(() => done('Copied ✓'), () => done('Copy blocked: select the code by hand'));
  } catch (e) { done('Copy blocked: select the code by hand'); }
}));

/* ---------- line by line: click a line to highlight it in the code ---------- */
function lightLines(card, a, nn, li){
  const code = card.querySelector('.code');
  card.querySelectorAll('.ln.on').forEach(x => x.classList.remove('on'));
  card.querySelectorAll('.lbl li.on').forEach(x => x.classList.remove('on'));
  if (li) li.classList.add('on');
  let first = null;
  for (let k = a; k < a + nn; k++){ const ln = code.querySelector('.ln[data-l="' + k + '"]'); if (ln){ ln.classList.add('on'); if (!first) first = ln; } }
  const box = code.querySelector('.codewrap');
  if (first && box.scrollHeight > box.clientHeight + 4) box.scrollTo({top: Math.max(0, first.offsetTop - 60), behavior: RM ? 'auto' : 'smooth'});
}
document.querySelectorAll('.lbl li').forEach(li => {
  const go = () => lightLines(li.closest('.card'), +li.dataset.l, +li.dataset.n, li);
  li.addEventListener('click', go);
  li.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' '){ e.preventDefault(); go(); } });
});
document.querySelectorAll('.code .ln').forEach(ln => ln.addEventListener('click', () => {
  const card = ln.closest('.card'), k = +ln.dataset.l;
  const li = Array.from(card.querySelectorAll('.lbl li')).find(x => k >= +x.dataset.l && k < +x.dataset.l + +x.dataset.n);
  if (li) lightLines(card, +li.dataset.l, +li.dataset.n, li);
}));

/* ---------- dashboard tour: click-to-reveal callouts ---------- */
const tour = document.getElementById('tour');
if (tour){
  const fr = tour.querySelector('.dashframe');
  const d = D.dash, k = d.kpi;
  const BOX = {
    1: {l: 1, t: 1.2, w: 98, h: 5}, 2: {l: 1, t: 6.6, w: 98, h: 4},
    3: {l: k[0].l - 1, t: k[0].t - 1, w: k[3].l + k[3].w - k[0].l + 2, h: k[0].h + 2},
    4: {l: k[2].l - .6, t: k[2].t - .6, w: k[2].w + 1.2, h: k[2].h + 1.2},
    5: {l: 1, t: d.bars.t - 4, w: d.bars.l + d.bars.w - 1, h: d.bars.h + 8},
    6: {l: d.scatter.l - 4, t: d.scatter.t - 4, w: d.scatter.w + 5, h: d.scatter.h + 8},
    7: {l: d.hist.l - 4, t: d.hist.t - 4, w: d.hist.w + 5, h: d.hist.h + 8},
    8: {l: d.table.l - .5, t: d.table.t - 4, w: d.table.w + 1, h: d.table.h},
    9: {l: 1, t: 96.6, w: 98, h: 3.2}
  };
  Object.keys(BOX).forEach(key => {
    const b = BOX[key];
    const bx = H('div', 'hbox', fr); bx.dataset.k = key;
    bx.style.left = b.l + '%'; bx.style.top = b.t + '%'; bx.style.width = b.w + '%'; bx.style.height = b.h + '%';
    const bt = H('button', 'hs', fr, key); bt.type = 'button'; bt.dataset.k = key; bt.setAttribute('aria-label', 'Show callout ' + key);
    bt.style.left = 'calc(' + b.l + '% - 6px)'; bt.style.top = 'calc(' + b.t + '% - 6px)';
    bt.addEventListener('click', () => reveal(key, true));
  });
  function reveal(key, scroll){
    tour.querySelectorAll('.hbox').forEach(x => x.classList.toggle('cur', x.dataset.k === key));
    tour.querySelectorAll('.hs').forEach(x => x.classList.toggle('cur', x.dataset.k === key));
    const li = tour.querySelector('.callouts li[data-k="' + key + '"]');
    tour.querySelectorAll('.callouts li').forEach(x => x.classList.remove('cur'));
    if (li){ li.classList.add('shown', 'cur'); if (scroll) li.scrollIntoView({block: 'nearest', behavior: RM ? 'auto' : 'smooth'}); }
  }
  tour.querySelectorAll('.callouts li').forEach(li => li.addEventListener('click', () => reveal(li.dataset.k, false)));
  const all = tour.querySelector('.showall');
  if (all) all.addEventListener('click', () => { tour.querySelectorAll('.callouts li').forEach(x => x.classList.add('shown')); });
}

/* ---------- step links: mark the section in view ---------- */
const links = Array.from(document.querySelectorAll('.steps a'));
if ('IntersectionObserver' in window && links.length){
  const io = new IntersectionObserver(es => { es.forEach(e => { if (e.isIntersecting){ links.forEach(a => a.classList.toggle('cur', a.getAttribute('href') === '#' + e.target.id));
    const cur = links.find(a => a.classList.contains('cur')); if (cur && cur.parentElement.scrollWidth > cur.parentElement.clientWidth) cur.parentElement.scrollTo({left: cur.offsetLeft - 40, behavior: RM ? 'auto' : 'smooth'}); } }); }, {rootMargin: '-45% 0px -50% 0px'});
  links.forEach(a => { const t = document.querySelector(a.getAttribute('href')); if (t) io.observe(t); });
}
}
