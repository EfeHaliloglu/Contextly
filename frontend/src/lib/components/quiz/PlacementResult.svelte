<!--
	Placement result: the level, what it means in plain English, and the walk the
	questions took (a small step chart: up after a right answer, down after a wrong one).
-->
<script lang="ts">
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { Level, Placement } from '#lib/types/quiz.ts';

	let { result }: { result: Placement } = $props();

	const LEVELS: Level[] = ['A1', 'A2', 'B1', 'B2', 'C1'];
	const meaning = $derived(copy.placement.levels[result.level]);

	// Chart geometry (viewBox units).
	const W = 320;
	const H = 150;
	const PAD = { l: 30, r: 10, t: 10, b: 12 };
	const x = (i: number, n: number) => PAD.l + (n <= 1 ? 0 : (i / (n - 1)) * (W - PAD.l - PAD.r));
	const y = (level: Level) => H - PAD.b - (LEVELS.indexOf(level) / 4) * (H - PAD.t - PAD.b);
	const points = $derived(result.steps.map((s, i) => ({ ...s, cx: x(i, result.steps.length), cy: y(s.level) })));
	const path = $derived(points.map((p, i) => `${i ? 'L' : 'M'}${p.cx.toFixed(1)},${p.cy.toFixed(1)}`).join(' '));
	const summary = $derived(
		copy.placement.walkSummary(
			result.steps
				.map((s) => `${s.level} ${s.is_correct ? copy.placement.stepRight : copy.placement.stepWrong}`)
				.join(', ')
		)
	);
</script>

<GlassPanel as="section" glow="pulse" aria-labelledby="placement-level">
	<div class="result">
		<div class="badge" aria-hidden="true">
			<span class="ring"></span>
			<span class="glyph">{result.level}</span>
		</div>
		<div class="text">
			<p class="mono eyebrow">{copy.placement.resultEyebrow}</p>
			<h2 id="placement-level">{result.level} · {meaning.name}</h2>
			<p class="body">{meaning.body}</p>
			<p class="muted">{copy.placement.resultLead}</p>
			<div class="row">
				<Button href="/tests?level={result.level}" size="lg">
					{copy.placement.firstTest}
					<ArrowRight weight="bold" aria-hidden="true" />
				</Button>
				<Button href="/hub" variant="secondary" size="lg">{copy.placement.toHub}</Button>
			</div>
		</div>
	</div>

	<figure class="walk">
		<figcaption class="mono">{copy.placement.walk}</figcaption>
		<svg viewBox="0 0 {W} {H}" role="img" aria-label={summary}>
			{#each LEVELS as level (level)}
				<line class="grid" class:target={level === result.level} x1={PAD.l} x2={W - PAD.r} y1={y(level)} y2={y(level)} />
				<text class="axis" x={PAD.l - 8} y={y(level) + 3.5} text-anchor="end">{level}</text>
			{/each}
			<path class="line" d={path} />
			{#each points as p, i (i)}
				{#if p.is_correct}
					<circle class="right" cx={p.cx} cy={p.cy} r="4.5" />
				{:else}
					<path class="wrong" d="M{p.cx - 3.5},{p.cy - 3.5}L{p.cx + 3.5},{p.cy + 3.5}M{p.cx + 3.5},{p.cy - 3.5}L{p.cx - 3.5},{p.cy + 3.5}" />
				{/if}
			{/each}
		</svg>
	</figure>
</GlassPanel>

<style>
	.result {
		display: grid;
		grid-template-columns: auto 1fr;
		gap: var(--sp-6);
		align-items: center;
	}
	.badge {
		position: relative;
		display: grid;
		place-items: center;
		width: 148px;
		aspect-ratio: 1;
	}
	.ring {
		position: absolute;
		inset: 0;
		border-radius: 50%;
		border: 1px solid color-mix(in srgb, var(--pulse) 55%, transparent);
		background: radial-gradient(circle at 40% 35%, var(--pulse-soft), transparent 70%);
		box-shadow:
			0 0 40px -8px color-mix(in srgb, var(--pulse) 50%, transparent),
			inset 0 0 24px -6px color-mix(in srgb, var(--pulse) 45%, transparent);
	}
	.glyph {
		font-family: var(--font-display);
		font-size: 3.5rem;
		line-height: 1;
		color: var(--pulse);
	}
	.text {
		display: grid;
		gap: var(--sp-3);
		justify-items: start;
	}
	.eyebrow {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	h2 {
		font-size: var(--fs-2xl);
		line-height: var(--lh-tight);
	}
	.body {
		font-size: var(--fs-md);
		max-width: 56ch;
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: var(--sp-2);
	}
	.walk {
		margin: var(--sp-6) 0 0;
		display: grid;
		gap: var(--sp-3);
	}
	figcaption {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	svg {
		width: 100%;
		max-width: 640px;
		height: auto;
		overflow: visible;
	}
	.grid {
		stroke: var(--line-strong);
		stroke-dasharray: 2 4;
	}
	.grid.target {
		stroke: var(--pulse);
		stroke-dasharray: none;
		opacity: 0.6;
	}
	.axis {
		font-family: var(--font-mono);
		font-size: 9px;
		fill: var(--text-muted);
	}
	.line {
		fill: none;
		stroke: var(--ion);
		stroke-width: 1.6;
		stroke-linejoin: round;
	}
	.right {
		fill: var(--pulse);
		stroke: var(--void);
		stroke-width: 1.5;
	}
	.wrong {
		stroke: var(--flare);
		stroke-width: 2.4;
		stroke-linecap: round;
	}
	@media (max-width: 640px) {
		.result {
			grid-template-columns: 1fr;
			justify-items: start;
		}
		.badge {
			width: 112px;
		}
		.glyph {
			font-size: 2.6rem;
		}
	}
</style>
