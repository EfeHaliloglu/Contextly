<!--
	The question, laid out like a dictionary entry from the future:
	mono label row · scene (italic) · dialogue · prompt with a scanning blank.
	After the answer: the correct words decode into the blank, then the taught
	words light up (Context Lens) and can be opened as word cards.
-->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import { copy } from '#lib/copy/en.ts';
	import { DURATION, decode, reduced } from '#lib/motion/motion.ts';
	import type { LensSpan, Level, Question } from '#lib/types/quiz.ts';

	let {
		question,
		level,
		index,
		total,
		answer = null,
		solved = null,
		lens = [],
		onword,
		actions
	}: {
		question: Question;
		/** Null hides it (placement: the level would give the walk away). */
		level: Level | null;
		index: number;
		total: number;
		/** The correct text, once the learner has answered. */
		answer?: { text: string; correct: boolean } | null;
		solved?: { context: string[]; prompt: string | null } | null;
		lens?: LensSpan[];
		onword?: (wordId: number) => void;
		actions?: Snippet;
	} = $props();

	const BLANK = '___';
	let settled = $state(false);

	$effect(() => {
		settled = false;
		if (!answer) return;
		const timer = setTimeout(() => (settled = true), reduced() ? 0 : DURATION.decode + 80);
		return () => clearTimeout(timer);
	});

	type Piece = { text: string; word?: number };

	function lensPieces(text: string, segment: 'context' | 'prompt', i: number): Piece[] {
		const spans = lens
			.filter((s) => s.segment === segment && s.index === i)
			.sort((a, b) => a.start - b.start);
		const out: Piece[] = [];
		let at = 0;
		for (const s of spans) {
			if (s.start > at) out.push({ text: text.slice(at, s.start) });
			out.push({ text: text.slice(s.start, s.end), word: s.word_id });
			at = s.end;
		}
		if (at < text.length) out.push({ text: text.slice(at) });
		return out;
	}

	const showSolved = $derived(answer !== null && settled && solved !== null);
</script>

{#snippet withBlank(text: string)}
	{@const parts = text.split(BLANK)}
	{#each parts as part, i (i)}
		{part}{#if i < parts.length - 1}
			{#if answer}
				<span class="filled" class:good={answer.correct} class:bad={!answer.correct} use:decode={answer.text}
				></span>
			{:else}
				<span class="blank" role="img" aria-label={copy.question.blank}></span>
			{/if}
		{/if}
	{/each}
{/snippet}

{#snippet solvedText(text: string, segment: 'context' | 'prompt', i: number)}
	{#each lensPieces(text, segment, i) as piece, j (j)}
		{#if piece.word !== undefined}
			<button type="button" class="lens" onclick={() => onword?.(piece.word!)}>{piece.text}</button>
		{:else}{piece.text}{/if}
	{/each}
{/snippet}

<article class="card" aria-labelledby="q-{question.id}-label">
	<header>
		<p id="q-{question.id}-label" class="mono label">
			{copy.question.label(copy.kinds[question.kind], level, index + 1, total)}
		</p>
		{#if actions}<div class="actions">{@render actions()}</div>{/if}
	</header>

	{#if question.scene}
		<p class="scene">{question.scene}</p>
	{/if}

	{#if question.context.length}
		<div class="dialogue">
			{#each question.context as line, i (i)}
				<p class="line">
					{#if line.speaker}<span class="speaker mono">{line.speaker}</span>{/if}
					<span class="said">
						{#if showSolved && solved}
							{@render solvedText(solved.context[i], 'context', i)}
						{:else}
							{@render withBlank(line.line)}
						{/if}
					</span>
				</p>
			{/each}
		</div>
	{/if}

	{#if question.prompt}
		<p class="prompt">
			{#if showSolved && solved?.prompt}
				{@render solvedText(solved.prompt, 'prompt', 0)}
			{:else}
				{@render withBlank(question.prompt)}
			{/if}
		</p>
	{/if}
</article>

<style>
	.card {
		position: relative;
		display: grid;
		gap: var(--sp-4);
		padding: var(--sp-5) var(--sp-5) var(--sp-6);
		border-radius: var(--radius-lg);
		border: 1px solid var(--line);
		background:
			/* faint scan grid: the notebook lines, reimagined */
			repeating-linear-gradient(
				to bottom,
				transparent 0 27px,
				color-mix(in srgb, var(--ion) 7%, transparent) 27px 28px
			),
			var(--panel-glass);
		backdrop-filter: blur(22px) saturate(140%);
		box-shadow: var(--shadow-panel);
		overflow: hidden;
	}
	/* margin line on the left, in ion light */
	.card::before {
		content: '';
		position: absolute;
		left: 0;
		top: var(--sp-5);
		bottom: var(--sp-5);
		width: 2px;
		border-radius: 2px;
		background: linear-gradient(to bottom, var(--ion), transparent);
		opacity: 0.8;
	}
	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
	}
	.label {
		color: var(--ion);
	}
	.actions {
		display: flex;
		gap: var(--sp-2);
	}
	.scene {
		font-style: italic;
		color: var(--text-muted);
		max-width: var(--measure);
	}
	.dialogue {
		display: grid;
		gap: var(--sp-3);
	}
	.line {
		display: grid;
		grid-template-columns: minmax(64px, auto) 1fr;
		gap: var(--sp-3);
		align-items: baseline;
		font-size: var(--fs-lg);
		line-height: 1.45;
		max-width: var(--measure);
	}
	.line:not(:has(.speaker)) {
		grid-template-columns: 1fr;
	}
	.speaker {
		color: var(--text-muted);
		font-size: 0.75rem;
	}
	.prompt {
		font-size: var(--fs-xl);
		line-height: 1.35;
		max-width: var(--measure);
		font-weight: 500;
	}

	/* The blank: an empty slot with a light scanning across it. */
	.blank {
		position: relative;
		display: inline-block;
		width: 5.5em;
		height: 1.1em;
		vertical-align: -0.15em;
		margin: 0 0.15em;
		border-bottom: 2px solid var(--ion);
		background: linear-gradient(to top, var(--ion-soft), transparent 70%);
		overflow: hidden;
	}
	.blank::after {
		content: '';
		position: absolute;
		top: 0;
		bottom: 0;
		width: 30%;
		background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--ion) 55%, transparent), transparent);
		animation: scan 2.4s var(--ease-in-out) infinite;
	}
	.filled {
		display: inline-block;
		padding: 0 0.2em;
		margin: 0 0.1em;
		border-bottom: 2px solid var(--pulse);
		color: var(--text);
		font-family: var(--font-mono);
		font-size: 0.92em;
		letter-spacing: 0.02em;
		background: var(--pulse-soft);
		border-radius: 4px 4px 0 0;
	}
	.filled.bad {
		border-bottom-color: var(--signal-ink);
		background: var(--signal-soft);
	}

	/* Context Lens: taught words glow and open their word card. */
	.lens {
		padding: 0 0.15em;
		border: 0;
		border-radius: 4px;
		background: var(--signal-soft);
		color: inherit;
		font: inherit;
		box-shadow: inset 0 -2px 0 var(--signal-ink);
		animation: lens-in 600ms var(--ease-out);
		cursor: pointer;
	}
	.lens:hover {
		background: var(--signal);
		color: #0b1220;
		box-shadow: var(--glow-signal);
	}

	@keyframes scan {
		from {
			left: -30%;
		}
		to {
			left: 100%;
		}
	}
	@keyframes lens-in {
		from {
			background: transparent;
			box-shadow: inset 0 0 0 var(--signal-ink);
		}
	}
	@media (max-width: 560px) {
		.line {
			grid-template-columns: 1fr;
			gap: 2px;
			font-size: var(--fs-md);
		}
		.prompt {
			font-size: var(--fs-lg);
		}
	}
</style>
