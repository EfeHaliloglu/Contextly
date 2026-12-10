/**
 * A small, honest password strength guess (0–4). No big dictionary: length does
 * most of the work, and the obvious traps (common words, runs, repeats) cost points.
 */

export const PASSWORD_MIN = 10;

const COMMON = [
	'password',
	'passw0rd',
	'qwerty',
	'letmein',
	'welcome',
	'iloveyou',
	'admin',
	'contextly',
	'monkey',
	'dragon',
	'football',
	'sunshine',
	'123456',
	'111111',
	'abc123'
];

const SEQUENCES = ['abcdefghijklmnopqrstuvwxyz', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm', '0123456789'];

function hasRun(lower: string): boolean {
	for (const seq of SEQUENCES) {
		for (let i = 0; i + 4 <= seq.length; i++) {
			const part = seq.slice(i, i + 4);
			if (lower.includes(part) || lower.includes([...part].reverse().join(''))) return true;
		}
	}
	return false;
}

export function passwordScore(password: string): 0 | 1 | 2 | 3 | 4 {
	if (password.length < PASSWORD_MIN) return 0;
	const lower = password.toLowerCase();

	let score = password.length >= 20 ? 4 : password.length >= 16 ? 3 : password.length >= 12 ? 2 : 1;

	const classes = [/[a-z]/, /[A-Z]/, /\d/, /[^A-Za-z0-9\s]/, /\s/].filter((r) =>
		r.test(password)
	).length;
	if (classes >= 3) score += 1;
	if (classes === 1 && password.length < 16) score -= 1;
	if (/(.)\1\1/.test(password)) score -= 1;
	if (hasRun(lower)) score -= 1;
	if (new Set(lower).size < 5) score -= 2;
	if (COMMON.some((word) => lower.includes(word))) score = Math.min(score, 1);

	return Math.max(1, Math.min(4, score)) as 1 | 2 | 3 | 4;
}
