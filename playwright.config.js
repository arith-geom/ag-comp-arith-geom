const { defineConfig, devices } = require('@playwright/test');

const prebuilt = process.env.PREBUILT_SITE === '1';
const baseURL = 'http://127.0.0.1:4000/ag-comp-arith-geom/';

module.exports = defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 2 : undefined,
  reporter: process.env.CI ? 'github' : 'list',
  use: {
    baseURL,
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
  projects: [
    {
      name: 'desktop-chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'android-mobile',
      use: { ...devices['Pixel 7'], browserName: 'chromium' },
    },
    {
      name: 'ios-mobile-emulation',
      use: { ...devices['iPhone 13'], browserName: 'chromium' },
    },
  ],
  webServer: {
    command: 'bundle exec jekyll serve --no-watch --host 127.0.0.1 --port 4000'
      + (prebuilt ? ' --skip-initial-build' : ''),
    url: baseURL,
    reuseExistingServer: !process.env.CI && !prebuilt,
    timeout: 120_000,
  },
});
