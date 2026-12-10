<!-- Lexicon (first version): the empty state. M8 adds the word list, review and the Constellation. -->
<script lang="ts">
	import BookOpenText from 'phosphor-svelte/lib/BookOpenText';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import { copy } from '#lib/copy/en.ts';
</script>

<svelte:head><title>{copy.lexicon.title} · {copy.app.name}</title></svelte:head>

<PageHeader eyebrow={copy.nav.lexicon} title={copy.lexicon.title} lead={copy.lexicon.lead} />

<GlassPanel>
	<div class="empty">
		<span class="icon" aria-hidden="true"><BookOpenText weight="duotone" /></span>
		<p>{copy.lexicon.empty}</p>
		<Button href="/tests" variant="secondary">{copy.hub.start}</Button>
	</div>
</GlassPanel>

<style>
	.empty {
		display: grid;
		justify-items: center;
		gap: var(--sp-4);
		padding: var(--sp-6) var(--sp-4);
		text-align: center;
		color: var(--text-muted);
	}
	.icon {
		font-size: 3rem;
		color: var(--signal-ink);
		filter: drop-shadow(0 0 16px var(--signal-soft));
	}
</style>
