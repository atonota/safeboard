import { expect, test } from '@playwright/test';

// The fake API responses must reach page.route before the dashboard renders.
test.use({ serviceWorkers: 'block' });

test.beforeEach(async ({ page }) => {
  await page.route('**/api/data', (route) => route.fulfill({
    json: {
      machine: { load: 0, cpus: 1 },
      paperclip: {
        status: {},
        burn: [{ open: 0 }],
        daily: [{ done: 0, new: 0 }],
        agents: {},
        staleBlocked: 0,
        blocked: [],
        recent: [],
      },
    },
  }));
  await page.route('**/api/burndown?*', (route) =>
    route.fulfill({ json: { error: 'Deneme verisi' } }));
  await page.goto('/');
  for (const [group, label] of [['bd-teams', 'Hepsi'], ['teams', 'Hepsi'], ['sorts', 'Çok iş']]) {
    await expect(page.locator(`#${group} button[aria-pressed="true"]`)).toHaveText(label);
  }
});

test('320 px: Tab draws a focus line on every toggle button', async ({ page }) => {
  const toggles = page.locator('button[aria-pressed]:visible');
  const count = await toggles.count();
  expect(await page.locator('button[aria-pressed="false"]:visible').count()).toBeGreaterThan(0);
  const shadows = await toggles.evaluateAll((buttons) =>
    buttons.map((button) => getComputedStyle(button).boxShadow));
  const visited = new Set();

  for (let step = 0; step < 60 && visited.size < count; step++) {
    await page.keyboard.press('Tab');
    const focused = page.locator(':focus');
    if (await focused.count() === 0) break;
    await expect.soft(focused).toHaveCSS('outline-style', 'none');
    const index = await toggles.evaluateAll((buttons) => buttons.indexOf(document.activeElement));
    if (index === -1) continue;
    visited.add(index);
    await expect.soft(focused).toHaveCSS('box-shadow', shadows[index]);
    await expect.soft(focused, await focused.textContent())
      .toHaveCSS('background-image', /^linear-gradient\(/, { timeout: 500 });
    await expect.soft(focused).toHaveCSS('background-position', '50% 100%', { timeout: 500 });
  }

  expect(visited.size).toBe(count);
  const overflow = await page.evaluate(() => {
    const root = document.documentElement;
    return root.scrollWidth - root.clientWidth;
  });
  expect(overflow).toBeLessThanOrEqual(0);
});

test('320 px: only Tab and Shift+Tab enable the focus line', async ({ page }) => {
  const all = page.getByRole('group', { name: 'Burndown takımı' })
    .getByRole('button', { name: 'Hepsi' });
  const root = page.locator('html');

  await all.click();
  for (const key of ['ArrowRight', 'ArrowLeft', 'Escape']) {
    await page.keyboard.press(key);
    await expect(root).not.toHaveClass(/\bkbd\b/);
    await expect(all).toHaveCSS('background-image', 'none');
  }

  await page.keyboard.press('Tab');
  await expect(root).toHaveClass(/\bkbd\b/);
  await page.mouse.click(2, 2);
  await expect(root).not.toHaveClass(/\bkbd\b/);
  const next = page.locator('#bd-teams button').nth(1);
  await next.focus();
  await expect(root).not.toHaveClass(/\bkbd\b/);
  await page.keyboard.press('Shift+Tab');
  await expect(all).toBeFocused();
  await expect(root).toHaveClass(/\bkbd\b/);
  await expect(all).toHaveCSS('background-image', /^linear-gradient\(/, { timeout: 500 });
});
