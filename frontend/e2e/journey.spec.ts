/**
 * M11.1: the whole learner journey in one go, in both themes:
 * sign up → placement → a first test → the Lexicon → a review a day later.
 */
import { expect, test, type Page } from '@playwright/test';
import { PASSWORD, call, uniqueEmail, usePrefs } from './helpers.ts';

/** Answers every question of the running attempt with option `key` until the results page. */
async function answerAll(page: Page, key = '1'): Promise<number> {
	const verdict = page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ });
	const progress = page.getByText(/^Question \d+ of \d+$/);
	const atNext = async (n: number) =>
		/\/results\//.test(page.url()) ||
		((await progress.textContent({ timeout: 500 }).catch(() => '')) ?? '').startsWith(`Question ${n} of`);
	let answered = 0;
	await expect.poll(() => atNext(1)).toBe(true);
	while (!/\/results\//.test(page.url())) {
		await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
		await page.keyboard.press(key);
		await expect(verdict).toBeFocused();
		answered += 1;
		await page.keyboard.press('Enter');
		await expect.poll(() => atNext(answered + 1), { timeout: 10_000 }).toBe(true);
	}
	return answered;
}

for (const theme of ['dark', 'light'] as const) {
	test(`sign up, find a level, take a test, review a day later (${theme})`, async ({ page }) => {
		test.setTimeout(90_000);
		await usePrefs(page, { theme, motion: 'reduced' });
		await page.goto('/signup');
		await page.getByLabel('Your name').fill('Lin');
		await page.getByLabel('Email').fill(uniqueEmail());
		await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
		await page.getByRole('button', { name: 'Create account' }).click();
		await expect(page.locator('html')).toHaveAttribute('data-theme', theme);

		// Placement: ten questions, then a level.
		await expect(page).toHaveURL(/\/placement$/);
		await page.getByRole('button', { name: 'Start' }).click();
		expect(await answerAll(page)).toBe(10);
		const level = page.getByRole('heading', { level: 2, name: /^(A1|A2|B1|B2|C1) · / });
		await expect(level).toBeVisible();
		const placed = (await level.textContent())!.slice(0, 2);

		// The first test at that level, wrong answers included.
		await page.getByRole('link', { name: 'Take your first test' }).click();
		await expect(page).toHaveURL(new RegExp(`/tests\\?level=${placed}$`));
		await page.getByRole('main').getByRole('listitem').first().getByRole('link').first().click();
		await expect(page).toHaveURL(/\/test\//);
		expect(await answerAll(page, '2')).toBe(8);

		// Missed words wait in the Lexicon.
		await expect(page).toHaveURL(/\/results\//);
		await page.goto('/lexicon');
		await expect(page).toHaveURL(/\/lexicon$/);
		const entries = page.locator('button.entry');
		await expect(entries.first()).toBeVisible();
		await expect(page.getByText('Nothing to review right now.')).toBeVisible();

		// A day later they come back for review.
		await call(page, 'POST', '/_test/clock', { days: 1 });
		await page.reload();
		const cta = page.getByRole('link', { name: /^Review \d+ words?$/ });
		await expect(cta).toBeVisible();
		await cta.click();
		await expect(page).toHaveURL(/\/review$/);
		expect(await answerAll(page)).toBeGreaterThanOrEqual(1);
		await expect(page).toHaveURL(/\/results\//);
	});
}
