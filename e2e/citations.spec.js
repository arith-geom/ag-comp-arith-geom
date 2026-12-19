const { expect, test } = require('@playwright/test');
const { readFile } = require('node:fs/promises');

test('BibTeX and RIS downloads describe the selected publication', async ({ page }) => {
  await page.goto('publications/');
  await page.locator('#publication-grid .publication-title a').first().click();
  await expect(page.locator('.publication-page')).toBeVisible();
  const detailURL = page.url();
  const canonical = await page.locator('link[rel="canonical"]').getAttribute('href');
  expect(new URL(canonical).pathname).toBe(new URL(detailURL).pathname);

  for (const [format, file] of [['BibTeX', 'citation.bib'], ['RIS', 'citation.ris']]) {
    const link = page.getByRole('link', { name: format, exact: true });
    const [download] = await Promise.all([page.waitForEvent('download'), link.click()]);
    expect(download.url()).toBe(new URL(file, detailURL).href);
    expect(download.suggestedFilename()).toBe(file);
    expect(await download.failure()).toBeNull();

    const text = (await readFile(await download.path(), 'utf8')).trim();
    expect(text).toContain(canonical);
    if (format === 'BibTeX') {
      expect(text).toMatch(/^@[a-z]+\{[^,]+,/i);
      expect(text).toMatch(/^\s*title\s*=\s*\{.+\}/im);
      expect(text).toMatch(/\}$/);
    } else {
      expect(text).toMatch(/^TY  - [A-Z]+/);
      expect(text).toMatch(/^T[I1]  - .+/m);
      expect(text.endsWith('ER  -')).toBe(true);
    }
    await expect(page).toHaveURL(detailURL);
  }
});
