<!--
	Shared frame for /login and /signup: glass panel, title, the form, a server
	error line, and the link to the other page.
-->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import { decode } from '#lib/motion/motion.ts';

	let {
		title,
		lead,
		error = null,
		notice = null,
		onsubmit,
		children,
		footer
	}: {
		title: string;
		lead: string;
		error?: string | null;
		notice?: string | null;
		onsubmit: () => void;
		children: Snippet;
		footer: Snippet;
	} = $props();

	const id = $props.id();
</script>

<GlassPanel as="section" glow="ion" padding="var(--sp-6)" aria-labelledby="{id}-title">
	{#if notice}
		<p class="notice" role="status">{notice}</p>
	{/if}
	<h1 id="{id}-title">
		<span class="visually-hidden">{title}</span>
		<span aria-hidden="true" use:decode={title}></span>
	</h1>
	<p class="lead">{lead}</p>
	<form
		novalidate
		onsubmit={(event) => {
			event.preventDefault();
			onsubmit();
		}}
	>
		{@render children()}
		{#if error}<p class="error" role="alert">{error}</p>{/if}
	</form>
	<p class="footer">{@render footer()}</p>
</GlassPanel>

<style>
	.notice {
		margin: calc(-1 * var(--sp-2)) 0 var(--sp-5);
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid color-mix(in srgb, var(--signal-ink) 50%, transparent);
		background: var(--signal-soft);
		font-size: var(--fs-sm);
	}
	h1 {
		font-size: var(--fs-xl);
		letter-spacing: -0.02em;
	}
	.lead {
		margin-top: var(--sp-2);
		color: var(--text-muted);
	}
	form {
		display: grid;
		gap: var(--sp-4);
		margin-top: var(--sp-5);
	}
	.error {
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid color-mix(in srgb, var(--flare) 55%, transparent);
		background: var(--flare-soft);
		font-size: var(--fs-sm);
	}
	.footer {
		margin-top: var(--sp-5);
		font-size: var(--fs-sm);
		color: var(--text-muted);
	}
</style>
