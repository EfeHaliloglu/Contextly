import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { usePrefs } from './helpers.ts';

for (const theme of ['dark', 'light'] as const) {
	test(`design lab has no axe violations (${theme})`, async ({ page }) => {
		await usePrefs(page, { theme, motion: 'reduced' });
		await page.goto('/_lab');
		await expect(page.locator('html')).toHaveAttribute('data-theme', theme);
		await expect(page.getByRole('heading', { level: 1 })).toBeVisible();

		const results = await new AxeBuilder({ page })
			.withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
			.analyze();
		const summary = results.violations.map((v) => ({
			id: v.id,
			impact: v.impact,
			nodes: v.nodes.slice(0, 5).map((n) => `${n.target.join(' ')} :: ${n.failureSummary}`)
		}));
		expect(summary).toEqual([]);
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
