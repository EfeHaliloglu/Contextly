<!-- Tests: a quick mix, filters by level and question type (kept in the URL), resume a test in progress. -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '#lib/api/client.ts';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import MixPanel from '#lib/components/quiz/MixPanel.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import ResumeCard from '#lib/components/quiz/ResumeCard.svelte';
	import TestCard from '#lib/components/quiz/TestCard.svelte';
	import Segmented from '#lib/components/Segmented.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { QuestionKind, TestSummary } from '#lib/types/quiz.ts';

	const LEVELS = ['A1', 'A2', 'B1', 'B2', 'C1'] as const;
	const KINDS = Object.keys(copy.kinds) as QuestionKind[];

	let list = $state<TestSummary[] | null>(null);
	let error = $state<string | null>(null);
	api.get<TestSummary[]>('/tests').then(
		(tests) => (list = tests),
		(e: Error) => (error = e.message)
	);

	const level = $derived(page.url.searchParams.get('level') ?? 'all');
	const kind = $derived(page.url.searchParams.get('kind') ?? 'all');

	// Only offer filters that match something.
	const levels = $derived(LEVELS.filter((l) => list?.some((t) => t.level === l)));
	const kinds = $derived(KINDS.filter((k) => list?.some((t) => t.kinds.includes(k))));
	const shown = $derived(
		(list ?? []).filter(
			(t) =>
				(level === 'all' || t.level === level) &&
				(kind === 'all' || t.kinds.includes(kind as QuestionKind))
		)
	);
	const inProgress = $derived(list?.find((t) => t.in_progress_attempt_id !== null));

	function setFilter(name: 'level' | 'kind', value: string) {
		const url = new URL(page.url.href);
		if (value === 'all') url.searchParams.delete(name);
		else url.searchParams.set(name, value);
		void goto(url, { replace: true, reset: false }); // keep focus and scroll
	}
</script>

<svelte:head><title>{copy.tests.title} · {copy.app.name}</title></svelte:head>

<PageHeader eyebrow={copy.nav.tests} title={copy.tests.title} lead={copy.tests.lead} />

{#if error}
	<GlassPanel><p role="alert">{error}</p></GlassPanel>
{:else if !list}
	<div class="grid" aria-busy="true">
		{#each [1, 2, 3] as i (i)}
			<GlassPanel>
				<div class="stack"><Skeleton width="50%" height="24px" /><Skeleton /><Skeleton width="60%" /></div>
			</GlassPanel>
		{/each}
	</div>
{:else}
	<div class="stack-lg">
		{#if inProgress}<ResumeCard test={inProgress} />{/if}

		{#if levels.length}<MixPanel {levels} />{/if}

		<div class="filters">
			<Segmented
				label={copy.filters.level}
				value={level}
				onchange={(v: string) => setFilter('level', v)}
				options={[{ value: 'all', label: copy.filters.all }, ...levels.map((l) => ({ value: l, label: l }))]}
			/>
			<Segmented
				label={copy.filters.kind}
				value={kind}
				onchange={(v: string) => setFilter('kind', v)}
				options={[
					{ value: 'all', label: copy.filters.all },
					...kinds.map((k) => ({ value: k, label: copy.kinds[k] }))
				]}
			/>
		</div>

		{#if shown.length}
			<ul class="grid">
				{#each shown as test (test.slug)}
					<li><TestCard {test} /></li>
				{/each}
			</ul>
		{:else}
			<GlassPanel><p class="muted" role="status">{copy.filters.none}</p></GlassPanel>
		{/if}
	</div>
{/if}

<style>
	.grid {
		display: grid;
		gap: var(--sp-5);
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr));
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.stack {
		display: grid;
		gap: var(--sp-3);
	}
	.stack-lg {
		display: grid;
		gap: var(--sp-6);
	}
	.filters {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-5);
	}
</style>
