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
		addedToast: (w: string) => `“${w}” is in your Lexicon now.`,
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
	landing: {
		eyebrow: 'English in context',
		title: 'Words make sense in context.',
		lead: 'Short tests built from real situations. When you miss, a clear, simple explanation. The words you miss go to your Lexicon, so you see them again before you forget.',
		start: 'Start free',
		try: 'Try a question',
		hub: 'Open your Hub',
		fieldLabel: 'One word, many meanings',
		demoEyebrow: 'Try it now',
		demoTitle: 'One question. No account needed.',
		demoLead: 'Pick an answer. Right or wrong, you will see why.',
		demoAnother: 'Try another question',
		demoKeep: 'Make an account to keep the words you miss.',
		demoError: 'The demo question could not load. Please try again in a moment.',
		howEyebrow: 'How it works',
		howTitle: 'Three steps, every day.',
		steps: [
			{
				title: 'Test',
				body: 'Answer short questions from scenes, chats, films and daily life. Five options, one fits.'
			},
			{
				title: 'Learn why',
				body: 'Every answer comes with a short, plain explanation: why yours does not fit, and why the right one does.'
			},
			{
				title: 'Lexicon remembers',
				body: 'The words you miss go to your Lexicon. They come back for review just before you would forget them.'
			}
		],
		plainTitle: 'Explanations you can read on a tired evening.',
		plainBody: 'Short sentences. Common words. Hard terms only with a short note in brackets. If you can read this page, you can read every explanation.',
		ctaTitle: 'Start in context.',
		ctaBody: 'Free, and it takes less than a minute.',
		footer: 'Contextly · English in context'
	},
	nav: {
		label: 'Main',
		hub: 'Hub',
		tests: 'Tests',
		lexicon: 'Lexicon',
		profile: 'Profile',
		search: 'Search',
		skip: 'Skip to content'
	},
	auth: {
		loginTitle: 'Welcome back',
		loginLead: 'Log in to pick up where you left off.',
		signupTitle: 'Start in context',
		signupLead: 'Make a free account. It takes less than a minute.',
		name: 'Your name',
		nameHint: 'This is how we greet you.',
		email: 'Email',
		password: 'Password',
		passwordHint: 'At least 10 characters. A short sentence works well.',
		login: 'Log in',
		signup: 'Create account',
		toSignup: 'New here?',
		toSignupLink: 'Create an account',
		toLogin: 'Already have an account?',
		toLoginLink: 'Log in',
		expired: 'Your session has ended. Please log in again.',
		missingName: 'Please write your name.',
		badEmail: 'Please write a full email address, like name@example.com.',
		shortPassword: (n: number) => `Your password needs ${n} more character${n === 1 ? '' : 's'}.`,
		missingPassword: 'Please write your password.',
		strength: ['Too short', 'Weak', 'Okay', 'Strong', 'Very strong'] as const,
		strengthLabel: 'Password strength',
		logout: 'Log out',
		logoutAll: 'Log out on all devices',
		loggedOut: 'You are logged out. See you soon.'
	},
	palette: {
		open: 'Open command palette',
		title: 'Command palette',
		placeholder: 'Type a page, a test or an action…',
		empty: 'Nothing matches. Try another word.',
		pages: 'Pages',
		tests: 'Tests',
		actions: 'Actions',
		words: 'Your words',
		themeDark: 'Switch to Deep Field (dark)',
		themeLight: 'Switch to Daylight (light)',
		motionReduce: 'Reduce motion',
		motionFull: 'Allow full motion',
		hint: 'Ctrl K'
	},
	notFound: {
		title: 'This page is out of context.',
		lead: 'The link may be old, or the address has a typo.',
		home: 'Go to the start',
		hub: 'Open your Hub'
	},
	error: {
		title: 'Something went wrong.',
		lead: 'Please try again in a moment.',
		retry: 'Try again'
	},
	hub: {
		greeting: (name: string) => `Hello, ${name}.`,
		lead: 'A few questions a day keep new words in your head.',
		wordOfDay: 'Word of the day',
		start: 'Choose a test'
	},
	tests: {
		title: 'Tests',
		lead: 'Short tests built from real situations. Pick one and start.',
		questions: (n: number) => `${n} questions`,
		minutes: (n: number) => `about ${n} min`,
		best: (score: number, total: number) => `Best ${score}/${total}`,
		resume: 'Continue',
		start: 'Start'
	},
	run: {
		exit: 'Leave test',
		exitTitle: 'Leave this test?',
		exitBody: 'Your answers so far are saved. You can come back and finish later.',
		stay: 'Stay',
		leave: 'Leave',
		listen: 'Listen',
		listenSlow: 'Listen slowly',
		shortcuts: 'Keyboard shortcuts',
		shortcutsButton: 'Shortcuts',
		keys: [
			['1–5 or A–E', 'Choose an answer'],
			['Enter', 'Next question'],
			['L', 'Listen to the lines'],
			['Esc', 'Leave the test (answers are saved)'],
			['?', 'Show this list']
		] as const,
		loading: 'Getting your test ready…',
		notFound: 'We could not find this test.',
		finishing: 'Counting your answers…',
		answering: 'Checking your answer…',
		wordTitle: 'Word card'
	},
	results: {
		title: 'Results',
		score: (score: number, total: number) => `${score} out of ${total}`,
		newBest: 'New best score',
		best: (n: number, total: number) => `Your best before: ${n}/${total}`,
		perfect: 'Every answer right. Well done.',
		good: 'Good work. A few words to look at again.',
		keepGoing: 'Every miss is a word you will remember better next time.',
		questions: 'Question by question',
		yourAnswer: 'Your answer',
		answer: 'Answer',
		added: (n: number) =>
			n === 0
				? 'No new words for your Lexicon this time.'
				: `${n} word${n === 1 ? '' : 's'} added to your Lexicon.`,
		again: 'One more round?',
		next: 'Next test',
		allTests: 'All tests'
	},
	filters: {
		level: 'Level',
		kind: 'Question type',
		all: 'All',
		none: 'No tests match these filters yet.'
	},
	resume: {
		title: 'You have a test in progress',
		body: (title: string) => `Pick up “${title}” where you stopped.`,
		action: 'Resume'
	},
	lexicon: {
		title: 'Lexicon',
		lead: 'Words you missed or saved come here. Review them before you forget.',
		empty: 'Your Lexicon is empty for now. Answer a few questions and it will grow.',
		counts: { due: 'Due now', learning: 'Learning', learned: 'Learned' },
		review: (n: number) => `Review ${n} word${n === 1 ? '' : 's'}`,
		nothingDue: 'Nothing to review right now.',
		nextDue: (when: string) => `Next review ${when}.`,
		view: 'View',
		views: { list: 'List', stars: 'Constellation' },
		search: 'Search your words',
		filter: 'Show',
		filters: { all: 'All', due: 'Due', learning: 'Learning', learned: 'Learned' },
		noMatch: 'No words match. Try another search.',
		status: {
			due: 'Due now',
			learning: (when: string) => `Back ${when}`,
			learned: 'Learned'
		},
		mastery: (p: number) => `Mastery ${p}%`,
		remove: 'Remove from Lexicon',
		removed: (w: string) => `“${w}” is out of your Lexicon.`,
		removeTitle: (w: string) => `Remove “${w}”?`,
		removeBody: 'Its review schedule is lost. You can add it again from any word card.',
		keep: 'Keep it',
		fromTests: 'From',
		lapses: (n: number) => `Missed ${n} time${n === 1 ? '' : 's'} in review`,
		starsLabel: (n: number) =>
			`Constellation of your ${n} word${n === 1 ? '' : 's'}. The list view shows the same words.`,
		starsHint: 'Drag to turn. Click a star to open its word. Brighter stars are words you know better; pulsing stars are due.',
		starsFallback: 'The Constellation needs more graphics power, so here is the list.',
		starsReduced: 'Reduced motion is on, so the list is shown.',
		legend: { due: 'Due', learning: 'Learning', learned: 'Learned' },
		legendLabel: 'Star colours',
		loadingStars: 'Lighting up your stars…',
		emptyTitle: 'tabula rasa',
		emptyBody: 'Your Lexicon is empty. Finish a test and words you miss will land here.',
		countsLabel: 'Your Lexicon in numbers',
		total: (n: number) => `${n} word${n === 1 ? '' : 's'}`,
		shown: (n: number, total: number) => `${n} of ${total} word${total === 1 ? '' : 's'}`,
		facts: {
			status: 'Status',
			mastery: 'Mastery',
			from: 'From',
			added: 'Added',
			reviews: 'Reviews'
		},
		reviews: (reps: number, lapses: number) =>
			`${reps} right in a row${lapses ? ` · missed ${lapses} time${lapses === 1 ? '' : 's'}` : ''}`,
		addedOn: (when: string) => when,
		removeConfirm: 'Remove',
		reviewNow: 'Review now',
		notFound: 'That word is not in your Lexicon.'
	},
	review: {
		title: 'Review',
		label: 'Review · Lexicon',
		emptyTitle: 'All caught up',
		emptyBody: 'Your words are resting. Come back when they are due, or take a new test.',
		toLexicon: 'Open your Lexicon',
		toTests: 'Take a test',
		resultsLead: 'Words you knew come back later. Words you missed come back tomorrow.',
		schedule: 'When each word comes back',
		back: (when: string) => `back ${when}`,
		again: 'Review more'
	},
	profile: {
		title: 'Profile',
		account: 'Account',
		appearance: 'Appearance',
		session: 'Sessions'
	},
	common: {
		close: 'Close',
		showPassword: 'Show password',
		hidePassword: 'Hide password',
		loading: 'Loading…',
		dismiss: 'Dismiss',
		back: 'Go back'
	}
} as const;
