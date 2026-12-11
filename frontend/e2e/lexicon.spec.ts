/**
 * M8 gate: a missed word comes back in /review after the clock moves a day; the Lexicon list
 * (search, filters, word dialog, remove); the Constellation, its keyboard path and its fallbacks.
 */
import { expect, test } from '@playwright/test';
import { asCapableDevice, call, lexiconEntry, missSomeWords, signUp, usePrefs } from './helpers.ts';

test.describe('with reduced motion', () => {
	test.beforeEach(async ({ page }) => {
		await usePrefs(page, { motion: 'reduced' });
		await signUp(page);
	});

	test('an empty Lexicon says how it fills up', async ({ page }) => {
		await page.goto('/lexicon');
		await expect(page.getByText('tabula rasa')).toBeVisible();
		await expect(page.getByText('Finish a test and words you miss will land here.')).toBeVisible();
	});

	test('a missed word comes back in review a day later', async ({ page }) => {
		const missed = await missSomeWords(page);

		await page.goto('/lexicon');
		await expect(page.getByText('Nothing to review right now.')).toBeVisible();
		await expect(page.getByText(/Next review tomorrow\./)).toBeVisible();
		await page.goto('/review');
		await expect(page.getByRole('heading', { name: 'All caught up' })).toBeVisible();

		await call(page, 'POST', '/_test/clock', { days: 1 });

		await page.goto('/lexicon');
		const cta = page.getByRole('link', { name: /^Review \d+ words?$/ });
		await expect(cta).toBeVisible();
		await cta.click();
		await expect(page).toHaveURL(/\/review$/);
		await expect(page.getByText(/^Question 1 of \d+$/)).toBeAttached();
		await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();

		// The review asks about the words that were missed.
		const card = page.locator('main');
		await page.keyboard.press('1');
		await expect(page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ })).toBeVisible();
		const text = (await card.textContent()) ?? '';
		expect(missed.some((w) => text.includes(w.headword)), text).toBe(true);
	});

	test('list: search, filters, a word and removing it', async ({ page }) => {
		const missed = await missSomeWords(page);
		const word = missed[0].headword;

		await page.goto('/lexicon');
		const total = missed.length;
		await expect(page.getByText(`${total} of ${total} word${total === 1 ? '' : 's'}`)).toBeVisible();
		await expect(page.getByRole('heading', { level: 2, name: word.charAt(0).toUpperCase() })).toBeVisible();

		// Nothing is due yet.
		await page.getByText('Due', { exact: true }).click();
		await expect(page.getByText('No words match. Try another search.')).toBeVisible();
		await page.getByText('All', { exact: true }).click();

		await page.getByRole('searchbox', { name: 'Search your words' }).fill(word);
		const entry = lexiconEntry(page, word);
		await expect(entry).toBeVisible();
		await page.getByRole('searchbox', { name: 'Search your words' }).fill('zzzz');
		await expect(page.getByText('No words match. Try another search.')).toBeVisible();
		await page.getByRole('searchbox', { name: 'Search your words' }).fill('');

		await entry.click();
		await expect(page).toHaveURL(/\?word=/);
		const dialog = page.getByRole('dialog', { name: word });
		await expect(dialog).toBeVisible();
		await expect(dialog.getByText('Back tomorrow')).toBeVisible();
		await dialog.getByRole('button', { name: 'Remove from Lexicon' }).click();
		const confirm = page.getByRole('dialog', { name: `Remove “${word}”?` });
		await expect(confirm.getByText('Its review schedule is lost.', { exact: false })).toBeVisible();
		await confirm.getByRole('button', { name: 'Remove', exact: true }).click();

		await expect(page.getByText(`“${word}” is out of your Lexicon.`)).toBeVisible();
		await expect(lexiconEntry(page, word)).toHaveCount(0);
		await expect(page).not.toHaveURL(/\?word=/);
	});

	test('the Constellation falls back to the list with reduced motion', async ({ page }) => {
		await missSomeWords(page);
		await page.goto('/lexicon?view=stars');
		await expect(page.getByText('Reduced motion is on, so the list is shown.')).toBeVisible();
		await expect(lexiconEntry(page)).toBeVisible();
		await expect(page.getByRole('application')).toHaveCount(0);
	});
});

test.describe('with full motion', () => {
	test.beforeEach(async ({ page }) => {
		await usePrefs(page, { motion: 'full' });
		await asCapableDevice(page);
		await signUp(page);
	});

	test('without WebGL2 the Constellation gives way to the list', async ({ page }) => {
		await page.addInitScript(() => {
			const original = HTMLCanvasElement.prototype.getContext;
			HTMLCanvasElement.prototype.getContext = function (this: HTMLCanvasElement, kind: string, ...rest: unknown[]) {
				if (kind === 'webgl2') return null;
				return (original as (...a: unknown[]) => unknown).call(this, kind, ...rest);
			} as typeof original;
		});
		await missSomeWords(page);
		await page.goto('/lexicon?view=stars');
		await expect(page.getByText('The Constellation needs more graphics power, so here is the list.')).toBeVisible();
		await expect(lexiconEntry(page)).toBeVisible();
	});

	test('the Constellation opens a word from the keyboard', async ({ page }) => {
		const missed = await missSomeWords(page);
		await page.goto('/lexicon');
		await page.getByText('Constellation', { exact: true }).click();
		await expect(page).toHaveURL(/view=stars/);
		const stage = page.getByRole('application', { name: /^Constellation of your \d+ words?\./ });
		await expect(stage).toBeVisible();
		await expect(stage.locator('canvas')).toHaveCount(1);

		await stage.focus();
		await page.keyboard.press('ArrowRight');
		const first = [...missed].sort((a, b) => a.headword.localeCompare(b.headword))[0].headword;
		await expect(page.getByText(new RegExp(`^${first}\\. `))).toBeAttached();
		await page.keyboard.press('Enter');
		await expect(page.getByRole('dialog', { name: first })).toBeVisible();
	});
});

test('a low-power device gets the list instead of the Constellation', async ({ page }) => {
	await usePrefs(page, { motion: 'full' });
	await page.addInitScript(() => {
		Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 2 });
	});
	await signUp(page);
	await missSomeWords(page);
	await page.goto('/lexicon?view=stars');
	await expect(page.getByText('The Constellation needs more graphics power, so here is the list.')).toBeVisible();
	await expect(page.getByRole('application')).toHaveCount(0);
});
