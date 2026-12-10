<!-- A real question from the bank, no account: /demo/question and /demo/answer. -->
<script lang="ts">
	import { onMount, tick } from 'svelte';
	import { api } from '#lib/api/client.ts';
	import Button from '#lib/components/Button.svelte';
	import FeedbackPanel from '#lib/components/FeedbackPanel.svelte';
	import OptionRow from '#lib/components/OptionRow.svelte';
	import QuestionCard from '#lib/components/QuestionCard.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import type { Feedback, Level, OptionState, Question } from '#lib/types/quiz.ts';

	const LETTERS = ['A', 'B', 'C', 'D', 'E'];

	let demo = $state<{ question: Question; level: Level } | null>(null);
	let failed = $state(false);
	let chosen = $state<number | null>(null);
	let feedback = $state<Feedback | null>(null);
	let pending = $state(false);
	let host: HTMLElement | undefined = $state();

	async function load() {
		failed = false;
		feedback = null;
		chosen = null;
		try {
			// Avoid showing the same question twice in a row when there is a choice.
			const previous = demo?.question.id;
			let next = await api.get<{ question: Question; level: Level }>('/demo/question');
			if (next.question.id === previous) next = await api.get('/demo/question');
			demo = next;
		} catch {
			failed = true;
		}
	}

	onMount(load);

	function optionState(id: number): OptionState {
		if (!feedback) return chosen === id ? 'selected' : 'idle';
		if (id === feedback.correct_option_id) return 'correct';
		if (id === feedback.chosen_option_id) return 'wrong';
		return 'dimmed';
	}

	async function choose(optionId: number) {
		if (!demo || feedback || pending) return;
		chosen = optionId;
		pending = true;
		try {
			feedback = await api.post<Feedback>('/demo/answer', {
				question_id: demo.question.id,
				option_id: optionId
			});
			await tick();
			host?.querySelector<HTMLElement>('h2[tabindex="-1"]')?.focus({ preventScroll: true });
		} catch (error) {
			chosen = null;
			toasts.push((error as Error).message, 'error');
		} finally {
			pending = false;
		}
	}
</script>

<div class="demo" bind:this={host}>
	{#if failed}
		<p role="alert" class="muted">{copy.landing.demoError}</p>
	{:else if !demo}
		<div class="loading" aria-busy="true">
			<Skeleton width="30%" />
			<Skeleton height="26px" />
			<Skeleton width="70%" height="26px" />
			{#each [1, 2, 3, 4, 5] as i (i)}<Skeleton height="56px" radius="var(--radius)" />{/each}
		</div>
	{:else}
		{#key demo.question.id}
			<QuestionCard
				question={demo.question}
				level={demo.level}
				index={0}
				total={1}
				answer={feedback ? { text: feedback.correct_text, correct: feedback.is_correct } : null}
				solved={feedback?.solved ?? null}
				lens={feedback?.lens ?? []}
			/>
			<div class="options" role="group" aria-label={copy.question.options}>
				{#each demo.question.options as option, i (option.id)}
					<OptionRow
						letter={LETTERS[i]}
						text={option.text}
						state={optionState(option.id)}
						locked={feedback !== null || pending}
						onselect={() => choose(option.id)}
					/>
				{/each}
			</div>
		{/key}
		{#if feedback}
			<FeedbackPanel
				{feedback}
				chosenText={demo.question.options.find((o) => o.id === feedback?.chosen_option_id)?.text ?? ''}
				nextLabel={copy.landing.demoAnother}
				onnext={load}
			/>
			<p class="keep">
				{copy.landing.demoKeep}
				<Button href="/signup" size="sm" variant="secondary">{copy.landing.start}</Button>
			</p>
		{/if}
	{/if}
</div>

<style>
	.demo,
	.loading {
		display: grid;
		gap: var(--sp-4);
	}
	.loading {
		gap: var(--sp-3);
	}
	.options {
		display: grid;
		gap: var(--sp-2);
	}
	.keep {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--sp-3);
		color: var(--text-muted);
	}
</style>
