/**
 * M6 gate: a test can be solved with the keyboard, with the mouse, and at 375 px;
 * nothing animates with reduced motion; a wrong answer explains itself in the §2.1 order.
 */
import { expect, test, type Page } from '@playwright/test';
import { signUp, usePrefs } from './helpers.ts';

const TEST = '/test/a2-coffee-break';
const ORDER = ['Not quite.', 'You chose', 'The answer is', 'Why not the other options?'];

/** Open the test and wait until the first question is ready for input. */
async function openTest(page: Page): Promise<void> {
	await page.goto(TEST);
	await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
}

const verdict = (page: Page) =>
	page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ });

/** Checks the §2.1 order on the feedback panel that is showing. */
async function expectFeedbackOrder(page: Page): Promise<void> {
	const panel = page.locator('section').filter({ has: verdict(page) });
	const text = (await panel.textContent()) ?? '';
	const positions = ORDER.map((s) => text.indexOf(s));
	expect(positions.every((p) => p >= 0), text).toBe(true);
	expect([...positions].sort((a, b) => a - b)).toEqual(positions);
}

test.beforeEach(async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
	await signUp(page);
});

test('solve a whole test with the keyboard only', async ({ page }) => {
	await openTest(page);

	let sawWrong = false;
	for (let i = 0; i < 8; i++) {
		await expect(page.getByText(`Question ${i + 1} of 8`, { exact: true })).toBeAttached();
		await page.keyboard.press(String((i % 5) + 1));
		await expect(verdict(page)).toBeFocused();
		if (!sawWrong && (await verdict(page).textContent()) === 'Not quite.') {
			sawWrong = true;
			await expectFeedbackOrder(page);
		}
		await page.keyboard.press('Enter');
	}
	expect(sawWrong).toBe(true); // 8 answers, each a 1-in-5 guess: practically certain

	await expect(page).toHaveURL(/\/results\/[0-9a-f-]{36}$/);
	await expect(page.getByRole('img', { name: /out of 8/ })).toBeVisible();
	await expect(page.getByText(/added to your Lexicon\.|No new words/).first()).toBeVisible();
	await expect(page.getByRole('listitem')).toHaveCount(8);
});

test('solve with the mouse on a 375 px phone', async ({ page }) => {
	await page.setViewportSize({ width: 375, height: 760 });
	await page.goto(TEST);
	const group = page.getByRole('group', { name: 'Choose an answer' });

	for (let i = 0; i < 8; i++) {
		await group.getByRole('button').nth(i % 5).click();
		await expect(verdict(page)).toBeVisible();
		// Nothing wider than the screen.
		expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
		await page.getByRole('button', { name: i === 7 ? 'See results' : 'Next question' }).click();
	}
	await expect(page).toHaveURL(/\/results\//);
	expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
});

test.describe('reduced motion', () => {
	test.use({ reducedMotion: 'reduce' });

	test('answering plays no animation', async ({ page }) => {
		await page.evaluate(() => localStorage.removeItem('ctx-motion')); // follow the OS
		await openTest(page);
		await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduced');
		await page.keyboard.press('1');
		await expect(verdict(page)).toBeVisible();
		expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
	});
});

test('leave with Esc and resume where you stopped', async ({ page }) => {
	await openTest(page);
	for (const key of ['1', '2']) {
		await page.keyboard.press(key);
		await expect(verdict(page)).toBeFocused();
		await page.keyboard.press('Enter');
	}
	await page.keyboard.press('Escape');
	const dialog = page.getByRole('dialog', { name: 'Leave this test?' });
	await expect(dialog).toBeVisible();
	await dialog.getByRole('button', { name: 'Leave' }).click();
	await expect(page).toHaveURL(/\/tests$/);

	await page.getByRole('link', { name: /^Resume\s*: Coffee Break$/ }).click();
	await expect(page.getByText('Question 3 of 8', { exact: true })).toBeAttached();
	await expect(page.getByText('1: correct').or(page.getByText('1: not quite'))).toBeAttached();
});

test('after an answer, taught words open their word card', async ({ page }) => {
	await openTest(page);
	await page.keyboard.press('1');
	await expect(verdict(page)).toBeVisible();
	const lensWords = page.locator('article button.lens');
	await expect(lensWords.first()).toBeVisible();
	await lensWords.first().click();
	const card = page.getByRole('dialog', { name: 'Word card' });
	await expect(card).toBeVisible();
	await expect(card.getByRole('heading', { level: 3 })).toBeVisible();
	await page.keyboard.press('Escape');
	await expect(card).toBeHidden();
});

test('? shows the keyboard shortcuts', async ({ page }) => {
	await openTest(page);
	await page.keyboard.press('?');
	await expect(page.getByRole('dialog', { name: 'Keyboard shortcuts' })).toBeVisible();
});

test('filter tests by level and type', async ({ page }) => {
	await page.goto('/tests');
	await expect(page.getByRole('heading', { name: 'Coffee Break' })).toBeVisible();
	await expect(page.getByRole('heading', { name: 'Series Night' })).toBeVisible();

	await page.getByRole('group', { name: 'Level' }).getByRole('radio', { name: 'A2' }).check();
	await expect(page).toHaveURL(/level=A2/);
	await expect(page.getByRole('heading', { name: 'Series Night' })).toBeHidden();
	await expect(page.getByRole('heading', { name: 'Coffee Break' })).toBeVisible();

	await page.getByRole('group', { name: 'Level' }).getByRole('radio', { name: 'All' }).check();
	await expect(page.getByRole('heading', { name: 'Series Night' })).toBeVisible();
});
