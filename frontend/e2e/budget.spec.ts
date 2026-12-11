import { gzipSync } from 'node:zlib';
import { expect, test } from '@playwright/test';
import { asCapableDevice, lexiconEntry, missSomeWords, signUp, usePrefs } from './helpers.ts';

const BUDGET = 160 * 1024; // Milestones.md §3: initial JS ≤ 160 KB gzip

for (const path of ['/', '/_lab']) {
	test(`initial JS on ${path} stays under 160 KB gzip`, async ({ page }) => {
		const scripts = new Map<string, number>();
		page.on('response', async (response) => {
			const url = response.url();
			if (!url.endsWith('.js') || response.status() !== 200) return;
			const body = await response.body();
			scripts.set(url, gzipSync(body, { level: 9 }).length);
		});
		await page.goto(path, { waitUntil: 'networkidle' });

		const total = [...scripts.values()].reduce((a, b) => a + b, 0);
		console.log(`${path}: ${scripts.size} scripts, ${(total / 1024).toFixed(1)} KB gzip`);
		expect(scripts.size).toBeGreaterThan(0);
		expect(total).toBeLessThanOrEqual(BUDGET);
	});
}

test('the Lexicon list stays in budget; three.js loads only for the Constellation', async ({ page }) => {
	await usePrefs(page, { motion: 'full' });
	await asCapableDevice(page);
	await signUp(page);
	await missSomeWords(page);

	const scripts = new Map<string, number>();
	page.on('response', async (response) => {
		const url = response.url();
		if (!url.endsWith('.js') || response.status() !== 200) return;
		scripts.set(url, gzipSync(await response.body(), { level: 9 }).length);
	});
	await page.goto('/lexicon', { waitUntil: 'networkidle' });
	await expect(lexiconEntry(page)).toBeVisible();
	const list = [...scripts.values()].reduce((a, b) => a + b, 0);
	console.log(`/lexicon: ${scripts.size} scripts, ${(list / 1024).toFixed(1)} KB gzip`);
	expect(list).toBeLessThanOrEqual(BUDGET);
	const before = new Set(scripts.keys());

	await page.getByText('Constellation', { exact: true }).click();
	await expect(page.getByRole('application')).toBeVisible();
	await page.waitForLoadState('networkidle');
	const lazy = [...scripts].filter(([url]) => !before.has(url));
	const lazyKb = lazy.reduce((a, [, size]) => a + size, 0) / 1024;
	console.log(`Constellation chunk(s): ${lazy.length}, ${lazyKb.toFixed(1)} KB gzip`);
	expect(lazy.length).toBeGreaterThan(0); // three.js was not in the first load
});
