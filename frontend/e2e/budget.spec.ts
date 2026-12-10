import { gzipSync } from 'node:zlib';
import { expect, test } from '@playwright/test';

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
