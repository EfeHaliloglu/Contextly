<script lang="ts">
	import type { Snippet } from 'svelte';

	let {
		tone = 'neutral',
		children
	}: { tone?: 'neutral' | 'ion' | 'signal' | 'pulse' | 'flare'; children: Snippet } = $props();
</script>

<span class="tag {tone}">{@render children()}</span>

<style>
	.tag {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		height: 24px;
		padding: 0 10px;
		border-radius: var(--radius-pill);
		border: 1px solid var(--line-strong);
		font-family: var(--font-mono);
		font-size: 0.75rem;
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
		white-space: nowrap;
	}
	.ion {
		color: var(--ion);
		border-color: color-mix(in srgb, var(--ion) 45%, transparent);
		background: var(--ion-soft);
	}
	.signal {
		color: var(--signal-ink);
		border-color: color-mix(in srgb, var(--signal-ink) 45%, transparent);
		background: var(--signal-soft);
	}
	.pulse {
		color: var(--pulse);
		border-color: color-mix(in srgb, var(--pulse) 45%, transparent);
		background: var(--pulse-soft);
	}
	.flare {
		color: var(--flare);
		border-color: color-mix(in srgb, var(--flare) 45%, transparent);
		background: var(--flare-soft);
	}
</style>
