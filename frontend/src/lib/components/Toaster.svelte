<script lang="ts">
	import CheckCircle from 'phosphor-svelte/lib/CheckCircle';
	import Info from 'phosphor-svelte/lib/Info';
	import WarningCircle from 'phosphor-svelte/lib/WarningCircle';
	import X from 'phosphor-svelte/lib/X';
	import { fly } from 'svelte/transition';
	import { copy } from '#lib/copy/en.ts';
	import { dur } from '#lib/motion/motion.ts';
	import { toasts } from './toasts.svelte.ts';
</script>

<div class="region" role="status" aria-live="polite">
	{#each toasts.items as toast (toast.id)}
		<div class="toast {toast.tone}" transition:fly={{ y: 16, duration: dur(220) }}>
			<span class="icon" aria-hidden="true">
				{#if toast.tone === 'success'}<CheckCircle weight="duotone" />
				{:else if toast.tone === 'error'}<WarningCircle weight="duotone" />
				{:else}<Info weight="duotone" />{/if}
			</span>
			<p>{toast.message}</p>
			<button type="button" aria-label={copy.common.dismiss} onclick={() => toasts.dismiss(toast.id)}>
				<X aria-hidden="true" />
			</button>
		</div>
	{/each}
</div>

<style>
	.region {
		position: fixed;
		right: var(--sp-4);
		bottom: var(--sp-4);
		z-index: var(--z-toast);
		display: grid;
		gap: var(--sp-2);
		width: min(380px, calc(100vw - 32px));
	}
	.toast {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) var(--sp-3) var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass-strong);
		backdrop-filter: blur(20px);
		box-shadow: var(--shadow-panel);
		font-size: var(--fs-sm);
	}
	.icon {
		display: inline-flex;
		font-size: 1.3rem;
		color: var(--ion);
	}
	.success .icon {
		color: var(--pulse);
	}
	.error .icon {
		color: var(--flare);
	}
	.success {
		border-color: color-mix(in srgb, var(--pulse) 50%, transparent);
	}
	.error {
		border-color: color-mix(in srgb, var(--flare) 50%, transparent);
	}
	button {
		display: grid;
		place-items: center;
		width: 32px;
		height: 32px;
		border: 0;
		border-radius: var(--radius-sm);
		background: transparent;
		color: var(--text-muted);
	}
	button:hover {
		background: var(--ion-soft);
		color: var(--text);
	}
</style>
