import { expect, type Page } from '@playwright/test';

/** Set theme/motion before any page script runs (same keys as the app's prefs). */
export async function usePrefs(
	page: Page,
	prefs: { theme?: 'dark' | 'light'; motion?: 'reduced' | 'full' }
): Promise<void> {
	await page.addInitScript((p) => {
		if (p.theme) localStorage.setItem('ctx-theme', p.theme);
		if (p.motion) localStorage.setItem('ctx-motion', p.motion);
	}, prefs);
}

export const PASSWORD = 'Rainy night, old detective 7';

export function uniqueEmail(): string {
	return `learner-${Date.now()}-${Math.random().toString(36).slice(2, 8)}@example.com`;
}

export async function signUp(page: Page, email: string = uniqueEmail(), name = 'Ada'): Promise<void> {
	await page.goto('/signup');
	await page.getByLabel('Your name').fill(name);
	await page.getByLabel('Email').fill(email);
	await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await page.getByRole('button', { name: 'Create account' }).click();
	await expect(page).toHaveURL(/\/hub$/);
	await expect(page.getByRole('heading', { level: 1 })).toContainText(`Hello, ${name}.`);
}
