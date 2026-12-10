<!-- Start page (first version). M7 replaces it with the full landing and the live demo question. -->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import { onMount } from 'svelte';
	import { session } from '#lib/auth/session.svelte.ts';
	import AuroraField from '#lib/components/AuroraField.svelte';
	import Button from '#lib/components/Button.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { decode } from '#lib/motion/motion.ts';

	onMount(() => {
		session.ensure().catch(() => {});
	});
</script>

<svelte:head><title>{copy.app.name} · {copy.app.tagline}</title></svelte:head>

<AuroraField />

<main class="hero">
	<p class="mono eyebrow">{copy.app.name}</p>
	<h1>
		<span class="visually-hidden">{copy.app.tagline}</span>
		<span aria-hidden="true" use:decode={copy.app.tagline}></span>
	</h1>
	<p class="lead">
		Short tests from real situations. When you miss, a clear, simple explanation. The words you
		miss go to your Lexicon, so you see them again before you forget.
	</p>
	<div class="row">
		{#if session.status === 'authenticated'}
			<Button href="/hub" size="lg">
				{copy.notFound.hub}
				<ArrowRight weight="bold" aria-hidden="true" />
			</Button>
		{:else}
			<Button href="/signup" size="lg">
				{copy.auth.signup}
				<ArrowRight weight="bold" aria-hidden="true" />
			</Button>
			<Button href="/login" size="lg" variant="secondary">{copy.auth.login}</Button>
		{/if}
	</div>
</main>

<style>
	.hero {
		position: relative;
		z-index: var(--z-content);
		display: grid;
		align-content: center;
		justify-items: start;
		gap: var(--sp-5);
		min-height: 100dvh;
		max-width: 1040px;
		margin: 0 auto;
		padding: var(--sp-7) var(--sp-5);
	}
	.eyebrow {
		color: var(--ion);
	}
	h1 {
		font-size: var(--fs-hero);
		letter-spacing: -0.035em;
		max-width: 13ch;
		min-height: 2.2em;
	}
	.lead {
		max-width: 52ch;
		font-size: var(--fs-lg);
		color: var(--text-muted);
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: var(--sp-3);
	}
</style>
