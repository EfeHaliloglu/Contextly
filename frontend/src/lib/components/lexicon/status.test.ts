import { describe, expect, it } from 'vitest';
import type { Entry } from '#lib/types/lexicon.ts';
import { byLetter, statusText, visible } from './status.ts';

function entry(headword: string, status: Entry['status'], definition = 'a word'): Entry {
	return {
		word: {
			id: headword.length * 31 + headword.charCodeAt(0),
			slug: headword,
			headword,
			pos: 'noun',
			ipa: '',
			definition,
			example: '',
			level: 'B1',
			origin_note: null,
			in_lexicon: true
		},
		source: 'mistake',
		status,
		mastery: 0,
		ease: 2.5,
		interval_days: 1,
		reps: 0,
		lapses: 0,
		due_at: '2026-12-12T09:00:00Z',
		added_at: '2026-12-11T09:00:00Z',
		last_reviewed_at: null,
		tests: []
	};
}

const words = [
	entry('turn in', 'due', 'go to bed'),
	entry('exhausted', 'learning', 'very tired'),
	entry('Échelon', 'learned'),
	entry('awkward', 'learning'),
	entry('2-for-1', 'learning')
];

describe('lexicon list helpers', () => {
	it('groups A–Z like a dictionary, ignoring case and accents', () => {
		const groups = byLetter(words);
		expect(groups.map((g) => g.letter)).toEqual(['#', 'A', 'E', 'T']);
		expect(groups[2].entries.map((e) => e.word.headword)).toEqual(['Échelon', 'exhausted']);
	});

	it('filters by status and searches headwords and definitions', () => {
		expect(visible(words, 'due', '').map((e) => e.word.headword)).toEqual(['turn in']);
		expect(visible(words, 'all', 'TIRED').map((e) => e.word.headword)).toEqual(['exhausted']);
		expect(visible(words, 'all', 'eche')).toHaveLength(1);
		expect(visible(words, 'learned', 'bed')).toEqual([]);
	});

	it('says when a learning word comes back', () => {
		const now = new Date('2026-12-11T12:00:00');
		expect(statusText({ status: 'learning', due_at: '2026-12-12T12:00:00' }, now)).toBe('Back tomorrow');
		expect(statusText({ status: 'due', due_at: '2026-12-10T12:00:00' }, now)).toBe('Due now');
	});
});
