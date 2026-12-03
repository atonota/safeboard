import { expect, test } from '@playwright/test';

test('320 px: stage filters, discard, share and go back', async ({ page, context }) => {
  await context.route(/\/api\/data(?:\?|$)/, (route) => route.fulfill({ json: {
    machine: { load: 0, cpus: 1 },
    paperclip: {
      status: {}, burn: [{ open: 0 }], daily: [{ done: 0, new: 0 }],
      agents: {}, staleBlocked: 0, blocked: [], recent: [], matchingIssues: 1,
    },
  } }));
  await context.route(/\/api\/burndown(?:\?|$)/, (route) => route.fulfill({ json: { error: 'Deneme' } }));
  await page.goto('/?lang=tr&team=unknown&range=custom&from=2026-02-30');
  const filters = page.getByRole('button', { name: /^Süzgeçler/ });
  const open = async () => {
    await filters.click();
    const dialog = page.getByRole('dialog', { name: 'Süzgeçler' });
    await expect(dialog).toBeVisible();
    return dialog;
  };
  let dialog = await open();
  await expect(dialog.getByRole('combobox', { name: 'Takım' })).toHaveValue('');
  const chooseTeam = async () => {
    await dialog.getByRole('combobox', { name: 'Takım' }).focus();
    await page.keyboard.press('ArrowDown');
    await page.keyboard.press('Enter');
  };
  await chooseTeam();
  expect(new URL(page.url()).searchParams.get('team')).toBe('unknown');
  await dialog.getByRole('button', { name: 'Süzgeçleri kapat' }).click();
  await expect(dialog).toBeHidden();
  await expect(filters).toBeFocused();

  dialog = await open();
  await chooseTeam();
  await dialog.getByRole('button', { name: 'Sonuçları göster' }).click();
  await expect(page).toHaveURL(/team=team-a/);
  await expect(page).toHaveURL(/lang=tr/);
  expect(new URL(page.url()).searchParams.has('range')).toBe(false);
  await expect(page.locator('#bd-teams button[aria-pressed="true"]')).toHaveText('Team A');

  const copy = await context.newPage();
  await copy.goto(page.url());
  await expect(copy.locator('#bd-teams button[aria-pressed="true"]')).toHaveText('Team A');
  await copy.close();

  await page.goBack();
  await expect(page.locator('#bd-teams button[aria-pressed="true"]')).toHaveText('Hepsi');
  await page.locator('#bd-teams').getByRole('button', { name: 'Team B' }).click();
  await expect(page).toHaveURL(/team=team-b/);
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth))
    .toBeLessThanOrEqual(0);
});
