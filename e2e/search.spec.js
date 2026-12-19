const { expect, test } = require('@playwright/test');

const index = [
  { title: 'Alice', type: 'Member', text: 'Geometry', url: '/members/alice/' },
  { title: 'Bob', type: 'Member', text: 'Algebra', url: '/members/bob/' },
];

test('one pending index request serves only the latest query', async ({ page }) => {
  let release;
  const pending = new Promise((resolve) => { release = resolve; });
  let requests = 0;
  await page.route('**/search-index.json', async (route) => {
    requests++;
    await pending;
    await route.fulfill({ json: index });
  });
  await page.goto('./');
  await page.keyboard.press('/');
  const input = page.locator('#site-search-input');
  const status = page.locator('#site-search-status');
  await input.fill('Alice');
  await input.clear();
  await expect(status).toHaveText('Start typing to search the site.');
  await input.fill('Bob');
  release();
  await expect(status).toHaveText('1 result');
  await expect(page.locator('.site-search-result-title')).toHaveText(['Bob']);
  expect(requests).toBe(1);
});

test('search retries after failure and arrow keys move between the input and results', async ({ page }) => {
  let fail = true;
  await page.route('**/search-index.json', (route) =>
    route.fulfill(fail ? { status: 503 } : { json: index }),
  );
  await page.goto('./');
  const opener = page.locator('.header-main .brand');
  await opener.focus();
  await page.keyboard.press('/');
  const input = page.locator('#site-search-input');
  await input.fill('Alice');
  await expect(page.locator('#site-search-status')).toContainText('temporarily unavailable');
  fail = false;
  await input.fill('Member');
  const links = page.locator('#site-search-results a');
  await expect(links).toHaveCount(2);
  await input.press('ArrowDown');
  await expect(links.first()).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await expect(links.last()).toBeFocused();
  await page.keyboard.press('ArrowUp');
  await page.keyboard.press('ArrowUp');
  await expect(input).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(opener).toBeFocused();
});
