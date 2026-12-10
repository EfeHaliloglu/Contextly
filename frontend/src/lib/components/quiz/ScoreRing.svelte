<!-- Score ring: the arc fills and the number counts up to the score (instant with reduced motion). -->
<script lang="ts">
	import { copy } from '#lib/copy/en.ts';
	import { DURATION, reduced } from '#lib/motion/motion.ts';

	let { score, total }: { score: number; total: number } = $props();

	const R = 70;
	const C = 2 * Math.PI * R;
	let shown = $state(0);

	$effect(() => {
		const target = score;
		if (reduced()) {
			shown = target;
			return;
		}
		shown = 0;
		const start = performance.now();
		let frame = requestAnimationFrame(function step(now) {
			const t = Math.min(1, (now - start) / DURATION.count);
			const eased = 1 - Math.pow(1 - t, 3);
			shown = eased * target;
			if (t < 1) frame = requestAnimationFrame(step);
		});
		return () => cancelAnimationFrame(frame);
	});

	const ratio = $derived(total ? shown / total : 0);
	const tone = $derived(score / Math.max(1, total) >= 0.75 ? 'pulse' : score / Math.max(1, total) >= 0.5 ? 'ion' : 'flare');
</script>

<figure class="ring {tone}" role="img" aria-label={copy.results.score(score, total)}>
	<svg viewBox="0 0 180 180" aria-hidden="true">
		<circle class="track" cx="90" cy="90" r={R} />
		<circle
			class="arc"
			cx="90"
			cy="90"
			r={R}
			stroke-dasharray={C}
			stroke-dashoffset={C * (1 - ratio)}
			transform="rotate(-90 90 90)"
		/>
	</svg>
	<figcaption aria-hidden="true">
		<span class="num">{Math.round(shown)}</span><span class="of">/{total}</span>
	</figcaption>
</figure>

<style>
	.ring {
		--tone: var(--pulse);
		position: relative;
		display: grid;
		place-items: center;
		width: 200px;
		aspect-ratio: 1;
		margin: 0;
	}
	.ion {
		--tone: var(--ion);
	}
	.flare {
		--tone: var(--flare);
	}
	svg {
		position: absolute;
		inset: 0;
		overflow: visible;
	}
	.track {
		fill: none;
		stroke: var(--line-strong);
		stroke-width: 8;
	}
	.arc {
		fill: none;
		stroke: var(--tone);
		stroke-width: 8;
		stroke-linecap: round;
		filter: drop-shadow(0 0 10px var(--tone));
	}
	figcaption {
		position: relative;
		font-family: var(--font-display);
		line-height: 1;
	}
	.num {
		font-size: var(--fs-3xl);
		font-weight: 600;
		letter-spacing: -0.03em;
	}
	.of {
		font-size: var(--fs-lg);
		color: var(--text-muted);
	}
</style>
