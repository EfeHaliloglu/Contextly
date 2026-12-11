import type { Level, QuestionKind, TestSummary } from '#lib/types/quiz.ts';

export type Stats = {
	level: Level | null;
	daily_goal: number;
	today: number;
	streak: number;
	best_streak: number;
	/** The last 84 days, oldest first, in the learner's time zone. */
	heatmap: { date: string; count: number }[];
	skills: { kind: QuestionKind; answered: number; correct: number }[];
	due_words: number;
	weakest_kind: QuestionKind | null;
	next_test: TestSummary | null;
};

export type DeviceSession = {
	id: string;
	started_at: string;
	last_active_at: string;
	expires_at: string;
	user_agent: string | null;
	current: boolean;
};
