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

test('titles outrank body hits and keyboard users can reach the complete list', async ({ page }) => {
  const entries = Array.from({ length: 13 }, (_, i) => ({
    title: `Notes ${i}`, text: 'Geometry', type: 'Teaching', url: `/teaching/${i}/`,
  }));
  entries.push({ title: 'Geometry', text: '', type: 'Publication', url: '/publications/geometry/' });
  await page.route('**/search-index.json', (route) => route.fulfill({ json: entries }));
  await page.goto('./');
  await page.keyboard.press('/');
  await page.locator('#site-search-input').fill('geometry');
  const links = page.locator('#site-search-results a');
  const status = page.locator('#site-search-status');
  await expect(status).toHaveText('12 of 14 results');
  await expect(links).toHaveCount(12);
  await expect(links.first()).toHaveAttribute('href', /\/publications\/geometry\/$/);
  await links.last().press('ArrowDown');
  const more = page.getByRole('button', { name: 'Show more results' });
  await expect(more).toBeFocused();
  await more.press('Enter');
  await expect(links.nth(12)).toBeFocused();
  await expect(status).toHaveText('14 results');
  await expect(more).toHaveCount(0);
});

test('German spellings and researcher and publication identifiers resolve to real pages', async ({ page }) => {
  await page.goto('./');
  await page.keyboard.press('/');
  const input = page.locator('#site-search-input');
  const first = page.locator('#site-search-results a').first();
  for (const term of ['Boeckle', 'Böckle', 'https://orcid.org/0000-0003-1758-1537']) {
    await input.fill(term);
    await expect(first).toHaveAttribute('href', /\/members\/prof-dr-gebhard-bockle\/$/);
  }
  const doi = '10.48550/arXiv.2502.10799';
  await input.fill(`https://doi.org/${doi}`);
  await expect(first).toHaveAttribute('href', /\/publications\/on-the-image-of-automorphic-galois-representations\/$/);
  await first.click();
  await expect(page.locator('h1').first()).toContainText('Automorphic Galois Representations');

  await page.goto('publications/');
  await page.locator('#publication-search-input').fill(doi);
  await expect(page.locator('#publication-grid > .publication-card:visible')).toHaveCount(1);
});

test('German queries show the localized destination and result count', async ({ page }) => {
  await page.goto('de/');
  await page.keyboard.press('/');
  await page.locator('#site-search-input').fill('Kontakt');
  await expect(page.locator('#site-search-status')).toContainText('Treffer');
  const link = page.locator('#site-search-results a').first();
  await expect(link).toHaveAttribute('href', /\/de\/kontakt\/$/);
  await link.click();
  await page.waitForURL('**/de/kontakt/', { waitUntil: 'load' });
  await expect(page.locator('html')).toHaveAttribute('lang', /^de/);
  await page.keyboard.press('/');
  await page.locator('#site-search-input').fill('10.48550/arXiv.2502.10799');
  await expect(link).toHaveAttribute('href', /\/de\/publikationen\/on-the-image-of-automorphic-galois-representations\/$/);
  await link.click();
  await expect(page.locator('html')).toHaveAttribute('lang', 'de');
  await expect(page.locator('.publication-page')).toBeVisible();
});
