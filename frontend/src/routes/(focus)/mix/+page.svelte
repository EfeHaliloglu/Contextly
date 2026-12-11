<!-- Quick mix: 8 random questions from every test (?level=B1&kind=idiom to narrow it). A new set each time. -->
<script lang="ts">
	import Shuffle from 'phosphor-svelte/lib/Shuffle';
	import { page } from '$app/state';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import AttemptRunner from '#lib/components/quiz/AttemptRunner.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { mixHref, mixKind, mixLevel } from '#lib/mix.ts';

	const level = $derived(mixLevel(page.url.searchParams.get('level')));
	const kind = $derived(mixKind(page.url.searchParams.get('kind')));
</script>

<AttemptRunner
	startUrl={mixHref(level, kind)}
	exitHref="/tests"
	label={copy.mix.label(level, kind && copy.kinds[kind])}
	title={copy.mix.title}
>
	{#snippet empty()}
		<GlassPanel glow="ion">
			<div class="empty">
				<span class="icon" aria-hidden="true"><Shuffle weight="duotone" /></span>
				<h1>{copy.mix.emptyTitle}</h1>
				<p class="muted">{copy.mix.emptyBody}</p>
				<Button href="/tests">{copy.mix.toTests}</Button>
			</div>
		</GlassPanel>
	{/snippet}
</AttemptRunner>

<style>
	.empty {
		display: grid;
		justify-items: center;
		gap: var(--sp-4);
		padding: var(--sp-6) var(--sp-3);
		text-align: center;
	}
	h1 {
		font-size: var(--fs-2xl);
	}
	.icon {
		font-size: 3rem;
		color: var(--ion);
		filter: drop-shadow(0 0 16px color-mix(in srgb, var(--ion) 40%, transparent));
	}
</style>
