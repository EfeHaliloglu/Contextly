/** Sample data for the design lab, taken from the real bank (content/en/b1/series-night.yaml, q1). */

import type { Feedback, Placement, Question, QuestionKind, WordCard } from '#lib/types/quiz.ts';

export const question: Question = {
	id: 101,
	kind: 'daily',
	scene: null,
	context: [
		{ speaker: 'A', line: 'Want to watch another episode?' },
		{ speaker: 'B', line: "I'm exhausted. I think I'll ___ early tonight." }
	],
	prompt: null,
	options: [
		{ id: 1, text: 'turn up' },
		{ id: 2, text: 'turn in' },
		{ id: 3, text: 'turn on' },
		{ id: 4, text: 'turn off' },
		{ id: 5, text: 'turn out' }
	]
};

export const sceneQuestion: Question = {
	id: 102,
	kind: 'scene',
	scene: "A rainy night in an old detective's office. A young woman stands at the door.",
	context: [
		{ speaker: 'Detective', line: "I'm not asking you to trust me. I'm asking you to ___ me a chance." }
	],
	prompt: null,
	options: []
};

export const turnIn: WordCard = {
	id: 11,
	slug: 'turn-in',
	headword: 'turn in',
	pos: 'phrasal verb',
	ipa: '/tɜːn ˈɪn/',
	definition: 'An informal way to say "go to bed".',
	example: "It's late. I think I'll turn in.",
	level: 'B1',
	origin_note: null,
	in_lexicon: false
};

export const exhausted: WordCard = {
	id: 12,
	slug: 'exhausted',
	headword: 'exhausted',
	pos: 'adjective',
	ipa: '/ɪɡˈzɔːstɪd/',
	definition: 'Very, very tired.',
	example: 'After the long walk, we were exhausted.',
	level: 'B1',
	origin_note: 'From Latin "exhaurire": to draw out, as water from a well.',
	in_lexicon: true
};

const others = [
	{ option_id: 3, text: 'turn on', why_wrong: '"Turn on" means "start a machine". It needs a thing after it, like "turn on the TV".' },
	{ option_id: 4, text: 'turn off', why_wrong: '"Turn off" means "stop a machine". It also needs a thing after it.' },
	{ option_id: 5, text: 'turn out', why_wrong: '"Turn out" talks about how something ends: "It turned out fine."' }
];

const solved = {
	context: ['Want to watch another episode?', "I'm exhausted. I think I'll turn in early tonight."],
	prompt: null
};

const lens = [
	{ segment: 'context' as const, index: 1, start: 4, end: 13, word_id: 12 },
	{ segment: 'context' as const, index: 1, start: 28, end: 35, word_id: 11 }
];

export const wrongFeedback: Feedback = {
	question_id: 101,
	is_correct: false,
	chosen_option_id: 1,
	correct_option_id: 2,
	correct_text: 'turn in',
	chosen_why_wrong: '"Turn up" means "arrive" or "appear". It is not about sleep.',
	explanation: '"Turn in" means "go to bed". B is very tired, so B wants to sleep early.',
	others,
	words: [turnIn, exhausted],
	solved,
	lens
};

export const correctFeedback: Feedback = {
	...wrongFeedback,
	question_id: 103,
	is_correct: true,
	chosen_option_id: 2,
	chosen_why_wrong: null,
	others: [
		{ option_id: 1, text: 'turn up', why_wrong: '"Turn up" means "arrive" or "appear". It is not about sleep.' },
		...others
	],
	words: [turnIn]
};

/** 84 days of made-up activity, ending on a fixed day, so screenshots always match. */
export function activity(goal: number): { date: string; count: number }[] {
	const out: { date: string; count: number }[] = [];
	const today = new Date(Date.UTC(2026, 11, 11));
	let seed = 7;
	for (let i = 83; i >= 0; i--) {
		seed = (seed * 9301 + 49297) % 233280;
		const r = seed / 233280;
		const day = new Date(today.getTime() - i * 86_400_000);
		const count = r < 0.3 ? 0 : Math.round(r * goal * 1.4 * (1 - i / 168));
		out.push({ date: day.toISOString().slice(0, 10), count });
	}
	return out;
}

const STAR_WORDS =
	'turn in,exhausted,awkward,bargain,commute,deadline,errand,fluent,grateful,hesitate,itinerary,jet lag,keen,leftovers,mild,nap,overdue,polite,queue,rush,shy,tidy,upset,vague,worth,yawn,zone,break down,run out,look after'.split(
		','
	);

/** n fake Lexicon words for the Constellation demo (and the 100-star fps check). */
export function starWords(n: number) {
	const statuses = ['learning', 'learning', 'due', 'learned'] as const;
	return Array.from({ length: n }, (_, i) => ({
		id: i + 1,
		headword: STAR_WORDS[i % STAR_WORDS.length] + (i < STAR_WORDS.length ? '' : ` ${Math.floor(i / STAR_WORDS.length) + 1}`),
		status: statuses[(i * 7) % 4],
		mastery: ((i * 37) % 100) / 100,
		tests: [`test-${i % 9}`, ...(i % 11 === 0 ? [`test-${(i + 3) % 9}`] : [])]
	}));
}

export const skills = [
	{ kind: 'scene', answered: 12, correct: 9 },
	{ kind: 'daily', answered: 10, correct: 8 },
	{ kind: 'grammar', answered: 14, correct: 7 },
	{ kind: 'vocab', answered: 8, correct: 7 },
	{ kind: 'idiom', answered: 6, correct: 2 },
	{ kind: 'error_hunt', answered: 0, correct: 0 }
] as const satisfies { kind: QuestionKind; answered: number; correct: number }[];

export const placement: Placement = {
	level: 'B1',
	steps: [
		{ level: 'A2', is_correct: true },
		{ level: 'B1', is_correct: true },
		{ level: 'B2', is_correct: false },
		{ level: 'B1', is_correct: true },
		{ level: 'B2', is_correct: false },
		{ level: 'B1', is_correct: true },
		{ level: 'B2', is_correct: true },
		{ level: 'C1', is_correct: false },
		{ level: 'B2', is_correct: false },
		{ level: 'B1', is_correct: true }
	]
};
