<!--
	Word card: a small holographic plate. Tilts toward the pointer, light slides
	across its surface. Headword in Unbounded, pronunciation in Charis (IPA).
-->
<script lang="ts">
	import BookmarkSimple from 'phosphor-svelte/lib/BookmarkSimple';
	import CheckCircle from 'phosphor-svelte/lib/CheckCircle';
	import SpeakerHigh from 'phosphor-svelte/lib/SpeakerHigh';
	import { copy } from '#lib/copy/en.ts';
	import { tilt } from '#lib/motion/motion.ts';
	import { canSpeak, speak } from '#lib/speech.ts';
	import type { WordCard } from '#lib/types/quiz.ts';

	let {
		word,
		onadd,
		compact = false
	}: { word: WordCard; onadd?: (word: WordCard) => void; compact?: boolean } = $props();

	const id = $props.id();
</script>

<div class="stage">
	<article class="card" class:compact use:tilt aria-labelledby="{id}-word">
		<span class="shine" aria-hidden="true"></span>
		<header>
			<div>
				<h3 id="{id}-word" class="headword">{word.headword}</h3>
				<p class="meta">
					<span class="ipa">{word.ipa}</span>
					<span class="mono pos">{word.pos} · {word.level}</span>
				</p>
			</div>
			{#if canSpeak()}
				<button
					type="button"
					class="listen"
					aria-label="{copy.word.listen}: {word.headword}"
					onclick={() => speak(word.headword, 0.8)}
				>
					<SpeakerHigh weight="duotone" aria-hidden="true" />
				</button>
			{/if}
		</header>

		<p class="definition">{word.definition}</p>
		<p class="example"><span class="mono">{copy.word.example}</span> {word.example}</p>
		{#if word.origin_note && !compact}
			<p class="origin"><span class="mono">{copy.word.origin}</span> {word.origin_note}</p>
		{/if}

		{#if onadd}
			<button
				type="button"
				class="add"
				class:added={word.in_lexicon}
				disabled={word.in_lexicon}
				onclick={() => onadd?.(word)}
			>
				{#if word.in_lexicon}
					<CheckCircle weight="fill" aria-hidden="true" />{copy.word.added}
				{:else}
					<BookmarkSimple weight="bold" aria-hidden="true" />{copy.word.add}
				{/if}
			</button>
		{/if}
	</article>
</div>

<style>
	.stage {
		perspective: 900px;
	}
	.card {
		--tilt-x: 0deg;
		--tilt-y: 0deg;
		--shine-x: 30%;
		position: relative;
		display: grid;
		gap: var(--sp-3);
		padding: var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid var(--line-strong);
		background:
			radial-gradient(120% 80% at 0% 0%, var(--ion-soft), transparent 60%),
			radial-gradient(90% 70% at 100% 100%, var(--signal-soft), transparent 60%),
			var(--panel-glass-strong);
		backdrop-filter: blur(20px);
		box-shadow: var(--shadow-panel);
		transform: rotateX(var(--tilt-x)) rotateY(var(--tilt-y));
		transform-style: preserve-3d;
		transition: transform var(--dur) var(--ease-out);
		overflow: hidden;
	}
	.compact {
		padding: var(--sp-4);
	}
	/* Holographic sheen that follows the pointer. */
	.shine {
		position: absolute;
		inset: 0;
		pointer-events: none;
		background: linear-gradient(
			105deg,
			transparent calc(var(--shine-x) - 25%),
			rgb(79 227 240 / 0.12) calc(var(--shine-x) - 8%),
			rgb(212 255 106 / 0.14) var(--shine-x),
			rgb(143 184 255 / 0.12) calc(var(--shine-x) + 8%),
			transparent calc(var(--shine-x) + 25%)
		);
		mix-blend-mode: screen;
	}
	header {
		display: flex;
		justify-content: space-between;
		align-items: start;
		gap: var(--sp-3);
	}
	.headword {
		font-size: var(--fs-xl);
		font-weight: 600;
		letter-spacing: -0.015em;
	}
	.compact .headword {
		font-size: var(--fs-lg);
	}
	.meta {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: var(--sp-3);
		margin-top: var(--sp-1);
	}
	.ipa {
		font-size: var(--fs-md);
	}
	.pos {
		color: var(--text-muted);
		font-size: 0.7rem;
	}
	.listen {
		display: grid;
		place-items: center;
		flex: none;
		width: 40px;
		height: 40px;
		border-radius: 50%;
		border: 1px solid color-mix(in srgb, var(--ipa) 50%, transparent);
		background: transparent;
		color: var(--ipa);
		font-size: 1.2rem;
		transition: box-shadow var(--dur), background var(--dur);
	}
	.listen:hover {
		background: color-mix(in srgb, var(--ipa) 15%, transparent);
		box-shadow: 0 0 20px -4px var(--ipa);
	}
	.definition {
		font-size: var(--fs-md);
	}
	.example,
	.origin {
		font-size: var(--fs-sm);
		color: var(--text-muted);
	}
	.example .mono,
	.origin .mono {
		margin-right: var(--sp-2);
		font-size: 0.7rem;
		color: var(--ion);
	}
	.example {
		font-style: italic;
	}
	.example .mono {
		font-style: normal;
	}
	.add {
		justify-self: start;
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		min-height: 36px;
		padding: 0 var(--sp-4);
		border-radius: var(--radius-pill);
		border: 1px solid var(--signal-ink);
		background: transparent;
		color: var(--signal-ink);
		font-weight: 700;
		font-size: var(--fs-xs);
		transition: background var(--dur), box-shadow var(--dur);
	}
	.add:hover:not(:disabled) {
		background: var(--signal-soft);
		box-shadow: var(--glow-signal);
	}
	.add.added {
		border-color: transparent;
		background: var(--signal-soft);
		cursor: default;
	}
</style>
