import { expect, type Locator, type Page } from '@playwright/test';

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
	// New learners land on the placement test; most tests skip it (level A2).
	await expect(page).toHaveURL(/\/placement$/);
	await page.getByRole('button', { name: 'Skip for now' }).click();
	await expect(page).toHaveURL(/\/hub$/);
	await expect(page.getByRole('heading', { level: 1 })).toContainText(`Hello, ${name}.`);
}

type Attempt = { id: string; questions: { id: number; options: { id: number }[] }[] };
type Summary = { added_words: { id: number; headword: string }[] };

/** API call from the signed-in page (same cookies, CSRF header like the app). */
export async function call<T>(page: Page, method: 'GET' | 'POST', path: string, body?: unknown): Promise<T> {
	const csrf = (await page.context().cookies()).find((c) => c.name === 'ctx_csrf')?.value ?? '';
	const response = await page.request.fetch(`/api/v1${path}`, {
		method,
		data: body,
		headers: { 'x-csrf-token': csrf, origin: new URL(page.url()).origin }
	});
	expect(response.ok(), await response.text()).toBe(true);
	return (await response.json()) as T;
}

/** Finish a test through the API, choosing option `pick` every time. Returns the missed words. */
export async function finishTest(page: Page, slug: string, pick = 0): Promise<Summary['added_words']> {
	const attempt = await call<Attempt>(page, 'POST', `/tests/${slug}/attempts`);
	for (const q of attempt.questions) {
		await call(page, 'POST', `/attempts/${attempt.id}/answers`, {
			question_id: q.id,
			option_id: q.options[pick % q.options.length].id
		});
	}
	return (await call<Summary>(page, 'POST', `/attempts/${attempt.id}/finish`)).added_words;
}

/** At least one missed word (each answer is a 1-in-5 guess, so this almost never loops). */
export async function missSomeWords(page: Page): Promise<Summary['added_words']> {
	for (const [slug, pick] of [
		['a2-coffee-break', 0],
		['b1-series-night', 1],
		['a2-coffee-break', 2]
	] as const) {
		const added = await finishTest(page, slug, pick);
		if (added.length) return added;
	}
	throw new Error('no word was missed');
}

/** A word's row in the Lexicon list (its button is named by the visible text, headword first). */
export function lexiconEntry(page: Page, headword?: string): Locator {
	const rows = page.locator('button.entry');
	return headword ? rows.filter({ has: page.getByText(headword, { exact: true }) }) : rows.first();
}

/**
 * Report a capable device. CI runners for private repos have 2 cores, which the Lexicon
 * (rightly) treats as low-power and answers with the list instead of the Constellation.
 */
export async function asCapableDevice(page: Page): Promise<void> {
	await page.addInitScript(() => {
		Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 8 });
		Object.defineProperty(navigator, 'deviceMemory', { get: () => 8 });
	});
}
