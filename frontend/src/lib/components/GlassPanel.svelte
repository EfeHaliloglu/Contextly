<!--
	Glass panel: blurred surface, a thin light edge (top-left), and a soft spotlight
	that follows the pointer. Falls back to a solid panel with reduced transparency.
-->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLAttributes } from 'svelte/elements';
	import { spotlight } from '#lib/motion/motion.ts';

	type Props = HTMLAttributes<HTMLElement> & {
		as?: 'div' | 'section' | 'article' | 'aside';
		padding?: string;
		glow?: 'none' | 'ion' | 'pulse' | 'flare';
		children: Snippet;
	};

	let { as = 'div', padding = 'var(--sp-5)', glow = 'none', children, ...rest }: Props = $props();
</script>

<svelte:element
	this={as}
	class="glass glow-{glow}"
	style:--pad={padding}
	use:spotlight
	{...rest}
>
	{@render children()}
</svelte:element>

<style>
	.glass {
		--mx: 50%;
		--my: -200px;
		position: relative;
		padding: var(--pad);
		border-radius: var(--radius-lg);
		background:
			radial-gradient(420px circle at var(--mx) var(--my), var(--ion-soft), transparent 60%),
			var(--panel-glass);
		backdrop-filter: blur(22px) saturate(140%);
		-webkit-backdrop-filter: blur(22px) saturate(140%);
		border: 1px solid var(--line);
		box-shadow: var(--shadow-panel);
		transition:
			box-shadow var(--dur) var(--ease-out),
			border-color var(--dur) var(--ease-out);
	}
	/* Light edge: a 1px gradient border drawn with a mask. */
	.glass::before {
		content: '';
		position: absolute;
		inset: 0;
		padding: 1px;
		border-radius: inherit;
		background: var(--edge-light);
		mask:
			linear-gradient(#000 0 0) content-box exclude,
			linear-gradient(#000 0 0);
		pointer-events: none;
	}
	.glow-ion {
		box-shadow: var(--shadow-panel), var(--glow-ion);
	}
	.glow-pulse {
		box-shadow: var(--shadow-panel), var(--glow-pulse);
	}
	.glow-flare {
		box-shadow: var(--shadow-panel), var(--glow-flare);
	}
</style>
