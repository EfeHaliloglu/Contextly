/** M7: the landing page works without an account, without WebGL, and even without JS. */
import { expect, test } from '@playwright/test';
import { usePrefs } from './helpers.ts';

const verdict = /^(Correct\.|Not quite\.)$/;

test('the live demo question works without an account', async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
	await page.goto('/');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Words make sense in context.');

	await page.getByRole('link', { name: 'Try a question' }).click();
	const demo = page.locator('#demo');
	const options = demo.getByRole('group', { name: 'Choose an answer' });
	await expect(options.getByRole('button')).toHaveCount(5);
	await options.getByRole('button').first().click();

	await expect(demo.getByRole('heading', { level: 2, name: verdict })).toBeVisible();
	await expect(demo.getByText('The answer is')).toBeVisible();
	await demo.getByRole('button', { name: 'Try another question' }).click();
	await expect(options.getByRole('button').first()).toBeEnabled();
	await expect(demo.getByRole('heading', { level: 2, name: verdict })).toBeHidden();
});

test('without WebGL the page is complete (CSS aurora instead)', async ({ page }) => {
	await page.addInitScript(() => {
		const original = HTMLCanvasElement.prototype.getContext;
		HTMLCanvasElement.prototype.getContext = function (this: HTMLCanvasElement, type: string, ...rest: unknown[]) {
			if (type.startsWith('webgl')) return null;
			return (original as (...a: unknown[]) => unknown).call(this, type, ...rest);
		} as typeof original;
	});
	const errors: string[] = [];
	page.on('pageerror', (e) => errors.push(e.message));
	await page.goto('/');
	await expect(page.locator('.aurora')).toHaveAttribute('data-state', 'fallback');
	await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
	await expect(page.locator('#demo').getByRole('group', { name: 'Choose an answer' })).toBeVisible();
	await expect(page.getByRole('heading', { name: 'Three steps, every day.' })).toBeVisible();
	expect(errors).toEqual([]);
});

test.describe('without JavaScript', () => {
	test.use({ javaScriptEnabled: false });

	test('the landing page is still readable (prerendered)', async ({ page }) => {
		await page.goto('/');
		await expect(page.getByRole('heading', { level: 1 })).toHaveText('Words make sense in context.');
		await expect(page.getByRole('heading', { name: 'Three steps, every day.' })).toBeVisible();
		await expect(page.getByRole('link', { name: 'Start free' }).first()).toHaveAttribute('href', '/signup');
	});
});

test('a signed-in visitor is offered the Hub', async ({ page }) => {
	await page.goto('/signup');
	await page.getByLabel('Your name').fill('Ada');
	await page.getByLabel('Email').fill(`landing-${Date.now()}@example.com`);
	await page.getByLabel('Password', { exact: true }).fill('Rainy night, old detective 7');
	await page.getByRole('button', { name: 'Create account' }).click();
	await expect(page).toHaveURL(/\/placement$/);
	await page.goto('/');
	await expect(page.getByRole('link', { name: 'Open your Hub' }).first()).toBeVisible();
});
