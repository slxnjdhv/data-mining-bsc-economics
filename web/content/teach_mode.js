
/* ---------------- Teach mode, reveal, keyboard, materials ---------------- */
function setPoints(block, n){ const lis = block.querySelectorAll(".points li"); block.dataset.shown = n;
  lis.forEach((li,i)=>li.classList.toggle("pending", i >= n));
  const b = block.querySelector(".nextpt"); if (b) b.textContent = n >= lis.length ? "All points shown" : `Next point (${n} of ${lis.length})`; }
function teachOn(on){ document.body.classList.toggle("teaching", on); $("#teachBtn").setAttribute("aria-pressed", on); store.set("w1-teach", on);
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
teachOn(!!store.get("w1-teach", false));
["mon","tue","wed"].forEach(d=>{ const head = $(`.day[data-day="${d}"] .dayhead`); if (!head) return;
  const box = document.createElement("div"); box.className = "mats";
  box.innerHTML = `<div class="lab-title">Your materials for this day (saved in this browser)</div><ul></ul>
    <form><input type="text" placeholder="Title, e.g. Slides for Monday" aria-label="Material title"><input type="text" placeholder="https://…" aria-label="Material link"><button class="btn small" type="submit">Add</button></form>`;
  head.appendChild(box); const key = "w1-mats-"+d;
  const draw = () => { const items = store.get(key, []);
    box.querySelector("ul").innerHTML = items.length ? items.map((m,i)=>`<li><a href="${esc(m.u)}" target="_blank" rel="noopener">${esc(m.t)}</a><button class="btn small" data-x="${i}" type="button" aria-label="Remove ${esc(m.t)}">Remove</button></li>`).join("") : '<li class="note">Add links to slides, videos, readings or LMS pages you use with this session.</li>';
    box.querySelectorAll("[data-x]").forEach(b=>b.addEventListener("click",()=>{ const it = store.get(key, []); it.splice(+b.dataset.x,1); store.set(key,it); draw(); })); };
  box.querySelector("form").addEventListener("submit", e=>{ e.preventDefault(); const [t,u] = box.querySelectorAll("input");
    const url = u.value.trim(); if (!/^https?:\/\//i.test(url)){ u.value = ""; u.placeholder = "Start the link with https://"; u.focus(); return; }
    const it = store.get(key, []); it.push({t: t.value.trim() || url, u: url}); store.set(key, it); t.value = ""; u.value = ""; draw(); });
  draw(); });
