<!-- Results: the score counts up, then each question, the words that went to the Lexicon, and what next. -->
<script lang="ts">
	import ArrowClockwise from 'phosphor-svelte/lib/ArrowClockwise';
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import ShareNetwork from 'phosphor-svelte/lib/ShareNetwork';
	import Check from 'phosphor-svelte/lib/Check';
	import X from 'phosphor-svelte/lib/X';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '#lib/api/client.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import PlacementResult from '#lib/components/quiz/PlacementResult.svelte';
	import ScoreRing from '#lib/components/quiz/ScoreRing.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import WordCard from '#lib/components/WordCard.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import { mixHref } from '#lib/mix.ts';
	import { shareCard, type CardData } from '#lib/share/card.ts';
	import { relativeDay } from '#lib/time.ts';
	import type { Summary, TestSummary } from '#lib/types/quiz.ts';

	const id = $derived(page.params.id ?? '');
	const summary = $derived(api.get<Summary>(`/attempts/${encodeURIComponent(id)}/summary`));
	const tests = api.get<TestSummary[]>('/tests').catch(() => [] as TestSummary[]);

	// A finished placement sets the level on the server; keep the shell in step.
	$effect(() => {
		void summary.then((s) => {
			if (s.placement && session.user && session.user.level !== s.placement.level) {
				session.user = { ...session.user, level: s.placement.level };
			}
		});
	});

	function verdict(s: Summary): string {
		if (s.kind === 'placement') return copy.placement.resultLead;
		if (s.kind === 'review') return copy.review.resultsLead;
		if (s.score === s.total) return copy.results.perfect;
		if (s.score / s.total >= 0.6) return copy.results.good;
		return copy.results.keepGoing;
	}

	let sharing = $state(false);
	async function share(s: Summary) {
		const site = location.host;
		const data: CardData = s.placement
			? {
					eyebrow: copy.share.placementEyebrow,
					title: copy.share.placementTitle,
					big: s.placement.level,
					progress: 1,
					line: copy.share.placementLine(s.placement.level),
					site
				}
			: {
					eyebrow: copy.share.testEyebrow(s.test?.level ?? s.level ?? copy.mix.all),
					title: s.test?.title ?? (s.kind === 'mix' ? copy.mix.title : copy.results.title),
					big: `${s.score}/${s.total}`,
					progress: s.total ? s.score / s.total : 0,
					line: copy.share.testLine(s.score, s.total),
					site
				};
		sharing = true;
		try {
			const how = await shareCard(data, `contextly-${s.test?.slug ?? (s.kind === 'mix' ? 'mix' : 'level')}.png`, copy.share.text);
			if (how === 'downloaded') toasts.push(copy.share.saved);
		} catch {
			toasts.push(copy.share.failed);
		} finally {
			sharing = false;
		}
	}

	/** The next test to suggest: one never finished, nearest in level, else any other. */
	function nextTest(list: TestSummary[], current: string | undefined): TestSummary | undefined {
		const others = list.filter((t) => t.slug !== current);
		return others.find((t) => t.best_score === null) ?? others[0];
	}
</script>

<svelte:head><title>{copy.results.title} · {copy.app.name}</title></svelte:head>

<main id="main" class="results">
	{#await summary}
		<GlassPanel aria-busy="true">
			<div class="stack"><Skeleton width="40%" height="32px" /><Skeleton /><Skeleton width="60%" /></div>
		</GlassPanel>
	{:then s}
		{@const review = s.kind === 'review'}
		{@const mixed = s.kind === 'mix'}
		{#if s.placement}
		<PageHeader eyebrow={copy.placement.eyebrow} title={copy.placement.title} />
		<PlacementResult result={s.placement} />
		<div class="row">
			<Button onclick={() => share(s)} variant="ghost" size="lg" disabled={sharing}>
				{#snippet icon()}<ShareNetwork weight="bold" />{/snippet}
				{sharing ? copy.share.working : copy.share.action}
			</Button>
		</div>
		{:else}
		<PageHeader
			eyebrow={copy.results.title}
			title={s.test?.title ??
				(review ? copy.review.title : mixed
					? copy.mix.label(s.level, s.question_kind && copy.kinds[s.question_kind])
					: copy.results.title)}
			lead={verdict(s)}
		/>

		<GlassPanel as="section" glow={s.score === s.total ? 'pulse' : 'none'} aria-label={copy.results.title}>
			<div class="top">
				<ScoreRing score={s.score} total={s.total} />
				<div class="facts">
					{#if s.best_before !== null && s.score > s.best_before}
						<Tag tone="signal">{copy.results.newBest}</Tag>
					{/if}
					{#if s.best_before !== null}
						<p class="muted">{copy.results.best(s.best_before, s.total)}</p>
					{/if}
					{#if !review}<p class="added">{copy.results.added(s.added_words.length)}</p>{/if}
					<div class="row">
						{#if review}
							<Button href="/lexicon" size="lg">
								{copy.review.toLexicon}
								<ArrowRight weight="bold" aria-hidden="true" />
							</Button>
						{/if}
						{#if mixed}
							<Button onclick={() => goto(mixHref(s.level, s.question_kind))} size="lg">
								{#snippet icon()}<ArrowClockwise weight="bold" />{/snippet}
								{copy.mix.again}
							</Button>
						{/if}
						{#if s.test}
							<Button onclick={() => goto(`/test/${s.test!.slug}`)} size="lg">
								{#snippet icon()}<ArrowClockwise weight="bold" />{/snippet}
								{copy.results.again}
							</Button>
						{/if}
						{#if !review && !mixed}
						{#await tests then list}
							{@const n = nextTest(list, s.test?.slug)}
							{#if n}
								<Button href="/test/{n.slug}" variant="secondary" size="lg">
									{copy.results.next}: {n.title}
									<ArrowRight weight="bold" aria-hidden="true" />
								</Button>
							{/if}
						{/await}
						{/if}
						<Button href="/tests" variant="ghost" size="lg">{copy.results.allTests}</Button>
						{#if (s.test || mixed) && !review}
							<Button onclick={() => share(s)} variant="ghost" size="lg" disabled={sharing}>
								{#snippet icon()}<ShareNetwork weight="bold" />{/snippet}
								{sharing ? copy.share.working : copy.share.action}
							</Button>
						{/if}
					</div>
				</div>
			</div>
		</GlassPanel>
		{/if}

		<section aria-labelledby="r-questions">
			<h2 id="r-questions" class="mono section">{copy.results.questions}</h2>
			<ol class="list">
				{#each s.questions as q, i (q.question_id)}
					<li class:good={q.is_correct} class:bad={!q.is_correct}>
						<span class="mark" aria-hidden="true">
							{#if q.is_correct}<Check weight="bold" />{:else}<X weight="bold" />{/if}
						</span>
						<span class="mono num">{String(i + 1).padStart(2, '0')}</span>
						<span class="what">
							<span class="mono kind">{copy.kinds[q.kind]}</span>
							{#if q.is_correct}
								<span><span class="visually-hidden">{copy.feedback.correctBadge}: </span>{q.correct_text}</span>
							{:else}
								<span>
									<span class="visually-hidden">{copy.feedback.wrongBadge}. </span>
									<s class="chosen"><span class="visually-hidden">{copy.results.yourAnswer}: </span>{q.chosen_text}</s>
									<span class="arrow" aria-hidden="true">→</span>
									<span class="visually-hidden">{copy.results.answer}: </span>{q.correct_text}
								</span>
							{/if}
						</span>
					</li>
				{/each}
			</ol>
		</section>

		{#if s.reviewed.length}
			<section aria-labelledby="r-schedule">
				<h2 id="r-schedule" class="mono section">{copy.review.schedule}</h2>
				<ul class="schedule">
					{#each s.reviewed as r (r.word_id)}
						<li class:good={r.is_correct} class:bad={!r.is_correct}>
							<span class="hw">{r.headword}</span>
							<span class="mono when">
								<span class="visually-hidden">{r.is_correct ? copy.feedback.correctBadge : copy.feedback.wrongBadge}, </span>
								{copy.review.back(relativeDay(r.due_at))}
							</span>
						</li>
					{/each}
				</ul>
			</section>
		{/if}

		{#if s.added_words.length}
			<section aria-labelledby="r-words">
				<h2 id="r-words" class="mono section">{copy.results.added(s.added_words.length)}</h2>
				<div class="words">
					{#each s.added_words as word (word.id)}
						<WordCard {word} compact />
					{/each}
				</div>
			</section>
		{/if}
	{:catch error}
		<GlassPanel>
			<p role="alert">{error.message}</p>
			<p class="back"><a href="/tests">{copy.results.allTests}</a></p>
		</GlassPanel>
	{/await}
</main>

<style>
	.results {
		display: grid;
		gap: var(--sp-6);
		width: min(920px, 100%);
		margin: 0 auto;
		padding: var(--sp-7) var(--sp-4) var(--sp-8);
	}
	.schedule {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
		gap: var(--sp-2);
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.schedule li {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line);
		border-left: 3px solid var(--pulse);
		background: var(--panel);
	}
	.schedule li.bad {
		border-left-color: var(--flare);
	}
	.schedule .hw {
		font-family: var(--font-display);
		font-weight: 600;
	}
	.schedule .when {
		color: var(--text-muted);
		font-size: 0.7rem;
	}
	.stack {
		display: grid;
		gap: var(--sp-3);
	}
	.top {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--sp-6);
	}
	.facts {
		display: grid;
		gap: var(--sp-3);
		flex: 1;
		min-width: 260px;
		justify-items: start;
	}
	.added {
		font-size: var(--fs-lg);
		font-weight: 700;
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: var(--sp-2);
	}
	.section {
		margin-bottom: var(--sp-3);
		color: var(--text-muted);
		font-weight: 500;
	}
	.list {
		display: grid;
		gap: var(--sp-2);
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.list li {
		display: grid;
		grid-template-columns: auto auto 1fr;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line);
		background: var(--panel-glass);
	}
	.mark {
		display: grid;
		place-items: center;
		width: 28px;
		height: 28px;
		border-radius: 50%;
		font-size: 0.9rem;
	}
	.good .mark {
		background: var(--pulse-soft);
		color: var(--pulse);
	}
	.bad .mark {
		background: var(--flare-soft);
		color: var(--flare);
	}
	.num {
		color: var(--text-muted);
	}
	.what {
		display: grid;
		gap: 2px;
	}
	.kind {
		color: var(--text-muted);
		font-size: 0.66rem;
	}
	.chosen {
		color: var(--text-muted);
		text-decoration-color: var(--flare);
	}
	.arrow {
		margin: 0 var(--sp-2);
		color: var(--text-muted);
	}
	.words {
		display: grid;
		gap: var(--sp-4);
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
	}
	.back {
		margin-top: var(--sp-3);
	}
</style>
