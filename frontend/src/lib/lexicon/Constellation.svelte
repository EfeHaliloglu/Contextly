<!--
	Lexicon Constellation: every word is a star in a dark "space" panel.
	Loaded on demand (three.js lives only in this chunk). Mouse: drag to turn, click a star.
	Keyboard: arrows move between stars (A–Z), Enter opens one. The list view has the same words.
-->
<script lang="ts">
	import { Canvas } from '@threlte/core';
	import { NoToneMapping, WebGLRenderer } from 'three';
	import { copy } from '#lib/copy/en.ts';
	import type { EntryStatus } from '#lib/types/lexicon.ts';
	import { layout as buildLayout } from './layout.ts';
	import StarScene from './StarScene.svelte';

	export type StarWord = {
		id: number;
		headword: string;
		status: EntryStatus;
		mastery: number;
		tests: string[];
	};

	let {
		words,
		onopen,
		onslow
	}: { words: StarWord[]; onopen: (id: number) => void; onslow: () => void } = $props();

	const id = $props.id();
	const layout = $derived(buildLayout(words));
	const order = $derived([...words].sort((a, b) => a.headword.localeCompare(b.headword)));
	const byId = $derived(new Map(words.map((w) => [w.id, w])));

	let hovered = $state<number | null>(null);
	let focused = $state<number | null>(null); // keyboard choice
	const active = $derived(hovered ?? focused);
	const current = $derived(active === null ? undefined : byId.get(active));

	let label: HTMLElement | undefined = $state();
	let fps = $state(0);

	function describe(w: StarWord): string {
		const status = copy.lexicon.legend[w.status];
		return `${w.headword}. ${status}. ${copy.lexicon.mastery(Math.round(w.mastery * 100))}.`;
	}

	function onkeydown(e: KeyboardEvent) {
		if (!order.length) return;
		const at = focused === null ? -1 : order.findIndex((w) => w.id === focused);
		let next: number | null = null;
		if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (at + 1) % order.length;
		else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp')
			next = (at - 1 + order.length) % order.length;
		else if (e.key === 'Home') next = 0;
		else if (e.key === 'End') next = order.length - 1;
		else if ((e.key === 'Enter' || e.key === ' ') && focused !== null) {
			e.preventDefault();
			onopen(focused);
			return;
		} else if (e.key === 'Escape' && focused !== null) {
			focused = null;
			return;
		}
		if (next === null) return;
		e.preventDefault();
		hovered = null;
		focused = order[next].id;
	}

	const createRenderer = (canvas: HTMLCanvasElement) =>
		new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
</script>

<div class="space" data-fps={fps}>
	<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
	<div
		class="stage"
		role="application"
		tabindex="0"
		aria-roledescription={copy.lexicon.views.stars}
		aria-label={copy.lexicon.starsLabel(words.length)}
		aria-describedby="{id}-hint"
		{onkeydown}
		onblur={() => (focused = null)}
	>
		<Canvas {createRenderer} dpr={[1, 2]} toneMapping={NoToneMapping}>
			{#key layout}
				<StarScene
					{layout}
					{active}
					{label}
					onhover={(h) => (hovered = h)}
					onpick={onopen}
					onfps={(f) => (fps = f)}
					{onslow}
				/>
			{/key}
		</Canvas>
		<div class="label" bind:this={label} hidden aria-hidden="true">
			{#if current}
				<span class="name">{current.headword}</span>
				<span class="mono state state-{current.status}">{copy.lexicon.legend[current.status]}</span>
			{/if}
		</div>
	</div>

	<p class="visually-hidden" aria-live="polite">{focused !== null && current ? describe(current) : ''}</p>

	<div class="foot">
		<p id="{id}-hint" class="hint">{copy.lexicon.starsHint}</p>
		<ul class="legend mono" aria-label={copy.lexicon.legendLabel}>
			<li><span class="dot due"></span>{copy.lexicon.legend.due}</li>
			<li><span class="dot learning"></span>{copy.lexicon.legend.learning}</li>
			<li><span class="dot learned"></span>{copy.lexicon.legend.learned}</li>
		</ul>
	</div>
</div>

<style>
	/* Always deep space, in both themes: the stars need the dark. */
	.space {
		--space-text: #e8eef6;
		--space-muted: #a5b4c8;
		position: relative;
		border-radius: var(--radius-lg);
		overflow: hidden;
		border: 1px solid rgb(79 227 240 / 0.18);
		background:
			radial-gradient(120% 90% at 50% 40%, #0d1b2a 0%, #070a0f 60%, #03050a 100%);
		box-shadow: var(--shadow-panel), inset 0 1px 0 rgb(255 255 255 / 0.06);
		color: var(--space-text);
	}
	.stage {
		position: relative;
		height: clamp(380px, 62vh, 640px);
		touch-action: none;
		outline: none;
	}
	.stage:focus-visible {
		box-shadow: inset 0 0 0 2px var(--ion);
		border-radius: var(--radius-lg) var(--radius-lg) 0 0;
	}
	.label {
		position: absolute;
		top: 0;
		left: 0;
		pointer-events: none;
		display: grid;
		gap: 2px;
		padding: 6px 10px;
		margin: 14px 0 0 14px;
		border-radius: var(--radius);
		background: rgb(7 10 15 / 0.78);
		border: 1px solid rgb(79 227 240 / 0.35);
		backdrop-filter: blur(8px);
		white-space: nowrap;
		will-change: transform;
	}
	.label[hidden] {
		display: none;
	}
	.name {
		font-family: var(--font-display);
		font-size: var(--fs-md);
	}
	.state {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--space-muted);
	}
	.state-due {
		color: #4fe3f0;
	}
	.state-learned {
		color: #d4ff6a;
	}
	.foot {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		padding: var(--sp-3) var(--sp-4);
		border-top: 1px solid rgb(255 255 255 / 0.08);
	}
	.hint {
		font-size: var(--fs-sm);
		color: var(--space-muted);
		max-width: 56ch;
	}
	.legend {
		display: flex;
		gap: var(--sp-4);
		list-style: none;
		padding: 0;
		margin: 0;
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--space-muted);
	}
	.legend li {
		display: flex;
		align-items: center;
		gap: 6px;
	}
	.dot {
		width: 9px;
		height: 9px;
		border-radius: 50%;
	}
	.dot.due {
		background: #4fe3f0;
		box-shadow: 0 0 10px #4fe3f0;
	}
	.dot.learning {
		background: #e8eef6;
		opacity: 0.7;
	}
	.dot.learned {
		background: #d4ff6a;
		box-shadow: 0 0 10px rgb(212 255 106 / 0.6);
	}
</style>
