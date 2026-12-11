/**
 * M9 gate: a new learner finishes the first-run flow alone:
 * sign up → placement (10 adaptive questions) → their level → Hub → first test.
 * Also: the Hub after some practice, and the profile (goal, theme, devices, password, delete).
 */
import { expect, test } from '@playwright/test';
import { PASSWORD, finishTest, signUp, uniqueEmail, usePrefs } from './helpers.ts';

const verdict = (page: import('@playwright/test').Page) =>
	page.getByRole('heading', { level: 2, name: /^(Correct\.|Not quite\.)$/ });

test.beforeEach(async ({ page }) => {
	await usePrefs(page, { motion: 'reduced' });
});

test('first run: sign up, placement, level, Hub, first test', async ({ page }) => {
	await page.goto('/signup');
	await page.getByLabel('Your name').fill('Grace');
	await page.getByLabel('Email').fill(uniqueEmail());
	await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await page.getByRole('button', { name: 'Create account' }).click();

	await expect(page).toHaveURL(/\/placement$/);
	await expect(page.getByRole('heading', { level: 1, name: 'Find your level' })).toBeVisible();
	await page.getByRole('button', { name: 'Start' }).click();

	for (let i = 0; i < 10; i++) {
		await expect(page.getByText(`Question ${i + 1} of 10`, { exact: true })).toBeAttached();
		await page.keyboard.press(String((i % 5) + 1));
		await expect(verdict(page)).toBeFocused();
		await page.keyboard.press('Enter');
	}

	await expect(page).toHaveURL(/\/results\//);
	const level = page.getByRole('heading', { level: 2, name: /^(A1|A2|B1|B2|C1) · / });
	await expect(level).toBeVisible();
	const name = (await level.textContent())!.slice(0, 2);
	await expect(page.getByRole('img', { name: /^Question levels, in order:/ })).toBeVisible();

	await page.getByRole('link', { name: 'Go to your Hub' }).click();
	await expect(page).toHaveURL(/\/hub$/);
	await expect(page.getByRole('heading', { level: 1 })).toContainText('Hello, Grace.');
	await expect(page.getByText(`Hub · Level ${name}`)).toBeVisible();
	await expect(page.getByRole('heading', { name: 'Up next' })).toBeVisible();

	await page.getByRole('link', { name: /^Start\s*: / }).click();
	await expect(page).toHaveURL(/\/test\//);
	await expect(page.getByRole('group', { name: 'Choose an answer' })).toBeVisible();
});

test('skipping the placement starts at A2', async ({ page }) => {
	await signUp(page); // skips
	await expect(page.getByText('Hub · Level A2')).toBeVisible();
	await page.getByRole('link', { name: 'Profile', exact: true }).click();
	await expect(page.getByText('Elementary')).toBeVisible();
});

test('the Hub counts today, the streak, skills and due words', async ({ page }) => {
	await signUp(page);
	await expect(page.getByText('0 of 10 questions today')).toBeVisible();
	await expect(page.getByText('Answer a few questions and your skills show up here.')).toBeVisible();

	await finishTest(page, 'b1-series-night', 0);
	await page.reload();
	await expect(page.getByText('8 of 10 questions today')).toBeVisible();
	await expect(page.getByRole('img', { name: /^1-day streak\./ })).toBeVisible();
	await expect(page.getByRole('img', { name: /^Accuracy by skill: / })).toBeVisible();
	await expect(page.getByRole('img', { name: /^Accuracy by skill: .*%/ })).toBeVisible();
});

test('profile: goal, theme, devices, password and deleting the account', async ({ page, browser }) => {
	const email = uniqueEmail();
	await signUp(page, email);
	await page.getByRole('link', { name: 'Profile', exact: true }).click();
	await expect(page.getByRole('heading', { level: 1, name: 'Ada' })).toBeVisible();

	// Daily goal and theme save to the account.
	await page.getByRole('group', { name: 'Daily goal' }).getByText('20', { exact: true }).click();
	await expect(page.getByText('Saved.')).toBeVisible();
	await page.getByRole('group', { name: 'Theme' }).getByText('Daylight').click();
	await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
	await page.reload();
	await expect(page.getByRole('group', { name: 'Daily goal' }).getByRole('radio', { name: '20' })).toBeChecked();

	// A second device shows up, and can be logged out from here.
	const other = await browser.newContext();
	const phone = await other.newPage();
	await phone.goto('/login');
	await phone.getByLabel('Email').fill(email);
	await phone.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await phone.getByRole('button', { name: 'Log in' }).click();
	await expect(phone).toHaveURL(/\/hub$/);
	// It logged in with the account's theme.
	await expect(phone.locator('html')).toHaveAttribute('data-theme', 'light');

	await page.reload();
	await expect(page.getByText('This device')).toBeVisible();
	const end = page.getByRole('button', { name: /^Log out \w+ on \w+$/ }); // "Log out Chrome on Windows"
	await expect(end).toHaveCount(1);
	await end.click();
	await expect(page.getByText('That device is logged out.')).toBeVisible();
	await other.close();

	// Password: the wrong one is refused, the right one works.
	await page.getByLabel('Current password').fill('not my password at all');
	await page.getByLabel('New password').fill('A new long password 42');
	await page.getByRole('button', { name: 'Change password' }).click();
	await expect(page.getByRole('alert')).toHaveText('That password is not right.');
	await page.getByLabel('Current password').fill(PASSWORD);
	await page.getByRole('button', { name: 'Change password' }).click();
	await expect(page.getByText('Password changed.', { exact: false })).toBeVisible();

	// Delete: asks for the password, then everything is gone.
	await page.getByRole('button', { name: 'Delete my account' }).click();
	const dialog = page.getByRole('dialog', { name: 'Delete your account?' });
	await dialog.getByLabel('Type your password to confirm.').fill('A new long password 42');
	await dialog.getByRole('button', { name: 'Delete everything' }).click();
	await expect(page).toHaveURL(/\/$/);
	await expect(page.getByText('Your account is deleted.', { exact: false })).toBeVisible();

	await page.goto('/login');
	await page.getByLabel('Email').fill(email);
	await page.getByLabel('Password', { exact: true }).fill('A new long password 42');
	await page.getByRole('button', { name: 'Log in' }).click();
	await expect(page.getByRole('alert')).toHaveText('Email or password is incorrect.');
});
