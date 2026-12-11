/** Quick mix: 8 random questions from every test, at one level or all of them. */
import type { Level } from '#lib/types/quiz.ts';

export const LEVELS: readonly Level[] = ['A1', 'A2', 'B1', 'B2', 'C1'];

/** A level from the URL, or null (every level) for anything else. */
export function mixLevel(value: string | null | undefined): Level | null {
	return LEVELS.find((l) => l === value) ?? null;
}

/** The page that runs a mix. */
export function mixHref(level: Level | null): string {
	return level ? `/mix?level=${level}` : '/mix';
}

/** The API call that starts (or resumes) a mix. */
export function mixStartUrl(level: Level | null): string {
	return level ? `/mix?level=${level}` : '/mix';
}
