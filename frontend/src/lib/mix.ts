/** Quick mix: 8 random questions from every test, at one level or all, of one type or all. */
import type { Level, QuestionKind } from '#lib/types/quiz.ts';

export const LEVELS: readonly Level[] = ['A1', 'A2', 'B1', 'B2', 'C1'];
export const KINDS: readonly QuestionKind[] = ['scene', 'daily', 'grammar', 'vocab', 'idiom', 'error_hunt'];

/** A level from the URL, or null (every level) for anything else. */
export function mixLevel(value: string | null | undefined): Level | null {
	return LEVELS.find((l) => l === value) ?? null;
}

/** A question type from the URL, or null (every type) for anything else. */
export function mixKind(value: string | null | undefined): QuestionKind | null {
	return KINDS.find((k) => k === value) ?? null;
}

/** The types a mix can have at a level: error hunts start at B1. */
export function kindsFor(level: Level | null): QuestionKind[] {
	const hunts = level === null || LEVELS.indexOf(level) >= LEVELS.indexOf('B1');
	return KINDS.filter((k) => k !== 'error_hunt' || hunts);
}

/** The query for a mix: the same for the page (/mix) and the API call (POST /mix). */
export function mixHref(level: Level | null, kind: QuestionKind | null = null): string {
	const query = new URLSearchParams();
	if (level) query.set('level', level);
	if (kind) query.set('kind', kind);
	const q = query.toString();
	return q ? `/mix?${q}` : '/mix';
}
