import { existsSync } from 'node:fs';
import { defineConfig, devices } from '@playwright/test';

const PORT = Number(process.env.E2E_PORT ?? 4173);
const LOCAL = '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome';
const exe = process.env.PW_CHROMIUM ?? (existsSync(LOCAL) ? LOCAL : undefined);

export default defineConfig({
  testDir: 'e2e',
  timeout: 60_000,
  fullyParallel: false,
  workers: 1,
  reporter: [['list']],
  use: {
    baseURL: `http://localhost:${PORT}/repo/`,
    trace: 'off',
    serviceWorkers: 'allow',
    launchOptions: exe ? { executablePath: exe } : {},
  },
  projects: [{ name: 'mobile', use: { ...devices['Pixel 5'], launchOptions: exe ? { executablePath: exe } : {} } }],
  webServer: {
    command: `node tools/serve-subpath.mjs ${PORT} /repo/`,
    url: `http://localhost:${PORT}/repo/`,
    reuseExistingServer: !process.env.CI,
  },
});
