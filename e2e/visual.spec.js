const { test, expect } = require('@playwright/test');

// Compare relative geometry so that small font variations between runners are harmless.
test('the homepage hero and feature cards fit the viewport without overlapping', async ({ page }, testInfo) => {
  await page.goto('./');
  await page.locator('.hero-image').evaluate((image) => image.decode());
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: testInfo.outputPath('home.png'), fullPage: true, animations: 'disabled' });
  const hero = await page.locator('.hero-header').boundingBox();
  const title = await page.locator('.hero-title').boundingBox();
  expect(title.y).toBeGreaterThanOrEqual(hero.y - 1);
  expect(title.y + title.height).toBeLessThanOrEqual(hero.y + hero.height + 1);
  const cards = await page.locator('.feature-card').evaluateAll((items) =>
    items.map((item) => item.getBoundingClientRect().toJSON()),
  );
  expect(cards.length).toBeGreaterThan(0);
  const width = await page.evaluate(() => document.documentElement.clientWidth);
  for (const [index, card] of cards.entries()) {
    expect(card.top).toBeGreaterThanOrEqual(hero.y + hero.height - 1);
    expect(card.left).toBeGreaterThanOrEqual(-1);
    expect(card.right).toBeLessThanOrEqual(width + 1);
    for (const previous of cards.slice(0, index)) {
      const sameRow = card.top < previous.bottom - 1;
      if (width <= 768) expect(sameRow).toBe(false);
      if (sameRow) expect(card.left).toBeGreaterThanOrEqual(previous.right - 1);
    }
  }
});

test('long academic titles wrap inside their cards without obscuring metadata', async ({ page }, testInfo) => {
  await page.goto('publications/');
  const card = page.locator('#publication-grid .publication-card').first();
  const link = card.locator('.publication-title a');
  await link.evaluate((element) => {
    element.textContent = 'Computing deformation rings for Galois representations over ' +
      'WittVectorsOfFiniteExtensionsOfTheFieldOfRationalFunctions ' +
      'with prescribed local conditions at places of bad reduction';
  });
  await page.evaluate(() => document.fonts.ready);
  await card.screenshot({ path: testInfo.outputPath('long-title.png'), animations: 'disabled' });
  const layout = await card.evaluate((element) => {
    const box = element.getBoundingClientRect();
    const sidebar = element.querySelector('.publication-sidebar').getBoundingClientRect();
    const lines = Array.from(element.querySelector('.publication-title a').getClientRects());
    return {
      lines: lines.length,
      clipped: lines.some((line) => line.left < box.left - 1 || line.right > box.right + 1 ||
        line.top < box.top - 1 || line.bottom > box.bottom + 1),
      overlap: lines.some((line) => line.right > sidebar.left + 1 && line.left < sidebar.right - 1 &&
        line.bottom > sidebar.top + 1 && line.top < sidebar.bottom - 1),
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    };
  });
  expect(layout.lines).toBeGreaterThan(1);
  expect(layout.clipped).toBe(false);
  expect(layout.overlap).toBe(false);
  expect(layout.overflow).toBeLessThanOrEqual(1);
});
