<script lang="ts">
	import { fetchHealth, type Health } from '#lib/api/health.ts';

	// Temporary M0 page: proves the SPA and the API share one origin.
	// The real landing page arrives in M7.
	let health = $state<Health | null>(null);

	$effect(() => {
		fetchHealth().then((h) => (health = h));
	});
</script>

<svelte:head>
	<title>Contextly</title>
</svelte:head>

<main>
	<p class="tag">CONTEXTLY · M0</p>
	<h1>Words make sense in context.</h1>
	<p class="status" aria-live="polite">
		{#if health === null}
			Checking the API…
		{:else if health.status === 'ok'}
			API online · database {health.database}
		{:else}
			API degraded · database {health.database}
		{/if}
	</p>
</main>

<style>
	:global(body) {
		margin: 0;
		min-height: 100vh;
		background: #070a0f;
		color: #e8eef6;
		font-family: system-ui, sans-serif;
	}
	main {
		max-width: 68ch;
		margin: 0 auto;
		padding: 20vh 24px;
	}
	.tag {
		font-family: ui-monospace, monospace;
		font-size: 13px;
		letter-spacing: 0.08em;
		color: #94a3b8;
	}
	h1 {
		font-size: clamp(34px, 6vw, 64px);
		line-height: 1.1;
		margin: 12px 0 24px;
	}
	.status {
		color: #4fe3f0;
	}
</style>
