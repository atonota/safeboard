import { expect, test } from '@playwright/test';

// The board scrolls on open, so the notice must stay in the sticky top bar,
// fully inside the viewport and not covered by anything (AJA-3255).
const data = {
  at: new Date().toISOString(),
  machine: { load: 0, cpus: 1 },
  paperclip: {
    status: {}, burn: [{ open: 0 }], daily: [{ done: 0, new: 0 }],
    agents: {}, staleBlocked: 0, blocked: [], recent: [],
  },
};

test.use({ locale: 'tr-TR' });

test.beforeEach(async ({ page }) => {
  await page.route('**/api/data', (route) => route.fulfill({ json: data }));
  await page.route('**/api/burndown?*', (route) => route.fulfill({ json: { error: 'Deneme verisi' } }));
});

async function expectNoticeVisible(page) {
  const notice = page.getByRole('status').filter({ hasText: 'Çevrimdışısınız.' });
  await expect(notice).toBeVisible();
  await expect(notice).toBeInViewport({ ratio: 1 });
  const hidden = await notice.evaluate((el) => {
    const r = el.getBoundingClientRect();
    const points = [[r.left + 4, r.top + 4], [r.right - 4, r.top + 4], [r.left + 4, r.bottom - 4], [r.right - 4, r.bottom - 4]];
    return points.filter(([x, y]) => !el.contains(document.elementFromPoint(x, y))).length;
  });
  expect(hidden, 'corners of the notice covered by other content').toBe(0);
}

test('320 px: offline notice is fully visible when the board opens offline', async ({ page }) => {
  await page.addInitScript(() => Object.defineProperty(Navigator.prototype, 'onLine', { get: () => false }));
  await page.goto('/?lang=tr');
  await expect(page.locator('#ago')).not.toHaveText('Yükleniyor');
  await page.waitForTimeout(500);
  await expectNoticeVisible(page);
});

test('320 px: offline notice is fully visible when the connection drops', async ({ page, context }) => {
  await page.goto('/?lang=tr');
  await expect(page.locator('#ago')).not.toHaveText('Yükleniyor');
  await page.waitForTimeout(500);
  const card = page.locator('main .card').nth(2);
  const before = (await card.boundingBox()).y;
  await context.setOffline(true);
  await expectNoticeVisible(page);
  // The notice grows the sticky bar; the content the reader looks at must not jump.
  expect(Math.abs((await card.boundingBox()).y - before), 'content moved when the notice appeared').toBeLessThanOrEqual(1);
  await page.locator('#refresh').click();
  await expect(page.locator('#refresh')).toBeEnabled();
  await page.waitForTimeout(300);
  await expectNoticeVisible(page);
  await context.setOffline(false);
});

// The notice follows the board's language, not the browser's (AJA-3196).
test('offline notice uses the chosen board language', async ({ page, context }) => {
  await page.goto('/');
  await expect(page.locator('#ago')).not.toHaveText('Loading');
  await context.setOffline(true);
  const notice = page.locator('.offline');
  await expect(notice).toContainText('You are offline.');
  await expect(notice).toHaveAttribute('lang', 'en-GB');
  await page.getByRole('button', { name: 'Türkçe' }).click();
  await expect(notice).toContainText('Çevrimdışısınız.');
  await expect(notice).toHaveAttribute('lang', 'tr');
  await context.setOffline(false);
});
