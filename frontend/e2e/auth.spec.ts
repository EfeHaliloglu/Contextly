/**
 * M5 gate: sign up → log in → silent refresh (clock moved forward) → log out,
 * and two open tabs never break the refresh chain.
 */
import { expect, test, type Request } from '@playwright/test';
import { PASSWORD, signUp, uniqueEmail, usePrefs } from './helpers.ts';

const isRefresh = (r: Request) => r.url().endsWith('/api/v1/auth/refresh') && r.method() === 'POST';

test.beforeEach(async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
});

test('sign up, log out, fail a login, log in again', async ({ page }) => {
	const email = uniqueEmail();
	await signUp(page, email);

	await page.getByRole('link', { name: 'Profile' }).click();
	await expect(page.getByText(email)).toBeVisible();
	await page.getByRole('button', { name: 'Log out', exact: true }).click();
	await expect(page).toHaveURL(/\/login$/);

	await page.getByLabel('Email').fill(email);
	await page.getByLabel('Password', { exact: true }).fill('not the password');
	await page.getByRole('button', { name: 'Log in' }).click();
	await expect(page.getByRole('alert')).toHaveText('Email or password is incorrect.');
	await expect(page.getByLabel('Password', { exact: true })).toBeFocused();

	await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await page.getByRole('button', { name: 'Log in' }).click();
	await expect(page).toHaveURL(/\/hub$/);
});

test('the form explains mistakes before sending anything', async ({ page }) => {
	await page.goto('/signup');
	await page.getByLabel('Email').fill('not-an-email');
	await page.getByLabel('Password', { exact: true }).fill('short');
	await expect(page.getByText('Too short')).toBeVisible();
	await page.getByRole('button', { name: 'Create account' }).click();

	await expect(page.getByText('Please write your name.')).toBeVisible();
	await expect(page.getByText('Please write a full email address')).toBeVisible();
	await expect(page.getByText('Your password needs 5 more characters.')).toBeVisible();
	await expect(page.getByLabel('Your name')).toBeFocused();
});

test('a protected page sends you to log in, then back', async ({ page }) => {
	const email = uniqueEmail();
	await signUp(page, email);
	await page.context().clearCookies();

	await page.goto('/lexicon');
	await expect(page).toHaveURL(/\/login\?next=%2Flexicon$/);
	await page.getByLabel('Email').fill(email);
	await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await page.getByRole('button', { name: 'Log in' }).click();
	await expect(page).toHaveURL(/\/lexicon$/);
});

test('the session refreshes silently before the access token runs out', async ({ page }) => {
	await page.clock.install();
	await signUp(page, uniqueEmail());

	const refreshed = page.waitForResponse((r) => isRefresh(r.request()) && r.status() === 200);
	await page.clock.fastForward('09:30'); // the timer fires 60 s before the 10 min mark
	await refreshed;

	// Still signed in, without a reload or a login form.
	await page.getByRole('link', { name: 'Profile' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toContainText('Ada');
});

test('an expired access cookie is refreshed once and the request retried', async ({ page }) => {
	await signUp(page, uniqueEmail());
	const cookies = await page.context().cookies();
	await page.context().clearCookies({ name: 'ctx_access' });
	expect(cookies.some((c) => c.name === 'ctx_refresh')).toBe(true);

	const refreshes: Request[] = [];
	page.on('request', (r) => {
		if (isRefresh(r)) refreshes.push(r);
	});
	await page.goto('/tests');
	await expect(page.getByRole('heading', { name: 'Coffee Break' })).toBeVisible();
	expect(refreshes).toHaveLength(1);
});

test('two tabs refreshing at the same moment keep the session alive', async ({ context }) => {
	const first = await context.newPage();
	await first.clock.install();
	await signUp(first, uniqueEmail());

	const second = await context.newPage();
	await second.clock.install();
	await second.goto('/hub');
	await expect(second.getByRole('heading', { level: 1 })).toContainText('Hello, Ada.');

	// Every refresh, from either tab, with when it started and ended (Node's clock).
	const log: { start: number; end?: number; status?: number }[] = [];
	for (const p of [first, second]) {
		p.on('request', (r) => {
			if (!isRefresh(r)) return;
			const entry: (typeof log)[number] = { start: performance.now() };
			log.push(entry);
			void r.response().then((res) => {
				entry.end = performance.now();
				entry.status = res?.status();
			});
		});
	}

	// Both timers fire together. The Web Lock lets one tab refresh at a time, so the
	// refresh token is never sent twice (which the server would treat as theft).
	// Note: each page has its own fake clock here, so the second tab may refresh again
	// after the first instead of adopting its result; it then sends the new token.
	await Promise.all([first.clock.fastForward('09:30'), second.clock.fastForward('09:30')]);
	await expect.poll(() => log.length && log.every((e) => e.end !== undefined)).toBeTruthy();
	await first.waitForTimeout(500);
	expect(log.every((e) => e.status === 200)).toBe(true);
	const ordered = [...log].sort((a, b) => a.start - b.start);
	for (let i = 1; i < ordered.length; i++) {
		expect(ordered[i].start).toBeGreaterThanOrEqual(ordered[i - 1].end!);
	}

	// Neither tab was logged out: the refresh chain was not treated as stolen.
	for (const p of [first, second]) {
		await p.getByRole('link', { name: 'Profile' }).click();
		await expect(p.getByRole('heading', { level: 1 })).toContainText('Ada');
	}
	const check = await first.request.get('/api/v1/auth/session');
	expect(check.status()).toBe(200);
});

test('logging out in one tab logs out the other', async ({ context }) => {
	const first = await context.newPage();
	await signUp(first, uniqueEmail());
	const second = await context.newPage();
	await second.goto('/hub');
	await expect(second.getByRole('heading', { level: 1 })).toContainText('Hello');

	await first.getByRole('link', { name: 'Profile' }).click();
	await first.getByRole('button', { name: 'Log out', exact: true }).click();
	await expect(second).toHaveURL(/\/login$/);
});

test('an unknown page is out of context', async ({ page }) => {
	await page.goto('/no/such/page');
	await expect(page.getByRole('heading', { level: 1, name: 'This page is out of context.' })).toBeVisible();
	await expect(page.getByRole('link', { name: 'Go to the start' })).toBeVisible();
});

test('the command palette opens with Ctrl+K and navigates', async ({ page }) => {
	await signUp(page, uniqueEmail());
	await page.keyboard.press('Control+k');
	const input = page.getByRole('combobox', { name: 'Command palette' });
	await expect(input).toBeFocused();
	await input.fill('lex');
	await page.keyboard.press('Enter');
	await expect(page).toHaveURL(/\/lexicon$/);
	// Let the page change (and its view transition) finish before the next shortcut.
	await expect(page.getByRole('heading', { level: 1, name: 'Lexicon' })).toBeVisible();
	await page.waitForLoadState('networkidle');

	await page.keyboard.press('Control+k');
	await expect(input).toBeFocused();
	await input.fill('coffee');
	await expect(page.getByRole('option', { name: /Coffee Break/ })).toBeVisible();
	await page.keyboard.press('Escape');
	await expect(input).toBeHidden();
});
