<!-- Dialog on the native <dialog>: focus trap, Esc to close and inert background for free. -->
<script lang="ts">
	import X from 'phosphor-svelte/lib/X';
	import type { Snippet } from 'svelte';
	import { copy } from '#lib/copy/en.ts';

	let {
		open = $bindable(false),
		title,
		children,
		actions
	}: { open?: boolean; title: string; children: Snippet; actions?: Snippet } = $props();

	let dialog: HTMLDialogElement | undefined = $state();
	const id = $props.id();

	$effect(() => {
		if (!dialog) return;
		if (open && !dialog.open) dialog.showModal();
		if (!open && dialog.open) dialog.close();
	});
</script>

<dialog
	bind:this={dialog}
	aria-labelledby="{id}-title"
	onclose={() => (open = false)}
	onclick={(e) => {
		if (e.target === dialog) open = false; // click on the backdrop
	}}
>
	<div class="panel">
		<header>
			<h2 id="{id}-title">{title}</h2>
			<button class="close" type="button" aria-label={copy.common.close} onclick={() => (open = false)}>
				<X aria-hidden="true" />
			</button>
		</header>
		<div class="body">{@render children()}</div>
		{#if actions}<footer>{@render actions()}</footer>{/if}
	</div>
</dialog>

<style>
	dialog {
		padding: 0;
		border: 0;
		background: transparent;
		color: var(--text);
		max-width: min(520px, calc(100vw - 32px));
		width: 100%;
	}
	dialog::backdrop {
		background: rgb(3 6 10 / 0.6);
		backdrop-filter: blur(6px);
	}
	dialog[open] .panel {
		animation: rise var(--dur-page) var(--ease-out);
	}
	.panel {
		border-radius: var(--radius-lg);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass-strong);
		backdrop-filter: blur(24px) saturate(140%);
		box-shadow: var(--shadow-panel), var(--glow-ion);
		padding: var(--sp-5);
	}
	header {
		display: flex;
		align-items: start;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-4);
	}
	h2 {
		font-size: var(--fs-lg);
	}
	.close {
		display: grid;
		place-items: center;
		width: 36px;
		height: 36px;
		border: 0;
		border-radius: var(--radius-sm);
		background: transparent;
		color: var(--text-muted);
		font-size: 1.1rem;
	}
	.close:hover {
		color: var(--text);
		background: var(--ion-soft);
	}
	.body {
		color: var(--text-muted);
	}
	footer {
		display: flex;
		justify-content: flex-end;
		gap: var(--sp-3);
		margin-top: var(--sp-5);
	}
	@keyframes rise {
		from {
			opacity: 0;
			transform: translateY(12px) scale(0.97);
		}
	}
</style>
