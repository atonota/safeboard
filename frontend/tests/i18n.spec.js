import { expect, test } from '@playwright/test';

const data = {
  at: '2026-11-29T10:00:00Z',
  machine: { load: 1.5, cpus: 8 },
  github: [],
  paperclip: {
    status: { in_progress: 1234 },
    burn: [{ t: '2026-11-28T10:00:00Z', open: 1200 }, { t: '2026-11-29T10:00:00Z', open: 1234 }],
    daily: [{ d: '2026-11-29', done: 2, new: 3 }],
    agents: { running: 1 },
    staleBlocked: 0,
    blocked: [],
    recent: [{ id: 'AJA-1', title: 'Done item', at: '2026-11-29T09:05:00Z' }],
    workload: [],
  },
};
const burndown = {
  team: 'Hepsi',
  sprint: { name: 'Sprint 1', start: '2026-11-23', end: '2026-12-06', source: 'ayar' },
  days: [
    { d: '2026-11-23', scope: 5, remaining: 5, done: 0, added: 0, removed: 0 },
    { d: '2026-11-24', scope: 5, remaining: 4, done: 1, added: 0, removed: 0 },
    { d: '2026-11-25', future: true },
  ],
};

test.beforeEach(async ({ page }) => {
  await page.route('**/api/data', (route) => route.fulfill({ json: data }));
  await page.route('**/api/burndown?*', (route) => route.fulfill({ json: burndown }));
});

const overflow = (page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);

test('first visit opens in en-GB', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('html')).toHaveAttribute('lang', 'en-GB');
  await expect(page.locator('#refresh')).toHaveText('Refresh');
  await expect(page.locator('#h-open')).toHaveText('Unfinished work');
  await expect(page.locator('#open')).toHaveText('1,234');
  await expect(page.locator('#bd-when')).toContainText('23 November 2026');
  await expect(page.locator('#bd-teams button[aria-pressed="true"]')).toHaveText('All');
});

test('320 px: the language switch changes the page and keeps the choice', async ({ page }) => {
  await page.goto('/');
  const group = page.getByRole('group', { name: 'Language' });
  await expect(group).toBeVisible();
  await group.getByRole('button', { name: 'Türkçe' }).click();

  await expect(page.locator('html')).toHaveAttribute('lang', 'tr');
  await expect(page).toHaveURL(/[?&]lang=tr\b/);
  await expect(page.locator('#refresh')).toHaveText('Yenile');
  await expect(page.locator('#h-open')).toHaveText('Bitmemiş iş');
  await expect(page.locator('#open')).toHaveText('1.234');
  await expect(page.locator('#bd-when')).toContainText('23 Kasım 2026 Pazartesi');
  await expect(page.locator('#bd-teams button[aria-pressed="true"]')).toHaveText('Hepsi');
  expect(await overflow(page)).toBeLessThanOrEqual(0);

  await page.goto('/');
  await expect(page.locator('html')).toHaveAttribute('lang', 'tr');
  await page.getByRole('group', { name: 'Dil' }).getByRole('button', { name: 'English' }).click();
  await expect(page.locator('html')).toHaveAttribute('lang', 'en-GB');
  await expect(page.locator('#refresh')).toHaveText('Refresh');
});

test('the address wins over the saved language', async ({ page, context }) => {
  await page.goto('/');
  await page.evaluate(() => localStorage.setItem('safeboard.lang', 'en-GB'));
  const fresh = await context.newPage();
  await fresh.goto('/?lang=tr');
  await expect(fresh.locator('html')).toHaveAttribute('lang', 'tr');
  await expect(fresh.locator('#pause')).toHaveText('Durdur');
});

test('320 px: the language switch works with the keyboard, without a ring', async ({ page }) => {
  await page.goto('/');
  const turkish = page.getByRole('button', { name: 'Türkçe' });
  for (let step = 0; step < 20; step++) {
    await page.keyboard.press('Tab');
    if (await turkish.evaluate((el) => el === document.activeElement)) break;
  }
  await expect(turkish).toBeFocused();
  await expect(turkish).toHaveCSS('outline-style', 'none');
  await expect(turkish).toHaveCSS('background-image', /^linear-gradient\(/, { timeout: 500 });
  await page.keyboard.press('Enter');
  await expect(page.locator('html')).toHaveAttribute('lang', 'tr');
  await expect(page.getByRole('button', { name: 'Türkçe' })).toHaveAttribute('aria-pressed', 'true');
});
