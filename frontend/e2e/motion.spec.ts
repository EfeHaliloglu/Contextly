import { expect, test } from '@playwright/test';
import { usePrefs } from './helpers.ts';

test.describe('reduced motion', () => {
	test.use({ reducedMotion: 'reduce' });

	test('nothing animates when the OS asks for reduced motion', async ({ page }) => {
		await page.goto('/_lab');
		await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduced');
		await page
			.getByRole('radiogroup', { name: 'Choose an answer' })
			.getByRole('radio', { name: /turn up/ })
			.click();
		await expect(page.getByRole('region', { name: 'Not quite.' }).first()).toBeVisible();

		const running = await page.evaluate(() =>
			document.getAnimations().map((a) => (a as CSSAnimation).animationName ?? a.constructor.name)
		);
		expect(running).toEqual([]);
		await expect(page.locator('.aurora')).not.toHaveAttribute('data-state', 'running');
	});
});

test('the in-app motion switch overrides the OS setting', async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
	await page.goto('/_lab');
	await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduced');
	expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);

	await page.getByRole('radio', { name: 'Full' }).check();
	await expect(page.locator('html')).toHaveAttribute('data-motion', 'full');
	expect(await page.evaluate(() => document.getAnimations().length)).toBeGreaterThan(0);
});
