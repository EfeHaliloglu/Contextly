<!--
	Command palette (Ctrl K / ⌘K). ARIA combobox: focus stays in the input,
	arrows move the active option, Enter runs it, Esc closes.
-->
<script lang="ts">
	import MagnifyingGlass from 'phosphor-svelte/lib/MagnifyingGlass';
	import { copy } from '#lib/copy/en.ts';
	import { filterCommands, palette, type Command } from './palette.svelte.ts';

	let { commands }: { commands: Command[] } = $props();

	let dialog: HTMLDialogElement | undefined = $state();
	let input: HTMLInputElement | undefined = $state();
	let query = $state('');
	let active = $state(0);
	const id = $props.id();

	const results = $derived(filterCommands(commands, query));
	const groups = $derived(
		(['pages', 'tests', 'words', 'actions'] as const)
			.map((g) => ({ group: g, items: results.filter((c) => c.group === g) }))
			.filter((g) => g.items.length)
	);
	// Flat order as shown (grouped), for arrow keys.
	const flat = $derived(groups.flatMap((g) => g.items));

	$effect(() => {
		if (!dialog) return;
		if (palette.open && !dialog.open) {
			query = '';
			active = 0;
			dialog.showModal();
			input?.focus();
		} else if (!palette.open && dialog.open) {
			dialog.close();
		}
	});

	$effect(() => {
		void query;
		active = 0;
	});

	function onGlobalKey(event: KeyboardEvent) {
		if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
			event.preventDefault();
			palette.toggle();
		}
	}

	async function run(command: Command | undefined) {
		if (!command) return;
		palette.open = false;
		await command.run();
	}

	function onKey(event: KeyboardEvent) {
		if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
			event.preventDefault();
			if (!flat.length) return;
			const step = event.key === 'ArrowDown' ? 1 : -1;
			active = (active + step + flat.length) % flat.length;
			document.getElementById(`${id}-opt-${active}`)?.scrollIntoView({ block: 'nearest' });
		} else if (event.key === 'Enter') {
			event.preventDefault();
			void run(flat[active]);
		}
	}
</script>

<svelte:window onkeydown={onGlobalKey} />

<dialog
	bind:this={dialog}
	aria-label={copy.palette.title}
	onclose={() => (palette.open = false)}
	onclick={(e) => {
		if (e.target === dialog) palette.open = false;
	}}
>
	<div class="panel">
		<div class="search">
			<MagnifyingGlass aria-hidden="true" />
			<input
				bind:this={input}
				bind:value={query}
				type="text"
				role="combobox"
				aria-expanded="true"
				aria-controls="{id}-list"
				aria-activedescendant={flat.length ? `${id}-opt-${active}` : undefined}
				aria-autocomplete="list"
				aria-label={copy.palette.title}
				placeholder={copy.palette.placeholder}
				autocomplete="off"
				spellcheck="false"
				onkeydown={onKey}
			/>
			<kbd class="mono">Esc</kbd>
		</div>
		<div class="list" id="{id}-list" role="listbox" aria-label={copy.palette.title}>
			{#each groups as g (g.group)}
				<div role="group" aria-labelledby="{id}-g-{g.group}">
					<p class="mono heading" id="{id}-g-{g.group}" role="presentation">{copy.palette[g.group]}</p>
					{#each g.items as command (command.id)}
						{@const index = flat.indexOf(command)}
						<div
							id="{id}-opt-{index}"
							role="option"
							tabindex="-1"
							aria-selected={index === active}
							class="option"
							class:active={index === active}
							onpointermove={() => (active = index)}
							onclick={() => run(command)}
							onkeydown={() => {}}
						>
							<span>{command.label}</span>
							{#if command.hint}<span class="mono hint">{command.hint}</span>{/if}
						</div>
					{/each}
				</div>
			{:else}
				<p class="empty">{copy.palette.empty}</p>
			{/each}
		</div>
	</div>
</dialog>

<style>
	dialog {
		padding: 0;
		border: 0;
		margin: 12vh auto auto;
		width: min(620px, calc(100vw - 24px));
		background: transparent;
		color: var(--text);
	}
	dialog::backdrop {
		background: rgb(3 6 10 / 0.55);
		backdrop-filter: blur(6px);
	}
	dialog[open] .panel {
		animation: drop var(--dur) var(--ease-out);
	}
	.panel {
		border-radius: var(--radius-lg);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass-strong);
		backdrop-filter: blur(28px) saturate(150%);
		box-shadow: var(--shadow-panel), var(--glow-ion);
		overflow: hidden;
	}
	.search {
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		padding: 0 var(--sp-4);
		border-bottom: 1px solid var(--line);
		color: var(--ion);
		font-size: 1.2rem;
	}
	input {
		flex: 1;
		min-height: 56px;
		border: 0;
		background: transparent;
		font-size: var(--fs-md);
		color: var(--text);
	}
	input::placeholder {
		color: var(--text-muted);
	}
	input:focus-visible {
		outline: none;
	}
	kbd {
		padding: 2px 6px;
		border-radius: 4px;
		border: 1px solid var(--line-strong);
		color: var(--text-muted);
		font-size: 0.68rem;
	}
	.list {
		max-height: min(420px, 60vh);
		overflow-y: auto;
		padding: var(--sp-2);
	}
	.heading {
		margin: var(--sp-3) var(--sp-3) var(--sp-1);
		color: var(--text-muted);
		font-size: 0.68rem;
	}
	.option {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		min-height: 44px;
		padding: 0 var(--sp-3);
		border-radius: var(--radius-sm);
		cursor: pointer;
	}
	.option.active {
		background: var(--ion-soft);
		box-shadow: inset 2px 0 0 var(--ion);
	}
	.hint {
		color: var(--text-muted);
		font-size: 0.68rem;
	}
	.empty {
		padding: var(--sp-5) var(--sp-3);
		color: var(--text-muted);
		text-align: center;
	}
	@keyframes drop {
		from {
			opacity: 0;
			transform: translateY(-8px) scale(0.98);
		}
	}
</style>
