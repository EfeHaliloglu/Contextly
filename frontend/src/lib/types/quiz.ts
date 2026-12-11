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
	/** Placement only: the question this answer chose (null after the last one). */
	next_question?: Question | null;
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

export type Answered = {
	question_id: number;
	option_id: number;
	is_correct: boolean;
	correct_option_id: number;
};

export type AttemptTest = { slug: string; title: string; level: Level };

export type Attempt = {
	id: string;
	kind: 'normal' | 'placement' | 'review' | 'mix';
	status: 'in_progress' | 'finished';
	test: AttemptTest | null;
	/** A mix: the level it draws from (null: every level). */
	level: Level | null;
	/** A mix of one question type (null: every type). */
	question_kind: QuestionKind | null;
	started_at: string;
	/** Placement adds questions one by one, so this can be more than questions.length. */
	total: number;
	questions: Question[];
	answers: Answered[];
};

export type Summary = {
	attempt_id: string;
	kind: Attempt['kind'];
	test: AttemptTest | null;
	/** A mix: the level it drew from (null: every level). */
	level: Level | null;
	/** A mix of one question type (null: every type). */
	question_kind: QuestionKind | null;
	score: number;
	total: number;
	best_before: number | null;
	questions: {
		question_id: number;
		kind: QuestionKind;
		is_correct: boolean;
		chosen_text: string;
		correct_text: string;
	}[];
	added_words: WordCard[];
	reviewed: ReviewedWord[];
	placement: Placement | null;
	finished_at: string;
};

export type Placement = { level: Level; steps: { level: Level; is_correct: boolean }[] };

export type ReviewedWord = {
	word_id: number;
	headword: string;
	is_correct: boolean;
	interval_days: number;
	due_at: string;
};
