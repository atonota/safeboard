import { patch, shown } from "../../shell/layout.js";
import { date, getLang, num, onLangChange, t, translateTree } from "../../i18n";

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const PC = "http://127.0.0.1:3100/AJA/issues/";
// Dates and numbers follow the chosen language.
const fmtDay = { format: (d) => date(d, { day: "numeric", month: "short" }) };
const fmtTime = { format: (d) => date(d, { hour: "2-digit", minute: "2-digit" }) };
const fmtTip = { format: (d) => date(d, { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }) };
const n = (v) => num(Number(v) || 0);
const lc = () => (getLang() === "tr" ? "tr" : "en-GB");
// Fixed categorical order (validated reference slots 1-4): colour follows the status, never its rank.
const ST = [
  { key: "in_progress", color: "var(--sb-series-1)" },
  { key: "blocked", color: "var(--sb-series-2)" },
  { key: "in_review", color: "var(--sb-series-3)" },
  { key: "todo", color: "var(--sb-series-4)" },
].map((s) => ({ ...s, get label() { return t("state." + s.key); } }));
const STATUSES = ["todo", "in_progress", "in_review", "blocked", "done", "cancelled", "backlog"];
const AGENT_STATES = ["running", "idle", "paused", "error"];
// Team values are data the API understands ("Hepsi" means all teams). Only the labels are translated.
const TEAMS = ["Hepsi", "Team A", "Team B", "Team SAFe", "Diğer"];
const teamLabel = (v) => (v === "Hepsi" ? t("team.all") : v === "Diğer" ? t("team.other") : v);
const SORTS = ["load", "blocked", "name"];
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
    s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}" stroke="${k ? "var(--sb-grid)" : "var(--sb-axis)"}"/><text x="${m.l - 8}" y="${y + 5}" text-anchor="end">${n(v)}</text>`;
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
  const html = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("chart.burnLabel", { n: n(lp.open) }))}">
    <defs><linearGradient id="burn-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--sb-series-1)" stop-opacity=".22"/><stop offset="1" stop-color="var(--sb-series-1)" stop-opacity="0"/></linearGradient></defs>
    ${axes(W, H, m, max)}${ticks}<path d="${area}" fill="url(#burn-fill)"/><path d="${line}" fill="none" stroke="var(--sb-series-1)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
    <line class="guide" x1="0" x2="0" y1="${m.t}" y2="${H - m.b}" stroke="var(--sb-axis)" opacity="0"/>
    <circle class="pt" r="5" cx="${x(pts.length - 1)}" cy="${y(lp.open)}" fill="var(--sb-series-1)" stroke="var(--sb-surface)" stroke-width="2"/>
    <text x="${x(pts.length - 1) - 10}" y="${y(lp.open) - 2}" text-anchor="end" style="fill:var(--sb-ink);font-weight:600">${n(lp.open)}</text>${hits}</svg><div class="tip"></div>`;
  patch(box, html, "auto", () => {
  const guide = box.querySelector(".guide"), pt = box.querySelector(".pt");
  attachTip(box, pts.map((p, i) => ({ x: x(i), y: y(p.open), html: t("chart.burnTip", { n: n(p.open), when: fmtTip.format(new Date(p.t)) }),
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
  const last = days[days.length - 1];
  patch(box, `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("chart.dailyLabel", { new: n(last.new), done: n(last.done) }))}">${s}${hits}</svg><div class="tip"></div>`, "auto", () => attachTip(box, days.map((d, i) => ({ x: m.l + i * slot + slot / 2, y: y(Math.max(d.new, d.done)), html: t("chart.dailyTip", { day: fmtDay.format(new Date(d.d)), new: n(d.new), done: n(d.done) }) }))));
}

const kpi = (v, l, cls = "") => `<div class="kpi"><span class="v num ${cls}">${v}</span><span class="l">${l}</span></div>`;
function ciPill(state) {
  if (state === "success") return `<span class="pill good">${esc(t("ci.green"))}</span>`;
  if (state === "failure") return `<span class="pill bad">${esc(t("ci.red"))}</span>`;
  if (state === "bilinmiyor") return `<span class="pill idle">${esc(t("ci.none"))}</span>`;
  return `<span class="pill warn">${esc(t("ci.running"))}</span>`;
}
const segBtns = (items, cur, kind) => items.map(([v, l]) => `<button type="button" aria-pressed="${v === cur}" data-key="${kind}:${esc(v)}" data-v="${esc(v)}">${esc(l)}</button>`).join("");

function renderLoad(source = "auto") {
  patch($("teams"), segBtns(TEAMS.map((v) => [v, teamLabel(v)]), team, "team"), source);
  patch($("sorts"), segBtns(SORTS.map((v) => [v, t("sort." + v)]), sort, "sort"), source);
  patch($("load-key"), ST.map((s) => `<span><i style="background:${s.color}"></i>${s.label}</span>`).join(""));
  const tot = (r) => ST.reduce((a, s) => a + r[s.key], 0);
  const q = query.toLocaleLowerCase(lc());
  let rows = (last?.paperclip?.workload || []).filter((r) => (team === "Hepsi" || r.team === team) && (!q || r.name.toLocaleLowerCase(lc()).includes(q)));
  rows = rows.slice().sort(sort === "name" ? (a, b) => a.name.localeCompare(b.name, lc()) : sort === "blocked" ? (a, b) => b.blocked - a.blocked || tot(b) - tot(a) : (a, b) => tot(b) - tot(a));
  const max = Math.max(1, ...rows.map(tot));
  patch($("load"), rows.map((r) => {
    const segs = ST.filter((s) => r[s.key]).map((s) => `<span style="width:${(r[s.key] / max) * 100}%;background:${s.color}" title="${s.label}: ${n(r[s.key])}"></span>`).join("");
    const parts = ST.filter((s) => r[s.key]).map((s) => `${s.label} ${n(r[s.key])}`).join(", ");
    return `<div class="agent"><span class="nm"><span class="st ${esc(r.state)}" aria-hidden="true"></span>${esc(r.name)}<span class="muted">${esc(AGENT_STATES.includes(r.state) ? t("agent." + r.state) : "")}</span></span>
      <span class="tot">${esc(t("ov.load.items", { n: n(tot(r)) }))}</span><div class="track" role="img" aria-label="${esc(r.name)}: ${parts}">${segs}</div></div>`;
  }).join("") || `<p class="empty">${esc(t("ov.load.empty"))}</p>`, source);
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
    patch($("open"), n(open));
    const ago = pc.burn[Math.max(0, pc.burn.length - 5)].open, diff = open - ago;
    patch($("delta"), `<span class="delta ${diff > 0 ? "up" : diff < 0 ? "down" : "flat"}">${diff > 0 ? "▲" : diff < 0 ? "▼" : "■"} ${esc(t("delta", { n: n(Math.abs(diff)) }))}</span>`);
    $("stack").setAttribute("aria-label", ST.map((x) => `${x.label} ${n(s[x.key])}`).join(", "));
    patch($("stack"), ST.filter((x) => s[x.key]).map((x) => `<span style="flex:${s[x.key]};background:${x.color}" title="${x.label}: ${n(s[x.key])}"></span>`).join(""));
    patch($("legend"), ST.map((x) => `<div><span class="k"><i style="background:${x.color}"></i>${x.label}</span><span class="v num">${n(s[x.key])}</span></div>`).join(""));
    const today = pc.daily[pc.daily.length - 1], ratio = d.machine.load / d.machine.cpus;
    const total = Object.values(pc.agents).reduce((a, b) => a + b, 0);
    patch($("kpis"), [
      kpi(n(today.done), esc(t("kpi.doneToday")), "good"),
      kpi(n(today.new), esc(t("kpi.newToday"))),
      kpi(n(gh.reduce((a, r) => a + r.merged24, 0)), esc(t("kpi.merged24"))),
      kpi(`${n(pc.agents.running)}<span class="muted"> / ${n(total)}</span>`, esc(t("kpi.running"))),
      kpi(n(pc.staleBlocked), esc(t("kpi.stale")), pc.staleBlocked ? "warn" : ""),
      kpi(n(d.machine.load), esc(t("kpi.load", { cpus: n(d.machine.cpus) })), ratio > 4 ? "bad" : ratio > 1.5 ? "warn" : "good"),
    ].join(""));
    const bmax = Math.max(1, ...pc.blocked.map((r) => r.count));
    patch($("blocked"), pc.blocked.map((r) => `<div class="row">
      <div class="row-top"><span class="row-title">${/^AJA-/.test(r.id) ? `<a href="${PC}${esc(r.id)}" target="_blank" rel="noopener" data-key="b:${esc(r.id)}">${esc(r.id)}</a>` : `<b>${esc(r.id)}</b> `}${esc(r.title)}</span><span class="row-count">${n(r.count)}</span></div>
      <div class="track" aria-hidden="true"><span style="width:${(r.count / bmax) * 100}%;background:var(--sb-series-2)"></span></div>
      <div class="row-meta"><span class="pill ${r.status === "todo" ? "warn" : r.status === "blocked" ? "bad" : "idle"}">${esc(STATUSES.includes(r.status) ? t("status." + r.status) : t("ov.block.noStatus"))}</span><span>${esc(r.owner || t("ov.block.noOwner"))}</span></div></div>`).join("") || `<p class="empty">${esc(t("ov.block.empty"))}</p>`);
    patch($("recent"), pc.recent.map((r) => `<li><time datetime="${r.at}">${fmtTime.format(new Date(r.at))}</time><span><a href="${PC}${esc(r.id)}" target="_blank" rel="noopener" data-key="r:${esc(r.id)}">${esc(r.id)}</a>${esc(r.title)}</span></li>`).join(""));
    renderLoad();
  }
  // Check keys are API data. Only the labels are translated.
  const segs = [["yeşil", t("checks.green"), "var(--sb-series-3)"], ["sürüyor", t("checks.running"), "var(--sb-series-1)"], ["kırmızı", t("checks.red"), "var(--sb-series-2)"], ["yok", t("checks.none"), "var(--sb-axis)"]];
  patch($("repos"), gh.map((r) => {
    const c = r.checks;
    return `<section class="card" aria-label="${esc(r.repo)}">
      <div class="card-head"><div><span class="repo-name">${esc(r.repo)}</span></div>${ciPill(r.main)}</div>
      <div class="facts"><div><span class="v num">${n(r.open)}</span><span class="l">${esc(t("repo.open"))}</span></div><div><span class="v num">${n(r.merged)}</span><span class="l">${esc(t("repo.merged"))}</span></div><div><span class="v num">${n(r.autoMerge)}</span><span class="l">${esc(t("repo.autoMerge"))}</span></div></div>
      <span class="sub">${esc(t("repo.checks"))}</span>
      <div class="stack" role="img" aria-label="${esc(segs.map(([k, l]) => `${l} ${n(c[k])}`).join(", "))}">${segs.filter(([k]) => c[k]).map(([k, l, col]) => `<span style="flex:${c[k]};background:${col}" title="${esc(l)}: ${n(c[k])}"></span>`).join("")}</div>
      <div class="series-key">${segs.map(([k, l, col]) => `<span><i style="background:${col}"></i>${esc(l)} ${n(c[k])}</span>`).join("")}</div>
      <ul class="merged">${r.latest.slice(0, 3).map((p) => `<li><a href="${esc(p.url)}" target="_blank" rel="noopener" data-key="p:${esc(r.repo)}:${p.n}">#${p.n}</a><span>${esc(p.title)}</span></li>`).join("") || `<li><span>${esc(t("repo.noMerged"))}</span></li>`}</ul>
      <a class="btn ghost" href="${esc(r.url)}" target="_blank" rel="noopener" style="justify-self:start">${esc(t("repo.openAll"))}</a>
    </section>`;
  }).join(""));
}

function tickAgo() {
  if (!lastAt) return;
  const s = Math.round((Date.now() - lastAt) / 1000);
  $("ago").textContent = paused ? t("ago.paused") : s < 5 ? t("ago.now") : s < 60 ? t("ago.seconds", { n: n(s) }) : t("ago.minutes", { n: n(Math.round(s / 60)) });
  $("live").classList.toggle("paused", paused);
}
const SNAP = "snapshot.v1";
function readSnap() { try { return JSON.parse(sessionStorage.getItem(SNAP) || localStorage.getItem("safeboard." + SNAP) || "null"); } catch { return null; } }
function writeSnap(v) { const t = JSON.stringify(v); try { sessionStorage.setItem(SNAP, t); } catch {} try { localStorage.setItem("safeboard." + SNAP, t); } catch {} }
async function load(manual = false) {
  $("refresh").disabled = true;
  try {
    const [main, bd] = await Promise.all([
      fetch("/api/data", { cache: "no-store" }).then((r) => r.json()),
      fetch(`/api/burndown?team=${encodeURIComponent(bdTeam)}`, { cache: "no-store" }).then((r) => r.json()).catch(() => ({ error: t("bd.error") })),
    ]);
    render(main, manual ? "user" : "auto");
    if (bd.team === bdTeam || bd.error) { bdData = bd; renderBurndown(manual ? "user" : "auto"); }
    writeSnap({ main, bd, team: bdTeam });
    if (manual) $("announce").textContent = t("announce.refreshed");
  } catch {
    $("live").classList.add("stale"); $("ago").textContent = t("ago.offline");
  } finally { $("refresh").disabled = false; tickAgo(); }
}
function schedule() { clearInterval(timer); if (!paused) timer = setInterval(() => { if (!document.hidden) load(); }, REFRESH_MS); }
$("refresh").addEventListener("click", () => load(true));
$("pause").addEventListener("click", () => {
  paused = !paused; store.set("paused", paused ? "1" : "0");
  pauseLabel(); schedule(); tickAgo();
});
function pauseLabel() { $("pause").setAttribute("aria-pressed", String(paused)); $("pause").textContent = paused ? t("shell.resume") : t("shell.pause"); }
pauseLabel();
document.addEventListener("visibilitychange", () => { if (!document.hidden && !paused && Date.now() - lastAt > REFRESH_MS) load(); });
setInterval(tickAgo, 1000);

// Highlight the section in view without moving the page.
const navLinks = [...document.querySelectorAll(".nav a")];
navLinks.forEach((a) => new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) navLinks.forEach((n) => n.setAttribute("aria-current", String(n === a))); }), { rootMargin: "-35% 0px -60% 0px" }).observe($(a.dataset.sec)));

// ---------------------------------------------------------------------------
// Sprint burndown. Counts work items in the sprint; no estimate is invented.
// ---------------------------------------------------------------------------
const fmtLong = { format: (d) => date(d, { day: "numeric", month: "long", year: "numeric", weekday: "long" }) };
const fmtWd = { format: (d) => date(d, { day: "numeric", month: "short", weekday: "short" }) };
let bdTeam = TEAMS.includes(store.get("bdTeam", "Hepsi")) ? store.get("bdTeam", "Hepsi") : "Hepsi";
let bdData = null;
const bdTeamBtns = () => segBtns(TEAMS.filter((v) => v !== "Diğer").map((v) => [v, teamLabel(v)]), bdTeam, "bd");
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
  for (let k = 0; k <= 4; k++) { const v = Math.round((max * k) / 4); g += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${y(v)}" y2="${y(v)}" stroke="${k ? "var(--sb-grid)" : "var(--sb-axis)"}"/><text x="${pad.l - 8}" y="${y(v) + 5}" text-anchor="end">${n(v)}</text>`; }
  // future shading and today marker
  const ti = m.dayNo - 1;
  g += `<rect x="${xEdge(m.dayNo)}" y="${pad.t}" width="${Math.max(0, W - pad.r - xEdge(m.dayNo))}" height="${plotH}" fill="var(--sb-surface-2)" opacity=".55"/>`;
  g += `<line x1="${xc(ti)}" x2="${xc(ti)}" y1="${pad.t - 6}" y2="${bandTop + bandH}" stroke="var(--sb-ink-2)" stroke-dasharray="2 4"/>`;
  g += `<text x="${xc(ti)}" y="${pad.t - 8}" text-anchor="middle" style="fill:var(--sb-ink);font-weight:600">${esc(t("bd.today"))}</text>`;
  // ideal (dashed, whole sprint)
  const idealPath = `M${pad.l},${y(m.now.scope)}L${W - pad.r},${y(0)}`;
  g += `<path d="${idealPath}" fill="none" stroke="var(--sb-ink-2)" stroke-width="1.5" stroke-dasharray="6 5"/>`;
  // scope (step line)
  let sp = `M${pad.l},${y(m.past[0].scope - m.past[0].added + m.past[0].removed)}`;
  m.past.forEach((x, i) => { sp += `L${xEdge(i)},${y(x.scope)}L${xEdge(i + 1)},${y(x.scope)}`; });
  g += `<path d="${sp}" fill="none" stroke="var(--sb-muted)" stroke-width="2" stroke-linejoin="round"/>`;
  g += `<text x="${xEdge(ti + 1) + 6}" y="${y(m.now.scope) + 5}" style="fill:var(--sb-ink-2)">${esc(t("bd.scope", { n: n(m.now.scope) }))}</text>`;
  // remaining (area + line + points)
  const rl = m.past.map((x, i) => `${i ? "L" : "M"}${xc(i)},${y(x.remaining)}`).join("");
  g += `<path d="${rl}L${xc(ti)},${y(0)}L${xc(0)},${y(0)}Z" fill="url(#bd-fill)"/>`;
  g += `<path d="${rl}" fill="none" stroke="var(--sb-series-1)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`;
  m.past.forEach((x, i) => { g += `<circle cx="${xc(i)}" cy="${y(x.remaining)}" r="${i === ti ? 5 : 3.5}" fill="var(--sb-series-1)" stroke="var(--sb-surface)" stroke-width="2"/>`; });
  g += `<text x="${xc(ti) + 10}" y="${y(m.now.remaining) + 5}" style="fill:var(--sb-ink);font-weight:600">${n(m.now.remaining)}</text>`;
  // daily band: done above the band axis, added below
  const bmax = Math.max(1, ...m.past.flatMap((x) => [x.done, x.added]));
  const mid = bandTop + bandH / 2, bh = (v) => (v / bmax) * (bandH / 2 - 2), bw = Math.max(4, Math.min(18, step * 0.5));
  g += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${mid}" y2="${mid}" stroke="var(--sb-axis)"/>`;
  g += `<text x="${pad.l - 8}" y="${mid - bandH / 4 + 5}" text-anchor="end">+</text><text x="${pad.l - 8}" y="${mid + bandH / 4 + 5}" text-anchor="end">−</text>`;
  m.past.forEach((x, i) => {
    if (x.done) g += `<rect x="${xc(i) - bw / 2}" y="${mid - bh(x.done) - 1}" width="${bw}" height="${bh(x.done)}" rx="2" fill="var(--sb-series-3)"/>`;
    if (x.added) g += `<rect x="${xc(i) - bw / 2}" y="${mid + 1}" width="${bw}" height="${bh(x.added)}" rx="2" fill="var(--sb-series-2)"/>`;
  });
  g += `<text x="${xc(ti) + bw / 2 + 6}" y="${mid - 8}">${esc(t("bd.doneN", { n: n(m.now.done) }))}</text><text x="${xc(ti) + bw / 2 + 6}" y="${mid + 20}">${esc(t("bd.addedN", { n: n(m.now.added) }))}</text>`;
  // x labels
  const every = Math.max(1, Math.ceil(m.n / Math.max(1, (W - pad.l - pad.r) / 64)));
  m.days.forEach((x, i) => { if (i % every === 0 || i === m.n - 1) g += `<text x="${xc(i)}" y="${H - pad.b + 20}" text-anchor="middle">${fmtDay.format(dOf(x.d))}</text>`; });
  let hits = "";
  m.days.forEach((x, i) => { hits += `<rect data-i="${i}" x="${xEdge(i)}" y="${pad.t}" width="${step}" height="${H - pad.t}" fill="transparent"/>`; });
  const label = esc(t("bd.label", { n: n(m.n), day: n(m.dayNo), remaining: n(m.now.remaining), ideal: n(m.ideal[ti]) }));
  const html = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${label}"><defs><linearGradient id="bd-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--sb-series-1)" stop-opacity=".18"/><stop offset="1" stop-color="var(--sb-series-1)" stop-opacity="0"/></linearGradient></defs>${g}
    <line class="guide" x1="0" x2="0" y1="${pad.t}" y2="${bandTop + bandH}" stroke="var(--sb-ink-2)" opacity="0"/>${hits}</svg><div class="tip"></div>`;
  patch(box, html, source, () => {
    const guide = box.querySelector(".guide");
    attachTip(box, m.days.map((x, i) => ({
      x: xc(i), y: x.future ? y(m.ideal[i]) : y(x.remaining),
      html: x.future
        ? t("bd.tipFuture", { day: fmtWd.format(dOf(x.d)), ideal: n(m.ideal[i]) })
        : t("bd.tipPast", { day: fmtWd.format(dOf(x.d)), remaining: n(x.remaining), ideal: n(m.ideal[i]), scope: n(x.scope), done: n(x.done), added: n(x.added), removed: x.removed ? t("bd.tipRemoved", { n: n(x.removed) }) : "" }),
      onShow: () => { guide.setAttribute("x1", xc(i)); guide.setAttribute("x2", xc(i)); guide.setAttribute("opacity", 1); },
    })));
  });
}

function renderBurndown(source = "auto") {
  const b = bdData;
  patch($("bd-teams"), bdTeamBtns(), source);
  if (!b || b.error) { patch($("bd-verdict"), esc(b?.error || t("bd.loading")), source); return; }
  const m = bdModel(b), sp = b.sprint;
  patch($("bd-when"), esc(t("bd.when", { name: sp.name, start: fmtLong.format(dOf(sp.start)), end: fmtLong.format(dOf(sp.end)), n: n(m.n), day: n(m.dayNo) }) + (sp.source === "varsayılan" ? t("bd.defaultCalendar") : "")), source);
  const st = (v, l, cls = "") => `<div class="kpi"><span class="v num ${cls}">${v}</span><span class="l">${l}</span></div>`;
  patch($("bd-stats"), [
    st(n(m.now.remaining), esc(t("bd.stat.remaining"))),
    st(n(m.doneTotal), esc(t("bd.stat.done")), "good"),
    st(n(m.now.scope), esc(t("bd.stat.scope", { n: n(m.startScope) }))),
    st(`+${n(m.added)}`, esc(m.removed ? t("bd.stat.addedRemoved", { n: n(m.removed) }) : t("bd.stat.added")), m.added > m.doneTotal ? "warn" : ""),
    st(n(m.need), esc(t("bd.stat.need"))),
    st(n(m.pace), esc(t("bd.stat.pace")), m.pace >= m.need ? "good" : "bad"),
  ].join(""), source);
  bdChart($("bd-chart"), m, source);
  const ahead = m.gap <= 0;
  const verdict = m.left <= 0
    ? (m.now.remaining === 0 ? t("bd.verdict.allDone") : t("bd.verdict.notDone", { n: n(m.now.remaining) }))
    : [t(ahead ? "bd.verdict.ahead" : "bd.verdict.behind"),
      t("bd.verdict.body", { gap: n(Math.abs(m.gap)), left: n(m.left), need: n(m.need), pace: n(m.pace) }),
      t(m.added > m.doneTotal ? "bd.verdict.growing" : "bd.verdict.shrinking")].join(" ");
  patch($("bd-verdict"), esc(verdict), source);
  patch($("bd-rows"), m.days.map((x, i) => `<tr class="${i === m.dayNo - 1 ? "today" : ""}"><td>${fmtWd.format(dOf(x.d))}</td><td class="n">${x.future ? "–" : n(x.scope)}</td><td class="n">${x.future ? "–" : n(x.remaining)}</td><td class="n">${n(m.ideal[i])}</td><td class="n">${x.future ? "–" : n(x.done)}</td><td class="n">${x.future ? "–" : n(x.added)}</td><td class="n">${x.future ? "–" : n(x.removed)}</td></tr>`).join(""), source);
  const f = $("bd-form");
  if (!f.contains(document.activeElement)) { f.name.value = sp.name; f.start.value = sp.start; f.end.value = sp.end; }
}

let bdSeq = 0;
async function loadBurndown(source = "auto") {
  const seq = ++bdSeq, want = bdTeam;
  $("akis").setAttribute("aria-busy", "true");
  let data;
  try { data = await (await fetch(`/api/burndown?team=${encodeURIComponent(want)}`, { cache: "no-store" })).json(); }
  catch { data = { error: t("bd.error") }; }
  if (seq !== bdSeq || want !== bdTeam) return; // a newer request owns the chart
  bdData = data;
  $("akis").removeAttribute("aria-busy");
  renderBurndown(source);
}
$("bd-teams").addEventListener("click", (e) => { const b = e.target.closest("button[data-v]"); if (!b) return; bdTeam = b.dataset.v; store.set("bdTeam", bdTeam); patch($("bd-teams"), bdTeamBtns(), "user"); loadBurndown("user"); });
$("bd-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = e.target, msg = $("bd-form-msg");
  const r = await fetch("/api/sprint", { method: "PUT", headers: { "content-type": "application/json" }, body: JSON.stringify({ name: f.name.value, start: f.start.value, end: f.end.value }) });
  const j = await r.json();
  msg.textContent = r.ok ? t("ov.form.saved") : (j.error || t("ov.form.failed"));
  if (r.ok) loadBurndown("user");
});
new ResizeObserver(() => { if (bdData && !bdData.error) { shown.delete("bd-chart"); bdChart($("bd-chart"), bdModel(bdData), "resize"); } }).observe($("bd-chart"));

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

// A language change translates the fixed text in place and draws the data again.
onLangChange(() => {
  translateTree($("overview"));
  shown.clear();
  if (last) render(last, "user"); else renderLoad("user");
  renderBurndown("user");
  pauseLabel(); tickAgo();
});
