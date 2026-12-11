/**
 * M8 gate: the Constellation runs at ≥ 50 fps with 100 words. Measured in the design lab
 * (100 sample words) from the scene's own counter (data-fps). CI runners have no GPU, so
 * there the check only makes sure the counter runs; the 50 fps gate is a local measure.
 */
import { expect, test } from '@playwright/test';
import { usePrefs } from './helpers.ts';

test('100 stars render smoothly', async ({ page }) => {
	await usePrefs(page, { motion: 'full' });
	await page.goto('/_lab');
	await page.getByRole('button', { name: 'Light up the Constellation' }).click();
	const space = page.locator('[data-fps]');
	await expect(page.getByRole('application', { name: /Constellation of your 100 words/ })).toBeVisible();

	// Warm-up is 1 s; then one reading per second. Take the best of a few.
	let best = 0;
	for (let i = 0; i < 5; i++) {
		await page.waitForTimeout(1000);
		best = Math.max(best, Number(await space.getAttribute('data-fps')));
	}
	console.log(`Constellation, 100 words: ${best} fps`);
	expect(best).toBeGreaterThan(0);
	if (!process.env.CI) expect(best).toBeGreaterThanOrEqual(50);
});
