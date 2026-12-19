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

const details = [
  {
    overview: 'de/mitglieder/',
    english: 'members/prof-dr-gebhard-bockle/',
    pdf: 'Boeckle-2014-shortCV.pdf',
    external: 'https://orcid.org/0000-0003-1758-1537',
  },
  {
    overview: 'de/publikationen/',
    english: 'publications/equidimensionality-of-universal-pseudodeformation-rings-in-characteristic-p-for-absolute-galois-groups-of-p-adic-fields-pdf-91-pages/',
    pdf: 'Boeckle-Juschka-Pseudo-20230701.pdf',
    external: 'https://doi.org/10.1017/fms.2023.82',
  },
  {
    overview: 'de/lehre/',
    english: 'teaching/2021/winter-semester-2021-22/seminar-abelian-varieties/',
    pdf: 'program-Seminar-AV.pdf',
  },
  {
    overview: 'de/forschung/',
    english: 'research/galois-representations/',
  },
];

for (const { overview, english, pdf, external } of details) {
  test(`${overview} opens a German detail and keeps its resources when switching languages`, async ({ page, baseURL }) => {
    const en = new URL(english, baseURL);
    const de = new URL(overview + english.slice(english.indexOf('/') + 1), baseURL);
    await page.goto(overview);
    await page.locator(`#main-content a[href="${de.pathname}"]`).first().click();
    const switcher = page.locator('.header-main .language-switch');
    let pdfURL;
    for (const [url, language] of [[de, 'de'], [en, 'en']]) {
      await expect(page).toHaveURL(url.href);
      await expect(page.locator('html')).toHaveAttribute('lang', language);
      if (external) {
        const link = page.locator(`#main-content a[href="${external}"]`).first();
        await expect(link).toHaveAccessibleName(/\S/);
        await link.click({ trial: true });
      }
      if (pdf) {
        const link = page.locator(`#main-content a[href$="/${pdf}"]`).first();
        await expect(link).toHaveAccessibleName(/\S/);
        await link.click({ trial: true });
        const href = await link.evaluate(a => a.href);
        if (pdfURL) {
          expect(href).toBe(pdfURL);
        } else {
          pdfURL = href;
          expect(new URL(href).origin).toBe(en.origin);
          const response = await page.request.get(href);
          expect(response.ok()).toBe(true);
          expect((await response.body()).subarray(0, 5).toString()).toBe('%PDF-');
        }
      }
      await switcher.click();
    }
    await expect(page).toHaveURL(de.href);
  });
}

test('course PDF buttons stay clickable above the course card in both languages', async ({ page }) => {
  await page.goto('teaching/');
  const pdf = page.locator('.course-resources a[href$="/program-Seminar-AV.pdf"]').first();
  const href = await pdf.getAttribute('href');
  await pdf.click({ trial: true });
  await page.locator('.header-main .language-switch').click();
  await expect(page.locator('html')).toHaveAttribute('lang', 'de');
  await expect(pdf).toHaveAttribute('href', href);
  await pdf.click({ trial: true });
});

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
