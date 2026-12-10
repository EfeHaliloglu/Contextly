<!-- Hub (first version): greeting, word of the day, a way into the tests. M9 adds streak, goal and review. -->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import { api } from '#lib/api/client.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import ResumeCard from '#lib/components/quiz/ResumeCard.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import WordCard from '#lib/components/WordCard.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { TestSummary, WordCard as Word } from '#lib/types/quiz.ts';

	const word = api.get<Word>('/words/today');
	let inProgress = $state<TestSummary | null>(null);
	api.get<TestSummary[]>('/tests').then(
		(list) => (inProgress = list.find((t) => t.in_progress_attempt_id !== null) ?? null),
		() => {}
	);
</script>

<svelte:head><title>{copy.nav.hub} · {copy.app.name}</title></svelte:head>

<PageHeader
	eyebrow={copy.nav.hub}
	title={copy.hub.greeting(session.user?.display_name ?? '')}
	lead={copy.hub.lead}
>
	<Button href="/tests" size="lg">
		{copy.hub.start}
		<ArrowRight weight="bold" aria-hidden="true" />
	</Button>
</PageHeader>

{#if inProgress}
	<div class="resume"><ResumeCard test={inProgress} /></div>
{/if}

<section class="grid" aria-labelledby="wod">
	<div>
		<h2 id="wod" class="mono section">{copy.hub.wordOfDay}</h2>
		{#await word}
			<GlassPanel>
				<div class="stack">
					<Skeleton width="40%" height="28px" />
					<Skeleton width="30%" />
					<Skeleton />
					<Skeleton width="70%" />
				</div>
			</GlassPanel>
		{:then w}
			<WordCard word={w} />
		{:catch}
			<GlassPanel><p class="muted">{copy.error.lead}</p></GlassPanel>
		{/await}
	</div>
</section>

<style>
	.resume {
		margin-bottom: var(--sp-6);
		max-width: 760px;
	}
	.grid {
		display: grid;
		grid-template-columns: minmax(0, 560px);
	}
	.section {
		margin-bottom: var(--sp-3);
		color: var(--text-muted);
		font-weight: 500;
	}
	.stack {
		display: grid;
		gap: var(--sp-3);
	}
</style>
