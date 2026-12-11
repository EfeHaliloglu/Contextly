import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { asCapableDevice, finishTest, lexiconEntry, missSomeWords, signUp, usePrefs } from './helpers.ts';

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
		await page.keyboard.press('Escape');

		// The test screen, before and after a (wrong or right) answer, desktop and phone.
		for (const width of [1280, 375]) {
			await page.setViewportSize({ width, height: 800 });
			await page.goto('/test/a2-coffee-break');
			await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
			expect({ width, violations: await audit(page) }).toEqual({ width, violations: [] });
			await page.keyboard.press('1');
			await expect(page.getByRole('heading', { level: 2, name: /Correct\.|Not quite\./ })).toBeVisible();
			expect({ width, violations: await audit(page) }).toEqual({ width, violations: [] });
		}
		await page.setViewportSize({ width: 1280, height: 800 });
		await page.goto('/tests');
		await page.getByRole('heading', { name: 'Coffee Break' }).waitFor();
		expect(await audit(page)).toEqual([]);

		await page.goto('/mix?level=B1');
		await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
		expect({ page: 'mix', violations: await audit(page) }).toEqual({ page: 'mix', violations: [] });
	});

	test(`placement, its result, a busy Hub and the profile have no axe violations (${theme})`, async ({
		page
	}) => {
		await usePrefs(page, { theme, motion: 'reduced' });
		await signUp(page);
		await finishTest(page, 'b1-series-night', 1);
		await page.goto('/hub');
		await expect(page.getByText(/of 10 questions today/)).toBeVisible();
		await page.waitForLoadState('networkidle');
		expect({ page: 'hub', violations: await audit(page) }).toEqual({ page: 'hub', violations: [] });

		await page.goto('/profile');
		await expect(page.getByText('This device')).toBeVisible();
		expect({ page: 'profile', violations: await audit(page) }).toEqual({ page: 'profile', violations: [] });
		await page.getByRole('button', { name: 'Delete my account' }).click();
		await expect(page.getByRole('dialog', { name: 'Delete your account?' })).toBeVisible();
		expect(await audit(page)).toEqual([]);
		await page.keyboard.press('Escape');

		await page.goto('/placement');
		await expect(page.getByRole('heading', { level: 1, name: 'Find your level' })).toBeVisible();
		expect({ page: 'placement', violations: await audit(page) }).toEqual({ page: 'placement', violations: [] });
		await page.getByRole('button', { name: 'Start' }).click();
		for (let i = 0; i < 10; i++) {
			await expect(page.getByText(`Question ${i + 1} of 10`, { exact: true })).toBeAttached();
			await page.keyboard.press('1');
			await expect(page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ })).toBeFocused();
			await page.keyboard.press('Enter');
		}
		await expect(page.getByRole('link', { name: 'Go to your Hub' })).toBeVisible();
		expect({ page: 'result', violations: await audit(page) }).toEqual({ page: 'result', violations: [] });
	});

	test(`a full Lexicon has no axe violations (${theme})`, async ({ page }) => {
		await usePrefs(page, { theme, motion: 'full' });
		await asCapableDevice(page);
		await signUp(page);
		const [word] = await missSomeWords(page);
		for (const width of [1280, 375]) {
			await page.setViewportSize({ width, height: 800 });
			await page.goto('/lexicon');
			await expect(lexiconEntry(page, word.headword)).toBeVisible();
			expect({ width, violations: await audit(page) }).toEqual({ width, violations: [] });
		}
		await page.setViewportSize({ width: 1280, height: 800 });
		await lexiconEntry(page, word.headword).click();
		await expect(page.getByRole('dialog', { name: word.headword })).toBeVisible();
		expect(await audit(page)).toEqual([]);
		await page.keyboard.press('Escape');
		await page.goto('/lexicon?view=stars');
		await expect(page.getByRole('application')).toBeVisible();
		expect(await audit(page)).toEqual([]);
	});
}

test('answering in the lab shows feedback in the right order', async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
	await page.goto('/_lab');
	const group = page.getByRole('group', { name: 'Choose an answer' });
	await group.getByRole('button', { name: /turn up/ }).click();

	await expect(group.getByRole('button', { name: 'turn up Not quite' })).toBeVisible();
	await expect(group.getByRole('button', { name: 'turn in Correct' })).toBeVisible();
	const panel = page.getByRole('region', { name: 'Not quite.' }).first();
	await expect(panel).toBeVisible();
	const text = (await panel.textContent()) ?? "";
	const order = ['Not quite.', 'You chose', 'The answer is', 'Example', 'Why not the other options?'];
	const positions = order.map((s) => text.indexOf(s));
	expect(positions.every((p) => p >= 0)).toBe(true);
	expect([...positions].sort((a, b) => a - b)).toEqual(positions);
});
