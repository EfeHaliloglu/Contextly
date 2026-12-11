<!--
	Hub: a bento grid of what matters today. The next test (from the weakest skill),
	words due for review, the streak and today's goal, 12 weeks of activity, accuracy by
	skill and the word of the day. Without a level yet, the placement test comes first; a
	test in progress comes before a new one.
	While data loads, each tile keeps about its final height, so nothing jumps (CLS).
-->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import BookOpenText from 'phosphor-svelte/lib/BookOpenText';
	import Hourglass from 'phosphor-svelte/lib/HourglassMedium';
	import Shuffle from 'phosphor-svelte/lib/Shuffle';
	import Stairs from 'phosphor-svelte/lib/Stairs';
	import { api } from '#lib/api/client.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import Heatmap from '#lib/components/Heatmap.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import SkillRadar from '#lib/components/SkillRadar.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import StreakOrb from '#lib/components/StreakOrb.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import WordCard from '#lib/components/WordCard.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { mixHref, mixLevel } from '#lib/mix.ts';
	import { spotlight } from '#lib/motion/motion.ts';
	import { timeZone } from '#lib/time.ts';
	import type { Stats } from '#lib/types/me.ts';
	import type { TestSummary, WordCard as Word } from '#lib/types/quiz.ts';

	const word = api.get<Word>('/words/today');
	let wordReady = $state(false);
	word.then(
		() => (wordReady = true),
		() => (wordReady = true)
	);
	let stats = $state<Stats | null>(null);
	let statsError = $state(false);
	api.get<Stats>(`/me/stats?tz=${encodeURIComponent(timeZone())}`).then(
		(s) => (stats = s),
		() => (statsError = true)
	);
	let inProgress = $state<TestSummary | null>(null);
	let testsReady = $state(false);
	api
		.get<TestSummary[]>('/tests')
		.then(
			(list) => (inProgress = list.find((t) => t.in_progress_attempt_id !== null) ?? null),
			() => {}
		)
		.finally(() => (testsReady = true));

	const level = $derived(stats?.level ?? session.user?.level ?? null);
	const next = $derived(stats?.next_test ?? null);
</script>

<svelte:head><title>{copy.nav.hub} · {copy.app.name}</title></svelte:head>

<PageHeader
	eyebrow={level ? `${copy.nav.hub} · ${copy.hub.level(level)}` : copy.nav.hub}
	title={copy.hub.greeting(session.user?.display_name ?? '')}
	lead={copy.hub.lead}
>
	<Button href="/tests" size="lg" variant="secondary">
		{copy.hub.start}
		<ArrowRight weight="bold" aria-hidden="true" />
	</Button>
	<Button href={mixHref(mixLevel(session.user?.level))} size="lg" variant="ghost">
		{#snippet icon()}<Shuffle weight="bold" />{/snippet}
		{copy.hub.mix}
	</Button>
</PageHeader>

<div class="bento">
	<!-- Up next, or the placement test when there is no level yet -->
	<section class="tile next" class:loading={!stats || !testsReady} aria-labelledby="h-next" use:spotlight>
		{#if !session.user?.level && stats && !stats.level}
			<span class="tile-icon" aria-hidden="true"><Stairs weight="duotone" /></span>
			<h2 id="h-next" class="mono label">{copy.hub.placementTitle}</h2>
			<p class="big">{copy.hub.placementBody}</p>
			<div><Button href="/placement" size="lg">{copy.hub.placementCta}<ArrowRight weight="bold" aria-hidden="true" /></Button></div>
		{:else}
			<h2 id="h-next" class="mono label">{copy.hub.next}</h2>
			{#if !stats || !testsReady}
				<div class="stack"><Skeleton width="60%" height="32px" /><Skeleton width="80%" /><Skeleton width="30%" height="44px" /></div>
			{:else if inProgress}
				<span class="tile-icon signal" aria-hidden="true"><Hourglass weight="duotone" /></span>
				<p class="title">{inProgress.title}</p>
				<p class="muted">{copy.resume.title}.</p>
				<div>
					<Button href="/test/{inProgress.slug}" size="lg">
						{copy.resume.action}<span class="visually-hidden">: {inProgress.title}</span>
						<ArrowRight weight="bold" aria-hidden="true" />
					</Button>
				</div>
			{:else if next}
				<div class="tags">
					<Tag tone="ion">{next.level}</Tag>
					<Tag>{next.theme}</Tag>
				</div>
				<p class="title">{next.title}</p>
				<p class="muted">
					{stats.weakest_kind && next.kinds.includes(stats.weakest_kind)
						? copy.hub.nextWhy(copy.kinds[stats.weakest_kind])
						: copy.hub.nextFits}
				</p>
				<p class="mono meta">{copy.tests.questions(next.question_count)} · {copy.tests.minutes(next.minutes)}</p>
				<div>
					<Button href="/test/{next.slug}" size="lg">
						{copy.hub.startTest}<span class="visually-hidden">: {next.title}</span>
						<ArrowRight weight="bold" aria-hidden="true" />
					</Button>
				</div>
			{:else}
				<p class="muted">{copy.hub.nextNone}</p>
			{/if}
		{/if}
	</section>

	<!-- Streak and today's goal -->
	<section class="tile streak" class:loading={!stats} aria-labelledby="h-streak">
		<h2 id="h-streak" class="mono label">{copy.hub.streak}</h2>
		{#if stats}
			<div class="orb-row">
				<StreakOrb days={stats.streak} progress={stats.today / Math.max(1, stats.daily_goal)} />
				<div class="orb-text">
					<p>{copy.hub.today(stats.today, stats.daily_goal)}</p>
					{#if stats.today >= stats.daily_goal}<p class="done">{copy.hub.goalMet}</p>{/if}
					<p class="mono meta">{copy.hub.bestStreak(stats.best_streak)}</p>
				</div>
			</div>
		{:else}
			<Skeleton width="120px" height="120px" />
		{/if}
	</section>

	<!-- Review -->
	<section class="tile review" class:loading={!stats} class:due={(stats?.due_words ?? 0) > 0} aria-labelledby="h-review">
		<h2 id="h-review" class="mono label">{copy.hub.review}</h2>
		{#if stats}
			<p class="count" aria-hidden="true">{stats.due_words}</p>
			<p>{stats.due_words ? copy.hub.dueSome(stats.due_words) : copy.hub.dueNone}</p>
			<div class="row">
				{#if stats.due_words}<Button href="/review">{copy.hub.reviewCta}</Button>{/if}
				<Button href="/lexicon" variant="ghost">
					{#snippet icon()}<BookOpenText weight="duotone" />{/snippet}
					{copy.nav.lexicon}
				</Button>
			</div>
		{:else}
			<Skeleton width="40%" height="48px" />
		{/if}
	</section>

	<!-- Word of the day -->
	<section class="tile word" class:loading={!wordReady} aria-labelledby="h-word">
		<h2 id="h-word" class="mono label">{copy.hub.wordOfDay}</h2>
		{#await word}
			<div class="stack"><Skeleton width="40%" height="28px" /><Skeleton /><Skeleton width="70%" /></div>
		{:then w}
			<WordCard word={w} />
		{:catch}
			<p class="muted">{copy.error.lead}</p>
		{/await}
	</section>

	<!-- Activity -->
	<section class="tile activity" class:loading={!stats} aria-labelledby="h-activity">
		<h2 id="h-activity" class="mono label">{copy.hub.activity}</h2>
		{#if stats}
			<Heatmap days={stats.heatmap} goal={stats.daily_goal} />
		{:else}
			<Skeleton height="96px" />
		{/if}
	</section>

	<!-- Skills -->
	<section class="tile skills" class:loading={!stats} aria-labelledby="h-skills">
		<h2 id="h-skills" class="mono label">{copy.hub.skills}</h2>
		{#if stats}
			<SkillRadar skills={stats.skills} />
			{#if !stats.skills.some((s) => s.answered)}<p class="muted small">{copy.hub.skillsEmpty}</p>{/if}
		{:else}
			<Skeleton width="200px" height="200px" />
		{/if}
	</section>
</div>

{#if statsError}<p class="muted" role="status">{copy.error.lead}</p>{/if}

<style>
	.bento {
		display: grid;
		grid-template-columns: repeat(12, minmax(0, 1fr));
		gap: var(--sp-4);
	}
	.tile {
		--mx: 50%;
		--my: -200px;
		position: relative;
		display: grid;
		align-content: start;
		gap: var(--sp-3);
		padding: var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid var(--line);
		background:
			radial-gradient(420px circle at var(--mx) var(--my), var(--ion-soft), transparent 60%),
			var(--panel-glass);
		backdrop-filter: blur(20px) saturate(140%);
		box-shadow: var(--shadow-panel);
		min-width: 0;
	}
	/* About the height each tile has once loaded (measured with a new learner). */
	.tile.loading {
		min-height: var(--wait);
	}
	.next {
		--wait: 18rem;
	}
	.streak {
		--wait: 18rem;
	}
	.review {
		--wait: 15rem;
	}
	.word {
		--wait: 18.5rem;
	}
	.activity {
		--wait: 18.5rem;
	}
	.skills {
		--wait: 22rem;
	}
	.next {
		grid-column: span 7;
		border-color: color-mix(in srgb, var(--ion) 30%, var(--line));
	}
	.streak {
		grid-column: span 5;
	}
	.review {
		grid-column: span 4;
	}
	.review.due {
		border-color: color-mix(in srgb, var(--ion) 45%, var(--line));
		box-shadow: var(--shadow-panel), var(--glow-ion);
	}
	.word {
		grid-column: span 8;
	}
	.activity {
		grid-column: span 7;
	}
	.skills {
		grid-column: span 5;
	}
	.label {
		font-size: var(--fs-xs);
		font-weight: 500;
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	.tile-icon {
		font-size: 2.25rem;
		color: var(--ion);
	}
	.tile-icon.signal {
		color: var(--signal-ink);
	}
	.big {
		font-size: var(--fs-lg);
		max-width: 36ch;
	}
	.title {
		font-family: var(--font-display);
		font-size: var(--fs-2xl);
		line-height: var(--lh-tight);
	}
	.tags,
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	.meta {
		font-size: var(--fs-xs);
		color: var(--text-muted);
	}
	.stack {
		display: grid;
		gap: var(--sp-3);
	}
	.orb-row {
		display: flex;
		align-items: center;
		gap: var(--sp-5);
		flex-wrap: wrap;
	}
	.orb-text {
		display: grid;
		gap: var(--sp-2);
	}
	.done {
		color: var(--signal-ink);
		font-weight: 600;
	}
	.count {
		font-family: var(--font-display);
		font-size: var(--fs-3xl);
		line-height: 1;
		color: var(--ion);
	}
	.review:not(.due) .count {
		color: var(--text-muted);
	}
	.small {
		font-size: var(--fs-sm);
		text-align: center;
	}
	@media (max-width: 1080px) {
		.next,
		.streak,
		.review,
		.word,
		.activity,
		.skills {
			grid-column: span 6;
		}
		.word {
			grid-column: span 12;
		}
	}
	@media (max-width: 720px) {
		.bento > * {
			grid-column: 1 / -1 !important;
		}
		.streak {
			--wait: 20rem;
		}
		.word {
			--wait: 26.5rem;
		}
	}
</style>
