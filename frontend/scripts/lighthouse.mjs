// M11.4: Lighthouse on every main screen, phone and desktop.
//
//   pnpm build && (cd .. && uv run --project backend python scripts/e2e_server.py)   # one origin
//   node scripts/lighthouse.mjs [--base http://127.0.0.1:8100] [--min 90]
//                               [--only /hub,/tests] [--form mobile,desktop]
//
// Opens Chrome (through Playwright) with a debugging port, and Lighthouse audits pages in
// it. Signed-out pages get a fresh profile. For the app pages a throwaway learner signs up
// and finishes one test, so every screen has data; Lighthouse keeps that browser's cookies
// (a fixed Cookie header would not survive the session refresh). Exits with 1 if any score
// is under --min, or if a page redirected somewhere else.
import { exec } from 'node:child_process';
import { promisify } from 'node:util';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { chromium } from '@playwright/test';

const arg = (name, fallback) => {
	const i = process.argv.indexOf(`--${name}`);
	return i > 0 ? process.argv[i + 1] : fallback;
};
const BASE = arg('base', 'http://127.0.0.1:8100');
const MIN = Number(arg('min', '90'));
const ONLY = arg('only', '');
const FORMS = arg('form', 'mobile,desktop').split(',');
const CATEGORIES = ['performance', 'accessibility', 'best-practices', 'seo'];
const wanted = (path) => !ONLY || ONLY.split(',').includes(path);

const dir = mkdtempSync(join(tmpdir(), 'lh-'));
let failed = false;

/** Chrome with a debugging port Lighthouse can drive; a new, empty profile each time. */
async function openChrome(name, port) {
	return chromium.launchPersistentContext(join(dir, name), {
		...(process.env.CI ? {} : { channel: 'chrome' }),
		headless: true,
		args: [`--remote-debugging-port=${port}`]
	});
}

/** Audits `path` in the browser on `port`, keeping its cookies; returns the parsed report.
 * Async on purpose: Playwright must keep serving the browser while Lighthouse drives it. */
async function audit(path, formFactor, port) {
	const out = join(dir, `${formFactor}-${path.replace(/\W+/g, '_')}.json`);
	const args = [
		'pnpm dlx lighthouse@12',
		`${BASE}${path}`,
		`--port=${port}`,
		'--disable-storage-reset',
		'--quiet',
		'--output=json',
		`--output-path="${out}"`,
		`--only-categories=${CATEGORIES.join(',')}`,
		...(formFactor === 'desktop' ? ['--preset=desktop'] : [])
	];
	await promisify(exec)(args.join(' '), { timeout: 180_000 });
	return JSON.parse(readFileSync(out, 'utf8'));
}

async function auditAll(paths, port, chrome, label = (p) => p) {
	const cdp = await chrome.newCDPSession(chrome.pages()[0] ?? (await chrome.newPage()));
	for (const formFactor of FORMS) {
		for (const path of paths) {
			// Every page starts cold, like a first visit (the cookies stay).
			await cdp.send('Network.clearBrowserCache');
			const report = await audit(path, formFactor, port);
			const scores = CATEGORIES.map((c) => Math.round((report.categories[c]?.score ?? 0) * 100));
			const low = scores.some((s) => s < MIN);
			// A signed-out redirect would quietly audit the login page instead.
			const landed = new URL(report.finalDisplayedUrl).pathname;
			const moved = landed !== path;
			failed ||= low || moved;
			const [perf, a11y, bp, seo] = scores;
			console.log(
				`${formFactor.padEnd(7)} ${label(path).padEnd(24)} perf ${perf}  a11y ${a11y}  ` +
					`bp ${bp}  seo ${seo}  ${low ? 'LOW' : 'ok'}${moved ? `  (landed on ${landed}!)` : ''}`
			);
			const a11yMisses = report.categories.accessibility.auditRefs
				.filter((r) => r.weight > 0 && report.audits[r.id].score === 0)
				.map((r) => r.id);
			if (a11yMisses.length) console.log(`    accessibility: ${a11yMisses.join(', ')}`);
			if (low) {
				const a = report.audits;
				const keys = ['first-contentful-paint', 'largest-contentful-paint', 'total-blocking-time'];
				const below = Object.values(a)
					.filter((x) => x.score !== null && x.score < 0.9 && x.scoreDisplayMode === 'binary')
					.map((x) => x.id);
				console.log(`    ${keys.map((k) => `${k}: ${a[k].displayValue}`).join('  ')}`);
				if (below.length) console.log(`    failing: ${below.join(', ')}`);
			}
		}
	}
}

// Signed out.
const outside = ['/', '/login'].filter(wanted);
if (outside.length) {
	const guest = await openChrome('guest', 9334);
	await auditAll(outside, 9334, guest);
	await guest.close();
}

// Signed in.
const browser = await openChrome('learner', 9333);
const page = browser.pages()[0] ?? (await browser.newPage());

async function api(method, path, body) {
	const csrf = (await browser.cookies()).find((c) => c.name === 'ctx_csrf')?.value ?? '';
	const res = await browser.request.fetch(`${BASE}/api/v1${path}`, {
		method,
		data: body,
		headers: { 'x-csrf-token': csrf, origin: BASE }
	});
	if (!res.ok()) throw new Error(`${method} ${path}: ${res.status()} ${await res.text()}`);
	return res.json();
}

await page.goto(`${BASE}/signup`);
await page.getByLabel('Your name').fill('Ada');
await page.getByLabel('Email').fill(`audit-${Date.now()}@example.com`);
await page.getByLabel('Password', { exact: true }).fill('Rainy night, old detective 7');
await page.getByRole('button', { name: 'Create account' }).click();
await page.waitForURL(/\/placement$/);
await page.getByRole('button', { name: 'Skip for now' }).click();
await page.waitForURL(/\/hub$/);

const run = await api('POST', '/tests/b1-series-night/attempts');
for (const q of run.questions) {
	await api('POST', `/attempts/${run.id}/answers`, { question_id: q.id, option_id: q.options[1].id });
}
await api('POST', `/attempts/${run.id}/finish`);
await page.goto('about:blank');

const label = (p) => p.replace(run.id, ':id');
const inside = ['/hub', '/tests', '/test/a2-coffee-break', `/results/${run.id}`, '/lexicon', '/profile'];
await auditAll(
	inside.filter((p) => wanted(label(p))),
	9333,
	browser,
	label
);

await browser.close();
process.exit(failed ? 1 : 0);
