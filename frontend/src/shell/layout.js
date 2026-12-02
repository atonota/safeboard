const $ = (id) => document.getElementById(id);

/* ---------------------------------------------------------------------------
   Layout stability engine. Every DOM change goes through Event-Condition-Action
   rules, so no click, refresh or resize may move what the reader is looking at.
   Events: update:before, update:after, interaction:end, region:offscreen, nav:start, nav:end, bar:resize.
--------------------------------------------------------------------------- */
const STOP = Symbol("stop");
export const Layout = (() => {
  const rules = [];
  const state = { hover: null, focus: null, queue: new Map(), locks: new Map(), navScrolling: false, debug: /[?&]debug\b/.test(location.search) };
  const rule = (name, on, when, then) => rules.push({ name, on: [].concat(on), when, then });
  function fire(event, ctx = {}) {
    ctx.event = event; ctx.fired = [];
    for (const r of rules) {
      if (!r.on.includes(event) || !r.when(ctx, state)) continue;
      ctx.fired.push(r.name);
      if (r.then(ctx, state) === STOP) break;
    }
    if (state.debug && ctx.fired.length) console.debug("[layout]", event, ctx.el?.id || "", ctx.fired.join(" → "));
    return ctx;
  }
  return { rule, fire, state };
})();
export const shown = new Map();
const cardOf = (el) => el.closest(".card") || el;
const barH = () => document.querySelector(".bar").getBoundingClientRect().height;
const inView = (el) => { const r = el.getBoundingClientRect(); return r.bottom > barH() && r.top < innerHeight; };
const selectionInside = (el) => { const sel = getSelection(); return !!(sel && !sel.isCollapsed && el.contains(sel.anchorNode)); };

// update:before
Layout.rule("same-markup-skips", "update:before", (c) => shown.get(c.el.id) === c.html, (c) => { c.cancel = true; return STOP; });
Layout.rule("auto-refresh-waits-while-reader-interacts", "update:before",
  (c, s) => c.source === "auto" && (cardOf(c.el) === s.hover || cardOf(c.el) === s.focus || selectionInside(cardOf(c.el))),
  (c, s) => { s.queue.set(c.el.id, c); c.cancel = true; return STOP; });
Layout.rule("auto-refresh-waits-during-section-jump", "update:before", (c, s) => c.source === "auto" && s.navScrolling,
  (c, s) => { s.queue.set(c.el.id, c); c.cancel = true; return STOP; });
Layout.rule("measure-anchor-and-region", "update:before", () => true, (c) => {
  const top = barH() + 8;
  c.anchor = [...document.querySelectorAll("main .card, main > .grid > section > h2")].find((n) => !c.el.contains(n) && !n.contains(c.el) && n.getBoundingClientRect().bottom > top) || null;
  c.anchorTop = c.anchor ? c.anchor.getBoundingClientRect().top : 0;
  c.oldH = c.el.offsetHeight;
  c.wasAbove = c.el.getBoundingClientRect().bottom <= top;
  c.box = c.el.closest(".scroll"); c.inner = c.box ? c.box.scrollTop : 0;
  c.focusKey = c.el.contains(document.activeElement) ? document.activeElement.dataset.key : null;
});

// update:after
Layout.rule("keep-inner-scroll", "update:after", (c) => !!c.box, (c) => { c.box.scrollTop = Math.min(c.inner, c.box.scrollHeight - c.box.clientHeight); });
Layout.rule("keep-focus", "update:after", (c) => !!c.focusKey, (c) => {
  const f = c.el.querySelector(`[data-key="${CSS.escape(c.focusKey)}"]`);
  if (f) f.focus({ preventScroll: true });
});
Layout.rule("hold-height-when-visible-region-shrinks", "update:after",
  (c) => c.el.offsetHeight < c.oldH && !c.wasAbove && inView(cardOf(c.el)),
  (c, s) => { const h = Math.max(c.oldH, s.locks.get(c.el.id) || 0); c.el.style.minHeight = h + "px"; s.locks.set(c.el.id, h); });
Layout.rule("compensate-scroll-for-shift-above", "update:after", (c) => !!c.anchor, (c) => {
  const d = c.anchor.getBoundingClientRect().top - c.anchorTop;
  if (Math.abs(d) > 0.5) window.scrollBy({ top: d, behavior: "instant" });
});

// region:offscreen  (a held region may shrink back only where the reader cannot see it)
Layout.rule("release-hold-below-viewport", "region:offscreen", (c, s) => s.locks.has(c.el.id) && c.below, (c, s) => {
  c.el.style.minHeight = ""; s.locks.delete(c.el.id);
});
Layout.rule("release-hold-above-viewport-with-compensation", "region:offscreen", (c, s) => s.locks.has(c.el.id) && !c.below, (c, s) => {
  const h = c.el.offsetHeight; c.el.style.minHeight = ""; s.locks.delete(c.el.id);
  const d = c.el.offsetHeight - h; if (d) window.scrollBy({ top: d, behavior: "instant" });
});

// interaction:end  (apply what the auto refresh deferred, under the same rules)
Layout.rule("flush-deferred-updates", "interaction:end", (c, s) => s.queue.size > 0 && !s.navScrolling, (c, s) => {
  for (const [id, q] of [...s.queue]) {
    const card = cardOf(q.el);
    if (card === s.hover || card === s.focus) continue;
    s.queue.delete(id); patch(q.el, q.html, "deferred", q.after);
  }
});

// navigation and chrome
Layout.rule("mark-section-jump", "nav:start", () => true, (c, s) => { s.navScrolling = true; });
Layout.rule("end-section-jump", "nav:end", (c, s) => s.navScrolling, (c, s) => { s.navScrolling = false; Layout.fire("interaction:end"); });
Layout.rule("sticky-bar-offset-follows-bar", "bar:resize", () => true, (c) => { document.documentElement.style.setProperty("--sb-sticky-h", Math.round(c.height) + "px"); });
// OfflineNotice preserves scroll during its own update. The observer only compensates for
// height changes in the rest of the bar on browsers without native scroll anchoring.
const nativeAnchoring = CSS.supports("overflow-anchor", "auto");
Layout.rule("keep-content-when-bar-resizes", "bar:resize", (c, s) => !nativeAnchoring && s.controlsHeight != null && scrollY > 0, (c, s) => {
  const d = c.controlsHeight - s.controlsHeight;
  if (Math.abs(d) > 0.5) window.scrollBy({ top: d, behavior: "instant" });
});
Layout.rule("remember-bar-height", "bar:resize", () => true, (c, s) => { s.controlsHeight = c.controlsHeight; });

export function patch(el, html, source = "auto", after) {
  const c = Layout.fire("update:before", { el, html, source, after });
  if (c.cancel) return false;
  el.innerHTML = html;
  shown.set(el.id, html);
  if (after) after();
  Layout.fire("update:after", c);
  return true;
}

// Wire DOM events into the engine.
document.addEventListener("pointerover", (e) => { const card = e.target.closest?.(".card"); if (card !== Layout.state.hover) { Layout.state.hover = card; if (!card) Layout.fire("interaction:end"); } });
document.addEventListener("pointerleave", () => { Layout.state.hover = null; Layout.fire("interaction:end"); });
document.addEventListener("focusin", (e) => { Layout.state.focus = e.target.closest?.(".card") || null; });
document.addEventListener("focusout", () => setTimeout(() => { if (!document.activeElement || !document.activeElement.closest(".card")) { Layout.state.focus = null; Layout.fire("interaction:end"); } }, 0));
document.addEventListener("selectionchange", () => { if (getSelection().isCollapsed) Layout.fire("interaction:end"); });
const offIO = new IntersectionObserver((entries) => entries.forEach((e) => {
  if (e.isIntersecting) return;
  const region = e.target.querySelector("[data-region]") || e.target;
  for (const id of Layout.state.locks.keys()) { const el = $(id); if (el && e.target.contains(el)) Layout.fire("region:offscreen", { el, below: e.boundingClientRect.top > 0 }); }
}));
document.querySelectorAll("main .card").forEach((c) => offIO.observe(c));
const bar = document.querySelector(".bar");
const barControls = bar.querySelector(".bar-in");
const barObserver = new ResizeObserver(() => Layout.fire("bar:resize", {
  height: bar.getBoundingClientRect().height,
  controlsHeight: barControls.getBoundingClientRect().height,
}));
barObserver.observe(bar);
barObserver.observe(barControls);
let navTimer;
function startSectionNavigation() {
  Layout.fire("nav:start");
  clearTimeout(navTimer);
  const done = () => { clearTimeout(navTimer); removeEventListener("scrollend", done); Layout.fire("nav:end"); };
  addEventListener("scrollend", done, { once: true });
  navTimer = setTimeout(done, 1500);
}
const sectionLinks = [...document.querySelectorAll(".nav a[data-sec]")];
sectionLinks.forEach((link) => link.addEventListener("click", startSectionNavigation));
const initialSection = sectionLinks.find((link) => link.hash === location.hash);
if (initialSection) {
  startSectionNavigation();
  $(initialSection.dataset.sec).scrollIntoView({ behavior: "instant" });
}
