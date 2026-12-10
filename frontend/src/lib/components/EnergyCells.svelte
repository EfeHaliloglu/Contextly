<!-- Progress as energy cells: one per question; each "charges" green or red when answered. -->
<script lang="ts">
	import { copy } from '#lib/copy/en.ts';
	import type { CellState } from '#lib/types/quiz.ts';

	let { cells }: { cells: CellState[] } = $props();

	const current = $derived(cells.indexOf('current'));
	const done = $derived(cells.filter((c) => c === 'correct' || c === 'wrong').length);
</script>

<div class="energy">
	<p class="visually-hidden">
		{copy.question.progress(current >= 0 ? current + 1 : done, cells.length)}
	</p>
	<ol style:--count={cells.length}>
		{#each cells as cell, i (i)}
			<li class={cell}>
				<span class="visually-hidden">{i + 1}: {copy.cell[cell]}</span>
			</li>
		{/each}
	</ol>
</div>

<style>
	ol {
		display: grid;
		grid-template-columns: repeat(var(--count), 1fr);
		gap: 6px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	li {
		position: relative;
		height: 8px;
		border-radius: 3px;
		background: var(--line-strong);
		overflow: hidden;
	}
	li::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: inherit;
		transform-origin: left;
		transform: scaleX(0);
	}
	.correct::after,
	.wrong::after {
		transform: scaleX(1);
		animation: charge 400ms var(--ease-out);
	}
	.correct::after {
		background: var(--pulse);
		box-shadow: 0 0 12px var(--pulse);
	}
	.wrong::after {
		background: var(--flare);
		box-shadow: 0 0 12px var(--flare);
	}
	.current {
		background: color-mix(in srgb, var(--ion) 35%, var(--line-strong));
		outline: 1px solid var(--ion);
		outline-offset: 2px;
	}
	.current::after {
		transform: scaleX(1);
		background: linear-gradient(90deg, transparent, var(--ion), transparent);
		background-size: 50% 100%;
		background-repeat: no-repeat;
		animation: scan 1.8s var(--ease-in-out) infinite;
		opacity: 0.8;
	}
	@keyframes charge {
		from {
			transform: scaleX(0);
		}
	}
	@keyframes scan {
		from {
			background-position: -60% 0;
		}
		to {
			background-position: 160% 0;
		}
	}
</style>
