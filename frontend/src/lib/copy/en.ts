/**
 * Every piece of interface text, in one place (Milestones.md principle 6).
 * Plain, friendly English. Short sentences. No blame, no hype.
 */

export const copy = {
	app: {
		name: 'Contextly',
		tagline: 'Words make sense in context.'
	},
	kinds: {
		scene: 'Scene',
		daily: 'Everyday talk',
		grammar: 'Grammar',
		vocab: 'Word meaning',
		idiom: 'Idiom',
		error_hunt: 'Error hunt'
	},
	question: {
		label: (kind: string, level: string, n: number, total: number) =>
			`${kind} · ${level} · ${n}/${total}`,
		blank: 'blank',
		options: 'Choose an answer',
		progress: (n: number, total: number) => `Question ${n} of ${total}`
	},
	cell: {
		empty: 'not answered yet',
		current: 'current question',
		correct: 'correct',
		wrong: 'not quite'
	},
	feedback: {
		correct: 'Correct.',
		wrong: 'Not quite.',
		correctBadge: 'Correct',
		wrongBadge: 'Not quite',
		youChose: (text: string) => `You chose “${text}”.`,
		answerIs: (text: string) => `The answer is “${text}”.`,
		example: 'Example',
		others: 'Why not the other options?',
		next: 'Next question',
		finish: 'See results',
		enterHint: 'Enter'
	},
	word: {
		listen: 'Listen',
		listenSlow: 'Listen slowly',
		add: 'Add to Lexicon',
		added: 'In your Lexicon',
		origin: 'Origin',
		example: 'Example'
	},
	streak: {
		days: (n: number) => (n === 1 ? 'day streak' : 'day streak'),
		label: (n: number, percent: number) =>
			`${n}-day streak. Today's goal is ${percent}% done.`
	},
	heatmap: {
		title: 'Last 12 weeks',
		less: 'Less',
		more: 'More',
		cell: (date: string, count: number) =>
			`${date}: ${count === 0 ? 'no answers' : `${count} answer${count === 1 ? '' : 's'}`}`,
		summary: (days: number, total: number) =>
			`Practised on ${days} of the last 84 days, ${total} answers in total.`
	},
	prefs: {
		theme: 'Theme',
		motion: 'Motion',
		system: 'System',
		dark: 'Deep Field',
		light: 'Daylight',
		reduced: 'Reduced',
		full: 'Full'
	},
	common: {
		close: 'Close',
		showPassword: 'Show password',
		hidePassword: 'Hide password',
		loading: 'Loading…',
		dismiss: 'Dismiss'
	}
} as const;
