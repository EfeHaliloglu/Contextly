<!-- Live password strength: four cells that charge up, plus a word (never color alone). -->
<script lang="ts">
	import { passwordScore } from '#lib/auth/strength.ts';
	import { copy } from '#lib/copy/en.ts';

	let { password }: { password: string } = $props();

	const score = $derived(passwordScore(password));
	const tone = $derived(score <= 1 ? 'low' : score === 2 ? 'mid' : 'high');
</script>

<div class="meter {tone}" class:empty={password.length === 0}>
	<div class="cells" aria-hidden="true">
		{#each [1, 2, 3, 4] as cell (cell)}
			<span class:on={score >= cell}></span>
		{/each}
	</div>
	<p class="mono" aria-live="polite">
		<span class="visually-hidden">{copy.auth.strengthLabel}:</span>
		{password.length ? copy.auth.strength[score] : ''}
	</p>
</div>

<style>
	.meter {
		--tone: var(--flare);
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		min-height: 20px;
	}
	.mid {
		--tone: var(--signal-ink);
	}
	.high {
		--tone: var(--pulse);
	}
	.cells {
		display: grid;
		grid-template-columns: repeat(4, 1fr);
		gap: 4px;
		flex: 1;
	}
	span {
		height: 4px;
		border-radius: 2px;
		background: var(--line-strong);
		transition:
			background var(--dur) var(--ease-out),
			box-shadow var(--dur) var(--ease-out);
	}
	span.on {
		background: var(--tone);
		box-shadow: 0 0 10px -2px var(--tone);
	}
	p {
		min-width: 10ch;
		text-align: right;
		color: var(--tone);
		font-size: 0.7rem;
	}
	.empty p {
		color: var(--text-muted);
	}
</style>
