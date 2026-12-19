const { expect, test } = require('@playwright/test');

test('research renders inline and display math with one configured MathJax loader', async ({ page }) => {
  await page.goto('research/');
  await expect(page.locator('#MathJax-script')).toHaveCount(1);
  await expect(page.locator('script[src*="mathjax-setup.js"]')).toHaveCount(1);

  // Use fixed examples so edits to research descriptions cannot invalidate this check.
  await page.evaluate(async () => {
    await window.MathJax.startup.promise;
    const sample = document.createElement('div');
    sample.id = 'formula-sample';
    sample.textContent = '$x^2$ and $$y^2$$';
    document.querySelector('#main-content').append(sample);
    await window.MathJax.typesetPromise([sample]);
  });

  const formulas = page.locator('#formula-sample mjx-container');
  await expect(formulas).toHaveCount(2);
  await expect(formulas.first().locator('mjx-msup')).toBeVisible();
  await expect(formulas.last()).toHaveAttribute('display', 'true');
  await expect(formulas.last().locator('mjx-msup')).toBeVisible();
});

test('the homepage skips optional scripts and styles', async ({ page }) => {
  await page.goto('./');
  await expect(page.locator(
    'script[src*="mathjax" i], script[src*="bootstrap.bundle"], ' +
    'link[href*="mdb-ui-kit"], link[href*="academicons"], link[href*="syntax-highlighting"]',
  )).toHaveCount(0);
});
