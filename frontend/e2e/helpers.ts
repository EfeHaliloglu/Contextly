import type { Page } from '@playwright/test';

/** Set theme/motion before any page script runs (same keys as the app's prefs). */
export async function usePrefs(
	page: Page,
	prefs: { theme?: 'dark' | 'light'; motion?: 'reduced' | 'full' }
): Promise<void> {
	await page.addInitScript((p) => {
		if (p.theme) localStorage.setItem('ctx-theme', p.theme);
		if (p.motion) localStorage.setItem('ctx-motion', p.motion);
	}, prefs);
}
