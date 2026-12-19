const { expect, test } = require('@playwright/test');

const pairs = [
  ['./', 'de/'],
  ['research/', 'de/forschung/'],
  ['publications/', 'de/publikationen/'],
  ['teaching/', 'de/lehre/'],
  ['members/', 'de/mitglieder/'],
  ['links/', 'de/links/'],
  ['contact/', 'de/kontakt/'],
];

for (const [english, german] of pairs) {
  test(`${german} switches to the matching English page and back`, async ({ page, baseURL }) => {
    const en = new URL(english, baseURL);
    const de = new URL(german, baseURL);
    const switcher = page.locator('.header-main .language-switch');

    await page.goto(english);
    await expect(switcher).toHaveAccessibleName('Deutsch');
    await expect(switcher).toHaveAttribute('href', de.pathname);
    await switcher.click();
    await expect(page).toHaveURL(de.href);
    await expect(page.locator('html')).toHaveAttribute('lang', 'de');
    await expect(page.locator('#main-content h1')).toBeVisible();
    await expect(switcher).toHaveAccessibleName('English');
    await expect(switcher).toHaveAttribute('href', en.pathname);
    await expect(switcher).toBeInViewport();
    const overflow = await page.evaluate(async () => {
      await document.fonts.ready;
      return document.documentElement.scrollWidth - document.documentElement.clientWidth;
    });
    expect(overflow).toBeLessThanOrEqual(1);

    await switcher.click();
    await expect(page).toHaveURL(en.href);
    await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  });
}

test('German navigation stays in German and opens the localized search dialog', async ({ page, baseURL }) => {
  await page.goto('de/');
  const toggle = page.getByRole('button', { name: 'Navigation öffnen' });
  const mobile = await toggle.isVisible();
  if (mobile) await toggle.click();
  const menu = page.getByRole(mobile ? 'dialog' : 'navigation', { name: 'Seitennavigation' });
  const paths = await menu.getByRole('link').evaluateAll(links => links.map(link => link.pathname));
  expect(paths.sort()).toEqual(pairs.map(([, german]) => new URL(german, baseURL).pathname).sort());
  await menu.getByRole('button', { name: 'Suche', exact: true }).click();
  const search = page.getByRole('dialog', { name: 'Website durchsuchen' });
  await expect(search.getByRole('searchbox')).toBeFocused();
  await search.getByRole('button', { name: 'Suche schließen' }).click();
  await expect(search).toBeHidden();
});
