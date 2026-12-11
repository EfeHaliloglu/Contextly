import type { WordCard } from '#lib/types/quiz.ts';

export type EntryStatus = 'due' | 'learning' | 'learned';

export type Entry = {
	word: WordCard;
	source: 'mistake' | 'manual';
	status: EntryStatus;
	/** 0..1: how far the review gap has grown (30 days = 1). */
	mastery: number;
	ease: number;
	interval_days: number;
	reps: number;
	lapses: number;
	due_at: string;
	added_at: string;
	last_reviewed_at: string | null;
	/** Slugs of the tests that teach this word. */
	tests: string[];
};

export type Lexicon = {
	entries: Entry[];
	counts: { total: number; due: number; learning: number; learned: number };
	next_due_at: string | null;
	tests: Record<string, string>;
};
