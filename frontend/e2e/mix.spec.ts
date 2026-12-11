/**
 * Quick mix: pick a level on the Tests page, solve 8 random questions, then go again
 * with a new set. "All levels" mixes every level.
 */
import { expect, test, type Page } from '@playwright/test';
import { signUp, usePrefs } from './helpers.ts';

const verdict = (page: Page) =>
	page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ });

/** Answer every question of the open mix with the keyboard; returns the question texts. */
async function solveMix(page: Page): Promise<string[]> {
	const seen: string[] = [];
	for (let i = 0; i < 8; i++) {
		await expect(page.getByText(`Question ${i + 1} of 8`, { exact: true })).toBeAttached();
		const group = page.getByRole('group', { name: 'Choose an answer' });
		seen.push((await group.textContent()) ?? '');
		await page.keyboard.press(String((i % 5) + 1));
		await expect(verdict(page)).toBeFocused();
		await page.keyboard.press('Enter');
	}
	await expect(page).toHaveURL(/\/results\/[0-9a-f-]{36}$/);
	return seen;
}

test.beforeEach(async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
	await signUp(page);
});

test('a one-level mix, then another one with new questions', async ({ page }) => {
	await page.goto('/tests');
	const panel = page.getByRole('region', { name: 'Quick mix' });
	await expect(panel.getByRole('radio', { name: 'A2' })).toBeChecked(); // the learner's level
	await panel.getByRole('radio', { name: 'B1' }).check();
	await panel.getByRole('link', { name: 'Start a mix' }).click();

	await expect(page).toHaveURL(/\/mix\?level=B1$/);
	await expect(page.getByText('Quick mix · B1', { exact: true })).toBeVisible();
	const first = await solveMix(page);

	await expect(page.getByRole('heading', { level: 1, name: 'Quick mix · B1' })).toBeVisible();
	await expect(page.getByRole('img', { name: /out of 8/ })).toBeVisible();
	await expect(page.getByRole('listitem')).toHaveCount(8);
	await page.getByRole('button', { name: 'Another mix' }).click();

	await expect(page).toHaveURL(/\/mix\?level=B1$/);
	const second = await solveMix(page);
	expect(second.filter((q) => first.includes(q))).toEqual([]); // a new set each time
});

test('the hub mixes at the learner level; the Tests page can mix every level', async ({ page }) => {
	await expect(page.getByRole('link', { name: 'Quick mix' })).toHaveAttribute('href', '/mix?level=A2');

	await page.goto('/tests');
	const panel = page.getByRole('region', { name: 'Quick mix' });
	await panel.getByRole('radio', { name: 'All levels' }).check();
	await panel.getByRole('link', { name: 'Start a mix' }).click();
	await expect(page).toHaveURL(/\/mix$/);
	await expect(page.getByText('Quick mix · All levels', { exact: true })).toBeVisible();
	await solveMix(page);
	await expect(page.getByRole('heading', { level: 1, name: 'Quick mix · All levels' })).toBeVisible();
});

test('a mix of one question type; error hunts only from B1 up', async ({ page }) => {
	await page.goto('/tests');
	await expect(page.getByRole('group', { name: 'Question type' })).toHaveCount(1); // only the mix has one
	const panel = page.getByRole('region', { name: 'Quick mix' });
	await expect(panel.getByRole('radio', { name: 'Error hunt' })).toHaveCount(0); // A2
	await panel.getByRole('radio', { name: 'B1' }).check();
	await panel.getByRole('radio', { name: 'Grammar' }).check();
	await expect(panel.getByRole('radio', { name: 'Error hunt' })).toHaveCount(1);
	await panel.getByRole('link', { name: 'Start a mix' }).click();

	await expect(page).toHaveURL(/\/mix\?level=B1&kind=grammar$/);
	await expect(page.getByText('Quick mix · B1 · Grammar', { exact: true })).toBeVisible();
	await solveMix(page);
	const rows = page.getByRole('listitem');
	await expect(rows).toHaveCount(8);
	for (const row of await rows.all()) await expect(row).toContainText('Grammar');

	await page.getByRole('button', { name: 'Another mix' }).click();
	await expect(page).toHaveURL(/\/mix\?level=B1&kind=grammar$/);
});
