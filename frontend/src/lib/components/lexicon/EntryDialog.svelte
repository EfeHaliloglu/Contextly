<!-- One Lexicon word: its card, where it stands in the review schedule, and remove (with a confirm step). -->
<script lang="ts">
	import Trash from 'phosphor-svelte/lib/Trash';
	import Button from '#lib/components/Button.svelte';
	import Dialog from '#lib/components/Dialog.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import WordCard from '#lib/components/WordCard.svelte';
	import { copy } from '#lib/copy/en.ts';
	import type { Entry } from '#lib/types/lexicon.ts';
	import { statusText, statusTone } from './status.ts';

	let {
		entry,
		open = $bindable(false),
		tests,
		onremove
	}: {
		entry: Entry | null;
		open?: boolean;
		tests: Record<string, string>;
		onremove: (entry: Entry) => Promise<void>;
	} = $props();

	let confirming = $state(false);
	let busy = $state(false);

	$effect(() => {
		if (!open) confirming = false;
	});

	const added = (iso: string) =>
		new Date(iso).toLocaleDateString('en', { day: 'numeric', month: 'short', year: 'numeric' });

	async function remove() {
		if (!entry) return;
		busy = true;
		try {
			await onremove(entry);
			open = false;
		} finally {
			busy = false;
		}
	}
</script>

<Dialog
	bind:open
	title={entry ? (confirming ? copy.lexicon.removeTitle(entry.word.headword) : entry.word.headword) : ''}
>
	{#if entry}
		{#if confirming}
			<p class="muted">{copy.lexicon.removeBody}</p>
		{:else}
			<div class="stack">
				<WordCard word={entry.word} compact />
				<dl class="facts">
					<div>
						<dt class="mono">{copy.lexicon.facts.status}</dt>
						<dd><Tag tone={statusTone(entry.status)}>{statusText(entry)}</Tag></dd>
					</div>
					<div>
						<dt class="mono">{copy.lexicon.facts.mastery}</dt>
						<dd>
							<span class="meter" aria-hidden="true">
								<span style:width="{Math.round(entry.mastery * 100)}%"></span>
							</span>
							{Math.round(entry.mastery * 100)}%
						</dd>
					</div>
					{#if entry.tests.length}
						<div>
							<dt class="mono">{copy.lexicon.facts.from}</dt>
							<dd>
								{#each entry.tests as slug, i (slug)}
									<a href="/test/{slug}">{tests[slug] ?? slug}</a>{i < entry.tests.length - 1 ? ', ' : ''}
								{/each}
							</dd>
						</div>
					{/if}
					<div>
						<dt class="mono">{copy.lexicon.facts.reviews}</dt>
						<dd>{copy.lexicon.reviews(entry.reps, entry.lapses)}</dd>
					</div>
					<div>
						<dt class="mono">{copy.lexicon.facts.added}</dt>
						<dd><time datetime={entry.added_at}>{added(entry.added_at)}</time></dd>
					</div>
				</dl>
			</div>
		{/if}
	{/if}

	{#snippet actions()}
		{#if confirming}
			<Button variant="ghost" onclick={() => (confirming = false)}>{copy.lexicon.keep}</Button>
			<Button variant="danger" loading={busy} onclick={remove}>{copy.lexicon.removeConfirm}</Button>
		{:else}
			<Button variant="ghost" onclick={() => (confirming = true)}>
				{#snippet icon()}<Trash aria-hidden="true" />{/snippet}
				{copy.lexicon.remove}
			</Button>
			{#if entry?.status === 'due'}
				<Button href="/review">{copy.lexicon.reviewNow}</Button>
			{/if}
		{/if}
	{/snippet}
</Dialog>

<style>
	.stack {
		display: grid;
		gap: var(--sp-4);
	}
	.facts {
		display: grid;
		gap: var(--sp-2);
		margin: 0;
	}
	.facts > div {
		display: grid;
		grid-template-columns: 7.5rem 1fr;
		align-items: center;
		gap: var(--sp-3);
	}
	dt {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	dd {
		margin: 0;
		display: flex;
		align-items: center;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	dd a {
		color: var(--ion);
	}
	.meter {
		display: inline-block;
		width: 96px;
		height: 6px;
		border-radius: var(--radius-pill);
		background: var(--line-strong);
		overflow: hidden;
	}
	.meter span {
		display: block;
		height: 100%;
		background: var(--signal-ink);
		box-shadow: var(--glow-signal);
	}
</style>
