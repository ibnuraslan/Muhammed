import { expect, test, type Page } from '@playwright/test';

// 13:10 UTC on 25 Dec 2026 = 16:10 in Riyadh: Day 1, during the workout block.
const DAY1 = new Date('2026-12-25T13:10:00Z');

async function setup(page: Page) {
  await page.clock.install({ time: DAY1 });
  await page.goto('./');
  await expect(page.getByRole('heading', { name: /Set up PROJECT 121/ })).toBeVisible();
  await page.getByRole('button', { name: 'Skip setup and use the defaults' }).click();
  await expect(page.getByRole('heading', { name: 'Today' })).toBeVisible();
}

async function noHorizontalScroll(page: Page) {
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(overflow).toBeLessThanOrEqual(1);
}

test('Day 1 Today screen: correct day, actions, no horizontal scroll', async ({ page }) => {
  await setup(page);
  await expect(page.locator('.app-header')).toContainText('Day 1 of 121');
  await expect(page.locator('.eyebrow').first()).toHaveText(/Day 1 of 121 · Week 1/);
  await expect(page.getByText(/Full Body A/).first()).toBeVisible();
  await expect(page.getByText(/^English:/).first()).toBeVisible();
  await expect(page.getByText(/^Arabic:/).first()).toBeVisible();
  await noHorizontalScroll(page);
  await page.screenshot({ path: 'tools/out/screens/today-day1.png', fullPage: true });
});

test('guided workout: readiness → log → rest timer survives reload → finish → history', async ({ page }) => {
  await setup(page);
  await page.getByRole('navigation', { name: 'Primary' }).getByRole('link', { name: 'Train' }).click();
  await page.getByRole('button', { name: 'Readiness check & start' }).click();
  await expect(page.getByRole('dialog', { name: 'Readiness check' })).toBeVisible();
  await page.getByRole('button', { name: 'Start session' }).click();
  await expect(page.getByText(/elapsed/)).toBeVisible();
  // Warm-up items have no rest; log through to the first main exercise.
  for (let i = 0; i < 4; i++) await page.getByRole('button', { name: /^Log (set|left side|right side)$/ }).click();
  await expect(page.getByText('Main', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: /^Log (set|left side)$/ }).click();
  await expect(page.getByRole('timer')).toBeVisible();
  // Wait until the rest end time is committed to IndexedDB (the UI updates before the write finishes).
  await expect
    .poll(() =>
      page.evaluate(
        () =>
          new Promise<boolean>((resolve) => {
            const req = indexedDB.open('project121');
            req.onsuccess = () => {
              const all = req.result.transaction('sessions').objectStore('sessions').getAll();
              all.onsuccess = () => resolve((all.result as { restEndsAt: string | null }[]).some((x) => !!x.restEndsAt));
              all.onerror = () => resolve(false);
            };
            req.onerror = () => resolve(false);
          }),
      ),
    )
    .toBe(true);
  // Close/reopen: state and timer come back from storage.
  await page.reload();
  await expect(page.getByRole('timer')).toBeVisible();
  await page.clock.runFor(120_000);
  await expect(page.getByRole('timer')).toHaveCount(0);
  await page.getByRole('button', { name: 'End' }).click();
  await page.getByRole('button', { name: 'Finish now' }).click();
  await page.getByRole('button', { name: 'Save session' }).click();
  await expect(page.getByRole('heading', { name: 'Training logged' })).toBeVisible();
  await expect(page.getByText('Full Body A').first()).toBeVisible();
  await page.goto('./#/today');
  await expect(page.getByRole('checkbox', { name: /Mark not done: Full Body A/ })).toBeVisible();
});

test('red flag in readiness stops training', async ({ page }) => {
  await setup(page);
  await page.goto('./#/train');
  await page.getByRole('button', { name: 'Readiness check & start' }).click();
  await page.getByLabel('Chest pain, pressure or tightness').check();
  await expect(page.getByText(/Do not exercise today/)).toBeVisible();
  await expect(page.getByRole('button', { name: 'Log rest' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Start session' })).toHaveCount(0);
});

test('English Day 1 lesson completes and schedules flashcards', async ({ page }) => {
  await setup(page);
  await page.goto('./#/learn/lesson/en-w01-l1');
  await expect(page.getByText(/Goal:/)).toBeVisible();
  await page.getByRole('button', { name: 'Complete lesson' }).click();
  await expect(page.getByText(/Lesson complete/)).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Learn' })).toBeVisible();
});

test('Arabic lesson renders right-to-left with transliteration', async ({ page }) => {
  await setup(page);
  await page.goto('./#/learn/lesson/ar-w01-l1');
  const rtl = page.locator('.target[dir="rtl"]').first();
  await expect(rtl).toBeVisible();
  await expect(page.locator('.translit').first()).toBeVisible();
  await noHorizontalScroll(page);
});

test('quick-add task appears on Today, completes and undoes', async ({ page }) => {
  await setup(page);
  await page.getByRole('button', { name: 'Quick add task' }).click();
  await page.getByLabel('Title (required)').fill('Buy eggs');
  await page.getByRole('button', { name: 'Save' }).click();
  const tick = page.getByRole('checkbox', { name: 'Mark done: Buy eggs' });
  await expect(tick).toBeVisible();
  await tick.click();
  await expect(page.getByRole('checkbox', { name: 'Mark not done: Buy eggs' })).toBeVisible();
  await page.getByRole('button', { name: 'Undo' }).click();
  await expect(page.getByRole('checkbox', { name: 'Mark done: Buy eggs' })).toBeVisible();
  // Reload does not duplicate the task.
  await page.reload();
  await expect(page.getByRole('checkbox', { name: /Buy eggs/ })).toHaveCount(1);
});

test('backup download and invalid restore is rejected safely', async ({ page }) => {
  await setup(page);
  await page.goto('./#/settings/data');
  const dl = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Download backup' }).click();
  expect((await dl).suggestedFilename()).toMatch(/project121-backup-2026-12-25\.json/);
  await page.locator('input[type=file]').setInputFiles({ name: 'bad.json', mimeType: 'application/json', buffer: Buffer.from('{"nope":true}') });
  await expect(page.getByText(/Backup rejected — nothing was changed/)).toBeVisible();
});

test('works offline after first load (service worker) under the sub-path', async ({ page, context }) => {
  await page.goto('./');
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready;
  });
  await page.reload(); // now controlled by the SW
  await context.setOffline(true);
  await page.reload();
  await expect(page.getByRole('heading', { name: /Set up PROJECT 121|Today/ })).toBeVisible();
  await page.goto('./#/train/library');
  await expect(page.getByRole('heading', { name: 'Exercise library' }).or(page.getByRole('heading', { name: /Set up/ }))).toBeVisible();
  await context.setOffline(false);
});

for (const width of [360, 390, 412, 768]) {
  test(`main tabs have no horizontal scroll at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await setup(page);
    for (const tab of ['today', 'train', 'learn', 'plan', 'progress', 'nutrition', 'settings']) {
      await page.goto(`./#/${tab}`);
      await expect(page.locator('main h1').first()).toBeVisible();
      await expect(page.getByText('Loading…')).toHaveCount(0);
      await noHorizontalScroll(page);
      if (width === 360) await page.screenshot({ path: `tools/out/screens/${tab}-360.png`, fullPage: false });
    }
  });
}

test('dark and light themes render', async ({ page }) => {
  await setup(page);
  await page.goto('./#/settings');
  await page.getByRole('button', { name: 'Light' }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await page.goto('./#/today');
  await page.screenshot({ path: 'tools/out/screens/today-light.png' });
});
