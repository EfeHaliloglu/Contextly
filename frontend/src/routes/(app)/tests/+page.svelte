<!-- Test list (first version). M6 adds filters and the full card design. -->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import { api } from '#lib/api/client.ts';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { TestSummary } from '#lib/types/quiz.ts';

	const tests = api.get<TestSummary[]>('/tests');
</script>

<svelte:head><title>{copy.tests.title} · {copy.app.name}</title></svelte:head>

<PageHeader eyebrow={copy.nav.tests} title={copy.tests.title} lead={copy.tests.lead} />

{#await tests}
	<div class="grid">
		{#each [1, 2] as i (i)}
			<GlassPanel>
				<div class="stack"><Skeleton width="50%" height="24px" /><Skeleton /><Skeleton width="60%" /></div>
			</GlassPanel>
		{/each}
	</div>
{:then list}
	<ul class="grid">
		{#each list as test (test.slug)}
			<li>
				<GlassPanel as="article" aria-labelledby="t-{test.slug}">
					<div class="stack">
						<div class="tags">
							<Tag tone="ion">{test.level}</Tag>
							<Tag>{test.theme}</Tag>
							{#if test.best_score !== null && test.best_total}
								<Tag tone="pulse">{copy.tests.best(test.best_score, test.best_total)}</Tag>
							{/if}
						</div>
						<h2 id="t-{test.slug}">{test.title}</h2>
						{#if test.description}<p class="muted">{test.description}</p>{/if}
						<p class="mono meta">
							{copy.tests.questions(test.question_count)} · {copy.tests.minutes(test.minutes)}
						</p>
						<a class="go" href="/test/{test.slug}">
							{test.in_progress_attempt_id ? copy.tests.resume : copy.tests.start}
							<span class="visually-hidden">: {test.title}</span>
							<ArrowRight weight="bold" aria-hidden="true" />
						</a>
					</div>
				</GlassPanel>
			</li>
		{/each}
	</ul>
{:catch error}
	<GlassPanel><p role="alert">{error.message}</p></GlassPanel>
{/await}

<style>
	.grid {
		display: grid;
		gap: var(--sp-5);
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 340px), 1fr));
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.stack {
		display: grid;
		gap: var(--sp-3);
	}
	.tags {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	h2 {
		font-size: var(--fs-lg);
	}
	.meta {
		color: var(--text-muted);
		font-size: 0.7rem;
	}
	.go {
		justify-self: start;
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		min-height: 40px;
		font-weight: 700;
		text-decoration: none;
	}
	.go:hover {
		text-decoration: underline;
	}
</style>
