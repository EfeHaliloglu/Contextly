<!-- Streak orb: a sphere of light. The ring fills with today's goal; it glows when the goal is met. -->
<script lang="ts">
	import { copy } from '#lib/copy/en.ts';

	let { days, progress }: { days: number; progress: number } = $props();

	const R = 52;
	const C = 2 * Math.PI * R;
	const clamped = $derived(Math.max(0, Math.min(1, progress)));
	const complete = $derived(clamped >= 1);
	const id = $props.id();
</script>

<div class="orb" class:complete role="img" aria-label={copy.streak.label(days, Math.round(clamped * 100))}>
	<svg viewBox="0 0 120 120" aria-hidden="true">
		<defs>
			<radialGradient id="{id}-core" cx="38%" cy="32%" r="70%">
				<stop offset="0%" style="stop-color: var(--signal); stop-opacity: 0.55" />
				<stop offset="45%" style="stop-color: var(--ion); stop-opacity: 0.18" />
				<stop offset="100%" style="stop-color: var(--ion); stop-opacity: 0" />
			</radialGradient>
		</defs>
		<circle cx="60" cy="60" r="44" fill="url(#{id}-core)" />
		<circle class="track" cx="60" cy="60" r={R} />
		<circle
			class="ring"
			cx="60"
			cy="60"
			r={R}
			stroke-dasharray={C}
			stroke-dashoffset={C * (1 - clamped)}
			transform="rotate(-90 60 60)"
		/>
	</svg>
	<span class="caption" aria-hidden="true">
		<span class="count">{days}</span>
		<span class="mono label">{copy.streak.days(days)}</span>
	</span>
</div>

<style>
	.orb {
		position: relative;
		display: grid;
		place-items: center;
		width: 160px;
		aspect-ratio: 1;
		margin: 0;
	}
	svg {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		overflow: visible;
	}
	.track {
		fill: none;
		stroke: var(--line-strong);
		stroke-width: 4;
	}
	.ring {
		fill: none;
		stroke: var(--signal-ink);
		stroke-width: 4;
		stroke-linecap: round;
		transition: stroke-dashoffset 900ms var(--ease-out);
		filter: drop-shadow(0 0 6px var(--signal-ink));
	}
	.complete .ring {
		animation: breathe 3.2s var(--ease-in-out) infinite;
	}
	.caption {
		position: relative;
		display: grid;
		justify-items: center;
		line-height: 1;
	}
	.count {
		font-family: var(--font-display);
		font-size: var(--fs-3xl);
		font-weight: 600;
		letter-spacing: -0.03em;
	}
	.label {
		margin-top: 6px;
		font-size: 0.68rem;
		color: var(--text-muted);
	}
	@keyframes breathe {
		50% {
			filter: drop-shadow(0 0 14px var(--signal-ink));
		}
	}
</style>
