import { defineConfig, devices } from '@playwright/test';

const CI = !!process.env.CI;
const PORT = 4173;

export default defineConfig({
	testDir: './e2e',
	snapshotPathTemplate: '{testDir}/__screenshots__/{platform}/{arg}{ext}',
	fullyParallel: true,
	forbidOnly: CI,
	retries: CI ? 1 : 0,
	reporter: CI ? [['list'], ['github']] : 'list',
	use: {
		baseURL: `http://127.0.0.1:${PORT}`,
		// Locally use the installed Chrome; CI installs Playwright's Chromium.
		...(CI ? {} : { channel: 'chrome' }),
		trace: 'retain-on-failure'
	},
	projects: [
		{
			name: 'desktop',
			testIgnore: /visual\.spec\.ts/,
			use: { ...devices['Desktop Chrome'], ...(CI ? {} : { channel: 'chrome' }) }
		},
		{
			// Opt-in: pnpm test:visual (baselines differ per OS, so not in CI)
			name: 'visual',
			testMatch: /visual\.spec\.ts/,
			use: { ...devices['Desktop Chrome'], ...(CI ? {} : { channel: 'chrome' }) }
		}
	],
	webServer: {
		command: `pnpm build && pnpm preview --port ${PORT} --strictPort --host 127.0.0.1`,
		url: `http://127.0.0.1:${PORT}/_lab`,
		reuseExistingServer: !CI,
		timeout: 120_000
	}
});
