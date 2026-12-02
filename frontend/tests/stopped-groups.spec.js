import { expect, test } from "@playwright/test";

const longCode = "claude_transient_upstream_gateway_timeout_while_waiting_for_provider_response";
const longTitle = "frontend/tests/fixtures/stopped_groups/cok-uzun-ve-bosluksuz-bir-dosya-yolu.json";
const at = (time) => `2026-11-28T${time}.000Z`;
const issue = (number, time) => ({
  identifier: `AJA-${number}`, title: `Uzun başlıklı örnek duran iş ${number}`, stoppedAt: at(time),
});
const record = (errorCode, issues) => ({
  errorCode, count: issues.length, issues,
  firstStoppedAt: issues[0].stoppedAt, lastStoppedAt: issues.at(-1).stoppedAt,
});
// Newest record first, as the endpoint returns them.
const fixture = {
  firstRunAt: "2026-11-28T00:05:00+00:00",
  lastRunAt: "2026-11-28T19:45:00+00:00",
  items: [
    record(null, [issue(3020, "19:40:00")]),
    record("provider_quota", [{ identifier: "AJA-3015", title: longTitle, stoppedAt: at("19:30:00") }]),
    record("adapter_failed", [issue(3010, "19:24:01")]),
    record("adapter_failed", Array.from({ length: 9 }, (_, index) => issue(3001 + index, `19:${13 + index}:00`))),
    record(longCode, [issue(2990, "18:00:00")]),
  ],
};

async function openBoard(page) {
  let response = { json: fixture };
  await page.route("**/api/**", async (route) => {
    if (new URL(route.request().url()).pathname === "/api/stopped-groups") {
      await route.fulfill(response);
      return;
    }
    await route.fulfill({ json: { error: "Sahte pano verisi." } });
  });
  await page.goto("/");
  const section = page.getByRole("region", { name: "Ortak nedenle duran işler", exact: true });
  const rows = section.locator("li").filter({ has: page.getByRole("button") });
  return { section, rows, setResponse: (next) => { response = next; } };
}

const measure = (row, label) => row.locator("dl > div").filter({ hasText: label }).locator("dd");

async function detailsOf(row) {
  return row.page().locator(`#${await row.getByRole("button").getAttribute("aria-controls")}`);
}

async function expectReadable(section) {
  const minSize = await section.evaluate((root) => Math.min(...Array.from(root.querySelectorAll("*"))
    .filter((element) => element.getClientRects().length && element.textContent.trim())
    .map((element) => parseFloat(getComputedStyle(element).fontSize))));
  expect(minSize).toBeGreaterThanOrEqual(14);
}

async function expectWholeWords(section) {
  const breaking = await section.evaluate((root) => Array.from(root.querySelectorAll("*"))
    .filter((element) => {
      const style = getComputedStyle(element);
      return style.wordBreak === "break-all" || style.overflowWrap === "anywhere";
    }).length);
  expect(breaking).toBe(0);
}

test("shows one record per cause and opens it with the keyboard", async ({ page }, info) => {
  const { section, rows } = await openBoard(page);
  await expect(rows).toHaveCount(5);
  for (const button of await section.getByRole("button").all()) {
    await expect(button).toHaveAttribute("aria-expanded", "false");
  }

  const nine = rows.filter({ hasText: "adapter_failed" }).nth(1);
  await expect(nine.getByRole("button")).toContainText("Hata kodu");
  await expect(nine.getByRole("button")).toContainText("adapter_failed");
  await expect(measure(nine, "Duran iş sayısı")).toHaveText("9");
  await expect(measure(nine, "İlk durma")).toHaveText("28 Kasım 2026 Cumartesi, 19:13 UTC");
  await expect(measure(nine, "Son durma")).toHaveText("28 Kasım 2026 Cumartesi, 19:21 UTC");

  const later = rows.filter({ hasText: "adapter_failed" }).first();
  await expect(measure(later, "Duran iş sayısı")).toHaveText("1");
  await expect(measure(later, "İlk durma")).toHaveText("28 Kasım 2026 Cumartesi, 19:24 UTC");
  await expect(measure(rows.filter({ hasText: "provider_quota" }), "Duran iş sayısı")).toHaveText("1");
  const noCode = rows.filter({ hasText: "Hata kodu yok" });
  await expect(noCode).toHaveCount(1);
  await expect(measure(noCode, "Duran iş sayısı")).toHaveText("1");

  const button = nine.getByRole("button");
  await button.focus();
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Tab");
  await expect(button).toBeFocused();
  await expect(button).toHaveCSS("outline-style", "none");
  await expect(button).toHaveCSS("background-image", /^linear-gradient\(/);
  await page.keyboard.press("Enter");
  await expect(button).toHaveAttribute("aria-expanded", "true");
  const list = await detailsOf(nine);
  await expect(list.getByRole("listitem")).toHaveCount(9);
  const first = list.getByRole("listitem").first();
  await expect(first).toContainText("AJA-3001");
  await expect(first).toContainText("Uzun başlıklı örnek duran iş 3001");
  await expect(first).toContainText("28 Kasım 2026 Cumartesi, 19:13 UTC");
  await expect(list.getByRole("listitem").last()).toContainText("AJA-3009");
  await expect(button.locator(".stopped-chevron")).toHaveCSS("transition-timing-function", "cubic-bezier(0.65, 0, 0.35, 1)");
  // The measures tell two records with the same code apart for screen readers.
  await expect(button).toHaveAccessibleDescription(/Duran iş sayısı\s*9/);

  await expect(section.locator("footer")).toContainText(
    "Okunan dönem 28 Kasım 2026 Cumartesi, 00:05 UTC ile 28 Kasım 2026 Cumartesi, 19:45 UTC arasıdır.");
  await expect(section.locator("footer")).toContainText(
    "Aynı hata koduyla 10 dakika içinde duran işler tek kayıtta toplanır.");

  // A long code scrolls inside its own box. The page itself does not scroll sideways.
  const code = rows.filter({ hasText: longCode }).locator(".stopped-code");
  expect(await code.evaluate((element) => element.scrollWidth > element.clientWidth)).toBe(true);
  await rows.filter({ hasText: longCode }).getByRole("button").focus();
  await page.keyboard.press("ArrowRight");
  await expect.poll(() => code.evaluate((element) => element.scrollLeft)).toBeGreaterThan(0);
  await page.keyboard.press("ArrowLeft");
  await expect.poll(() => code.evaluate((element) => element.scrollLeft)).toBe(0);
  await button.focus();
  await expect(code).toHaveCSS("overflow-x", "auto");
  await expect(code).toHaveCSS("white-space", "nowrap");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
  await expectReadable(section);
  await expectWholeWords(section);

  // The section only shows data: every control is a row toggle.
  await expect(section.getByRole("button")).toHaveCount(5);
  await expect(section.locator("form, input, select, textarea, a")).toHaveCount(0);
  await section.screenshot({ path: info.outputPath("stopped-groups-320.png") });

  await page.keyboard.press("Space");
  await expect(button).toHaveAttribute("aria-expanded", "false");
  await expect(list).toBeHidden();

  // A record with one issue opens the same way, here with the mouse.
  await later.getByRole("button").click();
  await expect((await detailsOf(later)).getByRole("listitem")).toHaveCount(1);
  await expect(await detailsOf(later)).toContainText("AJA-3010");

  // A long title without spaces scrolls in its own box and keeps the page narrow.
  const quota = rows.filter({ hasText: "provider_quota" });
  await quota.getByRole("button").click();
  const title = (await detailsOf(quota)).getByText(longTitle, { exact: true });
  expect(await title.evaluate((element) => element.scrollWidth > element.clientWidth)).toBe(true);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);

  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(button.locator(".stopped-chevron")).toHaveCSS("transition-duration", "0s");
});

test.describe("touch", () => {
  test.use({ hasTouch: true });
  test("opens a record with a tap", async ({ page }) => {
    const { rows } = await openBoard(page);
    const button = rows.filter({ hasText: "provider_quota" }).getByRole("button");
    await button.tap();
    await expect(button).toHaveAttribute("aria-expanded", "true");
    await expect(await detailsOf(rows.filter({ hasText: "provider_quota" }))).toContainText("AJA-3015");
  });
});

test("writes a plain sentence when a stop time is missing", async ({ page }) => {
  const { rows, setResponse } = await openBoard(page);
  await expect(rows).toHaveCount(5);
  setResponse({ json: { ...fixture, items: [{
    errorCode: "adapter_failed", count: 1, firstStoppedAt: null, lastStoppedAt: null,
    issues: [{ identifier: "AJA-3030", title: "Bitiş anı olmayan iş", stoppedAt: null }],
  }] } });
  await page.locator("#refresh").click();
  await expect(rows).toHaveCount(1);
  await expect(measure(rows, "İlk durma")).toHaveText("Kayıtlı değil");
  await expect(measure(rows, "Son durma")).toHaveText("Kayıtlı değil");
  await rows.getByRole("button").click();
  await expect(await detailsOf(rows)).toContainText("Durma anı: Kayıtlı değil");
});

test("shows no umbrella run section in this change", async ({ page }) => {
  await openBoard(page);
  await expect(page.locator("#umbrella")).toHaveCount(0);
  await expect(page.locator(".umbrella-toggle")).toHaveCount(0);
});

test("says so when nothing stopped", async ({ page }) => {
  const { section, rows, setResponse } = await openBoard(page);
  await expect(rows).toHaveCount(5);
  setResponse({ json: { items: [], firstRunAt: null, lastRunAt: null } });
  await page.locator("#refresh").click();
  await expect(section.getByText("Duran iş yok.", { exact: true })).toBeVisible();
  await expect(rows).toHaveCount(0);
  await expect(section.locator("footer")).toContainText("Okunan dönemde koşu kaydı yok.");
});

test("removes previous records on HTTP errors and malformed responses", async ({ page }) => {
  const { section, rows, setResponse } = await openBoard(page);
  const refresh = page.locator("#refresh");
  for (const response of [
    { status: 502, json: { error: "Paperclip verisi okunamadı." } },
    { json: { items: [{}] } },
    { json: { items: [{ errorCode: "adapter_failed", count: 1, issues: [{}] }] } },
  ]) {
    await expect(rows).toHaveCount(5);
    setResponse(response);
    await refresh.click();
    await expect(section.getByText("Pano duran işleri okuyamadı. Bu yüzden liste boş görünür.")).toBeVisible();
    await expect(rows).toHaveCount(0);
    await expect(section.getByText("adapter_failed")).toHaveCount(0);
    await expect(section.locator("footer")).not.toContainText("Okunan dönem");
    await expect(refresh).toBeEnabled();
    setResponse({ json: fixture });
    await refresh.click();
  }
  await expect(rows).toHaveCount(5);
});

test("stays readable and inside the page on wider screens", async ({ page }, info) => {
  test.skip(!process.env.CI, "Wide viewports run in CI.");
  const { section, rows } = await openBoard(page);
  await expect(rows).toHaveCount(5);
  await rows.filter({ hasText: "adapter_failed" }).nth(1).getByRole("button").click();
  for (const width of [360, 375, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 800 });
    await expect(rows).toHaveCount(5);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    await expectReadable(section);
    await expectWholeWords(section);
  }
  await section.screenshot({ path: info.outputPath("stopped-groups-wide.png") });
});
