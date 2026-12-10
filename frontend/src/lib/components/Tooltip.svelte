<!--
	Tooltip: shown on hover and keyboard focus. The trigger gets aria-describedby
	through the snippet argument: {#snippet children(describedby)}<button aria-describedby={describedby}>…
-->
<script lang="ts">
	import type { Snippet } from 'svelte';

	let { text, children }: { text: string; children: Snippet<[string]> } = $props();
	const id = $props.id();
</script>

<span class="wrap">
	{@render children(id)}
	<span {id} role="tooltip" class="tip">{text}</span>
</span>

<style>
	.wrap {
		position: relative;
		display: inline-flex;
	}
	.tip {
		position: absolute;
		bottom: calc(100% + 10px);
		left: 50%;
		translate: -50% 4px;
		z-index: var(--z-overlay);
		width: max-content;
		max-width: 240px;
		padding: 6px 10px;
		border-radius: var(--radius-sm);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass-strong);
		backdrop-filter: blur(14px);
		box-shadow: var(--shadow-panel);
		font-size: var(--fs-xs);
		color: var(--text);
		pointer-events: none;
		opacity: 0;
		transition:
			opacity var(--dur-fast) var(--ease-out),
			translate var(--dur-fast) var(--ease-out);
	}
	.wrap:hover .tip,
	.wrap:focus-within .tip {
		opacity: 1;
		translate: -50% 0;
	}
</style>
