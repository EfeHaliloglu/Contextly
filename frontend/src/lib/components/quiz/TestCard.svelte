<!--
	A test in the list: level, theme, best score, length. The title is the link and
	stretches over the whole card (so the link's name is just the title).
-->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import Tag from '#lib/components/Tag.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { spotlight } from '#lib/motion/motion.ts';
	import type { TestSummary } from '#lib/types/quiz.ts';

	let { test }: { test: TestSummary } = $props();
	const resume = $derived(test.in_progress_attempt_id !== null);
</script>

<article class="card" use:spotlight>
	<div class="tags">
		<Tag tone="ion">{test.level}</Tag>
		<Tag>{test.theme}</Tag>
		{#if test.best_score !== null && test.best_total}
			<Tag tone="pulse">{copy.tests.best(test.best_score, test.best_total)}</Tag>
		{/if}
	</div>
	<h2><a class="stretched" href="/test/{test.slug}">{test.title}</a></h2>
	{#if test.description}<p class="desc">{test.description}</p>{/if}
	<p class="mono meta">
		{copy.tests.questions(test.question_count)} · {copy.tests.minutes(test.minutes)}
		{#if test.kinds.length}· {test.kinds.map((k) => copy.kinds[k]).join(', ')}{/if}
	</p>
	<span class="go" class:resume aria-hidden="true">
		{resume ? copy.tests.resume : copy.tests.start}
		<ArrowRight weight="bold" />
	</span>
</article>

<style>
	.card {
		--mx: 50%;
		--my: -200px;
		position: relative;
		display: grid;
		gap: var(--sp-3);
		height: 100%;
		padding: var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid var(--line);
		background:
			radial-gradient(380px circle at var(--mx) var(--my), var(--ion-soft), transparent 60%),
			var(--panel-glass);
		backdrop-filter: blur(22px) saturate(140%);
		box-shadow: var(--shadow-panel);
		color: var(--text);
		text-decoration: none;
		transition:
			border-color var(--dur) var(--ease-out),
			transform var(--dur) var(--ease-out),
			box-shadow var(--dur) var(--ease-out);
	}
	.stretched {
		color: inherit;
		text-decoration: none;
	}
	.stretched::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: inherit;
	}
	.stretched:focus-visible {
		outline: none;
	}
	.card:has(.stretched:focus-visible) {
		outline: 2px solid var(--ion);
		outline-offset: 3px;
	}
	.card:hover {
		border-color: color-mix(in srgb, var(--ion) 50%, var(--line));
		transform: translateY(-2px);
		box-shadow: var(--shadow-panel), var(--glow-ion);
	}
	.tags {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	h2 {
		font-size: var(--fs-lg);
	}
	.desc {
		color: var(--text-muted);
	}
	.meta {
		color: var(--text-muted);
		font-size: 0.68rem;
	}
	.go {
		align-self: end;
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		margin-top: var(--sp-2);
		color: var(--ion);
		font-weight: 700;
		transition: gap var(--dur) var(--ease-out);
	}
	.card:hover .go {
		gap: var(--sp-3);
	}
	.go.resume {
		color: var(--signal-ink);
	}
</style>
