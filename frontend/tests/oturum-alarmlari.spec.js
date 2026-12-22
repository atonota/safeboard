// "claude_auth_required" alarmlarının gerçek ve yanlış diye ayrılması (AJA-2395). Bütün veri sahtedir.
import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

test.use({ serviceWorkers: "block" });

const DATA = JSON.parse(readFileSync(new URL("./fixtures/data.json", import.meta.url), "utf8"));

async function open(page, data = DATA) {
  await page.route("**/api/data", (route) => route.fulfill({ json: data }));
  await page.route("**/api/burndown**", (route) => route.fulfill({ json: { error: "Sahte veride burndown yok." } }));
  await page.goto("/");
  await expect(page.locator("#oturum-gruplari .kpi").first()).toBeVisible();
}

const tile = (page, name) => page.locator("#oturum-gruplari .kpi").filter({ has: page.getByText(name, { exact: true }) });

test("gerçek alarm ve yanlış alarm ayrı sayılarla görünür", async ({ page }) => {
  await open(page);
  await expect(page.getByRole("heading", { name: "Oturum alarmları" })).toBeVisible();
  await expect(page.locator("#oturum-gruplari .kpi")).toHaveCount(2);
  await expect(tile(page, "Gerçek alarm").locator(".v")).toHaveText("1");
  await expect(tile(page, "Yanlış alarm").locator(".v")).toHaveText("2");
  await expect(page.locator("#oturum-ozet")).toContainText("1000");
});

test("yalnız gerçek alarm sorun diye işaretlidir", async ({ page }) => {
  await open(page);
  const real = page.locator('#oturum-gruplari .kpi[data-real="true"]');
  await expect(real).toHaveCount(1);
  await expect(real).toContainText("Gerçek alarm");
  await expect(real.getByText("Oturum gerekli", { exact: true })).toBeVisible();
  await expect(tile(page, "Yanlış alarm").getByText("Oturum gerekli", { exact: true })).toHaveCount(0);
});

test("her alarmın nedeni ve oturum durumu yazıyla söylenir", async ({ page }) => {
  await open(page);
  const rows = page.locator("#oturum-liste li");
  await expect(rows).toHaveCount(3);
  await expect(rows.nth(0)).toContainText("Yanlış alarm");
  await expect(rows.nth(0)).toContainText("Kayıtta başarılı sonuç var.");
  await expect(rows.nth(0)).toContainText("SIGTERM");
  await expect(rows.nth(1)).toContainText("Gerçek alarm");
  await expect(rows.nth(1)).toContainText("Kayıtta oturum hatası yazıyor.");
  await expect(rows.nth(1)).toContainText("Oturum kapalı");
  await expect(rows.nth(2)).toContainText("Oturum açık");
});

test("alarm yoksa bölüm bunu söyler", async ({ page }) => {
  await open(page, { ...DATA, authAlarms: { real: 0, false: 0, runs: 1000, alarms: [] } });
  await expect(page.locator("#oturum-liste")).toContainText("Son çalışmalarda oturum alarmı yok.");
});

test("oturum alarmları okunamazsa bölüm bunu söyler", async ({ page }) => {
  const { authAlarms, ...rest } = DATA;
  await page.route("**/api/data", (route) => route.fulfill({ json: { ...rest, errors: ["Oturum alarmları okunamadı: sahte hata"] } }));
  await page.route("**/api/burndown**", (route) => route.fulfill({ json: { error: "Sahte veride burndown yok." } }));
  await page.goto("/");
  await expect(page.locator("#oturum-gruplari")).toContainText("Oturum alarmları okunamadı.");
  await expect(page.locator("#oturum-gruplari .kpi")).toHaveCount(0);
});

test("sayfa yatay taşmaz", async ({ page }) => {
  await open(page);
  const { scroll, client } = await page.evaluate(() => ({ scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth }));
  expect(scroll).toBeLessThanOrEqual(client);
  const box = await page.locator("#oturum").boundingBox();
  expect(box.x).toBeGreaterThanOrEqual(0);
  expect(box.x + box.width).toBeLessThanOrEqual(page.viewportSize().width);
});

test("bölüme üst menüden gidilir", async ({ page }) => {
  await open(page);
  const link = page.getByRole("navigation", { name: "Bu sayfada" }).getByRole("link", { name: "Oturum" });
  await expect(link).toHaveAttribute("href", "#oturum");
});
