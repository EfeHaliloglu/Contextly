/** M11.6: a finished test can be shared as a picture (downloaded where the browser cannot share files). */
import { readFileSync } from 'node:fs';
import { expect, test } from '@playwright/test';
import { call, signUp } from './helpers.ts';

type Run = { id: string; questions: { id: number; options: { id: number }[] }[] };

test('a result becomes a share picture', async ({ page }) => {
	// No system share sheet here, so the picture is downloaded.
	await page.addInitScript(() => {
		Object.defineProperty(Navigator.prototype, 'canShare', { value: undefined, configurable: true });
	});
	await signUp(page);
	const run = await call<Run>(page, 'POST', '/tests/a2-coffee-break/attempts');
	for (const q of run.questions) {
		await call(page, 'POST', `/attempts/${run.id}/answers`, { question_id: q.id, option_id: q.options[0].id });
	}
	await call(page, 'POST', `/attempts/${run.id}/finish`);

	await page.goto(`/results/${run.id}`);
	const downloading = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Share result' }).click();
	const download = await downloading;
	expect(download.suggestedFilename()).toBe('contextly-a2-coffee-break.png');

	// Kept next to the test results, to look at by eye.
	await download.saveAs(test.info().outputPath('card.png'));
	const png = readFileSync(await download.path());
	expect(png.subarray(1, 4).toString()).toBe('PNG');
	expect(png.readUInt32BE(16)).toBe(1200); // width
	expect(png.readUInt32BE(20)).toBe(630); // height
	await expect(page.getByText('Picture saved. You can post it anywhere.')).toBeVisible();
});
