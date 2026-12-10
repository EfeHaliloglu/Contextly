<!-- "You have a test in progress": shown on the Hub and above the test list. -->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import Hourglass from 'phosphor-svelte/lib/HourglassMedium';
	import Button from '#lib/components/Button.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { TestSummary } from '#lib/types/quiz.ts';

	let { test }: { test: TestSummary } = $props();
</script>

<section class="resume" aria-labelledby="resume-{test.slug}">
	<span class="icon" aria-hidden="true"><Hourglass weight="duotone" /></span>
	<div>
		<h2 id="resume-{test.slug}">{copy.resume.title}</h2>
		<p>{copy.resume.body(test.title)}</p>
	</div>
	<Button href="/test/{test.slug}">
		{copy.resume.action}<span class="visually-hidden">: {test.title}</span>
		<ArrowRight weight="bold" aria-hidden="true" />
	</Button>
</section>

<style>
	.resume {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-4) var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid color-mix(in srgb, var(--signal-ink) 45%, transparent);
		background:
			linear-gradient(90deg, var(--signal-soft), transparent 70%),
			var(--panel-glass);
		backdrop-filter: blur(20px);
	}
	.icon {
		font-size: 1.8rem;
		color: var(--signal-ink);
	}
	h2 {
		font-family: var(--font-body);
		font-size: var(--fs-md);
		font-weight: 700;
	}
	p {
		color: var(--text-muted);
		font-size: var(--fs-sm);
	}
	@media (max-width: 560px) {
		.resume {
			grid-template-columns: auto 1fr;
		}
		.resume > :global(:last-child) {
			grid-column: 1 / -1;
		}
	}
</style>
