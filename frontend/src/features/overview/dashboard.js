import { patch, shown } from "../../shell/layout.js";

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const PC = "http://127.0.0.1:3100/AJA/issues/";
const fmtDay = new Intl.DateTimeFormat("tr-TR", { day: "numeric", month: "short" });
const fmtTime = new Intl.DateTimeFormat("tr-TR", { hour: "2-digit", minute: "2-digit" });
const fmtTip = new Intl.DateTimeFormat("tr-TR", { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" });
// Fixed categorical order (validated reference slots 1-4): colour follows the status, never its rank.
const ST = [
  { key: "in_progress", label: "Sürüyor", color: "var(--sb-series-1)" },
  { key: "blocked", label: "Başka işi bekliyor", color: "var(--sb-series-2)" },
  { key: "in_review", label: "İncelemede", color: "var(--sb-series-3)" },
  { key: "todo", label: "Sırada", color: "var(--sb-series-4)" },
];
const STATUS_TR = { todo: "Sırada", in_progress: "Sürüyor", in_review: "İncelemede", blocked: "Bekliyor", done: "Bitti", cancelled: "İptal", backlog: "Birikimde" };
const AGENT_TR = { running: "çalışıyor", idle: "boşta", paused: "durdu", error: "hata" };
const TEAMS = ["Hepsi", "Team A", "Team B", "Team SAFe", "Diğer"];
const SORTS = [["load", "Çok iş"], ["blocked", "Çok bekleyen"], ["name", "Ada göre"]];
const REFRESH_MS = 30000;

// Per-viewer conveniences only; the page works without storage.
const store = { get(k, d) { try { return localStorage.getItem("safeboard." + k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("safeboard." + k, v); } catch {} } };
let team = TEAMS.includes(store.get("team", "Hepsi")) ? store.get("team", "Hepsi") : "Hepsi", sort = store.get("sort", "load"), query = "", paused = store.get("paused", "0") === "1";
let last = null, lastAt = 0, timer = null;

function niceMax(v) { const p = Math.pow(10, Math.floor(Math.log10(Math.max(v, 1)))); return Math.ceil(v / p) * p || 10; }
function axes(W, H, m, max, steps = 4) {
  let s = "";
  for (let k = 0; k <= steps; k++) {
    const v = Math.round((max * k) / steps), y = m.t + (1 - v / max) * (H - m.t - m.b);
    s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}" stroke="${k ? "var(--sb-grid)" : "var(--sb-axis)"}"/><text x="${m.l - 8}" y="${y + 5}" text-anchor="end">${v}</text>`;
  }
  return s;
}
function attachTip(box, hits) {
  const tip = box.querySelector(".tip");
  box.querySelectorAll("[data-i]").forEach((el) => {
    el.addEventListener("pointerenter", () => {
      const h = hits[el.dataset.i];
      tip.innerHTML = h.html;
      tip.style.left = Math.min(Math.max(h.x, 80), box.clientWidth - 80) + "px";
      tip.style.top = h.y - 10 + "px";
      tip.classList.add("on");
      if (h.onShow) h.onShow();
    });
    el.addEventListener("pointerleave", () => { tip.classList.remove("on"); const g = box.querySelector(".guide"); if (g) g.setAttribute("opacity", 0); });
  });
}

function burnChart(box, pts) {
  const W = Math.max(200, Math.floor(box.getBoundingClientRect().width)), H = 240, m = { l: 40, r: 12, t: 16, b: 32 };
  const max = niceMax(Math.max(...pts.map((p) => p.open)));
  const x = (i) => m.l + (i / Math.max(1, pts.length - 1)) * (W - m.l - m.r);
  const y = (v) => m.t + (1 - v / max) * (H - m.t - m.b);
  const line = pts.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.open).toFixed(1)}`).join("");
  const area = `${line}L${x(pts.length - 1)},${y(0)}L${x(0)},${y(0)}Z`;
  const every = Math.max(2, Math.ceil(pts.length / (W / 80)));
  let ticks = "";
  pts.forEach((p, i) => { if (i % every === 0 && i < pts.length - 2) ticks += `<text x="${x(i)}" y="${H - 8}" text-anchor="middle">${fmtDay.format(new Date(p.t))}</text>`; });
  const lp = pts[pts.length - 1], slot = (W - m.l - m.r) / Math.max(1, pts.length - 1);
  let hits = "";
  pts.forEach((p, i) => { hits += `<rect data-i="${i}" x="${x(i) - slot / 2}" y="${m.t}" width="${slot}" height="${H - m.t - m.b}" fill="transparent"/>`; });
  const html = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Kalan iş çizgisi. Şu an ${lp.open} iş bitmedi.">
    <defs><linearGradient id="burn-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--sb-series-1)" stop-opacity=".22"/><stop offset="1" stop-color="var(--sb-series-1)" stop-opacity="0"/></linearGradient></defs>
    ${axes(W, H, m, max)}${ticks}<path d="${area}" fill="url(#burn-fill)"/><path d="${line}" fill="none" stroke="var(--sb-series-1)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
    <line class="guide" x1="0" x2="0" y1="${m.t}" y2="${H - m.b}" stroke="var(--sb-axis)" opacity="0"/>
    <circle class="pt" r="5" cx="${x(pts.length - 1)}" cy="${y(lp.open)}" fill="var(--sb-series-1)" stroke="var(--sb-surface)" stroke-width="2"/>
    <text x="${x(pts.length - 1) - 10}" y="${y(lp.open) - 2}" text-anchor="end" style="fill:var(--sb-ink);font-weight:600">${lp.open}</text>${hits}</svg><div class="tip"></div>`;
  patch(box, html, "auto", () => {
  const guide = box.querySelector(".guide"), pt = box.querySelector(".pt");
  attachTip(box, pts.map((p, i) => ({ x: x(i), y: y(p.open), html: `<b>${p.open}</b> iş bitmedi<br>${fmtTip.format(new Date(p.t))}`,
    onShow: () => { guide.setAttribute("x1", x(i)); guide.setAttribute("x2", x(i)); guide.setAttribute("opacity", 1); pt.setAttribute("cx", x(i)); pt.setAttribute("cy", y(p.open)); } })));
  });
}

function dailyChart(box, days) {
  const W = Math.max(200, Math.floor(box.getBoundingClientRect().width)), H = 240, m = { l: 40, r: 8, t: 16, b: 32 };
  const max = niceMax(Math.max(...days.flatMap((d) => [d.new, d.done])));
  const slot = (W - m.l - m.r) / days.length, bw = Math.max(3, Math.min(14, slot / 2 - 3));
  const y = (v) => m.t + (1 - v / max) * (H - m.t - m.b), base = y(0);
  const bar = (x0, v, c) => { const h = Math.max(0, base - y(v)); if (!h) return ""; const r = Math.min(4, bw / 2, h); return `<path d="M${x0},${base}V${base - h + r}Q${x0},${base - h} ${x0 + r},${base - h}H${x0 + bw - r}Q${x0 + bw},${base - h} ${x0 + bw},${base - h + r}V${base}Z" fill="${c}"/>`; };
  const every = Math.max(1, Math.ceil(days.length / (W / 70)));
  let s = axes(W, H, m, max), hits = "";
  days.forEach((d, i) => {
    const cx = m.l + i * slot + slot / 2;
    s += bar(cx - bw - 1, d.new, "var(--sb-series-2)") + bar(cx + 1, d.done, "var(--sb-series-3)");
    if (i % every === 0) s += `<text x="${cx}" y="${H - 8}" text-anchor="middle">${fmtDay.format(new Date(d.d))}</text>`;
    hits += `<rect data-i="${i}" x="${m.l + i * slot}" y="${m.t}" width="${slot}" height="${H - m.t - m.b}" fill="transparent"/>`;
  });
  const t = days[days.length - 1];
  patch(box, `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Bugün ${t.new} iş açıldı, ${t.done} iş bitti.">${s}${hits}</svg><div class="tip"></div>`, "auto", () => attachTip(box, days.map((d, i) => ({ x: m.l + i * slot + slot / 2, y: y(Math.max(d.new, d.done)), html: `${fmtDay.format(new Date(d.d))}<br>Açılan <b>${d.new}</b>, biten <b>${d.done}</b>` }))));
}

const kpi = (v, l, cls = "") => `<div class="kpi"><span class="v num ${cls}">${v}</span><span class="l">${l}</span></div>`;
function ciPill(state) {
  if (state === "success") return `<span class="pill good">✓ Main yeşil</span>`;
  if (state === "failure") return `<span class="pill bad">✕ Main kırmızı</span>`;
  if (state === "bilinmiyor") return `<span class="pill idle">– CI yok</span>`;
  return `<span class="pill warn">● CI çalışıyor</span>`;
}
const segBtns = (items, cur, kind) => items.map(([v, l]) => `<button type="button" aria-pressed="${v === cur}" data-key="${kind}:${esc(v)}" data-v="${esc(v)}">${esc(l)}</button>`).join("");

function renderLoad(source = "auto") {
  patch($("teams"), segBtns(TEAMS.map((t) => [t, t]), team, "team"), source);
  patch($("sorts"), segBtns(SORTS, sort, "sort"), source);
  patch($("load-key"), ST.map((s) => `<span><i style="background:${s.color}"></i>${s.label}</span>`).join(""));
  const tot = (r) => ST.reduce((a, s) => a + r[s.key], 0);
  const q = query.toLocaleLowerCase("tr");
  let rows = (last?.paperclip?.workload || []).filter((r) => (team === "Hepsi" || r.team === team) && (!q || r.name.toLocaleLowerCase("tr").includes(q)));
  rows = rows.slice().sort(sort === "name" ? (a, b) => a.name.localeCompare(b.name, "tr") : sort === "blocked" ? (a, b) => b.blocked - a.blocked || tot(b) - tot(a) : (a, b) => tot(b) - tot(a));
  const max = Math.max(1, ...rows.map(tot));
  patch($("load"), rows.map((r) => {
    const segs = ST.filter((s) => r[s.key]).map((s) => `<span style="width:${(r[s.key] / max) * 100}%;background:${s.color}" title="${s.label}: ${r[s.key]}"></span>`).join("");
    const parts = ST.filter((s) => r[s.key]).map((s) => `${s.label} ${r[s.key]}`).join(", ");
    return `<div class="agent"><span class="nm"><span class="st ${esc(r.state)}" aria-hidden="true"></span>${esc(r.name)}<span class="muted">${esc(AGENT_TR[r.state] || "")}</span></span>
      <span class="tot">${tot(r)} iş</span><div class="track" role="img" aria-label="${esc(r.name)}: ${parts}">${segs}</div></div>`;
  }).join("") || `<p class="empty">Bu seçime uyan ajan yok. Süzgeci ya da aramayı değiştirin.</p>`, source);
}

function onSeg(id, apply) {
  $(id).addEventListener("click", (e) => { const b = e.target.closest("button[data-v]"); if (!b) return; apply(b.dataset.v); renderLoad("user"); });
}
onSeg("teams", (v) => { team = v; store.set("team", v); });
onSeg("sorts", (v) => { sort = v; store.set("sort", v); });
$("q").addEventListener("input", (e) => { query = e.target.value.trim(); renderLoad("user"); });

function render(d, source = "auto") {
  // Offline, the service worker returns the last data read; its age comes from the data itself.
  last = d; lastAt = Date.parse(d.at) || Date.now();
  $("live").classList.remove("stale");
  patch($("errors"), (d.errors || []).map((e) => `<p class="err">${esc(e)}</p>`).join(""));
  const pc = d.paperclip, gh = d.github || [];
  if (pc) {
    const s = pc.status, open = ST.reduce((a, x) => a + (s[x.key] || 0), 0) + (s.backlog || 0);
    patch($("open"), String(open));
    const ago = pc.burn[Math.max(0, pc.burn.length - 5)].open, diff = open - ago;
    patch($("delta"), `<span class="delta ${diff > 0 ? "up" : diff < 0 ? "down" : "flat"}">${diff > 0 ? "▲" : diff < 0 ? "▼" : "■"} ${Math.abs(diff)} iş, son 24 saatte</span>`);
    $("stack").setAttribute("aria-label", ST.map((x) => `${x.label} ${s[x.key] || 0}`).join(", "));
    patch($("stack"), ST.filter((x) => s[x.key]).map((x) => `<span style="flex:${s[x.key]};background:${x.color}" title="${x.label}: ${s[x.key]}"></span>`).join(""));
    patch($("legend"), ST.map((x) => `<div><span class="k"><i style="background:${x.color}"></i>${x.label}</span><span class="v num">${s[x.key] || 0}</span></div>`).join(""));
    const today = pc.daily[pc.daily.length - 1], ratio = d.machine.load / d.machine.cpus;
    const total = Object.values(pc.agents).reduce((a, b) => a + b, 0);
    patch($("kpis"), [
      kpi(today.done, "Bugün biten iş", "good"),
      kpi(today.new, "Bugün açılan iş"),
      kpi(gh.reduce((a, r) => a + r.merged24, 0), "Son 24 saatte birleşen PR"),
      kpi(`${pc.agents.running || 0}<span class="muted"> / ${total}</span>`, "Çalışan ajan"),
      kpi(pc.staleBlocked, "3 günden uzun bekleyen iş", pc.staleBlocked ? "warn" : ""),
      kpi(d.machine.load, `Makine yükü, ${d.machine.cpus} işlemci`, ratio > 4 ? "bad" : ratio > 1.5 ? "warn" : "good"),
    ].join(""));
    const bmax = Math.max(1, ...pc.blocked.map((r) => r.count));
    patch($("blocked"), pc.blocked.map((r) => `<div class="row">
      <div class="row-top"><span class="row-title">${/^AJA-/.test(r.id) ? `<a href="${PC}${esc(r.id)}" target="_blank" rel="noopener" data-key="b:${esc(r.id)}">${esc(r.id)}</a>` : `<b>${esc(r.id)}</b> `}${esc(r.title)}</span><span class="row-count">${r.count}</span></div>
      <div class="track" aria-hidden="true"><span style="width:${(r.count / bmax) * 100}%;background:var(--sb-series-2)"></span></div>
      <div class="row-meta"><span class="pill ${r.status === "todo" ? "warn" : r.status === "blocked" ? "bad" : "idle"}">${esc(STATUS_TR[r.status] || "Engel yazılmamış")}</span><span>${esc(r.owner || "Sahibi yok")}</span></div></div>`).join("") || `<p class="empty">Bekleyen iş yok.</p>`);
    patch($("recent"), pc.recent.map((r) => `<li><time datetime="${r.at}">${fmtTime.format(new Date(r.at))}</time><span><a href="${PC}${esc(r.id)}" target="_blank" rel="noopener" data-key="r:${esc(r.id)}">${esc(r.id)}</a>${esc(r.title)}</span></li>`).join(""));
    renderLoad();
  }
  const segs = [["yeşil", "Geçti", "var(--sb-series-3)"], ["sürüyor", "Çalışıyor", "var(--sb-series-1)"], ["kırmızı", "Düştü", "var(--sb-series-2)"], ["yok", "Test yok", "var(--sb-axis)"]];
  patch($("repos"), gh.map((r) => {
    const c = r.checks;
    return `<section class="card" aria-label="${esc(r.repo)}">
      <div class="card-head"><div><span class="repo-name">${esc(r.repo)}</span></div>${ciPill(r.main)}</div>
      <div class="facts"><div><span class="v num">${r.open}</span><span class="l">Açık PR</span></div><div><span class="v num">${r.merged}</span><span class="l">Birleşen PR</span></div><div><span class="v num">${r.autoMerge}</span><span class="l">auto-merge etiketli</span></div></div>
      <span class="sub">Açık PR'ların test durumu</span>
      <div class="stack" role="img" aria-label="${segs.map(([k, l]) => `${l} ${c[k] || 0}`).join(", ")}">${segs.filter(([k]) => c[k]).map(([k, l, col]) => `<span style="flex:${c[k]};background:${col}" title="${l}: ${c[k]}"></span>`).join("")}</div>
      <div class="series-key">${segs.map(([k, l, col]) => `<span><i style="background:${col}"></i>${l} ${c[k] || 0}</span>`).join("")}</div>
      <ul class="merged">${r.latest.slice(0, 3).map((p) => `<li><a href="${esc(p.url)}" target="_blank" rel="noopener" data-key="p:${esc(r.repo)}:${p.n}">#${p.n}</a><span>${esc(p.title)}</span></li>`).join("") || "<li><span>Henüz birleşen PR yok.</span></li>"}</ul>
      <a class="btn ghost" href="${esc(r.url)}" target="_blank" rel="noopener" style="justify-self:start">Bütün PR'ları GitHub'da aç</a>
    </section>`;
  }).join(""));
}

function tickAgo() {
  if (!lastAt) return;
  const s = Math.round((Date.now() - lastAt) / 1000);
  $("ago").textContent = paused ? "Yenileme durdu" : s < 5 ? "Az önce güncellendi" : s < 60 ? `${s} sn önce güncellendi` : `${Math.round(s / 60)} dk önce güncellendi`;
  $("live").classList.toggle("paused", paused);
}
const SNAP = "snapshot.v1";
function readSnap() { try { return JSON.parse(sessionStorage.getItem(SNAP) || localStorage.getItem("safeboard." + SNAP) || "null"); } catch { return null; } }
function writeSnap(v) { const t = JSON.stringify(v); try { sessionStorage.setItem(SNAP, t); } catch {} try { localStorage.setItem("safeboard." + SNAP, t); } catch {} }
async function load(manual = false) {
  $("refresh").disabled = true;
  const umbrella = Promise.all([loadUmbrellaRuns(), loadStoppedGroups()]);
  try {
    const [main, bd] = await Promise.all([
      fetch("/api/data", { cache: "no-store" }).then((r) => r.json()),
      fetch(`/api/burndown?team=${encodeURIComponent(bdTeam)}`, { cache: "no-store" }).then((r) => r.json()).catch(() => ({ error: "Burndown verisi alınamadı." })),
    ]);
    render(main, manual ? "user" : "auto");
    if (bd.team === bdTeam || bd.error) { bdData = bd; renderBurndown(manual ? "user" : "auto"); }
    writeSnap({ main, bd, team: bdTeam });
    if (manual) $("announce").textContent = "Pano yenilendi.";
  } catch {
    $("live").classList.add("stale"); $("ago").textContent = "Sunucuya ulaşılamadı";
  } finally { await umbrella; $("refresh").disabled = false; tickAgo(); }
}
function schedule() { clearInterval(timer); if (!paused) timer = setInterval(() => { if (!document.hidden) load(); }, REFRESH_MS); }
$("refresh").addEventListener("click", () => load(true));
$("pause").addEventListener("click", () => {
  paused = !paused; store.set("paused", paused ? "1" : "0");
  $("pause").setAttribute("aria-pressed", String(paused)); $("pause").textContent = paused ? "Sürdür" : "Durdur";
  schedule(); tickAgo();
});
$("pause").setAttribute("aria-pressed", String(paused)); $("pause").textContent = paused ? "Sürdür" : "Durdur";
document.addEventListener("visibilitychange", () => { if (!document.hidden && !paused && Date.now() - lastAt > REFRESH_MS) load(); });
setInterval(tickAgo, 1000);

// Highlight the section in view without moving the page.
const navLinks = [...document.querySelectorAll(".nav a")];
navLinks.forEach((a) => new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) navLinks.forEach((n) => n.setAttribute("aria-current", String(n === a))); }), { rootMargin: "-35% 0px -60% 0px" }).observe($(a.dataset.sec)));

// ---------------------------------------------------------------------------
// Sprint burndown. Counts work items in the sprint; no estimate is invented.
// ---------------------------------------------------------------------------
const fmtLong = new Intl.DateTimeFormat("tr-TR", { day: "numeric", month: "long", year: "numeric", weekday: "long" });
const fmtWd = new Intl.DateTimeFormat("tr-TR", { day: "numeric", month: "short", weekday: "short" });
let bdTeam = TEAMS.includes(store.get("bdTeam", "Hepsi")) ? store.get("bdTeam", "Hepsi") : "Hepsi";
let bdData = null;
const dOf = (iso) => new Date(iso + "T12:00:00");

function bdModel(b) {
  const days = b.days, n = days.length;
  const past = days.filter((x) => !x.future);
  const now = past[past.length - 1];
  const startScope = past.length ? past[0].scope : 0;
  // Ideal line: one straight line from today's total scope at sprint start to zero at sprint end.
  const idealAt = (k) => Math.round(now.scope * (1 - k / n));
  const ideal = days.map((x, i) => idealAt(i + 1));
  const dayNo = past.length, left = n - dayNo;
  const doneTotal = past.reduce((a, x) => a + x.done, 0), added = past.reduce((a, x) => a + x.added, 0), removed = past.reduce((a, x) => a + x.removed, 0);
  const last3 = past.slice(-3), pace = last3.length ? Math.round(last3.reduce((a, x) => a + x.done, 0) / last3.length) : 0;
  const need = left > 0 ? Math.ceil(now.remaining / left) : now.remaining;
  const gap = now.remaining - idealAt(past.length);
  return { days, n, past, now, startScope, ideal, idealAt, dayNo, left, doneTotal, added, removed, pace, need, gap };
}

function bdChart(box, m, source = "auto") {
  const W = Math.max(260, Math.floor(box.getBoundingClientRect().width)), H = 400;
  const pad = { l: 44, r: 16, t: 24, b: 128 }, bandH = 80, bandTop = H - pad.b + 34;
  const plotH = H - pad.t - pad.b;
  const max = niceMax(Math.max(...m.past.map((x) => x.scope), 10));
  const step = (W - pad.l - pad.r) / m.n;
  const xc = (i) => pad.l + step * i + step / 2;
  const xEdge = (i) => pad.l + step * i;
  const y = (v) => pad.t + (1 - v / max) * plotH;
  let g = "";
  for (let k = 0; k <= 4; k++) { const v = Math.round((max * k) / 4); g += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${y(v)}" y2="${y(v)}" stroke="${k ? "var(--sb-grid)" : "var(--sb-axis)"}"/><text x="${pad.l - 8}" y="${y(v) + 5}" text-anchor="end">${v}</text>`; }
  // future shading and today marker
  const ti = m.dayNo - 1;
  g += `<rect x="${xEdge(m.dayNo)}" y="${pad.t}" width="${Math.max(0, W - pad.r - xEdge(m.dayNo))}" height="${plotH}" fill="var(--sb-surface-2)" opacity=".55"/>`;
  g += `<line x1="${xc(ti)}" x2="${xc(ti)}" y1="${pad.t - 6}" y2="${bandTop + bandH}" stroke="var(--sb-ink-2)" stroke-dasharray="2 4"/>`;
  g += `<text x="${xc(ti)}" y="${pad.t - 8}" text-anchor="middle" style="fill:var(--sb-ink);font-weight:600">Bugün</text>`;
  // ideal (dashed, whole sprint)
  const idealPath = `M${pad.l},${y(m.now.scope)}L${W - pad.r},${y(0)}`;
  g += `<path d="${idealPath}" fill="none" stroke="var(--sb-ink-2)" stroke-width="1.5" stroke-dasharray="6 5"/>`;
  // scope (step line)
  let sp = `M${pad.l},${y(m.past[0].scope - m.past[0].added + m.past[0].removed)}`;
  m.past.forEach((x, i) => { sp += `L${xEdge(i)},${y(x.scope)}L${xEdge(i + 1)},${y(x.scope)}`; });
  g += `<path d="${sp}" fill="none" stroke="var(--sb-muted)" stroke-width="2" stroke-linejoin="round"/>`;
  g += `<text x="${xEdge(ti + 1) + 6}" y="${y(m.now.scope) + 5}" style="fill:var(--sb-ink-2)">Kapsam ${m.now.scope}</text>`;
  // remaining (area + line + points)
  const rl = m.past.map((x, i) => `${i ? "L" : "M"}${xc(i)},${y(x.remaining)}`).join("");
  g += `<path d="${rl}L${xc(ti)},${y(0)}L${xc(0)},${y(0)}Z" fill="url(#bd-fill)"/>`;
  g += `<path d="${rl}" fill="none" stroke="var(--sb-series-1)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`;
  m.past.forEach((x, i) => { g += `<circle cx="${xc(i)}" cy="${y(x.remaining)}" r="${i === ti ? 5 : 3.5}" fill="var(--sb-series-1)" stroke="var(--sb-surface)" stroke-width="2"/>`; });
  g += `<text x="${xc(ti) + 10}" y="${y(m.now.remaining) + 5}" style="fill:var(--sb-ink);font-weight:600">${m.now.remaining}</text>`;
  // daily band: done above the band axis, added below
  const bmax = Math.max(1, ...m.past.flatMap((x) => [x.done, x.added]));
  const mid = bandTop + bandH / 2, bh = (v) => (v / bmax) * (bandH / 2 - 2), bw = Math.max(4, Math.min(18, step * 0.5));
  g += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${mid}" y2="${mid}" stroke="var(--sb-axis)"/>`;
  g += `<text x="${pad.l - 8}" y="${mid - bandH / 4 + 5}" text-anchor="end">+</text><text x="${pad.l - 8}" y="${mid + bandH / 4 + 5}" text-anchor="end">−</text>`;
  m.past.forEach((x, i) => {
    if (x.done) g += `<rect x="${xc(i) - bw / 2}" y="${mid - bh(x.done) - 1}" width="${bw}" height="${bh(x.done)}" rx="2" fill="var(--sb-series-3)"/>`;
    if (x.added) g += `<rect x="${xc(i) - bw / 2}" y="${mid + 1}" width="${bw}" height="${bh(x.added)}" rx="2" fill="var(--sb-series-2)"/>`;
  });
  g += `<text x="${xc(ti) + bw / 2 + 6}" y="${mid - 8}">${m.now.done} biten</text><text x="${xc(ti) + bw / 2 + 6}" y="${mid + 20}">${m.now.added} eklenen</text>`;
  // x labels
  const every = Math.max(1, Math.ceil(m.n / Math.max(1, (W - pad.l - pad.r) / 64)));
  m.days.forEach((x, i) => { if (i % every === 0 || i === m.n - 1) g += `<text x="${xc(i)}" y="${H - pad.b + 20}" text-anchor="middle">${fmtDay.format(dOf(x.d))}</text>`; });
  let hits = "";
  m.days.forEach((x, i) => { hits += `<rect data-i="${i}" x="${xEdge(i)}" y="${pad.t}" width="${step}" height="${H - pad.t}" fill="transparent"/>`; });
  const label = `Sprint burndown. ${m.n} günün ${m.dayNo}. günü. Kalan iş ${m.now.remaining}, ideal ${m.ideal[ti]}.`;
  const html = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${label}"><defs><linearGradient id="bd-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--sb-series-1)" stop-opacity=".18"/><stop offset="1" stop-color="var(--sb-series-1)" stop-opacity="0"/></linearGradient></defs>${g}
    <line class="guide" x1="0" x2="0" y1="${pad.t}" y2="${bandTop + bandH}" stroke="var(--sb-ink-2)" opacity="0"/>${hits}</svg><div class="tip"></div>`;
  patch(box, html, source, () => {
    const guide = box.querySelector(".guide");
    attachTip(box, m.days.map((x, i) => ({
      x: xc(i), y: x.future ? y(m.ideal[i]) : y(x.remaining),
      html: x.future
        ? `<b>${fmtWd.format(dOf(x.d))}</b><br>Henüz gelmedi<br>İdeal kalan: <b>${m.ideal[i]}</b>`
        : `<b>${fmtWd.format(dOf(x.d))}</b><br>Kalan: <b>${x.remaining}</b> · İdeal: ${m.ideal[i]}<br>Kapsam: ${x.scope}<br>Biten: ${x.done} · Eklenen: ${x.added}${x.removed ? ` · Çıkarılan: ${x.removed}` : ""}`,
      onShow: () => { guide.setAttribute("x1", xc(i)); guide.setAttribute("x2", xc(i)); guide.setAttribute("opacity", 1); },
    })));
  });
}

function renderBurndown(source = "auto") {
  const b = bdData;
  patch($("bd-teams"), segBtns(TEAMS.filter((t) => t !== "Diğer").map((t) => [t, t]), bdTeam, "bd"), source);
  if (!b || b.error) { patch($("bd-verdict"), esc(b?.error || "Burndown yükleniyor."), source); return; }
  const m = bdModel(b), sp = b.sprint;
  patch($("bd-when"), `${esc(sp.name)}: ${fmtLong.format(dOf(sp.start))} ile ${fmtLong.format(dOf(sp.end))} arası. Bugün ${m.n} günün ${m.dayNo}. günü.${sp.source === "varsayılan" ? " Bu takvim varsayılandır." : ""}`, source);
  const st = (v, l, cls = "") => `<div class="kpi"><span class="v num ${cls}">${v}</span><span class="l">${l}</span></div>`;
  patch($("bd-stats"), [
    st(m.now.remaining, "Kalan iş"),
    st(m.doneTotal, "Sprintte biten", "good"),
    st(m.now.scope, `Kapsam, ilk gün ${m.startScope}`),
    st(`+${m.added}`, `Sonradan eklenen${m.removed ? `, çıkarılan ${m.removed}` : ""}`, m.added > m.doneTotal ? "warn" : ""),
    st(m.need, "Günde bitmesi gereken"),
    st(m.pace, "Son 3 günde günlük biten", m.pace >= m.need ? "good" : "bad"),
  ].join(""), source);
  bdChart($("bd-chart"), m, source);
  const ahead = m.gap <= 0;
  const verdict = m.left <= 0
    ? (m.now.remaining === 0 ? "Sprint bitti. Bütün işler tamamlandı." : `Sprint bitti. ${m.now.remaining} iş tamamlanmadı.`)
    : `${ahead ? "Takım ideal çizginin önünde." : "Takım ideal çizginin gerisinde."} Fark ${Math.abs(m.gap)} iş. ` +
      `Sprint ${m.left} gün sonra bitiyor. Kalan işin bitmesi için günde ${m.need} iş bitmeli. Son 3 günde günde ortalama ${m.pace} iş bitti. ` +
      (m.added > m.doneTotal ? "Sprint boyunca eklenen iş, biten işten fazla. Kapsam büyüyor." : "Biten iş, eklenen işten fazla. Kapsam eriyor.");
  patch($("bd-verdict"), esc(verdict), source);
  patch($("bd-rows"), m.days.map((x, i) => `<tr class="${i === m.dayNo - 1 ? "today" : ""}"><td>${fmtWd.format(dOf(x.d))}</td><td class="n">${x.future ? "–" : x.scope}</td><td class="n">${x.future ? "–" : x.remaining}</td><td class="n">${m.ideal[i]}</td><td class="n">${x.future ? "–" : x.done}</td><td class="n">${x.future ? "–" : x.added}</td><td class="n">${x.future ? "–" : x.removed}</td></tr>`).join(""), source);
  const f = $("bd-form");
  if (!f.contains(document.activeElement)) { f.name.value = sp.name; f.start.value = sp.start; f.end.value = sp.end; }
}

let bdSeq = 0;
async function loadBurndown(source = "auto") {
  const seq = ++bdSeq, want = bdTeam;
  $("akis").setAttribute("aria-busy", "true");
  let data;
  try { data = await (await fetch(`/api/burndown?team=${encodeURIComponent(want)}`, { cache: "no-store" })).json(); }
  catch { data = { error: "Burndown verisi alınamadı." }; }
  if (seq !== bdSeq || want !== bdTeam) return; // a newer request owns the chart
  bdData = data;
  $("akis").removeAttribute("aria-busy");
  renderBurndown(source);
}
$("bd-teams").addEventListener("click", (e) => { const b = e.target.closest("button[data-v]"); if (!b) return; bdTeam = b.dataset.v; store.set("bdTeam", bdTeam); patch($("bd-teams"), segBtns(TEAMS.filter((t) => t !== "Diğer").map((t) => [t, t]), bdTeam, "bd"), "user"); loadBurndown("user"); });
$("bd-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = e.target, msg = $("bd-form-msg");
  const r = await fetch("/api/sprint", { method: "PUT", headers: { "content-type": "application/json" }, body: JSON.stringify({ name: f.name.value, start: f.start.value, end: f.end.value }) });
  const j = await r.json();
  msg.textContent = r.ok ? "Takvim kaydedildi. Burndown yeniden hesaplandı." : (j.error || "Takvim kaydedilemedi.");
  if (r.ok) loadBurndown("user");
});
new ResizeObserver(() => { if (bdData && !bdData.error) { shown.delete("bd-chart"); bdChart($("bd-chart"), bdModel(bdData), "resize"); } }).observe($("bd-chart"));

const umbrellaMetrics = [
  ["Bugünkü koşu", (item, today) => item.days[today] ?? 0],
  ["Toplam koşu", (item) => item.total],
  ["Bağlı iş durdu uyarısı", (item) => item.reasons.issue_blocker_stalled ?? 0],
  ["Yeni sonuç üretti", (item) => item.groups.newResult],
  ["Yalnız yorum yazdı", (item) => item.groups.commentOnly],
  ["Koşu bitmedi", (item) => item.groups.notFinished],
  ["Yeni sonuç oranı", (item) => item.ratePercent == null ? "Koşu yok" : `yüzde ${item.ratePercent}`],
];
const umbrellaReasons = new Map([
  ["issue_blocker_stalled", "Bağlı iş durdu"],
  ["issue_commented", "Yeni yorum"],
  ["heartbeat_timer", "Zamanlı uyanma"],
  ["issue_disposition_repair", "İş durumu onarımı"],
  ["issue_blockers_resolved", "Engel kalktı"],
  ["issue_assigned", "İş atandı"],
]);
const umbrellaDate = new Intl.DateTimeFormat("tr-TR", {
  timeZone: "UTC", day: "numeric", month: "long", year: "numeric", weekday: "long",
});
const umbrellaTime = new Intl.DateTimeFormat("tr-TR", {
  timeZone: "UTC", hour: "2-digit", minute: "2-digit", hourCycle: "h23",
});
const umbrellaWide = matchMedia("(min-width: 768px)");
const umbrellaOpen = new Set();
let umbrellaData = null;
let umbrellaRequest = 0;

function umbrellaDateText(value) {
  const parts = Object.fromEntries(umbrellaDate.formatToParts(new Date(value)).map(({ type, value }) => [type, value]));
  return `${parts.day} ${parts.month} ${parts.year} ${parts.weekday}`;
}

function umbrellaDetailList(title, entries) {
  return `<div><h3>${title}</h3>${entries.length
    ? `<ul>${entries.map(([label, count]) => `<li>${esc(label)}: <span class="num">${esc(count)}</span></li>`).join("")}</ul>`
    : '<p class="sub">Bu listede koşu yok.</p>'}</div>`;
}

function umbrellaRow(item, index, today) {
  const key = esc(item.issueId);
  const open = umbrellaOpen.has(item.issueId);
  const detailId = `umbrella-detail-${index}`;
  const reasonCounts = new Map();
  for (const [reason, count] of Object.entries(item.reasons)) {
    const label = umbrellaReasons.get(reason) ?? "Diğer neden";
    reasonCounts.set(label, (reasonCounts.get(label) ?? 0) + count);
  }
  if (item.noReason) reasonCounts.set("Neden kaydı yok", item.noReason);
  const button = `<button type="button" class="umbrella-toggle" data-run-key="${key}"
    aria-controls="${detailId}" aria-expanded="${open}">
    <span class="identifier">${esc(item.identifier)}</span><span class="issue-title">${esc(item.title)}</span>
    <span class="umbrella-chevron" aria-hidden="true">⌄</span></button>`;
  const details = `<div class="umbrella-details" id="${detailId}" ${open ? "" : "hidden"}>
    ${umbrellaDetailList("Günlere göre koşu sayısı", Object.entries(item.days).sort().map(([day, count]) => [umbrellaDateText(day), count]))}
    ${umbrellaDetailList("Nedenlere göre koşu sayısı", [...reasonCounts])}</div>`;
  if (umbrellaWide.matches) {
    const cells = umbrellaMetrics.map(([, value]) => `<td class="num">${esc(value(item, today))}</td>`).join("");
    return `<tr><th scope="row">${button}</th>${cells}</tr>
      <tr ${open ? "" : "hidden"}><td colspan="${umbrellaMetrics.length + 1}">${details}</td></tr>`;
  }
  const measures = umbrellaMetrics.map(([label, value]) => `<div><dt>${label}</dt><dd class="num">${esc(value(item, today))}</dd></div>`).join("");
  return `<li>${button}<dl class="umbrella-measures">${measures}</dl>${details}</li>`;
}

function renderUmbrellaRuns() {
  const container = $("umbrella-results");
  const period = $("umbrella-period");
  period.hidden = !umbrellaData;
  if (umbrellaData) {
    const { firstRunAt, lastRunAt } = umbrellaData;
    period.textContent = firstRunAt && lastRunAt
      ? `Okunan dönem ${umbrellaDateText(firstRunAt)} ${umbrellaTime.format(new Date(firstRunAt))} ile ${umbrellaDateText(lastRunAt)} ${umbrellaTime.format(new Date(lastRunAt))} arasıdır.`
      : "Okunan dönemde koşu kaydı yok.";
  }
  if (!umbrellaData?.items.length) {
    container.replaceChildren();
    return;
  }
  const focused = container.contains(document.activeElement) ? document.activeElement : null;
  const region = container.querySelector(".umbrella-table-region");
  const scroll = region?.scrollLeft ?? 0;
  const today = new Date().toISOString().slice(0, 10);
  const rows = umbrellaData.items.map((item, index) => umbrellaRow(item, index, today)).join("");
  if (umbrellaWide.matches) {
    const headings = umbrellaMetrics.map(([label]) => `<th scope="col">${label}</th>`).join("");
    container.innerHTML = `<div class="umbrella-table-region" role="region" aria-label="Şemsiye işlerin koşu tablosu" tabindex="0">
      <table class="umbrella-table"><thead><tr><th scope="col">Şemsiye iş</th>${headings}</tr></thead><tbody>${rows}</tbody></table></div>`;
    container.firstElementChild.scrollLeft = scroll;
  } else {
    container.innerHTML = `<ul class="umbrella-items umbrella-list" role="list">${rows}</ul>`;
  }
  if (focused?.dataset.runKey) {
    container.querySelector(`[data-run-key="${CSS.escape(focused.dataset.runKey)}"]`)?.focus({ preventScroll: true });
  } else if (focused === region && region) {
    const fallback = umbrellaWide.matches ? container.firstElementChild : container.querySelector(".umbrella-toggle");
    fallback?.focus({ preventScroll: true });
  }
}

$("umbrella-results").addEventListener("click", (event) => {
  const button = event.target.closest(".umbrella-toggle");
  if (!button) return;
  const key = button.dataset.runKey;
  const open = !umbrellaOpen.has(key);
  if (open) umbrellaOpen.add(key);
  else umbrellaOpen.delete(key);
  button.setAttribute("aria-expanded", String(open));
  const details = $(button.getAttribute("aria-controls"));
  details.hidden = !open;
  if (umbrellaWide.matches) details.closest("tr").hidden = !open;
});
umbrellaWide.addEventListener("change", renderUmbrellaRuns);

async function loadUmbrellaRuns() {
  const request = ++umbrellaRequest;
  const status = $("umbrella-status");
  try {
    const response = await fetch("/api/umbrella-runs", { cache: "no-store" });
    if (!response.ok) throw new Error("Umbrella runs request failed");
    const data = await response.json();
    if (request !== umbrellaRequest) return;
    if (!Array.isArray(data.items)) throw new Error("Invalid umbrella runs response");
    umbrellaData = data;
    renderUmbrellaRuns();
    status.hidden = Boolean(data.items.length);
    status.textContent = "Pano şemsiye iş bulamadı.";
  } catch {
    if (request !== umbrellaRequest) return;
    umbrellaData = null;
    renderUmbrellaRuns();
    status.hidden = false;
    status.textContent = "Pano koşu bilgilerini alamadı.";
  }
}

// Issues stopped by a shared cause. The section only reads; it changes nothing.
const stoppedOpen = new Set();
let stoppedData = null;
let stoppedRequest = 0;

function stoppedTimeText(value) {
  if (!value) return "Kayıtlı değil";
  return `${umbrellaDateText(value).replace(/ (\S+)$/, " $1,")} ${umbrellaTime.format(new Date(value))} UTC`;
}

const stoppedKey = (record) => [record.errorCode ?? "", record.firstStoppedAt ?? "", record.issues[0].identifier].join("|");

function stoppedRow(record, index) {
  const key = stoppedKey(record);
  const open = stoppedOpen.has(key);
  const detailId = `stopped-detail-${index}`;
  const measures = [
    ["Duran iş sayısı", record.count], ["İlk durma", stoppedTimeText(record.firstStoppedAt)],
    ["Son durma", stoppedTimeText(record.lastStoppedAt)],
  ].map(([label, value]) => `<div><dt>${label}</dt><dd class="num">${esc(value)}</dd></div>`).join("");
  const issues = record.issues.map((issue) => `<li><span class="identifier">${esc(issue.identifier)}</span>
    <span class="issue-title">${esc(issue.title)}</span>
    <span class="sub">Durma anı: <span class="num">${esc(stoppedTimeText(issue.stoppedAt))}</span></span></li>`).join("");
  return `<li><button type="button" class="umbrella-toggle" data-stopped-key="${esc(key)}"
      aria-controls="${detailId}" aria-describedby="${detailId}-measures" aria-expanded="${open}">
      <span class="stopped-code-box"><span class="sub">Hata kodu</span>
        <span class="stopped-code">${esc(record.errorCode || "Hata kodu yok")}</span></span>
      <span class="umbrella-chevron" aria-hidden="true">⌄</span></button>
    <dl class="umbrella-measures stopped-measures" id="${detailId}-measures">${measures}</dl>
    <div class="stopped-details" id="${detailId}" ${open ? "" : "hidden"}>
      <ul class="stopped-issues" role="list">${issues}</ul></div></li>`;
}

function renderStoppedGroups() {
  const container = $("stopped-results");
  const period = $("stopped-period");
  period.hidden = !stoppedData;
  period.textContent = "";
  if (stoppedData) {
    const { firstRunAt, lastRunAt } = stoppedData;
    period.textContent = firstRunAt && lastRunAt
      ? `Okunan dönem ${stoppedTimeText(firstRunAt)} ile ${stoppedTimeText(lastRunAt)} arasıdır.`
      : "Okunan dönemde koşu kaydı yok.";
  }
  if (!stoppedData?.items.length) {
    container.replaceChildren();
    return;
  }
  const focusedKey = container.contains(document.activeElement) ? document.activeElement.dataset.stoppedKey : null;
  const rows = stoppedData.items.map(stoppedRow).join("");
  container.innerHTML = `<ul class="umbrella-list stopped-list" role="list">${rows}</ul>`;
  if (focusedKey) {
    const button = [...container.querySelectorAll("[data-stopped-key]")].find((element) => element.dataset.stoppedKey === focusedKey);
    (button ?? container.querySelector("[data-stopped-key]")).focus({ preventScroll: true });
  }
}

$("stopped-results").addEventListener("click", (event) => {
  const button = event.target.closest("[data-stopped-key]");
  if (!button) return;
  const key = button.dataset.stoppedKey;
  const open = !stoppedOpen.has(key);
  if (open) stoppedOpen.add(key);
  else stoppedOpen.delete(key);
  button.setAttribute("aria-expanded", String(open));
  $(button.getAttribute("aria-controls")).hidden = !open;
});

// A long error code scrolls inside the button. The arrow keys move it for keyboard users.
$("stopped-results").addEventListener("keydown", (event) => {
  const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
  const code = event.target.closest("[data-stopped-key]")?.querySelector(".stopped-code");
  if (!step || !code || code.scrollWidth <= code.clientWidth) return;
  event.preventDefault();
  code.scrollLeft += step * code.clientWidth / 2;
});

const isStoppedRecord = (record) => Number.isInteger(record?.count) && Array.isArray(record.issues) && record.issues.length > 0
  && record.issues.every((issue) => typeof issue?.identifier === "string" && typeof issue.title === "string");

async function loadStoppedGroups() {
  const request = ++stoppedRequest;
  const status = $("stopped-status");
  try {
    const response = await fetch("/api/stopped-groups", { cache: "no-store" });
    if (!response.ok) throw new Error("Stopped groups request failed");
    const data = await response.json();
    if (request !== stoppedRequest) return;
    if (!Array.isArray(data.items) || !data.items.every(isStoppedRecord)) throw new Error("Invalid stopped groups response");
    stoppedData = data;
    renderStoppedGroups();
    status.hidden = Boolean(data.items.length);
    status.textContent = "Duran iş yok.";
  } catch {
    if (request !== stoppedRequest) return;
    stoppedData = null;
    renderStoppedGroups();
    status.hidden = false;
    status.textContent = "Pano duran işleri okuyamadı. Bu yüzden liste boş görünür.";
  }
}


// Show the last known data at once, then replace it with fresh data.
const snap = readSnap();
if (snap && snap.main) {
  render(snap.main, "user");
  if (snap.bd && snap.team === bdTeam) { bdData = snap.bd; renderBurndown("user"); }
  lastAt = Date.parse(snap.main.at) || Date.now();
} else {
  $("kpis").innerHTML = Array.from({ length: 6 }, () => `<div class="kpi skel"></div>`).join("");
}
load(); schedule();
addEventListener("pageshow", (e) => { if (e.persisted) load(); });
