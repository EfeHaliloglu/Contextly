<!-- Segmented control on native radio inputs: arrow keys, labels and forms work for free. -->
<script lang="ts" generics="T extends string">
	let {
		label,
		options,
		value = $bindable(),
		onchange
	}: {
		label: string;
		options: { value: T; label: string }[];
		value: T;
		onchange?: (value: T) => void;
	} = $props();

	const name = $props.id();
</script>

<fieldset class="segmented">
	<legend class="mono">{label}</legend>
	<div class="track">
		{#each options as option (option.value)}
			<label class:active={value === option.value}>
				<input
					type="radio"
					{name}
					value={option.value}
					checked={value === option.value}
					onchange={() => {
						value = option.value;
						onchange?.(option.value);
					}}
				/>
				{option.label}
			</label>
		{/each}
	</div>
</fieldset>

<style>
	fieldset {
		margin: 0;
		padding: 0;
		border: 0;
		display: grid;
		gap: var(--sp-2);
	}
	legend {
		padding: 0;
		margin-bottom: var(--sp-2);
		color: var(--text-muted);
	}
	.track {
		display: inline-flex;
		flex-wrap: wrap;
		gap: 2px;
		padding: 3px;
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass);
		width: fit-content;
		max-width: 100%;
	}
	label {
		position: relative;
		display: inline-flex;
		align-items: center;
		min-height: 34px;
		padding: 0 var(--sp-3);
		border-radius: var(--radius-sm);
		font-size: var(--fs-xs);
		font-weight: 700;
		color: var(--text-muted);
		cursor: pointer;
		transition:
			background var(--dur) var(--ease-out),
			color var(--dur) var(--ease-out);
	}
	label:hover {
		color: var(--text);
	}
	label.active {
		background: var(--ion-soft);
		color: var(--text);
		box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--ion) 60%, transparent);
	}
	input {
		position: absolute;
		opacity: 0;
		inset: 0;
		margin: 0;
		cursor: pointer;
	}
	label:has(input:focus-visible) {
		outline: 2px solid var(--ion);
		outline-offset: 2px;
	}
</style>
