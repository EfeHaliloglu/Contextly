<!--
	Runs an attempt (a test, a review or the placement). One question at a time:
	choose (click, 1–5 or A–E) → the answer decodes into the blank → feedback in the
	§2.1 order → Enter for the next question. Progress lives on the server, so leaving
	(Esc) loses nothing; coming back resumes at the first unanswered question.
-->
<script lang="ts">
	import Keyboard from 'phosphor-svelte/lib/Keyboard';
	import SpeakerHigh from 'phosphor-svelte/lib/SpeakerHigh';
	import SpeakerSimpleLow from 'phosphor-svelte/lib/SpeakerSimpleLow';
	import X from 'phosphor-svelte/lib/X';
	import { onDestroy, tick, untrack } from 'svelte';
	import type { Snippet } from 'svelte';
	import { goto } from '$app/navigation';
	import { ApiError, api } from '#lib/api/client.ts';
	import Button from '#lib/components/Button.svelte';
	import Dialog from '#lib/components/Dialog.svelte';
	import EnergyCells from '#lib/components/EnergyCells.svelte';
	import FeedbackPanel from '#lib/components/FeedbackPanel.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import OptionRow from '#lib/components/OptionRow.svelte';
	import QuestionCard from '#lib/components/QuestionCard.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import WordCard from '#lib/components/WordCard.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { reduced } from '#lib/motion/motion.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import { play } from '#lib/sound.ts';
	import { canSpeak, speakLines, stopSpeaking } from '#lib/speech.ts';
	import type {
		Attempt,
		CellState,
		Feedback,
		OptionState,
		WordCard as Word
	} from '#lib/types/quiz.ts';

	const LETTERS = ['A', 'B', 'C', 'D', 'E'];

	let {
		startUrl,
		exitHref,
		label,
		title = copy.tests.title,
		empty
	}: {
		/** The tab title until the attempt says which test it is. */
		title?: string;
		/** POST here to start (or resume) the attempt. */
		startUrl: string;
		/** Where "Leave" goes. */
		exitHref: string;
		/** Shown above the progress cells when the attempt has no test (a review). */
		label?: string;
		/** Shown instead of the runner when the server says there is nothing to do (409). */
		empty?: Snippet<[string]>;
	} = $props();

	let attempt = $state<Attempt | null>(null);
	let loadError = $state<string | null>(null);
	let emptyMessage = $state<string | null>(null);
	let index = $state(0);
	let chosen = $state<number | null>(null);
	let feedback = $state<Feedback | null>(null);
	/** Said by screen readers after each answer (focus also moves to the verdict). */
	let announcement = $state('');
	let pending = $state(false);
	let finishing = $state(false);
	let results = $state<Record<number, boolean>>({});
	let shownAt = 0;

	let exitOpen = $state(false);
	let keysOpen = $state(false);
	let openWord = $state<Word | null>(null);
	let wordOpen = $state(false);
	let stage: HTMLElement | undefined = $state();
	let feedbackHost: HTMLElement | undefined = $state();

	const question = $derived(attempt?.questions[index] ?? null);
	// Placement asks one question at a time, so the total can be ahead of the questions.
	const total = $derived(Math.max(attempt?.total ?? 0, attempt?.questions.length ?? 0));
	const last = $derived(index === total - 1);
	const cells = $derived<CellState[]>(
		Array.from({ length: total }, (_, i) => {
			const q = attempt?.questions[i];
			if (q && q.id in results) return results[q.id] ? 'correct' : 'wrong';
			return i === index ? 'current' : 'empty';
		})
	);

	async function load(url: string) {
		try {
			const a = await api.post<Attempt>(url);
			results = Object.fromEntries(a.answers.map((x) => [x.question_id, x.is_correct]));
			const firstOpen = a.questions.findIndex((q) => !(q.id in results));
			attempt = a;
			if (firstOpen === -1) {
				await finish();
				return;
			}
			index = firstOpen;
			shownAt = performance.now();
		} catch (error) {
			if (error instanceof ApiError && error.status === 409 && empty) {
				emptyMessage = error.message;
			} else {
				loadError =
					error instanceof ApiError && error.status === 404
						? copy.run.notFound
						: (error as Error).message;
			}
		}
	}

	$effect(() => {
		const url = startUrl;
		untrack(() => {
			attempt = null;
			loadError = emptyMessage = null;
			void load(url);
		});
	});

	onDestroy(stopSpeaking);

	function optionState(id: number): OptionState {
		if (!feedback) return chosen === id ? 'selected' : 'idle';
		if (id === feedback.correct_option_id) return 'correct';
		if (id === feedback.chosen_option_id) return 'wrong';
		return 'dimmed';
	}

	async function choose(optionId: number) {
		if (!attempt || !question || feedback || pending) return;
		chosen = optionId;
		pending = true;
		const sound = session.user?.sound_enabled ?? false;
		play('select', sound);
		try {
			const result = await api.post<Feedback>(`/attempts/${attempt.id}/answers`, {
				question_id: question.id,
				option_id: optionId,
				time_ms: Math.round(performance.now() - shownAt)
			});
			feedback = result;
			results = { ...results, [question.id]: result.is_correct };
			play(result.is_correct ? 'correct' : 'wrong', sound);
			announcement = copy.run.announce(
				result.is_correct,
				result.correct_text,
				result.progress?.correct ?? Object.values(results).filter(Boolean).length,
				result.progress?.answered ?? Object.keys(results).length
			);
			if (attempt && (result.next_question || result.progress)) {
				attempt = {
					...attempt,
					total: result.progress?.total ?? attempt.total,
					questions: result.next_question
						? [...attempt.questions, result.next_question]
						: attempt.questions
				};
			}
			await tick();
			feedbackHost?.querySelector<HTMLElement>('h2')?.focus({ preventScroll: true });
			feedbackHost?.scrollIntoView({
				behavior: reduced() ? 'auto' : 'smooth',
				block: 'nearest'
			});
		} catch (error) {
			chosen = null;
			if (error instanceof ApiError && error.code === 'already_answered') {
				attempt = null;
				await load(startUrl); // another tab answered it: catch up
			} else {
				toasts.push((error as Error).message, 'error');
			}
		} finally {
			pending = false;
		}
	}

	async function next() {
		if (!feedback || finishing) return;
		stopSpeaking();
		if (last || Object.keys(results).length === total) {
			await finish();
			return;
		}
		// The next question nobody has answered yet (normally index + 1).
		const order = attempt!.questions;
		let i = index + 1;
		while (i < order.length && order[i].id in results) i++;
		if (i >= order.length) i = order.findIndex((q) => !(q.id in results));
		index = i;
		feedback = null;
		announcement = '';
		chosen = null;
		shownAt = performance.now();
		await tick();
		stage?.focus({ preventScroll: true });
		window.scrollTo({ top: 0, behavior: reduced() ? 'auto' : 'smooth' });
	}

	async function finish() {
		if (!attempt) return;
		finishing = true;
		try {
			await api.post(`/attempts/${attempt.id}/finish`);
			await goto(`/results/${attempt.id}`, { replace: true });
		} catch (error) {
			finishing = false;
			toasts.push((error as Error).message, 'error');
		}
	}

	function listen(rate: 0.8 | 1) {
		if (!question) return;
		const solved = feedback?.solved;
		const lines = solved
			? [...solved.context, solved.prompt ?? '']
			: [...question.context.map((l) => l.line), question.prompt ?? ''];
		speakLines(lines, rate);
	}

	function leave() {
		exitOpen = false;
		stopSpeaking();
		void goto(exitHref);
	}

	function onKey(event: KeyboardEvent) {
		if (event.ctrlKey || event.metaKey || event.altKey) return;
		if (document.querySelector('dialog[open]')) return; // dialogs handle their own keys
		const target = event.target as HTMLElement;
		if (target.closest('input, textarea, select, [contenteditable="true"]')) return;
		const onControl = target.closest('button, a, summary') !== null;

		if (event.key === 'Escape') {
			event.preventDefault();
			exitOpen = true;
		} else if (event.key === '?') {
			event.preventDefault();
			keysOpen = true;
		} else if (event.key === 'Enter' && feedback && !onControl) {
			event.preventDefault();
			void next();
		} else if (event.key.toLowerCase() === 'l' && canSpeak()) {
			listen(1);
		} else if (!feedback && question) {
			const key = event.key.toUpperCase();
			const i = /^[1-5]$/.test(key) ? Number(key) - 1 : LETTERS.indexOf(key);
			const option = i >= 0 ? question.options[i] : undefined;
			if (option) {
				event.preventDefault();
				void choose(option.id);
			}
		}
	}

	async function addWord(word: Word) {
		try {
			await api.post('/notebook', { word_id: word.id });
			const mark = (w: Word) => (w.id === word.id ? { ...w, in_lexicon: true } : w);
			if (feedback) feedback = { ...feedback, words: feedback.words.map(mark) };
			if (openWord) openWord = mark(openWord);
			toasts.push(copy.word.addedToast(word.headword), 'success');
		} catch (error) {
			toasts.push((error as Error).message, 'error');
		}
	}

	function openWordCard(wordId: number) {
		openWord = feedback?.words.find((w) => w.id === wordId) ?? null;
		wordOpen = openWord !== null;
	}
</script>

<svelte:window onkeydown={onKey} />
<svelte:head>
	<title>{attempt?.test?.title ?? title} · {copy.app.name}</title>
</svelte:head>

<div class="run">
	<header class="bar">
		<Button variant="ghost" size="sm" onclick={() => (exitOpen = true)} aria-keyshortcuts="Escape">
			{#snippet icon()}<X weight="bold" />{/snippet}
			{copy.run.exit}
		</Button>
		<div class="title">
			{#if attempt?.test}
				<p class="mono">{attempt.test.title} · {attempt.test.level}</p>
			{:else if label}
				<p class="mono">{label}</p>
			{/if}
			<EnergyCells {cells} />
		</div>
		<Button
			variant="ghost"
			size="sm"
			onclick={() => (keysOpen = true)}
			aria-keyshortcuts="Shift+?"
		>
			{#snippet icon()}<Keyboard weight="duotone" />{/snippet}
			<span class="wide">{copy.run.shortcutsButton}</span>
		</Button>
	</header>

	<main id="main">
		<p class="visually-hidden" role="status" data-testid="announcer">{announcement}</p>
		{#if emptyMessage !== null && empty}
			{@render empty(emptyMessage)}
		{:else if loadError}
			<GlassPanel>
				<p role="alert">{loadError}</p>
				<p class="back"><a href={exitHref}>{copy.common.back}</a></p>
			</GlassPanel>
		{:else if !attempt || !question || finishing}
			<GlassPanel aria-busy="true">
				<p class="visually-hidden" role="status">
					{finishing ? copy.run.finishing : copy.run.loading}
				</p>
				<div class="skeleton">
					<Skeleton width="30%" />
					<Skeleton height="28px" />
					<Skeleton width="70%" height="28px" />
				</div>
			</GlassPanel>
		{:else}
			<section class="stage" bind:this={stage} tabindex="-1" aria-label={copy.question.progress(index + 1, total)}>
				{#key question.id}
					<QuestionCard
						{question}
						level={attempt.test?.level ?? null}
						{index}
						{total}
						answer={feedback ? { text: feedback.correct_text, correct: feedback.is_correct } : null}
						solved={feedback?.solved ?? null}
						lens={feedback?.lens ?? []}
						onword={openWordCard}
					>
						{#snippet actions()}
							{#if canSpeak()}
								<button type="button" class="icon-btn" aria-label={copy.run.listen} aria-keyshortcuts="L" onclick={() => listen(1)}>
									<SpeakerHigh weight="duotone" aria-hidden="true" />
								</button>
								<button type="button" class="icon-btn" aria-label={copy.run.listenSlow} onclick={() => listen(0.8)}>
									<SpeakerSimpleLow weight="duotone" aria-hidden="true" />
								</button>
							{/if}
						{/snippet}
					</QuestionCard>

					<div class="options" role="group" aria-label={copy.question.options}>
						{#each question.options as option, i (option.id)}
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
				{#if pending}<p class="visually-hidden" role="status">{copy.run.answering}</p>{/if}
			</section>

			{#if feedback}
				<div class="sheet" bind:this={feedbackHost}>
					<span class="handle" aria-hidden="true"></span>
					<FeedbackPanel
						{feedback}
						chosenText={question.options.find((o) => o.id === feedback?.chosen_option_id)?.text ?? ''}
						{last}
						onnext={next}
						onadd={addWord}
					/>
				</div>
			{/if}
		{/if}
	</main>
</div>

<Dialog bind:open={exitOpen} title={copy.run.exitTitle}>
	<p>{copy.run.exitBody}</p>
	{#snippet actions()}
		<Button variant="ghost" onclick={() => (exitOpen = false)}>{copy.run.stay}</Button>
		<Button onclick={leave}>{copy.run.leave}</Button>
	{/snippet}
</Dialog>

<Dialog bind:open={keysOpen} title={copy.run.shortcuts}>
	<dl class="keys">
		{#each copy.run.keys as [key, what] (key)}
			<dt><kbd class="mono">{key}</kbd></dt>
			<dd>{what}</dd>
		{/each}
	</dl>
</Dialog>

<Dialog bind:open={wordOpen} title={copy.run.wordTitle}>
	{#if openWord}<WordCard word={openWord} onadd={addWord} />{/if}
</Dialog>

<style>
	.run {
		--width: 820px;
		display: grid;
		grid-template-rows: auto 1fr;
		min-height: 100dvh;
	}
	.bar {
		position: sticky;
		top: 0;
		z-index: var(--z-nav);
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-3) clamp(var(--sp-3), 4vw, var(--sp-6));
		border-bottom: 1px solid var(--line);
		background: color-mix(in srgb, var(--void) 70%, transparent);
		backdrop-filter: blur(18px);
	}
	.title {
		display: grid;
		gap: var(--sp-2);
		max-width: 520px;
		width: 100%;
		justify-self: center;
	}
	.title p {
		color: var(--text-muted);
		font-size: 0.7rem;
		text-align: center;
	}
	main {
		width: min(var(--width), 100%);
		margin: 0 auto;
		padding: var(--sp-6) var(--sp-4) var(--sp-8);
		display: grid;
		align-content: start;
		gap: var(--sp-5);
	}
	.stage {
		display: grid;
		gap: var(--sp-4);
	}
	.stage:focus {
		outline: none;
	}
	.options {
		display: grid;
		gap: var(--sp-2);
	}
	.icon-btn {
		display: grid;
		place-items: center;
		width: 36px;
		height: 36px;
		border-radius: 50%;
		border: 1px solid color-mix(in srgb, var(--ipa) 45%, transparent);
		background: transparent;
		color: var(--ipa);
		font-size: 1.1rem;
	}
	.icon-btn:hover {
		background: color-mix(in srgb, var(--ipa) 14%, transparent);
	}
	.handle {
		display: none;
	}
	.skeleton {
		display: grid;
		gap: var(--sp-4);
	}
	.back {
		margin-top: var(--sp-3);
	}
	.keys {
		display: grid;
		grid-template-columns: auto 1fr;
		gap: var(--sp-3) var(--sp-4);
		margin: 0;
		align-items: center;
	}
	.keys dd {
		margin: 0;
		color: var(--text);
	}
	kbd {
		display: inline-block;
		padding: 2px 8px;
		border-radius: 5px;
		border: 1px solid var(--line-strong);
		background: var(--panel);
		color: var(--text);
		font-size: 0.72rem;
		white-space: nowrap;
	}

	/* Phones: options sit low (thumb zone); feedback is a sheet from the bottom. */
	@media (max-width: 720px) {
		/* icon only on phones, but the name stays for screen readers */
		.wide {
			position: absolute;
			width: 1px;
			height: 1px;
			overflow: hidden;
			clip: rect(0 0 0 0);
			white-space: nowrap;
		}
		.bar {
			gap: var(--sp-2);
		}
		main {
			padding: var(--sp-4) var(--sp-3) var(--sp-6);
			min-height: calc(100dvh - 64px);
		}
		.stage {
			min-height: calc(100dvh - 64px - var(--sp-4) * 2);
			grid-template-rows: auto 1fr;
		}
		.options {
			align-self: end;
		}
		.sheet {
			position: fixed;
			left: 0;
			right: 0;
			bottom: 0;
			z-index: var(--z-overlay);
			max-height: 72dvh;
			overflow-y: auto;
			overscroll-behavior: contain;
			padding: var(--sp-3) var(--sp-2) calc(var(--sp-2) + env(safe-area-inset-bottom));
			border-radius: var(--radius-lg) var(--radius-lg) 0 0;
			background: var(--panel-glass-strong);
			backdrop-filter: blur(24px);
			box-shadow: 0 -24px 48px -12px rgb(0 0 0 / 0.5);
			animation: sheet-up var(--dur-page) var(--ease-out);
		}
		.handle {
			display: block;
			width: 40px;
			height: 4px;
			margin: 0 auto var(--sp-3);
			border-radius: 2px;
			background: var(--line-strong);
		}
	}
	@keyframes sheet-up {
		from {
			transform: translateY(100%);
		}
	}
</style>
