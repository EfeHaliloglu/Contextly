<script lang="ts">
	import Eye from 'phosphor-svelte/lib/Eye';
	import EyeSlash from 'phosphor-svelte/lib/EyeSlash';
	import type { HTMLInputAttributes } from 'svelte/elements';
	import { copy } from '#lib/copy/en.ts';

	type Props = Omit<HTMLInputAttributes, 'value'> & {
		label: string;
		value?: string;
		hint?: string;
		error?: string | null;
	};

	let { label, value = $bindable(''), hint, error = null, type = 'text', ...rest }: Props = $props();

	const id = $props.id();
	let reveal = $state(false);
	const describedBy = $derived(
		[hint ? `${id}-hint` : null, error ? `${id}-error` : null].filter(Boolean).join(' ') ||
			undefined
	);
</script>

<div class="field" class:invalid={!!error}>
	<label for={id}>{label}</label>
	<div class="control">
		<input
			{id}
			type={type === 'password' && reveal ? 'text' : type}
			bind:value
			aria-invalid={error ? true : undefined}
			aria-describedby={describedBy}
			{...rest}
		/>
		{#if type === 'password'}
			<button
				type="button"
				class="reveal"
				aria-label={reveal ? copy.common.hidePassword : copy.common.showPassword}
				aria-pressed={reveal}
				onclick={() => (reveal = !reveal)}
			>
				{#if reveal}<EyeSlash aria-hidden="true" />{:else}<Eye aria-hidden="true" />{/if}
			</button>
		{/if}
	</div>
	{#if hint}<p id="{id}-hint" class="hint">{hint}</p>{/if}
	{#if error}<p id="{id}-error" class="error" role="alert">{error}</p>{/if}
</div>

<style>
	.field {
		display: grid;
		gap: var(--sp-2);
	}
	label {
		font-family: var(--font-mono);
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	.control {
		position: relative;
	}
	input {
		width: 100%;
		min-height: 48px;
		padding: 0 var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass);
		backdrop-filter: blur(12px);
		color: var(--text);
		transition:
			border-color var(--dur) var(--ease-out),
			box-shadow var(--dur) var(--ease-out);
	}
	input::placeholder {
		color: var(--text-muted);
	}
	input:hover {
		border-color: color-mix(in srgb, var(--ion) 45%, var(--line-strong));
	}
	input:focus-visible {
		outline: none;
		border-color: var(--ion);
		box-shadow: var(--glow-ion);
	}
	.invalid input {
		border-color: var(--flare);
	}
	.reveal {
		position: absolute;
		right: 6px;
		top: 50%;
		translate: 0 -50%;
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
	.reveal:hover {
		color: var(--text);
		background: var(--ion-soft);
	}
	.control:has(.reveal) input {
		padding-right: 48px;
	}
	.hint {
		font-size: var(--fs-xs);
		color: var(--text-muted);
	}
	.error {
		font-size: var(--fs-xs);
		color: var(--flare);
	}
</style>
