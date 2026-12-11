<!-- Page title block: mono eyebrow, display title that decodes in, short lead. -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import { decode } from '#lib/motion/motion.ts';

	let {
		eyebrow,
		title,
		lead,
		children
	}: { eyebrow?: string; title: string; lead?: string; children?: Snippet } = $props();
</script>

<header>
	<div>
		{#if eyebrow}<p class="mono eyebrow">{eyebrow}</p>{/if}
		<h1>
			<span class="visually-hidden">{title}</span>
			<span aria-hidden="true" use:decode={title}></span>
		</h1>
		{#if lead}<p class="lead">{lead}</p>{/if}
	</div>
	{#if children}<div class="extra">{@render children()}</div>{/if}
</header>

<style>
	header {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: var(--sp-5);
		margin-bottom: var(--sp-6);
	}
	.extra {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--sp-3);
	}
	.eyebrow {
		color: var(--ion);
		margin-bottom: var(--sp-3);
	}
	h1 {
		font-size: var(--fs-2xl);
		letter-spacing: -0.02em;
	}
	.lead {
		margin-top: var(--sp-3);
		max-width: 56ch;
		color: var(--text-muted);
	}
</style>
