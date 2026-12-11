import { defineConfig, devices } from '@playwright/test';

const CI = !!process.env.CI;
const PORT = 8100;

export default defineConfig({
	testDir: './e2e',
	snapshotPathTemplate: '{testDir}/__screenshots__/{platform}/{arg}{ext}',
	fullyParallel: true,
	forbidOnly: CI,
	retries: CI ? 1 : 0,
	reporter: CI ? [['list'], ['github']] : 'list',
	use: {
		baseURL: `http://127.0.0.1:${PORT}`,
		// The service worker caches pages and data; only e2e/offline.spec.ts turns it on.
		serviceWorkers: 'block',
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
	// One origin, like production: FastAPI serves the built SPA and the API, with the real
	// CSP and cookies. It uses its own database (<name>_e2e); see scripts/e2e_server.py.
	webServer: {
		command: `pnpm build && uv run --project ../backend python ../scripts/e2e_server.py`,
		url: `http://127.0.0.1:${PORT}/api/v1/health`,
		env: { E2E_PORT: String(PORT) },
		reuseExistingServer: !CI,
		timeout: 180_000
	}
});
