import { defineConfig } from '@playwright/test';

const baseURL = 'http://127.0.0.1:3197';

export default defineConfig({
  testDir: './tests',
  use: { baseURL, viewport: { width: 320, height: 800 } },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'webkit', use: { browserName: 'webkit' } },
  ],
  webServer: {
    command: 'npm run dev -- --port 3197 --strictPort',
    url: baseURL,
  },
});
