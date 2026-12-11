/** Small pure helpers for the Lexicon list: status words, search, filters and A–Z groups. */
import { copy } from '#lib/copy/en.ts';
import { relativeDay } from '#lib/time.ts';
import type { Entry, EntryStatus } from '#lib/types/lexicon.ts';

export type Filter = 'all' | EntryStatus;

export function statusTone(status: EntryStatus): 'ion' | 'neutral' | 'signal' {
	return status === 'due' ? 'ion' : status === 'learned' ? 'signal' : 'neutral';
}

export function statusText(entry: Pick<Entry, 'status' | 'due_at'>, now: Date = new Date()): string {
	if (entry.status === 'due') return copy.lexicon.status.due;
	if (entry.status === 'learned') return copy.lexicon.status.learned;
	return copy.lexicon.status.learning(relativeDay(entry.due_at, now));
}

/** Search by headword first, then by definition; case and accents do not matter. */
export function matches(entry: Entry, query: string): boolean {
	const q = fold(query.trim());
	if (!q) return true;
	return fold(entry.word.headword).includes(q) || fold(entry.word.definition).includes(q);
}

export function visible(entries: Entry[], filter: Filter, query: string): Entry[] {
	return entries.filter((e) => (filter === 'all' || e.status === filter) && matches(e, query));
}

/** Dictionary order, grouped by first letter ("#" for anything that is not a letter). */
export function byLetter(entries: Entry[]): { letter: string; entries: Entry[] }[] {
	const sorted = [...entries].sort((a, b) =>
		a.word.headword.localeCompare(b.word.headword, 'en', { sensitivity: 'base' })
	);
	const groups: { letter: string; entries: Entry[] }[] = [];
	for (const entry of sorted) {
		const first = fold(entry.word.headword).charAt(0).toUpperCase();
		const letter = /[A-Z]/.test(first) ? first : '#';
		const last = groups.at(-1);
		if (last?.letter === letter) last.entries.push(entry);
		else groups.push({ letter, entries: [entry] });
	}
	return groups;
}

function fold(s: string): string {
	return s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
}
