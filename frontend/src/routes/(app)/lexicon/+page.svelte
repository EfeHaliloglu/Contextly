<!--
	Lexicon: the words you missed or saved. Counts and a review call at the top, then the
	words as an A–Z list (search, filters) or as the 3D Constellation (loaded on demand).
	URL: ?view=stars shows the Constellation, ?word=<slug> opens a word.
-->
<script lang="ts">
	import MagnifyingGlass from 'phosphor-svelte/lib/MagnifyingGlass';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '#lib/api/client.ts';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import EntryDialog from '#lib/components/lexicon/EntryDialog.svelte';
	import { byLetter, statusText, statusTone, visible, type Filter } from '#lib/components/lexicon/status.ts';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Segmented from '#lib/components/Segmented.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import { starsBlock, type StarsBlock } from '#lib/lexicon/capability.ts';
	import { prefs } from '#lib/prefs/prefs.svelte.ts';
	import { relativeDay } from '#lib/time.ts';
	import type { Entry, Lexicon } from '#lib/types/lexicon.ts';

	let lexicon = $state<Lexicon | null>(null);
	let error = $state<string | null>(null);
	api.get<Lexicon>('/notebook').then(
		(data) => (lexicon = data),
		(e: Error) => (error = e.message)
	);

	type View = 'list' | 'stars';
	const view = $derived<View>(page.url.searchParams.get('view') === 'stars' ? 'stars' : 'list');
	let filter = $state<Filter>('all');
	let query = $state('');

	const entries = $derived(lexicon?.entries ?? []);
	const shown = $derived(visible(entries, filter, query));
	const groups = $derived(byLetter(shown));

	// --- opening a word (?word=slug keeps it linkable, e.g. from the command palette) -------
	const openSlug = $derived(page.url.searchParams.get('word'));
	const openEntry = $derived(entries.find((e) => e.word.slug === openSlug) ?? null);
	let lastEntry = $state<Entry | null>(null); // keeps the dialog content while it closes
	$effect(() => {
		if (openEntry) lastEntry = openEntry;
	});
	$effect(() => {
		if (lexicon && openSlug && !openEntry) {
			toasts.push(copy.lexicon.notFound);
			setParam('word', null);
		}
	});

	function setParam(name: string, value: string | null) {
		const url = new URL(page.url.href);
		if (value === null) url.searchParams.delete(name);
		else url.searchParams.set(name, value);
		void goto(url, { replace: true, reset: false }); // keep focus and scroll
	}

	function openWord(id: number) {
		const entry = entries.find((e) => e.word.id === id);
		if (entry) setParam('word', entry.word.slug);
	}

	function closeWord(open: boolean) {
		if (!open && openSlug) setParam('word', null);
	}

	async function remove(entry: Entry) {
		await api.request(`/notebook/${entry.word.id}`, { method: 'DELETE' }).catch((e: Error) => {
			toasts.push(e.message, 'error');
			throw e;
		});
		if (lexicon) {
			const rest = lexicon.entries.filter((e) => e.word.id !== entry.word.id);
			const counts = { ...lexicon.counts, total: rest.length };
			counts[entry.status] -= 1;
			lexicon = { ...lexicon, entries: rest, counts };
		}
		toasts.push(copy.lexicon.removed(entry.word.headword), 'success');
	}

	// --- Constellation: only where it can run well; otherwise the list, with a reason -------
	let slow = $state(false);
	const block = $derived<StarsBlock | null>(
		view !== 'stars' ? null : slow ? 'slow' : starsBlock(prefs.reducedMotion)
	);
	const showStars = $derived(view === 'stars' && block === null && entries.length > 0);
	const constellation = $derived(showStars ? import('#lib/lexicon/Constellation.svelte') : null);
	const starWords = $derived(
		entries.map((e) => ({
			id: e.word.id,
			headword: e.word.headword,
			status: e.status,
			mastery: e.mastery,
			tests: e.tests
		}))
	);
</script>

<svelte:head><title>{copy.lexicon.title} · {copy.app.name}</title></svelte:head>

<PageHeader eyebrow={copy.nav.lexicon} title={copy.lexicon.title} lead={copy.lexicon.lead} />

{#if error}
	<GlassPanel><p role="alert">{error}</p></GlassPanel>
{:else if !lexicon}
	<div class="stack-lg" aria-busy="true">
		<GlassPanel><div class="row"><Skeleton width="40%" height="40px" /><Skeleton width="25%" height="40px" /></div></GlassPanel>
		<GlassPanel><div class="stack"><Skeleton /><Skeleton width="70%" /><Skeleton width="55%" /></div></GlassPanel>
	</div>
{:else if lexicon.counts.total === 0}
	<GlassPanel>
		<div class="empty">
			<p class="rasa" lang="la">{copy.lexicon.emptyTitle}</p>
			<p class="muted">{copy.lexicon.emptyBody}</p>
			<Button href="/tests" variant="secondary">{copy.hub.start}</Button>
		</div>
	</GlassPanel>
{:else}
	<div class="stack-lg">
		<GlassPanel glow={lexicon.counts.due ? 'ion' : 'none'}>
			<div class="summary">
				<dl class="counts" aria-label={copy.lexicon.countsLabel}>
					<div class="count due">
						<dt class="mono">{copy.lexicon.counts.due}</dt>
						<dd>{lexicon.counts.due}</dd>
					</div>
					<div class="count">
						<dt class="mono">{copy.lexicon.counts.learning}</dt>
						<dd>{lexicon.counts.learning}</dd>
					</div>
					<div class="count learned">
						<dt class="mono">{copy.lexicon.counts.learned}</dt>
						<dd>{lexicon.counts.learned}</dd>
					</div>
				</dl>
				<div class="cta">
					{#if lexicon.counts.due}
						<Button href="/review" size="lg">{copy.lexicon.review(Math.min(lexicon.counts.due, 10))}</Button>
					{:else}
						<p class="muted">
							{copy.lexicon.nothingDue}
							{#if lexicon.next_due_at}{copy.lexicon.nextDue(relativeDay(lexicon.next_due_at))}{/if}
						</p>
					{/if}
				</div>
			</div>
		</GlassPanel>

		<div class="toolbar">
			<Segmented
				label={copy.lexicon.view}
				value={view}
				onchange={(v: View) => setParam('view', v === 'stars' ? 'stars' : null)}
				options={[
					{ value: 'list', label: copy.lexicon.views.list },
					{ value: 'stars', label: copy.lexicon.views.stars }
				]}
			/>
			{#if !showStars}
				<Segmented
					label={copy.lexicon.filter}
					bind:value={filter}
					options={(['all', 'due', 'learning', 'learned'] as const).map((f) => ({
						value: f,
						label: copy.lexicon.filters[f]
					}))}
				/>
				<label class="search">
					<span class="visually-hidden">{copy.lexicon.search}</span>
					<MagnifyingGlass aria-hidden="true" />
					<input type="search" bind:value={query} placeholder={copy.lexicon.search} autocomplete="off" spellcheck="false" />
				</label>
			{/if}
		</div>

		{#if view === 'stars' && block}
			<p class="note" role="status">
				{block === 'reduced' ? copy.lexicon.starsReduced : copy.lexicon.starsFallback}
			</p>
		{/if}

		{#if showStars && constellation}
			{#await constellation}
				<div class="space-wait" aria-busy="true"><p class="mono">{copy.lexicon.loadingStars}</p></div>
			{:then { default: Constellation }}
				<Constellation words={starWords} onopen={openWord} onslow={() => (slow = true)} />
			{:catch}
				<p class="note" role="status">{copy.lexicon.starsFallback}</p>
			{/await}
		{:else}
			<div class="list-head">
			<p class="mono shown" aria-live="polite">{copy.lexicon.shown(shown.length, entries.length)}</p>
			{#if !shown.length}
				<GlassPanel><p class="muted">{copy.lexicon.noMatch}</p></GlassPanel>
			{:else}
				<div class="letters">
					{#each groups as group (group.letter)}
						<section class="letter" aria-labelledby="letter-{group.letter}">
							<h2 id="letter-{group.letter}" class="glyph">{group.letter}</h2>
							<ul>
								{#each group.entries as entry (entry.word.id)}
									<li>
										<button
											type="button"
											class="entry"
											class:due={entry.status === 'due'}
											onclick={() => openWord(entry.word.id)}
										>
											<span class="head">
												<span class="word">{entry.word.headword}</span>
												<span class="mono pos">{entry.word.pos} · {entry.word.level}</span>
											</span>
											<span class="def">{entry.word.definition}</span>
											<span class="side">
												<Tag tone={statusTone(entry.status)}>{statusText(entry)}</Tag>
												<span class="meter" aria-hidden="true">
													<span style:width="{Math.max(4, Math.round(entry.mastery * 100))}%"></span>
												</span>
											</span>
										</button>
									</li>
								{/each}
							</ul>
						</section>
					{/each}
				</div>
			{/if}
			</div>
		{/if}
	</div>
{/if}

<EntryDialog
	entry={openEntry ?? lastEntry}
	bind:open={() => !!openEntry, closeWord}
	tests={lexicon?.tests ?? {}}
	onremove={remove}
/>

<style>
	.stack-lg {
		display: grid;
		gap: var(--sp-5);
	}
	.list-head {
		display: grid;
		gap: var(--sp-3);
	}
	.stack {
		display: grid;
		gap: var(--sp-3);
	}
	.row {
		display: flex;
		justify-content: space-between;
		gap: var(--sp-4);
	}
	.empty {
		display: grid;
		justify-items: center;
		gap: var(--sp-4);
		padding: var(--sp-6) var(--sp-4);
		text-align: center;
	}
	.rasa {
		font-family: var(--font-display);
		font-style: italic;
		font-size: clamp(2.25rem, 7vw, 3.5rem);
		line-height: var(--lh-tight);
		color: var(--signal-ink);
		text-shadow: 0 0 32px var(--signal-soft);
		transform: skewX(-8deg);
	}
	.summary {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-5);
	}
	.counts {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-6);
		margin: 0;
	}
	.count {
		display: grid;
		gap: var(--sp-1);
	}
	.count dt {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	.count dd {
		margin: 0;
		font-family: var(--font-display);
		font-size: var(--fs-2xl);
		line-height: 1;
		font-variant-numeric: tabular-nums;
	}
	.count.due dd {
		color: var(--ion);
	}
	.count.learned dd {
		color: var(--signal-ink);
	}
	.cta p {
		max-width: 32ch;
	}
	.toolbar {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		gap: var(--sp-4);
	}
	.search {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		flex: 1 1 220px;
		min-height: 44px;
		padding: 0 var(--sp-3);
		border-radius: var(--radius);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass);
		color: var(--text-muted);
	}
	.search:focus-within {
		border-color: var(--ion);
		box-shadow: var(--glow-ion);
	}
	.search input {
		flex: 1;
		min-width: 0;
		border: 0;
		background: transparent;
		color: var(--text);
		font: inherit;
		outline: none;
	}
	.note {
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px dashed var(--line-strong);
		color: var(--text-muted);
	}
	.shown {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	.space-wait {
		display: grid;
		place-items: center;
		height: clamp(380px, 62vh, 640px);
		border-radius: var(--radius-lg);
		background: radial-gradient(120% 90% at 50% 40%, #0d1b2a 0%, #070a0f 60%, #03050a 100%);
		color: #a5b4c8;
	}
	.letters {
		display: grid;
		gap: var(--sp-5);
	}
	.letter {
		display: grid;
		grid-template-columns: 3.5rem 1fr;
		gap: var(--sp-4);
		align-items: start;
	}
	.glyph {
		position: sticky;
		top: var(--sp-4);
		font-size: var(--fs-2xl);
		color: var(--signal-ink);
		text-shadow: 0 0 24px var(--signal-soft);
		text-align: center;
	}
	.letter ul {
		display: grid;
		gap: var(--sp-2);
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.entry {
		width: 100%;
		display: grid;
		grid-template-columns: minmax(10rem, 14rem) 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--radius);
		border: 1px solid var(--line);
		background: var(--panel-glass);
		color: var(--text);
		font: inherit;
		text-align: left;
		cursor: pointer;
		transition:
			border-color var(--dur-fast),
			box-shadow var(--dur-fast),
			transform var(--dur-fast) var(--ease-out);
	}
	.entry:hover {
		border-color: var(--line-strong);
		transform: translateX(2px);
	}
	.entry:focus-visible {
		outline: none;
		box-shadow: var(--glow-ion);
	}
	.entry.due {
		border-left: 2px solid var(--ion);
	}
	.head {
		display: grid;
		gap: 2px;
	}
	.word {
		font-family: var(--font-display);
		font-size: var(--fs-lg);
		line-height: var(--lh-tight);
	}
	.pos {
		font-size: var(--fs-xs);
		color: var(--text-muted);
	}
	.def {
		color: var(--text-muted);
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.side {
		display: grid;
		justify-items: end;
		gap: var(--sp-2);
	}
	.meter {
		width: 72px;
		height: 4px;
		border-radius: var(--radius-pill);
		background: var(--line-strong);
		overflow: hidden;
	}
	.meter span {
		display: block;
		height: 100%;
		background: var(--signal-ink);
	}
	@media (max-width: 720px) {
		.letter {
			grid-template-columns: 2rem 1fr;
			gap: var(--sp-2);
		}
		.entry {
			grid-template-columns: 1fr auto;
		}
		.def {
			grid-column: 1 / -1;
			grid-row: 2;
			white-space: normal;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.entry {
			transition: none;
		}
		.entry:hover {
			transform: none;
		}
	}
</style>
