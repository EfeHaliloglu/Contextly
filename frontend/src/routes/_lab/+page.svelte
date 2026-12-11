<!--
	Design lab: every Signal component in every state, in both themes.
	Used by the e2e checks (axe, reduced motion, bundle budget). Not linked from the app.
-->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import Sparkle from 'phosphor-svelte/lib/Sparkle';
	import SpeakerHigh from 'phosphor-svelte/lib/SpeakerHigh';
	import AuroraField from '#lib/components/AuroraField.svelte';
	import Button from '#lib/components/Button.svelte';
	import Dialog from '#lib/components/Dialog.svelte';
	import EnergyCells from '#lib/components/EnergyCells.svelte';
	import FeedbackPanel from '#lib/components/FeedbackPanel.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import Heatmap from '#lib/components/Heatmap.svelte';
	import Input from '#lib/components/Input.svelte';
	import OptionRow from '#lib/components/OptionRow.svelte';
	import QuestionCard from '#lib/components/QuestionCard.svelte';
	import Segmented from '#lib/components/Segmented.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import MixPanel from '#lib/components/quiz/MixPanel.svelte';
	import PlacementResult from '#lib/components/quiz/PlacementResult.svelte';
	import SkillRadar from '#lib/components/SkillRadar.svelte';
	import StreakOrb from '#lib/components/StreakOrb.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import Tooltip from '#lib/components/Tooltip.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import WordCard from '#lib/components/WordCard.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { decode } from '#lib/motion/motion.ts';
	import { prefs, type MotionPref, type ThemePref } from '#lib/prefs/prefs.svelte.ts';
	import { play } from '#lib/sound.ts';
	import type { OptionState, WordCard as Word } from '#lib/types/quiz.ts';
	import * as sample from './sample.ts';

	const LETTERS = ['A', 'B', 'C', 'D', 'E'];
	const CORRECT_ID = 2;

	let chosen = $state<number | null>(null);
	let answered = $state(false);
	let dialogOpen = $state(false);
	let email = $state('');
	let password = $state('');
	let words = $state<Word[]>([sample.turnIn, sample.exhausted]);
	let headline = $state('Words make sense in context.');

	function optionState(id: number): OptionState {
		if (!answered) return chosen === id ? 'selected' : 'idle';
		if (id === CORRECT_ID) return 'correct';
		if (id === chosen) return 'wrong';
		return 'dimmed';
	}

	function addWord(word: Word) {
		words = words.map((w) => (w.id === word.id ? { ...w, in_lexicon: true } : w));
		toasts.push(`“${word.headword}” is in your Lexicon.`, 'success');
	}

	const states: OptionState[] = ['idle', 'selected', 'correct', 'wrong', 'dimmed'];

	// The Constellation (three.js) loads only when asked, so the lab's first load stays small.
	let stars = $state<Promise<typeof import('#lib/lexicon/Constellation.svelte')> | null>(null);
	let starPick = $state<string | null>(null);
	const starSample = sample.starWords(100);
</script>

<svelte:head>
	<title>Design lab · Contextly</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<AuroraField />

<main class="lab">
	<header class="top">
		<div>
			<p class="mono eyebrow">Signal · design lab</p>
			<h1><span class="visually-hidden">{headline}</span><span aria-hidden="true" use:decode={headline}></span></h1>
		</div>
		<div class="switches">
			<Segmented
				label={copy.prefs.theme}
				value={prefs.theme}
				onchange={(v: ThemePref) => prefs.setTheme(v)}
				options={[
					{ value: 'system', label: copy.prefs.system },
					{ value: 'dark', label: copy.prefs.dark },
					{ value: 'light', label: copy.prefs.light }
				]}
			/>
			<Segmented
				label={copy.prefs.motion}
				value={prefs.motion}
				onchange={(v: MotionPref) => prefs.setMotion(v)}
				options={[
					{ value: 'system', label: copy.prefs.system },
					{ value: 'reduced', label: copy.prefs.reduced },
					{ value: 'full', label: copy.prefs.full }
				]}
			/>
		</div>
	</header>

	<section aria-labelledby="s-type">
		<h2 id="s-type" class="mono section">Type & colour</h2>
		<GlassPanel>
			<div class="type">
				<p class="display">Context</p>
				<p class="body-sample">
					Atkinson Hyperlegible Next keeps every letter clear, even for tired eyes at night.
				</p>
				<p class="mono">Geist Mono · labels · 08/10</p>
				<p class="ipa big">/ˈkɒntekst/ · /ɪɡˈzɔːstɪd/ · /tɜːn ˈɪn/</p>
			</div>
			<ul class="swatches">
				{#each ['ion', 'signal-ink', 'pulse', 'flare', 'ipa'] as name (name)}
					<li>
						<span class="chip" style:background="var(--{name})"></span>
						<span class="mono">{name}</span>
					</li>
				{/each}
			</ul>
		</GlassPanel>
	</section>

	<section aria-labelledby="s-base">
		<h2 id="s-base" class="mono section">Base</h2>
		<div class="grid">
			<GlassPanel>
				<div class="stack">
					<div class="row">
						<Button>Start the test</Button>
						<Button variant="secondary">Try a question</Button>
						<Button variant="ghost">Skip</Button>
						<Button variant="danger">Delete account</Button>
					</div>
					<div class="row">
						<Button size="sm">Small</Button>
						<Button size="lg">
							Continue <ArrowRight weight="bold" aria-hidden="true" />
						</Button>
						<Button loading>Saving</Button>
						<Button disabled>Disabled</Button>
					</div>
					<div class="row">
						<Tag>A2</Tag>
						<Tag tone="ion">Scene</Tag>
						<Tag tone="signal">3 due</Tag>
						<Tag tone="pulse">Mastered</Tag>
						<Tag tone="flare">Missed</Tag>
					</div>
					<div class="row">
						<Tooltip text="Hear the word, said slowly.">
							{#snippet children(describedby)}
								<Button variant="secondary" size="sm" aria-describedby={describedby}>
									{#snippet icon()}<SpeakerHigh weight="duotone" />{/snippet}
									Listen
								</Button>
							{/snippet}
						</Tooltip>
						<Button variant="secondary" size="sm" onclick={() => (dialogOpen = true)}>
							Open dialog
						</Button>
						<Button
							variant="secondary"
							size="sm"
							onclick={() => toasts.push('Saved. See you tomorrow.', 'success')}
						>
							Toast
						</Button>
						<Button
							variant="ghost"
							size="sm"
							onclick={() => (headline = headline.startsWith('Words') ? 'Light marks meaning.' : 'Words make sense in context.')}
						>
							{#snippet icon()}<Sparkle weight="duotone" />{/snippet}
							Decode
						</Button>
					</div>
				</div>
			</GlassPanel>
			<GlassPanel>
				<form class="stack" onsubmit={(e) => e.preventDefault()}>
					<Input label="Email" type="email" bind:value={email} autocomplete="email" placeholder="you@example.com" />
					<Input
						label="Password"
						type="password"
						bind:value={password}
						autocomplete="new-password"
						hint="At least 10 characters."
					/>
					<Input label="Display name" value="" error="Please write a name." />
					<div class="stack tight" aria-label={copy.common.loading} role="status">
						<Skeleton width="60%" height="20px" />
						<Skeleton height="14px" />
						<Skeleton width="80%" height="14px" />
					</div>
				</form>
			</GlassPanel>
		</div>
	</section>

	<section aria-labelledby="s-options">
		<h2 id="s-options" class="mono section">Options · every state</h2>
		<div class="grid">
			<div class="stack tight" role="group" aria-label="Option states">
				{#each states as state, i (state)}
					<OptionRow letter={LETTERS[i]} text="turn in ({state})" {state} locked={state !== 'idle'} />
				{/each}
			</div>
			<GlassPanel>
				<div class="stack">
					<EnergyCells cells={['correct', 'wrong', 'correct', 'current', 'empty', 'empty', 'empty', 'empty']} />
					<EnergyCells cells={['correct', 'correct', 'wrong', 'correct', 'correct', 'correct', 'wrong', 'correct']} />
				</div>
			</GlassPanel>
		</div>
	</section>

	<section aria-labelledby="s-question">
		<h2 id="s-question" class="mono section">Question · try it</h2>
		<div class="stack">
			<QuestionCard
				question={sample.question}
				level="B1"
				index={0}
				total={8}
				answer={answered ? { text: 'turn in', correct: chosen === CORRECT_ID } : null}
				solved={sample.wrongFeedback.solved}
				lens={sample.wrongFeedback.lens}
				onword={(id) => toasts.push(`Word card ${id} would open here.`)}
			/>
			<div class="stack tight" role="group" aria-label={copy.question.options}>
				{#each sample.question.options as option, i (option.id)}
					<OptionRow
						letter={LETTERS[i]}
						text={option.text}
						state={optionState(option.id)}
						locked={answered}
						onselect={() => {
							chosen = option.id;
							answered = true;
						}}
					/>
				{/each}
			</div>
			{#if answered && chosen !== null}
				<FeedbackPanel
					feedback={chosen === CORRECT_ID ? sample.correctFeedback : { ...sample.wrongFeedback, chosen_option_id: chosen, chosen_why_wrong: chosen === 1 ? sample.wrongFeedback.chosen_why_wrong : 'This one does not fit here.' }}
					chosenText={sample.question.options.find((o) => o.id === chosen)?.text ?? ''}
					onadd={addWord}
					onnext={() => {
						answered = false;
						chosen = null;
					}}
				/>
			{/if}
			<QuestionCard question={sample.sceneQuestion} level="B1" index={2} total={8} />
		</div>
	</section>

	<section aria-labelledby="s-feedback">
		<h2 id="s-feedback" class="mono section">Feedback · wrong and correct</h2>
		<div class="grid">
			<FeedbackPanel feedback={sample.wrongFeedback} chosenText="turn up" onadd={addWord} />
			<FeedbackPanel feedback={sample.correctFeedback} chosenText="turn in" last onnext={() => {}} />
		</div>
	</section>

	<section aria-labelledby="s-words">
		<h2 id="s-words" class="mono section">Word cards</h2>
		<div class="grid">
			{#each words as word (word.id)}
				<WordCard {word} onadd={addWord} />
			{/each}
		</div>
	</section>

	<section aria-labelledby="s-stars">
		<h2 id="s-stars" class="mono section">Lexicon · Constellation (100 words)</h2>
		{#if !stars}
			<Button variant="secondary" onclick={() => (stars = import('#lib/lexicon/Constellation.svelte'))}>
				Light up the Constellation
			</Button>
		{:else}
			{#await stars then { default: Constellation }}
				<Constellation
					words={starSample}
					onopen={(id) => (starPick = starSample.find((w) => w.id === id)?.headword ?? null)}
					onslow={() => toasts.push('Under 24 fps: the Lexicon would show the list here.', 'info')}
				/>
			{/await}
			<p class="muted" aria-live="polite">{starPick ? `Opened: ${starPick}` : 'Click a star or use the arrow keys and Enter.'}</p>
		{/if}
	</section>

	<section aria-labelledby="s-progress">
		<h2 id="s-progress" class="mono section">Progress</h2>
		<div class="grid">
			<GlassPanel>
				<div class="row orbs">
					<StreakOrb days={6} progress={0.4} />
					<StreakOrb days={21} progress={1} />
				</div>
			</GlassPanel>
			<GlassPanel>
				<Heatmap days={sample.activity(10)} goal={10} />
			</GlassPanel>
			<GlassPanel>
				<SkillRadar skills={sample.skills} />
			</GlassPanel>
		</div>
	</section>

	<section aria-labelledby="s-mix">
		<h2 id="s-mix" class="mono section">Quick mix</h2>
		<MixPanel levels={['A1', 'A2', 'B1', 'B2', 'C1']} />
	</section>

	<section aria-labelledby="s-placement">
		<h2 id="s-placement" class="mono section">Placement result</h2>
		<PlacementResult result={sample.placement} />
	</section>

	<section aria-labelledby="s-sounds">
		<h2 id="s-sounds" class="mono section">Interface sounds</h2>
		<div class="row">
			<Button variant="secondary" onclick={() => play('select', true)}>Select</Button>
			<Button variant="secondary" onclick={() => play('correct', true)}>Correct</Button>
			<Button variant="secondary" onclick={() => play('wrong', true)}>Not quite</Button>
		</div>
	</section>
</main>

<Dialog bind:open={dialogOpen} title="Leave this test?">
	<p>Your answers so far are saved. You can come back and finish later.</p>
	{#snippet actions()}
		<Button variant="ghost" onclick={() => (dialogOpen = false)}>Stay</Button>
		<Button onclick={() => (dialogOpen = false)}>Leave</Button>
	{/snippet}
</Dialog>

<style>
	.lab {
		position: relative;
		z-index: var(--z-content);
		display: grid;
		gap: var(--sp-8);
		max-width: 1120px;
		margin: 0 auto;
		padding: var(--sp-7) var(--sp-5) var(--sp-8);
	}
	.top {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: var(--sp-5);
	}
	.eyebrow {
		color: var(--ion);
		margin-bottom: var(--sp-3);
	}
	h1 {
		font-size: var(--fs-hero);
		max-width: 14ch;
		min-height: 2.2em;
	}
	.switches {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-5);
	}
	section {
		display: grid;
		gap: var(--sp-4);
	}
	.section {
		font-family: var(--font-mono);
		font-size: var(--fs-xs);
		font-weight: 500;
		color: var(--text-muted);
		padding-bottom: var(--sp-2);
		border-bottom: 1px solid var(--line);
	}
	.grid {
		display: grid;
		gap: var(--sp-5);
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr));
		align-items: start;
	}
	.stack {
		display: grid;
		gap: var(--sp-4);
	}
	.tight {
		gap: var(--sp-2);
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--sp-3);
	}
	.orbs {
		justify-content: space-around;
	}
	.type {
		display: grid;
		gap: var(--sp-3);
	}
	.display {
		font-family: var(--font-display);
		font-size: var(--fs-3xl);
		font-weight: 700;
		letter-spacing: -0.03em;
		line-height: 1;
	}
	.big {
		font-size: var(--fs-lg);
	}
	.swatches {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-4);
		margin: var(--sp-5) 0 0;
		padding: 0;
		list-style: none;
	}
	.swatches li {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		color: var(--text-muted);
	}
	.chip {
		width: 28px;
		height: 28px;
		border-radius: var(--radius-sm);
		box-shadow: inset 0 0 0 1px var(--line-strong);
	}
</style>
