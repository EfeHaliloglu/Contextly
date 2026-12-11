<!--
	Placement: a short intro (what, how long, skip), then the adaptive runner. The server
	picks each next question from the last answer; the result page shows the level.
-->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import Stairs from 'phosphor-svelte/lib/Stairs';
	import { goto } from '$app/navigation';
	import { api } from '#lib/api/client.ts';
	import { session, type User } from '#lib/auth/session.svelte.ts';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import AttemptRunner from '#lib/components/quiz/AttemptRunner.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import { decode } from '#lib/motion/motion.ts';

	let started = $state(false);
	let skipping = $state(false);
	const level = $derived(session.user?.level ?? null);

	async function skip() {
		skipping = true;
		try {
			if (!level) {
				const user = await api.request<User>('/me', { method: 'PATCH', body: { level: 'A2' } });
				session.user = user;
			}
			await goto('/hub', { replace: true });
		} catch (error) {
			toasts.push((error as Error).message, 'error');
			skipping = false;
		}
	}
</script>

<svelte:head>
	{#if !started}<title>{copy.placement.title} · {copy.app.name}</title>{/if}
</svelte:head>

{#if started}
	<AttemptRunner startUrl="/placement" exitHref="/hub" label={copy.placement.label} title={copy.placement.title} />
{:else}
	<main id="main" class="intro">
		<GlassPanel glow="ion" padding="clamp(var(--sp-5), 5vw, var(--sp-8))">
			<div class="content">
				<span class="icon" aria-hidden="true"><Stairs weight="duotone" /></span>
				<p class="mono eyebrow">{copy.placement.eyebrow}</p>
				<h1><span class="visually-hidden">{copy.placement.title}</span><span aria-hidden="true" use:decode={copy.placement.title}></span></h1>
				<p class="lead">{copy.placement.lead}</p>
				<ul class="facts mono">
					{#each copy.placement.facts as fact (fact)}<li>{fact}</li>{/each}
				</ul>
				{#if level}<p class="muted">{copy.placement.current(level)}</p>{/if}
				<div class="row">
					<Button size="lg" onclick={() => (started = true)}>
						{copy.placement.start}
						<ArrowRight weight="bold" aria-hidden="true" />
					</Button>
					<Button size="lg" variant="ghost" loading={skipping} onclick={skip}>{copy.placement.skip}</Button>
				</div>
				{#if !level}<p class="note">{copy.placement.skipNote}</p>{/if}
			</div>
		</GlassPanel>
	</main>
{/if}

<style>
	.intro {
		display: grid;
		place-items: center;
		min-height: 100dvh;
		padding: var(--sp-6) var(--sp-4);
	}
	.intro :global(> *) {
		width: min(640px, 100%);
	}
	.content {
		display: grid;
		gap: var(--sp-4);
		justify-items: start;
	}
	.icon {
		font-size: 2.75rem;
		color: var(--ion);
		filter: drop-shadow(0 0 18px var(--ion-soft));
	}
	.eyebrow {
		color: var(--ion);
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
	}
	h1 {
		font-size: var(--fs-3xl);
		line-height: var(--lh-tight);
	}
	.lead {
		font-size: var(--fs-md);
		max-width: 52ch;
	}
	.facts {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
		list-style: none;
		margin: 0;
		padding: 0;
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
	}
	.facts li {
		padding: 4px 10px;
		border-radius: var(--radius-pill);
		border: 1px solid var(--line-strong);
		color: var(--text-muted);
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: var(--sp-2);
	}
	.note {
		font-size: var(--fs-sm);
		color: var(--text-muted);
	}
</style>
