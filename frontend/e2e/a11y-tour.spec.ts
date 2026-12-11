/**
 * M11.3: an accessibility tour beyond axe: what a screen reader hears after an answer,
 * the keyboard path into a page, and the main screens at 200% zoom (1280px → 640px).
 */
import { expect, test } from '@playwright/test';
import { call, signUp, usePrefs } from './helpers.ts';

test.beforeEach(async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
});

test('each answer is announced, with the score so far', async ({ page }) => {
	await signUp(page);
	await page.goto('/test/a2-coffee-break');
	const announcer = page.getByTestId('announcer');
	await expect(announcer).toHaveAttribute('role', 'status');
	await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
	await expect(announcer).toHaveText('');

	await page.keyboard.press('1');
	await expect(announcer).toHaveText(/^(Correct\.|Not quite\. The answer is “.+”\.) [01] of 1 right so far\.$/);
	// Focus moves to the verdict, so the next key press is "Enter for the next question".
	await expect(page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ })).toBeFocused();
	await page.keyboard.press('Enter');
	await expect(announcer).toHaveText('');
	await expect(page.getByText('Question 2 of 8', { exact: true })).toBeAttached();
});

test('the keyboard path starts with "Skip to content"', async ({ page }) => {
	await signUp(page);
	await page.keyboard.press('Tab');
	const skip = page.getByRole('link', { name: 'Skip to content' });
	await expect(skip).toBeFocused();
	await expect(skip).toBeVisible(); // it shows itself when it has focus
	await page.keyboard.press('Enter');
	await page.keyboard.press('Tab');
	// The next stop is inside the page, not back in the navigation.
	const inMain = await page.evaluate(() => !!document.activeElement?.closest('#main'));
	expect(inMain).toBe(true);
});

test('main screens reflow at 200% zoom with no sideways scrolling', async ({ page }) => {
	test.setTimeout(60_000);
	await signUp(page);
	// A finished test, so the results page and the Lexicon have something to show.
	type Run = { id: string; questions: { id: number; options: { id: number }[] }[] };
	const run = await call<Run>(page, 'POST', '/tests/b1-series-night/attempts');
	for (const q of run.questions) {
		await call(page, 'POST', `/attempts/${run.id}/answers`, { question_id: q.id, option_id: q.options[1].id });
	}
	await call(page, 'POST', `/attempts/${run.id}/finish`);
	await page.setViewportSize({ width: 640, height: 450 });
	const pages = ['/hub', '/tests', '/lexicon', '/profile', '/review', '/test/a2-coffee-break', `/results/${run.id}`];
	for (const path of pages) {
		await page.goto(path);
		await page.waitForLoadState('networkidle');
		const overflow = await page.evaluate(
			() => document.documentElement.scrollWidth - document.documentElement.clientWidth
		);
		expect({ path, overflow }).toEqual({ path, overflow: 0 });
	}
	await page.context().clearCookies();
	for (const path of ['/', '/login', '/signup']) {
		await page.goto(path);
		await page.waitForLoadState('networkidle');
		const overflow = await page.evaluate(
			() => document.documentElement.scrollWidth - document.documentElement.clientWidth
		);
		expect({ path, overflow }).toEqual({ path, overflow: 0 });
	}
});
