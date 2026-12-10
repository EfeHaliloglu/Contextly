/** Shapes returned by the API (backend/app/schemas/quiz.py). */

export type Level = 'A1' | 'A2' | 'B1' | 'B2' | 'C1';
export type QuestionKind = 'scene' | 'daily' | 'grammar' | 'vocab' | 'idiom' | 'error_hunt';

export type Line = { speaker?: string | null; line: string };
export type Option = { id: number; text: string };

export type Question = {
	id: number;
	kind: QuestionKind;
	scene: string | null;
	context: Line[];
	prompt: string | null;
	options: Option[];
};

export type WordCard = {
	id: number;
	slug: string;
	headword: string;
	pos: string;
	ipa: string;
	definition: string;
	example: string;
	level: Level;
	origin_note: string | null;
	in_lexicon: boolean;
};

export type LensSpan = {
	segment: 'context' | 'prompt';
	index: number;
	start: number;
	end: number;
	word_id: number;
};

export type Feedback = {
	question_id: number;
	is_correct: boolean;
	chosen_option_id: number;
	correct_option_id: number;
	correct_text: string;
	chosen_why_wrong: string | null;
	explanation: string;
	others: { option_id: number; text: string; why_wrong: string }[];
	words: WordCard[];
	solved: { context: string[]; prompt: string | null };
	lens: LensSpan[];
	progress?: { answered: number; correct: number; total: number } | null;
};

export type OptionState = 'idle' | 'selected' | 'correct' | 'wrong' | 'dimmed';
export type CellState = 'empty' | 'current' | 'correct' | 'wrong';

export type TestSummary = {
	slug: string;
	title: string;
	theme: string;
	level: Level;
	description: string | null;
	question_count: number;
	minutes: number;
	kinds: QuestionKind[];
	best_score: number | null;
	best_total: number | null;
	in_progress_attempt_id: string | null;
};
