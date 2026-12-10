<!--
	Feedback after an answer, always in the same order (Milestones.md §2.1):
	1 verdict · 2 why your choice does not fit · 3 the answer and why
	4 example · 5 other options (collapsed) · 6 word card(s) · next.
-->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import CaretDown from 'phosphor-svelte/lib/CaretDown';
	import CheckCircle from 'phosphor-svelte/lib/CheckCircle';
	import XCircle from 'phosphor-svelte/lib/XCircle';
	import { fly } from 'svelte/transition';
	import { copy } from '#lib/copy/en.ts';
	import { dur } from '#lib/motion/motion.ts';
	import type { Feedback, WordCard as Word } from '#lib/types/quiz.ts';
	import Button from './Button.svelte';
	import WordCard from './WordCard.svelte';

	let {
		feedback,
		chosenText,
		last = false,
		nextLabel,
		onnext,
		onadd
	}: {
		feedback: Feedback;
		chosenText: string;
		last?: boolean;
		/** Overrides "Next question" / "See results". */
		nextLabel?: string;
		onnext?: () => void;
		onadd?: (word: Word) => void;
	} = $props();

	const example = $derived(feedback.words[0]?.example);
	const step = (i: number) => ({ y: 10, duration: dur(260), delay: dur(60 * i) });
</script>

<section
	class="panel"
	class:good={feedback.is_correct}
	class:bad={!feedback.is_correct}
	aria-labelledby="fb-{feedback.question_id}"
	in:fly={{ y: 40, duration: dur(320) }}
>
	<!-- The page moves focus here after an answer, so screen readers start reading at the verdict. -->
	<h2 id="fb-{feedback.question_id}" class="verdict" tabindex="-1" in:fly={step(0)}>
		{#if feedback.is_correct}
			<CheckCircle weight="fill" aria-hidden="true" />{copy.feedback.correct}
		{:else}
			<XCircle weight="fill" aria-hidden="true" />{copy.feedback.wrong}
		{/if}
	</h2>

	{#if !feedback.is_correct && feedback.chosen_why_wrong}
		<div class="block" in:fly={step(1)}>
			<p class="lead">{copy.feedback.youChose(chosenText)}</p>
			<p>{feedback.chosen_why_wrong}</p>
		</div>
	{/if}

	<div class="block answer" in:fly={step(2)}>
		<p class="lead">{copy.feedback.answerIs(feedback.correct_text)}</p>
		<p>{feedback.explanation}</p>
	</div>

	{#if example}
		<p class="example" in:fly={step(3)}>
			<span class="mono">{copy.feedback.example}</span>
			{example}
		</p>
	{/if}

	{#if feedback.others.length}
		<details in:fly={step(4)}>
			<summary>
				<span>{copy.feedback.others}</span>
				<CaretDown aria-hidden="true" />
			</summary>
			<ul>
				{#each feedback.others as other (other.option_id)}
					<li><strong>“{other.text}”</strong> {other.why_wrong}</li>
				{/each}
			</ul>
		</details>
	{/if}

	{#if feedback.words.length}
		<div class="words" in:fly={step(5)}>
			{#each feedback.words as word (word.id)}
				<WordCard {word} {onadd} compact />
			{/each}
		</div>
	{/if}

	{#if onnext}
		<div class="next" in:fly={step(6)}>
			<Button size="lg" onclick={onnext}>
				{nextLabel ?? (last ? copy.feedback.finish : copy.feedback.next)}
				<ArrowRight weight="bold" aria-hidden="true" />
			</Button>
			{#if !nextLabel}<span class="mono hint" aria-hidden="true">{copy.feedback.enterHint} ↵</span>{/if}
		</div>
	{/if}
</section>

<style>
	.panel {
		--accent: var(--pulse);
		display: grid;
		gap: var(--sp-4);
		padding: var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--line));
		background:
			linear-gradient(to bottom, color-mix(in srgb, var(--accent) 10%, transparent), transparent 140px),
			var(--panel-glass-strong);
		backdrop-filter: blur(24px) saturate(140%);
		box-shadow: var(--shadow-panel);
	}
	.bad {
		--accent: var(--flare);
	}
	.verdict:focus {
		outline: none;
	}
	.verdict {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		font-size: var(--fs-xl);
		color: var(--accent);
	}
	.block {
		display: grid;
		gap: var(--sp-1);
		max-width: var(--measure);
	}
	.lead {
		font-weight: 700;
	}
	.answer {
		padding-left: var(--sp-4);
		border-left: 2px solid var(--pulse);
	}
	.example {
		font-style: italic;
		color: var(--text-muted);
	}
	.example .mono {
		font-style: normal;
		color: var(--ion);
		margin-right: var(--sp-2);
	}
	details {
		border-top: 1px solid var(--line);
		padding-top: var(--sp-3);
	}
	summary {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-2);
		min-height: 40px;
		cursor: pointer;
		list-style: none;
		color: var(--text-muted);
		font-weight: 700;
		font-size: var(--fs-sm);
	}
	summary::-webkit-details-marker {
		display: none;
	}
	summary :global(svg) {
		transition: transform var(--dur) var(--ease-out);
	}
	details[open] summary :global(svg) {
		transform: rotate(180deg);
	}
	ul {
		display: grid;
		gap: var(--sp-2);
		margin: var(--sp-2) 0 0;
		padding: 0;
		list-style: none;
		font-size: var(--fs-sm);
		color: var(--text-muted);
	}
	li strong {
		color: var(--text);
		margin-right: var(--sp-1);
	}
	.words {
		display: grid;
		gap: var(--sp-3);
		grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
	}
	.next {
		display: flex;
		align-items: center;
		gap: var(--sp-3);
	}
	.hint {
		color: var(--text-muted);
	}
</style>
