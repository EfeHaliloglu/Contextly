<!--
	Skill radar: accuracy per question type on six spokes. A skill not tried yet has a
	hollow marker at the centre. The figure has a text summary for screen readers.
-->
<script lang="ts">
	import { copy } from '#lib/copy/en.ts';
	import type { QuestionKind } from '#lib/types/quiz.ts';

	let {
		skills
	}: { skills: { kind: QuestionKind; answered: number; correct: number }[] } = $props();

	// Wide enough for the side labels ("EVERYDAY TALK") on both sides.
	const W = 340;
	const H = 250;
	const C = W / 2;
	const CY = H / 2;
	const R = 78;
	const n = $derived(skills.length);
	const angle = (i: number) => -Math.PI / 2 + (i / n) * Math.PI * 2;
	const at = (i: number, r: number) => [C + Math.cos(angle(i)) * r, CY + Math.sin(angle(i)) * r];
	const value = (s: { answered: number; correct: number }) => (s.answered ? s.correct / s.answered : 0);

	const shape = $derived(
		skills
			.map((s, i) => at(i, Math.max(0.06, value(s)) * R))
			.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`)
			.join(' ') + 'Z'
	);
	const tried = $derived(skills.some((s) => s.answered > 0));
	const summary = $derived(
		copy.hub.skillsSummary(
			skills
				.map((s) =>
					copy.hub.skillPart(copy.kinds[s.kind], s.answered ? Math.round(value(s) * 100) : null)
				)
				.join(', ')
		)
	);
</script>

<figure class="radar">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label={summary}>
		{#each [0.25, 0.5, 0.75, 1] as ring (ring)}
			<polygon
				class="ring"
				points={skills.map((_, i) => at(i, ring * R).join(',')).join(' ')}
			/>
		{/each}
		{#each skills as _, i (i)}
			{@const [x, y] = at(i, R)}
			<line class="spoke" x1={C} y1={CY} x2={x} y2={y} />
		{/each}
		{#if tried}<path class="shape" d={shape} />{/if}
		{#each skills as s, i (s.kind)}
			{@const [x, y] = at(i, Math.max(0.06, value(s)) * R)}
			{@const [lx, ly] = at(i, R + 22)}
			<circle class="dot" class:hollow={!s.answered} cx={x} cy={y} r="3.5" />
			<text
				class="label"
				x={lx}
				y={ly}
				text-anchor={Math.abs(lx - C) < 4 ? 'middle' : lx > C ? 'start' : 'end'}
				dominant-baseline="middle"
			>
				{copy.kinds[s.kind]}
				<tspan class="pct" x={lx} dy="13">{s.answered ? `${Math.round(value(s) * 100)}%` : '–'}</tspan>
			</text>
		{/each}
	</svg>
</figure>

<style>
	.radar {
		margin: 0;
		display: grid;
		place-items: center;
	}
	svg {
		width: 100%;
		max-width: 400px;
		height: auto;
		overflow: visible;
	}
	.ring {
		fill: none;
		stroke: var(--line-strong);
	}
	.spoke {
		stroke: var(--line);
	}
	.shape {
		fill: color-mix(in srgb, var(--signal) 22%, transparent);
		stroke: var(--signal-ink);
		stroke-width: 1.5;
		stroke-linejoin: round;
		filter: drop-shadow(0 0 10px var(--signal-soft));
	}
	.dot {
		fill: var(--signal-ink);
	}
	.dot.hollow {
		fill: var(--void);
		stroke: var(--text-muted);
	}
	.label {
		font-family: var(--font-mono);
		font-size: 10px;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		fill: var(--text-muted);
	}
	.pct {
		font-size: 11.5px;
		fill: var(--text);
	}
</style>
