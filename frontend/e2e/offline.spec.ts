/**
 * M11.6: the app is installable and the Lexicon can be read offline. Logging out removes
 * the offline copy of the learner's data from the device.
 */
import { expect, test, type Page } from '@playwright/test';
import { lexiconEntry, missSomeWords, signUp, usePrefs } from './helpers.ts';

test.use({ serviceWorkers: 'allow' });

const DATA_CACHE = 'ctx-data-v1';
const storedData = (page: Page) =>
	page.evaluate(async (name) => {
		if (!(await caches.has(name))) return 0;
		return (await (await caches.open(name)).keys()).length;
	}, DATA_CACHE);

test('the manifest makes the app installable', async ({ page }) => {
	const response = await page.request.get('/manifest.webmanifest');
	expect(response.ok()).toBe(true);
	expect(response.headers()['content-type']).toContain('application/manifest+json');
	const manifest = await response.json();
	expect(manifest).toMatchObject({ name: 'Contextly', display: 'standalone', start_url: '/hub' });
	for (const icon of manifest.icons as { src: string }[]) {
		expect((await page.request.get(icon.src)).ok(), icon.src).toBe(true);
	}
	await page.goto('/');
	await expect(page.locator('link[rel="manifest"]')).toHaveAttribute('href', '/manifest.webmanifest');
});

test('the Lexicon opens offline, and logging out removes the offline copy', async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' }); // the list, not the Constellation
	await signUp(page);
	const [word] = await missSomeWords(page);

	await page.goto('/lexicon');
	await page.evaluate(() => navigator.serviceWorker.ready);
	// From now on the worker handles requests: this visit stores the session and the Lexicon.
	await page.reload();
	await expect(lexiconEntry(page, word.headword)).toBeVisible();
	await expect.poll(() => storedData(page)).toBeGreaterThanOrEqual(2);

	await page.context().setOffline(true);
	await page.reload();
	await expect(lexiconEntry(page, word.headword)).toBeVisible();
	await page.context().setOffline(false);

	await page.goto('/profile');
	await page.getByRole('button', { name: 'Log out', exact: true }).click();
	await expect(page).toHaveURL(/\/login/);
	await expect.poll(() => storedData(page)).toBe(0);
});
