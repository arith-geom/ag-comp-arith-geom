const { expect, test } = require('@playwright/test');

test.use({ viewport: { width: 390, height: 480 } });

test('closed navigation is skipped and the open menu wraps keyboard focus', async ({ page }) => {
  await page.goto('./');
  const toggle = page.locator('.nav-toggle');
  const menu = page.locator('#sidebar-navigation');
  const close = menu.locator('.sidebar-close');
  const search = menu.locator('[data-site-search-open]');

  await toggle.focus();
  await page.keyboard.press('Tab');
  await expect(page.locator('#main-content a').first()).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(toggle).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(close).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(search).toBeFocused();
  await expect(search).toBeInViewport();
  await page.keyboard.press('Tab');
  await expect(close).toBeFocused();
  await expect(close).toBeInViewport();
  await page.keyboard.press('Escape');
  await expect(menu).toBeHidden();
  await expect(toggle).toBeFocused();
});

test('search closes the menu and restores focus to the menu toggle', async ({ page }) => {
  await page.goto('./');
  const toggle = page.locator('.nav-toggle');
  const menu = page.locator('#sidebar-navigation');
  await toggle.click();
  await menu.locator('[data-site-search-open]').click();
  await expect(menu).toBeHidden();
  await expect(page.locator('#site-search-input')).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(toggle).toBeFocused();
});

test('switching to desktop releases the modal menu', async ({ page }) => {
  await page.goto('./');
  await page.locator('.nav-toggle').click();
  await page.setViewportSize({ width: 1366, height: 768 });
  await expect(page.locator('#sidebar-navigation')).toBeHidden();
  await expect(page.locator('.main-nav-desktop a').first()).toBeFocused();
});
