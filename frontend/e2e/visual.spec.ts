/**
 * Visual regression for the design lab. Opt-in (`pnpm test:visual`, the "visual" project):
 * font rendering differs between Windows and Linux, so baselines are per platform
 * and this is not run in CI.
 */
import { expect, test } from '@playwright/test';
import { usePrefs } from './helpers.ts';

for (const theme of ['dark', 'light'] as const) {
	test(`lab looks right (${theme})`, async ({ page }) => {
		await page.setViewportSize({ width: 1280, height: 900 });
		await usePrefs(page, { theme, motion: 'reduced' });
		await page.goto('/_lab');
		await page.evaluate(() => document.fonts.ready);
		for (const id of ['s-base', 's-options', 's-feedback', 's-words', 's-progress']) {
			const section = page.locator(`section[aria-labelledby="${id}"]`);
			await expect(section).toHaveScreenshot(`${id}-${theme}.png`, {
				mask: [page.locator('.aurora')],
				maxDiffPixelRatio: 0.01
			});
		}
	});
}
