<!--
	One answer option. Lives inside a role="radiogroup".
	States: idle → selected → (after the answer) correct / wrong / dimmed.
	Never color alone: correct and wrong also get an icon and a word.
-->
<script lang="ts">
	import Check from 'phosphor-svelte/lib/Check';
	import X from 'phosphor-svelte/lib/X';
	import { copy } from '#lib/copy/en.ts';
	import { spotlight } from '#lib/motion/motion.ts';
	import type { OptionState } from '#lib/types/quiz.ts';

	let {
		letter,
		text,
		state = 'idle',
		locked = false,
		onselect
	}: {
		letter: string;
		text: string;
		state?: OptionState;
		locked?: boolean;
		onselect?: () => void;
	} = $props();

	const checked = $derived(state === 'selected' || state === 'wrong' || state === 'correct');
</script>

<button
	type="button"
	role="radio"
	aria-checked={checked}
	aria-disabled={locked || undefined}
	class="option {state}"
	use:spotlight
	onclick={() => {
		if (!locked) onselect?.();
	}}
>
	<span class="letter" aria-hidden="true">{letter}</span>
	<span class="text">{text}</span>
	{#if state === 'correct'}
		<span class="verdict good"><Check weight="bold" aria-hidden="true" />{copy.feedback.correctBadge}</span>
	{:else if state === 'wrong'}
		<span class="verdict bad"><X weight="bold" aria-hidden="true" />{copy.feedback.wrongBadge}</span>
	{/if}
</button>

<style>
	.option {
		--mx: 50%;
		--my: -100px;
		--accent: var(--ion);
		position: relative;
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		width: 100%;
		min-height: 56px;
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
		background:
			radial-gradient(240px circle at var(--mx) var(--my), var(--ion-soft), transparent 70%),
			var(--panel-glass);
		backdrop-filter: blur(14px);
		text-align: left;
		color: var(--text);
		font-size: var(--fs-md);
		transition:
			border-color var(--dur) var(--ease-out),
			box-shadow var(--dur) var(--ease-out),
			opacity var(--dur) var(--ease-out),
			transform var(--dur-fast) var(--ease-out);
	}
	.option:hover:not([aria-disabled='true']) {
		border-color: color-mix(in srgb, var(--ion) 60%, var(--line-strong));
		transform: translateX(2px);
	}
	.option[aria-disabled='true'] {
		cursor: default;
	}

	.letter {
		display: grid;
		place-items: center;
		width: 32px;
		height: 32px;
		border-radius: var(--radius-sm);
		border: 1px solid var(--line-strong);
		font-family: var(--font-mono);
		font-size: var(--fs-xs);
		font-weight: 600;
		color: var(--text-muted);
		transition: all var(--dur) var(--ease-out);
	}
	.text {
		position: relative;
		width: fit-content;
	}

	.selected {
		border-color: var(--ion);
		box-shadow: var(--glow-ion);
	}
	.selected .letter {
		background: var(--ion);
		border-color: var(--ion);
		color: var(--on-ion);
	}

	/* Correct: green edge, check, a ring of light that spreads out once. */
	.correct {
		border-color: var(--pulse);
		box-shadow: var(--glow-pulse);
		background: var(--pulse-soft);
	}
	.correct .letter {
		background: var(--pulse);
		border-color: var(--pulse);
		color: var(--void);
	}
	.correct::after {
		content: '';
		position: absolute;
		inset: -1px;
		border-radius: inherit;
		border: 2px solid var(--pulse);
		animation: ring 600ms var(--ease-out) forwards;
		pointer-events: none;
	}

	/* Wrong: a two-frame glitch, then a red line draws through the text. */
	.wrong {
		border-color: var(--flare);
		box-shadow: var(--glow-flare);
		background: var(--flare-soft);
		animation: glitch 180ms steps(2, end) 1;
	}
	.wrong .letter {
		background: var(--flare);
		border-color: var(--flare);
		color: var(--void);
	}
	.wrong .text::after {
		content: '';
		position: absolute;
		left: -2px;
		right: -2px;
		top: 55%;
		height: 2px;
		background: var(--flare);
		transform-origin: left;
		animation: strike 300ms var(--ease-out) 150ms both;
	}

	.dimmed {
		opacity: 0.45;
	}

	.verdict {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		font-family: var(--font-mono);
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		font-weight: 600;
	}
	.good {
		color: var(--pulse);
	}
	.bad {
		color: var(--flare);
	}

	@keyframes ring {
		from {
			opacity: 0.9;
			transform: scale(1);
		}
		to {
			opacity: 0;
			transform: scale(1.04, 1.25);
		}
	}
	@keyframes glitch {
		0% {
			transform: translate(3px, -1px);
			filter: hue-rotate(40deg);
		}
		50% {
			transform: translate(-3px, 1px);
			clip-path: inset(10% 0 30% 0);
		}
		100% {
			transform: none;
			clip-path: none;
			filter: none;
		}
	}
	@keyframes strike {
		from {
			transform: scaleX(0);
		}
		to {
			transform: scaleX(1);
		}
	}
</style>
