<!-- Login and sign-up: one glass panel in the middle of the aurora. -->
<script lang="ts">
	import AuroraField from '#lib/components/AuroraField.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<AuroraField />

<div class="frame">
	<a class="brand" href="/">
		<svg viewBox="0 0 64 64" aria-hidden="true">
			<path d="M42 21a15 15 0 1 0 0 22" />
			<circle cx="44" cy="32" r="5" />
		</svg>
		<span>{copy.app.name}</span>
	</a>
	<main id="main">
		{@render children()}
	</main>
	<p class="mono tagline">{copy.app.tagline}</p>
</div>

<style>
	.frame {
		position: relative;
		z-index: var(--z-content);
		display: grid;
		grid-template-rows: auto 1fr auto;
		justify-items: center;
		gap: var(--sp-6);
		min-height: 100dvh;
		padding: var(--sp-6) var(--sp-4);
	}
	main {
		display: grid;
		align-content: center;
		width: min(440px, 100%);
		view-transition-name: page;
	}
	.brand {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-3);
		color: var(--text);
		text-decoration: none;
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--fs-lg);
		letter-spacing: -0.02em;
	}
	.brand svg {
		width: 34px;
	}
	.brand path {
		fill: none;
		stroke: var(--ion);
		stroke-width: 6;
		stroke-linecap: round;
	}
	.brand circle {
		fill: var(--signal-ink);
	}
	.tagline {
		color: var(--text-muted);
	}
</style>
