<!-- Errors. 404 = "This page is out of context." in glitching type; anything else, a calm retry. -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { session } from '#lib/auth/session.svelte.ts';
	import AuroraField from '#lib/components/AuroraField.svelte';
	import Button from '#lib/components/Button.svelte';
	import { copy } from '#lib/copy/en.ts';

	const notFound = $derived(page.status === 404);
	onMount(() => {
		session.ensure().catch(() => {});
	});
	const title = $derived(notFound ? copy.notFound.title : copy.error.title);
</script>

<svelte:head><title>{notFound ? '404' : page.status} · {copy.app.name}</title></svelte:head>

<AuroraField />

<main class="wrap">
	<p class="mono code" aria-hidden="true">{page.status}</p>
	<h1 class="glitch">
		{title}<span class="g a" aria-hidden="true">{title}</span><span class="g b" aria-hidden="true"
			>{title}</span
		>
	</h1>
	<p class="lead">{notFound ? copy.notFound.lead : copy.error.lead}</p>
	<div class="row">
		{#if notFound}
			{#if session.status === 'authenticated'}
				<Button href="/hub" size="lg">{copy.notFound.hub}</Button>
			{:else}
				<Button href="/" size="lg">{copy.notFound.home}</Button>
			{/if}
		{:else}
			<Button size="lg" onclick={() => location.reload()}>{copy.error.retry}</Button>
		{/if}
	</div>
</main>

<style>
	.wrap {
		position: relative;
		z-index: var(--z-content);
		display: grid;
		align-content: center;
		justify-items: start;
		gap: var(--sp-5);
		min-height: 100dvh;
		max-width: 900px;
		margin: 0 auto;
		padding: var(--sp-7) var(--sp-5);
	}
	.code {
		color: var(--flare);
		font-size: var(--fs-sm);
	}
	h1 {
		font-size: clamp(2.25rem, 6vw, 4.25rem);
		letter-spacing: -0.03em;
		max-width: 14ch;
	}
	.lead {
		color: var(--text-muted);
		font-size: var(--fs-lg);
	}

	/* Glitch: two offset copies (ion and flare) slice in and out. Purely decorative. */
	.glitch {
		position: relative;
	}
	.g {
		position: absolute;
		inset: 0;
		pointer-events: none;
	}
	.a {
		color: var(--ion);
		transform: translate(-2px, 0);
		clip-path: inset(0 0 100% 0);
		animation: slice-a 3.2s steps(1, end) infinite;
		mix-blend-mode: screen;
	}
	.b {
		color: var(--flare);
		transform: translate(2px, 0);
		clip-path: inset(0 0 100% 0);
		animation: slice-b 3.2s steps(1, end) infinite 0.12s;
		mix-blend-mode: screen;
	}
	@keyframes slice-a {
		0%,
		84%,
		100% {
			clip-path: inset(0 0 100% 0);
		}
		86% {
			clip-path: inset(12% 0 62% 0);
			transform: translate(-4px, 0);
		}
		90% {
			clip-path: inset(58% 0 18% 0);
			transform: translate(3px, 0);
		}
		94% {
			clip-path: inset(32% 0 44% 0);
			transform: translate(-2px, 0);
		}
	}
	@keyframes slice-b {
		0%,
		85%,
		100% {
			clip-path: inset(0 0 100% 0);
		}
		87% {
			clip-path: inset(70% 0 8% 0);
			transform: translate(4px, 0);
		}
		91% {
			clip-path: inset(20% 0 56% 0);
			transform: translate(-3px, 0);
		}
	}
</style>
