/**
 * M11.2: visual regression for the main screens, both themes, phone (375px) and desktop
 * (1440px). Opt-in like the lab check (`pnpm test:visual`): fonts render differently
 * per OS, so the baselines are per platform and this is not run in CI.
 *
 * Things that change on their own are masked: the aurora, today's word, the activity
 * grid (it moves with the date), the email address and the answer order of a question.
 */
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
import { signUp, usePrefs } from './helpers.ts';

const WIDTHS = [375, 1440] as const;

async function shoot(page: Page, name: string, mask: string[] = [], fullPage = true) {
	await page.waitForLoadState('networkidle');
	await page.evaluate(() => document.fonts.ready);
	await expect(page).toHaveScreenshot(`${name}.png`, {
		fullPage,
		mask: mask.map((s) => page.locator(s)),
		// The aurora fills the whole screen; a mask would cover everything, so hide it.
		stylePath: fileURLToPath(new URL('./visual.css', import.meta.url)),
		maxDiffPixelRatio: 0.02,
		animations: 'disabled'
	});
}

for (const theme of ['dark', 'light'] as const) {
	for (const width of WIDTHS) {
		test(`main screens look right (${theme}, ${width}px)`, async ({ page }) => {
			test.setTimeout(90_000);
			const tag = `${theme}-${width}`;
			await page.setViewportSize({ width, height: 900 });
			await usePrefs(page, { theme, motion: 'reduced' });

			await page.goto('/login');
			await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
			await shoot(page, `login-${tag}`);

			await signUp(page);
			await expect(page.getByText('0 of 10 questions today')).toBeVisible();
			await shoot(page, `hub-${tag}`, ['.tile.word', '.tile.activity', '.tile.next']);

			await page.goto('/tests');
			await expect(page.getByText('The Heist')).toBeVisible();
			// The list of 20 tests is very long: the first screen is enough (and keeps the file small).
			await shoot(page, `tests-${tag}`, [], false);

			await page.goto('/lexicon');
			await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
			await shoot(page, `lexicon-${tag}`);

			await page.goto('/profile');
			await expect(page.getByText('This device')).toBeVisible();
			await shoot(page, `profile-${tag}`, ['.value', '.devices']);

			await page.goto('/test/a2-coffee-break');
			await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
			await shoot(page, `question-${tag}`, ['[role="group"]']);
		});
	}
}
