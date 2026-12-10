<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';

	type Props = HTMLButtonAttributes & {
		variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
		size?: 'sm' | 'md' | 'lg';
		loading?: boolean;
		href?: string;
		icon?: Snippet;
		children?: Snippet;
	};

	let {
		variant = 'primary',
		size = 'md',
		loading = false,
		href,
		icon,
		children,
		disabled,
		type = 'button',
		...rest
	}: Props = $props();
</script>

{#if href}
	<a {href} class="btn {variant} {size}" aria-disabled={disabled || undefined}>
		{#if icon}<span class="icon" aria-hidden="true">{@render icon()}</span>{/if}
		{@render children?.()}
	</a>
{:else}
	<button
		{type}
		class="btn {variant} {size}"
		disabled={disabled || loading}
		aria-busy={loading || undefined}
		{...rest}
	>
		{#if loading}
			<span class="spinner" aria-hidden="true"></span>
		{:else if icon}
			<span class="icon" aria-hidden="true">{@render icon()}</span>
		{/if}
		{@render children?.()}
	</button>
{/if}

<style>
	.btn {
		--h: 44px;
		position: relative;
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: var(--sp-2);
		min-height: var(--h);
		padding: 0 var(--sp-5);
		border: 1px solid transparent;
		border-radius: var(--radius);
		font-family: var(--font-body);
		font-weight: 700;
		font-size: var(--fs-sm);
		letter-spacing: 0.01em;
		text-decoration: none;
		white-space: nowrap;
		isolation: isolate;
		transition:
			transform var(--dur-fast) var(--ease-out),
			box-shadow var(--dur) var(--ease-out),
			background-color var(--dur) var(--ease-out),
			border-color var(--dur) var(--ease-out),
			color var(--dur) var(--ease-out);
	}
	.sm {
		--h: 36px;
		padding: 0 var(--sp-4);
		font-size: var(--fs-xs);
	}
	.lg {
		--h: 52px;
		padding: 0 var(--sp-6);
		font-size: var(--fs-md);
	}
	.btn:active:not(:disabled) {
		transform: scale(0.98);
	}
	.btn:disabled,
	.btn[aria-disabled='true'] {
		opacity: 0.5;
		cursor: not-allowed;
	}

	.primary {
		background: var(--ion);
		color: var(--on-ion);
	}
	.primary:hover:not(:disabled) {
		box-shadow: var(--glow-ion);
	}
	/* A sweep of light across the primary button on hover. */
	.primary::after {
		content: '';
		position: absolute;
		inset: 0;
		z-index: -1;
		border-radius: inherit;
		background: linear-gradient(
			100deg,
			transparent 30%,
			rgb(255 255 255 / 0.45) 50%,
			transparent 70%
		);
		background-size: 250% 100%;
		background-position: 120% 0;
		opacity: 0;
		transition:
			background-position 700ms var(--ease-out),
			opacity var(--dur);
	}
	.primary:hover:not(:disabled)::after {
		opacity: 0.6;
		background-position: -20% 0;
	}

	.secondary {
		background: var(--panel-glass);
		border-color: var(--line-strong);
		color: var(--text);
		backdrop-filter: blur(12px);
	}
	.secondary:hover:not(:disabled) {
		border-color: var(--ion);
		box-shadow: var(--glow-ion);
	}

	.ghost {
		background: transparent;
		color: var(--text);
	}
	.ghost:hover:not(:disabled) {
		background: var(--ion-soft);
	}

	.danger {
		background: transparent;
		border-color: var(--flare);
		color: var(--flare);
	}
	.danger:hover:not(:disabled) {
		background: var(--flare-soft);
		box-shadow: var(--glow-flare);
	}

	.icon {
		display: inline-flex;
		font-size: 1.15em;
	}
	.spinner {
		width: 1em;
		height: 1em;
		border-radius: 50%;
		border: 2px solid currentColor;
		border-right-color: transparent;
		animation: spin 700ms linear infinite;
	}
	@keyframes spin {
		to {
			transform: rotate(360deg);
		}
	}
</style>
