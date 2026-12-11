<!-- Review: 5–10 questions built from the Lexicon words that are due. -->
<script lang="ts">
	import Sparkle from 'phosphor-svelte/lib/Sparkle';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import AttemptRunner from '#lib/components/quiz/AttemptRunner.svelte';
	import { copy } from '#lib/copy/en.ts';
</script>

<AttemptRunner startUrl="/review" exitHref="/lexicon" label={copy.review.label} title={copy.review.title}>
	{#snippet empty()}
		<GlassPanel glow="pulse">
			<div class="empty">
				<span class="icon" aria-hidden="true"><Sparkle weight="duotone" /></span>
				<h1>{copy.review.emptyTitle}</h1>
				<p class="muted">{copy.review.emptyBody}</p>
				<div class="row">
					<Button href="/lexicon">{copy.review.toLexicon}</Button>
					<Button href="/tests" variant="secondary">{copy.review.toTests}</Button>
				</div>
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
		color: var(--pulse);
		filter: drop-shadow(0 0 16px color-mix(in srgb, var(--pulse) 40%, transparent));
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: var(--sp-3);
	}
</style>
