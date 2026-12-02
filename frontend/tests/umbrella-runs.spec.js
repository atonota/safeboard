import { expect, test } from "@playwright/test";

const day = "2026-11-28";
const fixture = {
  issuesComplete: true,
  firstRunAt: "2026-11-28T00:00:00Z",
  lastRunAt: "2026-11-28T23:59:00Z",
  items: [
    {
      issueId: "first", identifier: "AJA-1234", title: "Birden çok alt işi olan uzun başlıklı şemsiye iş",
      total: 665, ratePercent: 18, groups: { newResult: 118, commentOnly: 500, notFinished: 47 },
      days: { [day]: 42 }, reasons: { issue_blocker_stalled: 61, issue_commented: 6, future_reason: 5 }, noReason: 2,
    },
    {
      issueId: "empty", identifier: "AJA-1235", title: "Koşusu olmayan iş",
      total: 0, ratePercent: null, groups: { newResult: 0, commentOnly: 0, notFinished: 0 },
      days: {}, reasons: {}, noReason: 0,
    },
  ],
};

async function openBoard(page, data = fixture) {
  let response = { json: data };
  await page.clock.setFixedTime(new Date("2026-11-28T22:30:00Z"));
  await page.route("**/api/**", async (route) => {
    if (new URL(route.request().url()).pathname === "/api/umbrella-runs") {
      await route.fulfill(response);
      return;
    }
    await route.fulfill({ json: { error: "Sahte pano verisi." } });
  });
  await page.goto("/");
  return { section: page.getByRole("region", { name: "Şemsiye işlerin koşuları", exact: true }), setResponse: (next) => { response = next; } };
}

async function expectReadable(section) {
  const minSize = await section.evaluate((root) => Math.min(...Array.from(root.querySelectorAll("*"))
    .filter((element) => element.getClientRects().length && element.textContent.trim())
    .map((element) => parseFloat(getComputedStyle(element).fontSize))));
  expect(minSize).toBeGreaterThanOrEqual(14);
}

test("shows the seven measures and opens details with the keyboard", async ({ page }, info) => {
  const { section } = await openBoard(page);
  await expect(section.getByText("yüzde 18", { exact: true })).toBeVisible();
  await expect(section.getByText("Koşu yok", { exact: true })).toBeVisible();
  for (const [label, value] of [
    ["Bugünkü koşu", "42"], ["Toplam koşu", "665"], ["Bağlı iş durdu uyarısı", "61"],
    ["Yeni sonuç üretti", "118"], ["Yalnız yorum yazdı", "500"], ["Koşu bitmedi", "47"],
    ["Yeni sonuç oranı", "yüzde 18"],
  ]) {
    const measure = section.locator("dl > div").filter({ has: page.getByText(label, { exact: true }) }).first();
    await expect(measure.locator("dd")).toHaveText(value);
  }
  const button = section.getByRole("button", { name: /AJA-1234/ });
  await button.focus();
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Tab");
  await expect(button).toBeFocused();
  await expect(button).toHaveCSS("outline-style", "none");
  await expect(button).toHaveCSS("box-shadow", "none");
  await expect(button).toHaveCSS("background-image", /^linear-gradient\(/);
  await expect(button).toHaveCSS("background-position", "50% 100%");
  await page.keyboard.press("Enter");
  await expect(button).toHaveAttribute("aria-expanded", "true");
  const details = page.locator(`#${await button.getAttribute("aria-controls")}`);
  await expect(details.getByRole("heading", { name: "Günlere göre koşu sayısı" })).toBeVisible();
  await expect(details.getByRole("heading", { name: "Nedenlere göre koşu sayısı" })).toBeVisible();
  for (const label of ["Bağlı iş durdu: 61", "Yeni yorum: 6", "Diğer neden: 5", "Neden kaydı yok: 2"]) {
    await expect(details.getByText(label, { exact: true })).toBeVisible();
  }
  await expect(button.locator(".umbrella-chevron")).toHaveCSS("transition-timing-function", "cubic-bezier(0.65, 0, 0.35, 1)");
  await expect(section.getByText("Gün sınırı UTC saatine göredir.")).toBeVisible();
  await expect(section.locator("footer")).toContainText("28 Kasım 2026 Cumartesi");
  await expect(section.locator("footer")).toContainText("23:59");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
  await expectReadable(section);
  await section.screenshot({ path: info.outputPath("umbrella-runs-320.png") });
  await page.keyboard.press("Space");
  await expect(button).toHaveAttribute("aria-expanded", "false");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await button.click();
  await expect(button).toHaveAttribute("aria-expanded", "true");
  await expect(button.locator(".umbrella-chevron")).toHaveCSS("transition-duration", "0s");
});

test("removes previous results on HTTP errors and malformed responses", async ({ page }) => {
  const { section, setResponse } = await openBoard(page);
  const refresh = page.locator("#refresh");
  for (const response of [{ status: 502, json: { error: "Veri alınamadı." } }, { json: { items: [{}] } }]) {
    await expect(section.getByText("yüzde 18", { exact: true })).toBeVisible();
    setResponse(response);
    await refresh.click();
    await expect(section.getByText("Pano koşu bilgilerini alamadı.")).toBeVisible();
    await expect(section.getByText("yüzde 18", { exact: true })).toHaveCount(0);
    await expect(refresh).toBeEnabled();
    setResponse({ json: fixture });
    await refresh.click();
  }
  await expect(section.getByText("yüzde 18", { exact: true })).toBeVisible();
});

const incompleteReadWarning = "İşlerin hepsi okunamadı. Sayılar eksik olabilir.";

for (const width of [320, 360, 375, 390]) {
  test(`shows a readable warning for incomplete reads at ${width}px`, async ({ page }, info) => {
    test.skip(width !== 320 && !process.env.CI, "Wide viewports run in CI.");
    await page.setViewportSize({ width, height: 800 });
    const { section, setResponse } = await openBoard(page, { ...fixture, issuesComplete: false });
    const warning = section.getByText(incompleteReadWarning, { exact: true });
    await expect(warning).toBeVisible();
    await expect(section.getByText("yüzde 18", { exact: true })).toBeVisible();
    await expectReadable(section);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    if (width === 320) {
      await warning.evaluate((element) => element.scrollIntoView({ block: "center", behavior: "instant" }));
      await expect(warning).toBeInViewport({ ratio: 1 });
      await page.screenshot({ path: info.outputPath("umbrella-incomplete-320.png") });
    }

    setResponse({ json: fixture });
    await page.locator("#refresh").click();
    await expect(page.locator("#refresh")).toBeEnabled();
    await expect(warning).toBeHidden();
  });
}

test("contains scrolling and keeps details on wide screens", async ({ page }, info) => {
  test.skip(!process.env.CI, "Wide viewports run in CI.");
  const { section } = await openBoard(page);
  await expect(section.getByText("yüzde 18", { exact: true })).toBeVisible();
  for (const width of [360, 375, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 800 });
    await expect(section.getByRole("table")).toHaveCount(width < 768 ? 0 : 1);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    await expectReadable(section);
    if (width === 768) {
      const region = section.getByRole("region", { name: "Şemsiye işlerin koşu tablosu" });
      const scroll = await region.evaluate((element) => {
        element.scrollLeft = element.scrollWidth;
        return element.scrollLeft;
      });
      expect(scroll).toBeGreaterThan(0);
    }
  }
  await section.getByRole("button", { name: /AJA-1234/ }).click();
  await expect(section.getByRole("heading", { name: "Nedenlere göre koşu sayısı" })).toBeVisible();
  await section.screenshot({ path: info.outputPath("umbrella-runs-wide.png") });
});
