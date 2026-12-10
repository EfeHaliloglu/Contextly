<!--
	Hero visual: one word in the middle, three sentences around it, each giving the word
	a different meaning. Every few seconds the word changes and the sentences decode.
	Plain DOM and CSS (no WebGL), so it works everywhere and costs almost nothing.
	Decorative: the meanings are also listed for screen readers.
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import { copy } from '#lib/copy/en.ts';
	import { decode, reduced } from '#lib/motion/motion.ts';

	type Use = { before: string; phrase: string; after: string; meaning: string };
	const WORDS: { word: string; uses: [Use, Use, Use] }[] = [
		{
			word: 'turn',
			uses: [
				{ before: "I'm tired. I'll ", phrase: 'turn in', after: ' early.', meaning: 'go to bed' },
				{ before: 'Please ', phrase: 'turn down', after: ' the music.', meaning: 'make quieter' },
				{ before: 'He ', phrase: 'turned up', after: ' an hour late.', meaning: 'arrived' }
			]
		},
		{
			word: 'run',
			uses: [
				{ before: 'We ', phrase: 'ran out of', after: ' milk.', meaning: 'have none left' },
				{ before: 'She ', phrase: 'runs', after: ' a small café.', meaning: 'manages' },
				{ before: 'I ', phrase: 'ran into', after: ' Sam at the station.', meaning: 'met by chance' }
			]
		},
		{
			word: 'break',
			uses: [
				{ before: "Let's take a ", phrase: 'break', after: '.', meaning: 'a short rest' },
				{ before: 'They ', phrase: 'broke up', after: ' last year.', meaning: 'ended it' },
				{ before: 'The car ', phrase: 'broke down', after: ' again.', meaning: 'stopped working' }
			]
		},
		{
			word: 'give',
			uses: [
				{ before: 'Can you ', phrase: 'give', after: ' me a hand?', meaning: 'help me' },
				{ before: "Don't ", phrase: 'give up', after: ' now.', meaning: 'stop trying' },
				{ before: '', phrase: 'Give', after: ' it back, please.', meaning: 'return it' }
			]
		}
	];

	// Faint words drifting behind, at three depths.
	const DUST = [
		'context', 'meaning', 'phrase', 'idiom', 'scene', 'listen', 'remember', 'notice',
		'chance', 'hand', 'early', 'late', 'quiet', 'arrive', 'manage', 'rest', 'trust', 'worried'
	].map((word, i) => ({
		word,
		x: (i * 37) % 100,
		y: (i * 53 + 11) % 100,
		depth: (i % 3) + 1
	}));

	let current = $state(0);
	let stage: HTMLElement | undefined = $state();
	const entry = $derived(WORDS[current]);

	onMount(() => {
		if (reduced()) return;
		const timer = setInterval(() => {
			if (!document.hidden) current = (current + 1) % WORDS.length;
		}, 5200);
		const move = (e: PointerEvent) => {
			if (!stage || reduced()) return;
			const r = stage.getBoundingClientRect();
			stage.style.setProperty('--px', ((e.clientX - r.left) / r.width - 0.5).toFixed(3));
			stage.style.setProperty('--py', ((e.clientY - r.top) / r.height - 0.5).toFixed(3));
		};
		window.addEventListener('pointermove', move, { passive: true });
		return () => {
			clearInterval(timer);
			window.removeEventListener('pointermove', move);
		};
	});
</script>

<figure class="field" bind:this={stage}>
	<figcaption class="visually-hidden">
		{copy.landing.fieldLabel}: “{entry.word}”.
		{#each entry.uses as use (use.phrase)}{use.before}{use.phrase}{use.after} ({use.meaning}).
		{/each}
	</figcaption>

	<div class="dust" aria-hidden="true">
		{#each DUST as d (d.word)}
			<span class="d{d.depth}" style:left="{d.x}%" style:top="{d.y}%" data-word={d.word}></span>
		{/each}
	</div>

	<div class="orbit" aria-hidden="true">
		<span class="ring r1"></span>
		<span class="ring r2"></span>
		{#key current}
			<p class="word" use:decode={entry.word}>{entry.word}</p>
		{/key}
		{#each entry.uses as use, i (i)}
			<div class="use u{i}">
				{#key current}
					<p class="sentence">
						{use.before}<mark>{use.phrase}</mark>{use.after}
					</p>
					<p class="mono meaning" use:decode={`= ${use.meaning}`}>= {use.meaning}</p>
				{/key}
			</div>
		{/each}
	</div>
</figure>

<style>
	.field {
		--px: 0;
		--py: 0;
		position: relative;
		margin: 0;
		aspect-ratio: 1 / 1;
		width: min(560px, 100%);
		justify-self: center;
		isolation: isolate;
	}
	.dust {
		position: absolute;
		inset: -8%;
		overflow: hidden;
		mask-image: radial-gradient(closest-side, #000 55%, transparent);
		z-index: -1;
	}
	/* Pure decoration: the words live in CSS content, not in the document text. */
	.dust span::before {
		content: attr(data-word);
	}
	.dust span {
		position: absolute;
		font-family: var(--font-mono);
		letter-spacing: var(--tracking-mono);
		color: var(--text-muted);
		white-space: nowrap;
		animation: drift 18s var(--ease-in-out) infinite alternate;
	}
	.d1 {
		font-size: 0.7rem;
		opacity: 0.25;
		translate: calc(var(--px) * -10px) calc(var(--py) * -10px);
	}
	.d2 {
		font-size: 0.85rem;
		opacity: 0.35;
		translate: calc(var(--px) * -22px) calc(var(--py) * -22px);
		animation-duration: 24s;
	}
	.d3 {
		font-size: 1rem;
		opacity: 0.14;
		translate: calc(var(--px) * -36px) calc(var(--py) * -36px);
		animation-duration: 30s;
	}
	.orbit {
		position: absolute;
		inset: 0;
		display: grid;
		place-items: center;
		translate: calc(var(--px) * 12px) calc(var(--py) * 12px);
		transition: translate 600ms var(--ease-out);
	}
	.ring {
		position: absolute;
		border-radius: 50%;
		border: 1px solid var(--line-strong);
	}
	.r1 {
		inset: 18%;
		border-color: color-mix(in srgb, var(--ion) 35%, transparent);
		box-shadow:
			0 0 60px -10px color-mix(in srgb, var(--ion) 40%, transparent),
			inset 0 0 60px -20px color-mix(in srgb, var(--ion) 40%, transparent);
	}
	.r2 {
		inset: 4%;
		border-style: dashed;
		opacity: 0.5;
		animation: spin 90s linear infinite;
	}
	.word {
		position: relative;
		font-family: var(--font-display);
		font-size: clamp(2.5rem, 7vw, 4.25rem);
		font-weight: 700;
		letter-spacing: -0.04em;
		color: var(--text);
		text-shadow: 0 0 40px color-mix(in srgb, var(--ion) 55%, transparent);
	}
	.use {
		position: absolute;
		display: grid;
		gap: 4px;
		max-width: 62%;
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass-strong);
		backdrop-filter: blur(14px);
		box-shadow: var(--shadow-panel);
		font-size: var(--fs-sm);
		animation: float 7s var(--ease-in-out) infinite alternate;
	}
	/* Around the word, never on it: top left, lower right, bottom left. */
	.u0 {
		top: 4%;
		left: 0;
	}
	.u1 {
		top: 63%;
		right: 0;
		animation-delay: -2s;
	}
	.u2 {
		bottom: 1%;
		left: 4%;
		animation-delay: -4s;
	}
	.sentence {
		animation: fade-in var(--dur-page) var(--ease-out);
	}
	mark {
		padding: 0 0.15em;
		border-radius: 4px;
		background: var(--signal-soft);
		color: var(--text);
		box-shadow: inset 0 -2px 0 var(--signal-ink);
	}
	.meaning {
		color: var(--ion);
		font-size: 0.7rem;
		text-transform: none;
	}
	@keyframes drift {
		to {
			transform: translate(18px, -14px);
		}
	}
	@keyframes float {
		to {
			transform: translateY(-8px);
		}
	}
	@keyframes spin {
		to {
			rotate: 360deg;
		}
	}
	@keyframes fade-in {
		from {
			opacity: 0;
			filter: blur(4px);
		}
	}
	@media (max-width: 560px) {
		.use {
			max-width: 74%;
			font-size: var(--fs-xs);
			padding: var(--sp-2) var(--sp-3);
		}
		.u0 {
			top: 2%;
		}
		.u1 {
			top: 64%;
		}
		.u2 {
			bottom: -2%;
		}
	}
</style>
