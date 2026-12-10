import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { signUp, usePrefs } from './helpers.ts';

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];

async function audit(page: Page): Promise<unknown[]> {
	const results = await new AxeBuilder({ page }).withTags(TAGS).analyze();
	return results.violations.map((v) => ({
		id: v.id,
		impact: v.impact,
		nodes: v.nodes.slice(0, 5).map((n) => `${n.target.join(' ')} :: ${n.failureSummary}`)
	}));
}

for (const theme of ['dark', 'light'] as const) {
	test(`design lab has no axe violations (${theme})`, async ({ page }) => {
		await usePrefs(page, { theme, motion: 'reduced' });
		await page.goto('/_lab');
		await expect(page.locator('html')).toHaveAttribute('data-theme', theme);
		await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
		expect(await audit(page)).toEqual([]);
	});

	test(`public pages have no axe violations (${theme})`, async ({ page }) => {
		await usePrefs(page, { theme, motion: 'reduced' });
		for (const path of ['/', '/login', '/signup', '/no/such/page']) {
			await page.goto(path);
			await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
			expect({ path, violations: await audit(page) }).toEqual({ path, violations: [] });
		}
		// The sign-up form with every error showing.
		await page.goto('/signup');
		await page.getByLabel('Password', { exact: true }).fill('short');
		await page.getByRole('button', { name: 'Create account' }).click();
		await expect(page.getByText('Please write your name.')).toBeVisible();
		expect(await audit(page)).toEqual([]);
	});

	test(`app pages have no axe violations (${theme})`, async ({ page }) => {
		await usePrefs(page, { theme, motion: 'reduced' });
		await signUp(page);
		for (const [link, heading] of [
			['Hub', 'Hello'],
			['Tests', 'Tests'],
			['Lexicon', 'Lexicon'],
			['Profile', 'Ada']
		]) {
			await page.getByRole('link', { name: link, exact: true }).click();
			await expect(page.getByRole('heading', { level: 1 })).toContainText(heading);
			await page.waitForLoadState('networkidle');
			expect({ link, violations: await audit(page) }).toEqual({ link, violations: [] });
		}
		await page.keyboard.press('Control+k');
		await expect(page.getByRole('combobox', { name: 'Command palette' })).toBeFocused();
		expect(await audit(page)).toEqual([]);
	});
}

test('answering in the lab shows feedback in the right order', async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
	await page.goto('/_lab');
	const group = page.getByRole('radiogroup', { name: 'Choose an answer' });
	await group.getByRole('radio', { name: /turn up/ }).click();

	await expect(group.getByRole('radio', { name: /turn up/ })).toHaveAttribute('aria-checked', 'true');
	const panel = page.getByRole('region', { name: 'Not quite.' }).first();
	await expect(panel).toBeVisible();
	const text = (await panel.textContent()) ?? "";
	const order = ['Not quite.', 'You chose', 'The answer is', 'Example', 'Why not the other options?'];
	const positions = order.map((s) => text.indexOf(s));
	expect(positions.every((p) => p >= 0)).toBe(true);
	expect([...positions].sort((a, b) => a - b)).toEqual(positions);
});
