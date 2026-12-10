<!--
	12-week activity map: one cell per day, columns are weeks (Mon at the top).
	Brightness = answers that day vs the daily goal. A day that met the goal is full signal.
-->
<script lang="ts">
	import { copy } from '#lib/copy/en.ts';

	let { days, goal }: { days: { date: string; count: number }[]; goal: number } = $props();

	function level(count: number): 0 | 1 | 2 | 3 | 4 {
		if (count <= 0) return 0;
		const ratio = count / Math.max(1, goal);
		if (ratio >= 1) return 4;
		if (ratio >= 0.5) return 3;
		if (ratio >= 0.25) return 2;
		return 1;
	}

	const fmt = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
	const active = $derived(days.filter((d) => d.count > 0).length);
	const total = $derived(days.reduce((sum, d) => sum + d.count, 0));
	// Pad the start so the first column begins on a Monday.
	const lead = $derived(days.length ? (new Date(days[0].date).getUTCDay() + 6) % 7 : 0);
</script>

<figure class="heatmap">
	<figcaption class="mono">{copy.heatmap.title}</figcaption>
	<div class="grid" role="img" aria-label={copy.heatmap.summary(active, total)}>
		{#each { length: lead } as _, i (`pad-${i}`)}
			<span class="cell pad" aria-hidden="true"></span>
		{/each}
		{#each days as day (day.date)}
			<span
				class="cell l{level(day.count)}"
				title={copy.heatmap.cell(fmt.format(new Date(day.date)), day.count)}
				aria-hidden="true"
			></span>
		{/each}
	</div>
	<div class="legend mono" aria-hidden="true">
		<span>{copy.heatmap.less}</span>
		{#each [0, 1, 2, 3, 4] as l (l)}<span class="cell l{l}"></span>{/each}
		<span>{copy.heatmap.more}</span>
	</div>
</figure>

<style>
	.heatmap {
		display: grid;
		gap: var(--sp-3);
		margin: 0;
	}
	figcaption {
		color: var(--text-muted);
	}
	.grid {
		display: grid;
		grid-template-rows: repeat(7, 1fr);
		grid-auto-flow: column;
		grid-auto-columns: 1fr;
		gap: 4px;
		max-width: 420px;
	}
	.cell {
		aspect-ratio: 1;
		border-radius: 3px;
		background: var(--heat-0);
	}
	.pad {
		background: transparent;
	}
	.l1 {
		background: var(--heat-1);
	}
	.l2 {
		background: var(--heat-2);
	}
	.l3 {
		background: var(--heat-3);
	}
	.l4 {
		background: var(--heat-4);
		box-shadow: 0 0 8px -1px var(--heat-4);
	}
	.legend {
		display: flex;
		align-items: center;
		gap: 4px;
		font-size: 0.68rem;
		color: var(--text-muted);
	}
	.legend .cell {
		width: 12px;
	}
	.legend span:first-child {
		margin-right: 4px;
	}
	.legend span:last-child {
		margin-left: 4px;
	}
</style>
