<!--
	Three steps, each with a small live-looking scene made from the real components.
	Scroll-linked entrance where the browser supports it (CSS scroll timelines);
	everything is fully visible without it, and with reduced motion.
-->
<script lang="ts">
	import BookOpenText from 'phosphor-svelte/lib/BookOpenText';
	import Cards from 'phosphor-svelte/lib/Cards';
	import Lightbulb from 'phosphor-svelte/lib/Lightbulb';
	import EnergyCells from '#lib/components/EnergyCells.svelte';
	import OptionRow from '#lib/components/OptionRow.svelte';
	import { copy } from '#lib/copy/en.ts';

	const ICONS = [Cards, Lightbulb, BookOpenText];
</script>

<ol class="steps">
	{#each copy.landing.steps as step, i (step.title)}
		{@const Icon = ICONS[i]}
		<li class="step" style:--i={i}>
			<div class="text">
				<p class="mono num"><Icon weight="duotone" aria-hidden="true" /> 0{i + 1}</p>
				<h3>{step.title}</h3>
				<p class="body">{step.body}</p>
			</div>
			<div class="scene" aria-hidden="true" inert>
				{#if i === 0}
					<p class="line"><span class="mono who">A</span> Want to watch another episode?</p>
					<p class="line"><span class="mono who">B</span> I'm exhausted. I'll <span class="blank"></span> early.</p>
					<div class="opts">
						<OptionRow letter="A" text="turn in" state="correct" locked />
						<OptionRow letter="B" text="turn up" state="dimmed" locked />
					</div>
					<EnergyCells cells={['correct', 'correct', 'wrong', 'current', 'empty', 'empty']} />
				{:else if i === 1}
					<p class="verdict">✗ Not quite.</p>
					<p><strong>You chose “turn up”.</strong> “Turn up” means “arrive”. It is not about sleep.</p>
					<p class="answer"><strong>The answer is “turn in”.</strong> It means “go to bed”.</p>
				{:else}
					<ul class="lex">
						<li><span class="hw">turn in</span><span class="mono due">due today</span></li>
						<li><span class="hw">exhausted</span><span class="mono due soon">in 3 days</span></li>
						<li><span class="hw">give someone a hand</span><span class="mono due later">in 9 days</span></li>
					</ul>
				{/if}
			</div>
		</li>
	{/each}
</ol>

<style>
	.steps {
		display: grid;
		gap: var(--sp-7);
		margin: 0;
		padding: 0;
		list-style: none;
		counter-reset: step;
	}
	.step {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr);
		align-items: center;
		gap: var(--sp-7);
	}
	.step:nth-child(even) .text {
		order: 2;
	}
	.num {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		color: var(--ion);
		font-size: var(--fs-sm);
	}
	h3 {
		margin: var(--sp-3) 0;
		font-size: var(--fs-2xl);
		letter-spacing: -0.02em;
	}
	.body {
		max-width: 44ch;
		font-size: var(--fs-lg);
		color: var(--text-muted);
	}
	.scene {
		display: grid;
		gap: var(--sp-3);
		padding: var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid var(--line);
		background: var(--panel-glass);
		backdrop-filter: blur(20px);
		box-shadow: var(--shadow-panel);
		font-size: var(--fs-sm);
		pointer-events: none;
	}
	.line {
		display: flex;
		gap: var(--sp-3);
		align-items: baseline;
	}
	.who {
		color: var(--text-muted);
		font-size: 0.7rem;
	}
	.blank {
		display: inline-block;
		width: 4em;
		border-bottom: 2px solid var(--ion);
	}
	.opts {
		display: grid;
		gap: var(--sp-2);
	}
	.verdict {
		font-family: var(--font-display);
		font-size: var(--fs-lg);
		color: var(--flare);
	}
	.answer {
		padding-left: var(--sp-3);
		border-left: 2px solid var(--pulse);
	}
	.lex {
		display: grid;
		gap: var(--sp-2);
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.lex li {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
	}
	.hw {
		font-family: var(--font-display);
		font-weight: 600;
	}
	.due {
		color: var(--signal-ink);
		font-size: 0.68rem;
	}
	.due.soon,
	.due.later {
		color: var(--text-muted);
	}

	/* Scroll-linked entrance (Chrome, Edge, Safari 26+). Visible by default everywhere. */
	@supports (animation-timeline: view()) {
		.step {
			animation: rise linear both;
			animation-timeline: view();
			animation-range: entry 0% cover 35%;
		}
		.scene {
			animation: tilt-in linear both;
			animation-timeline: view();
			animation-range: entry 0% cover 40%;
		}
	}
	@keyframes rise {
		from {
			opacity: 0;
			transform: translateY(40px);
		}
	}
	@keyframes tilt-in {
		from {
			transform: perspective(900px) rotateX(18deg) scale(0.94);
			filter: blur(3px);
		}
	}
	@media (max-width: 820px) {
		.step {
			grid-template-columns: 1fr;
			gap: var(--sp-5);
		}
		.step:nth-child(even) .text {
			order: 0;
		}
	}
</style>
