<!-- Quick mix on the Tests page: choose a level and a question type (or all) and get 8 random questions. -->
<script lang="ts">
	import Shuffle from 'phosphor-svelte/lib/Shuffle';
	import { session } from '#lib/auth/session.svelte.ts';
	import Button from '#lib/components/Button.svelte';
	import Segmented from '#lib/components/Segmented.svelte';
	import { copy } from '#lib/copy/en.ts';
	import { kindsFor, mixHref, mixKind, mixLevel } from '#lib/mix.ts';
	import type { Level } from '#lib/types/quiz.ts';

	let { levels }: { levels: readonly Level[] } = $props();

	// Start at the learner's level when we know it.
	let choice = $state<string>(session.user?.level ?? 'all');
	let kindChoice = $state<string>('all');
	const level = $derived(mixLevel(choice));
	const kinds = $derived(kindsFor(level));
	// A type the level does not have (error hunt below B1) falls back to every type.
	const kind = $derived(kinds.find((k) => k === mixKind(kindChoice)) ?? null);
	const href = $derived(mixHref(level, kind));
</script>

<section class="mix" aria-labelledby="mix-title">
	<span class="icon" aria-hidden="true"><Shuffle weight="duotone" /></span>
	<div class="text">
		<h2 id="mix-title">{copy.mix.title}</h2>
		<p>{copy.mix.lead}</p>
	</div>
	<div class="controls">
		<Segmented
			label={copy.mix.from}
			value={choice}
			onchange={(v: string) => (choice = v)}
			options={[{ value: 'all', label: copy.mix.all }, ...levels.map((l) => ({ value: l, label: l }))]}
		/>
		<Segmented
			label={copy.mix.type}
			value={kind ?? 'all'}
			onchange={(v: string) => (kindChoice = v)}
			options={[
				{ value: 'all', label: copy.mix.allTypes },
				...kinds.map((k) => ({ value: k, label: copy.kinds[k] }))
			]}
		/>
		<div class="go">
			<Button {href} size="lg">
				{#snippet icon()}<Shuffle weight="bold" />{/snippet}
				{copy.mix.start}
			</Button>
		</div>
	</div>
</section>

<style>
	.mix {
		display: grid;
		grid-template-columns: auto 1fr;
		align-items: start;
		gap: var(--sp-4) var(--sp-5);
		padding: var(--sp-5);
		border-radius: var(--radius-lg);
		border: 1px solid color-mix(in srgb, var(--ion) 35%, transparent);
		background:
			linear-gradient(120deg, color-mix(in srgb, var(--ion) 12%, transparent), transparent 65%),
			var(--panel-glass);
		backdrop-filter: blur(20px);
	}
	.icon {
		font-size: 2rem;
		color: var(--ion);
		filter: drop-shadow(0 0 12px color-mix(in srgb, var(--ion) 45%, transparent));
	}
	.text {
		display: grid;
		gap: var(--sp-1);
	}
	h2 {
		font-size: var(--fs-xl);
	}
	p {
		color: var(--text-muted);
		max-width: 60ch;
	}
	.controls {
		grid-column: 1 / -1;
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		gap: var(--sp-4) var(--sp-5);
	}
	.go {
		margin-left: auto;
	}
</style>
