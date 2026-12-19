const { test, expect } = require('@playwright/test');
const { AxeBuilder } = require('@axe-core/playwright');

// Check accessible names, landmarks and interactive states in the rendered DOM.
async function checkAccessibility(page, { modal = false } = {}) {
  await page.evaluate(() => document.fonts.ready);
  const { violations } = await new AxeBuilder({ page })
    .withRules([
      'aria-allowed-attr', 'aria-dialog-name', 'aria-hidden-focus', 'aria-valid-attr-value',
      'button-name', 'document-title', 'duplicate-id-aria', 'html-has-lang', 'image-alt',
      'color-contrast', 'heading-order', 'label', 'link-name', 'nested-interactive', 'tabindex',
      // Opening a modal makes the document's main landmark inert.
      ...(modal ? [] : ['landmark-one-main']),
    ])
    .analyze();
  expect(violations.map(({ id, nodes }) => ({
    id,
    elements: nodes.map(({ target, failureSummary }) => ({ target, failureSummary })),
  }))).toEqual([]);
}

test('keyboard users can skip repeated navigation and enter the main content', async ({ page }) => {
  await page.goto('./');
  await page.keyboard.press('Tab');
  const skip = page.getByRole('link', { name: 'Skip to main content' });
  await expect(skip).toBeFocused();
  await expect(skip).toBeInViewport();
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/#main-content$/);
  await page.keyboard.press('Tab');
  await expect(page.getByRole('main').locator('a:focus')).toBeVisible();
});

test('homepage and open search dialog expose their controls to assistive technology', async ({ page }) => {
  await page.goto('./');
  await checkAccessibility(page);
  await page.keyboard.press('/');
  const dialog = page.getByRole('dialog', { name: 'Search this site' });
  await expect(dialog.getByRole('searchbox', { name: /Search pages/ })).toBeFocused();
  await expect(dialog.getByRole('status')).toBeVisible();
  await checkAccessibility(page, { modal: true });
});

test('publication search and generated result links have accessible names', async ({ page }) => {
  await page.goto('publications/');
  await expect(page.getByRole('searchbox', { name: 'Search publications' })).toBeVisible();
  await checkAccessibility(page);
});

test('teaching resources meet contrast and heading requirements', async ({ page }) => {
  await page.goto('teaching/');
  await expect(page.locator('.course-resources a').first()).toBeVisible();
  await checkAccessibility(page);
});
