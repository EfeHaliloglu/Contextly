<!--
	App shell: a thin icon rail on the left (desktop), a bottom bar (mobile),
	the aurora behind everything, and the command palette.
-->
<script lang="ts">
	import BookOpenText from 'phosphor-svelte/lib/BookOpenText';
	import Cards from 'phosphor-svelte/lib/Cards';
	import Command from 'phosphor-svelte/lib/Command';
	import SquaresFour from 'phosphor-svelte/lib/SquaresFour';
	import UserCircle from 'phosphor-svelte/lib/UserCircle';
	import type { IconComponentProps } from 'phosphor-svelte';
	import type { Component } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '#lib/api/client.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import AuroraField from '#lib/components/AuroraField.svelte';
	import CommandPalette from '#lib/components/shell/CommandPalette.svelte';
	import { palette, type Command as PaletteCommand } from '#lib/components/shell/palette.svelte.ts';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import { prefs } from '#lib/prefs/prefs.svelte.ts';
	import type { Lexicon } from '#lib/types/lexicon.ts';
	import type { TestSummary } from '#lib/types/quiz.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	type NavItem = { href: string; label: string; icon: Component<IconComponentProps> };
	const NAV: NavItem[] = [
		{ href: '/hub', label: copy.nav.hub, icon: SquaresFour },
		{ href: '/tests', label: copy.nav.tests, icon: Cards },
		{ href: '/lexicon', label: copy.nav.lexicon, icon: BookOpenText },
		{ href: '/profile', label: copy.nav.profile, icon: UserCircle }
	];

	const current = (href: string) =>
		page.url.pathname === href || page.url.pathname.startsWith(href + '/');

	// The session can end while the app is open: logout (here or in another tab), or a
	// refused refresh. Only an expired session comes back to this page after login.
	$effect(() => {
		if (session.status !== 'anonymous') return;
		const next = encodeURIComponent(page.url.pathname + page.url.search);
		void goto(session.expired ? `/login?next=${next}` : '/login', { replace: true });
	});

	let tests = $state<TestSummary[]>([]);
	let testsLoaded = false;
	$effect(() => {
		if (!palette.open || testsLoaded) return;
		testsLoaded = true;
		api.get<TestSummary[]>('/tests').then(
			(list) => (tests = list),
			() => (testsLoaded = false)
		);
	});

	// Lexicon words change often (tests, reviews): fetch them every time the palette opens.
	let words = $state<Lexicon['entries']>([]);
	$effect(() => {
		if (!palette.open) return;
		api.get<Lexicon>('/notebook').then(
			(lexicon) => (words = lexicon.entries),
			() => {}
		);
	});

	const commands = $derived<PaletteCommand[]>([
		...NAV.map((item) => ({
			id: `page:${item.href}`,
			group: 'pages' as const,
			label: item.label,
			run: () => goto(item.href)
		})),
		...tests.map((t) => ({
			id: `test:${t.slug}`,
			group: 'tests' as const,
			label: t.title,
			hint: `${t.level} · ${t.question_count}`,
			keywords: `${t.theme} ${t.level} ${t.description ?? ''}`,
			run: () => goto(`/test/${t.slug}`)
		})),
		...words.map((e) => ({
			id: `word:${e.word.slug}`,
			group: 'words' as const,
			label: e.word.headword,
			hint: copy.lexicon.legend[e.status],
			keywords: e.word.definition,
			run: () => goto(`/lexicon?word=${encodeURIComponent(e.word.slug)}`)
		})),
		{
			id: 'placement',
			group: 'actions',
			label: copy.profile.retake,
			keywords: 'level placement find my level',
			run: () => goto('/placement')
		},
		{
			id: 'theme',
			group: 'actions',
			label: prefs.resolvedTheme === 'dark' ? copy.palette.themeLight : copy.palette.themeDark,
			keywords: 'theme dark light colour color',
			run: () => prefs.setTheme(prefs.resolvedTheme === 'dark' ? 'light' : 'dark')
		},
		{
			id: 'motion',
			group: 'actions',
			label: prefs.reducedMotion ? copy.palette.motionFull : copy.palette.motionReduce,
			keywords: 'motion animation',
			run: () => prefs.setMotion(prefs.reducedMotion ? 'full' : 'reduced')
		},
		{
			id: 'logout',
			group: 'actions',
			label: copy.auth.logout,
			keywords: 'sign out exit',
			run: async () => {
				await session.logout();
				toasts.push(copy.auth.loggedOut);
			}
		}
	]);
</script>

<a class="skip" href="#main">{copy.nav.skip}</a>

<AuroraField />

<div class="shell">
	<nav class="rail" aria-label={copy.nav.label}>
		<a class="mark" href="/hub" aria-label="{copy.app.name}: {copy.nav.hub}">
			<svg viewBox="0 0 64 64" aria-hidden="true">
				<path d="M42 21a15 15 0 1 0 0 22" />
				<circle cx="44" cy="32" r="5" />
			</svg>
		</a>
		<ul>
			{#each NAV as item (item.href)}
				{@const Icon = item.icon}
				<li>
					<a href={item.href} aria-current={current(item.href) ? 'page' : undefined}>
						<Icon weight={current(item.href) ? 'fill' : 'regular'} aria-hidden="true" />
						<span class="label">{item.label}</span>
					</a>
				</li>
			{/each}
		</ul>
		<button
			type="button"
			class="search"
			aria-keyshortcuts="Control+K Meta+K"
			onclick={() => (palette.open = true)}
		>
			<Command aria-hidden="true" />
			<span class="label">{copy.nav.search}</span>
		</button>
	</nav>

	<main id="main" tabindex="-1">
		{@render children()}
	</main>
</div>

<CommandPalette {commands} />

<style>
	.skip {
		position: fixed;
		left: var(--sp-4);
		top: -60px;
		z-index: var(--z-toast);
		padding: var(--sp-2) var(--sp-4);
		border-radius: var(--radius);
		background: var(--ion);
		color: var(--on-ion);
		font-weight: 700;
		text-decoration: none;
	}
	.skip:focus {
		top: var(--sp-4);
	}
	.shell {
		position: relative;
		z-index: var(--z-content);
		display: grid;
		grid-template-columns: 76px 1fr;
		min-height: 100dvh;
	}
	main {
		min-width: 0;
		padding: var(--sp-7) clamp(var(--sp-4), 5vw, var(--sp-8)) var(--sp-8);
		view-transition-name: page;
	}
	main:focus {
		outline: none;
	}

	.rail {
		position: sticky;
		top: 0;
		height: 100dvh;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: var(--sp-5);
		padding: var(--sp-4) 0;
		border-right: 1px solid var(--line);
		background: color-mix(in srgb, var(--void) 55%, transparent);
		backdrop-filter: blur(18px);
		z-index: var(--z-nav);
		view-transition-name: rail;
	}
	.mark {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		border-radius: 12px;
		background: var(--panel);
		border: 1px solid var(--line-strong);
	}
	.mark svg {
		width: 30px;
	}
	.mark path {
		fill: none;
		stroke: var(--ion);
		stroke-width: 6;
		stroke-linecap: round;
	}
	.mark circle {
		fill: var(--signal-ink);
	}
	ul {
		display: flex;
		flex-direction: column;
		gap: var(--sp-2);
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.rail a:not(.mark),
	.search {
		position: relative;
		display: grid;
		place-items: center;
		width: 52px;
		height: 52px;
		border: 0;
		border-radius: 14px;
		background: transparent;
		color: var(--text-muted);
		font-size: 1.45rem;
		text-decoration: none;
		transition:
			color var(--dur) var(--ease-out),
			background var(--dur) var(--ease-out);
	}
	.rail a:not(.mark):hover,
	.search:hover {
		color: var(--text);
		background: var(--ion-soft);
	}
	.rail a[aria-current='page'] {
		color: var(--ion);
		background: var(--ion-soft);
	}
	/* a short beam of light marks the current page */
	.rail a[aria-current='page']::before {
		content: '';
		position: absolute;
		left: -12px;
		top: 12px;
		bottom: 12px;
		width: 3px;
		border-radius: 0 3px 3px 0;
		background: var(--ion);
		box-shadow: 0 0 12px var(--ion);
	}
	.search {
		margin-top: auto;
	}
	/* Desktop: labels appear as a tooltip-like tag on hover / focus. */
	.label {
		position: absolute;
		left: calc(100% + 12px);
		top: 50%;
		translate: -4px -50%;
		padding: 4px 10px;
		border-radius: var(--radius-sm);
		border: 1px solid var(--line-strong);
		background: var(--panel-glass-strong);
		color: var(--text);
		font-size: var(--fs-xs);
		font-weight: 700;
		white-space: nowrap;
		pointer-events: none;
		opacity: 0;
		transition:
			opacity var(--dur-fast) var(--ease-out),
			translate var(--dur-fast) var(--ease-out);
	}
	.rail a:hover .label,
	.rail a:focus-visible .label,
	.search:hover .label,
	.search:focus-visible .label {
		opacity: 1;
		translate: 0 -50%;
	}

	/* Mobile: the rail becomes a bottom bar with visible labels. */
	@media (max-width: 720px) {
		.shell {
			grid-template-columns: 1fr;
		}
		main {
			padding: var(--sp-5) var(--sp-4) calc(96px + env(safe-area-inset-bottom));
		}
		.rail {
			position: fixed;
			top: auto;
			bottom: 0;
			left: 0;
			right: 0;
			height: auto;
			flex-direction: row;
			justify-content: space-around;
			gap: 0;
			padding: var(--sp-2) var(--sp-2) calc(var(--sp-2) + env(safe-area-inset-bottom));
			border-right: 0;
			border-top: 1px solid var(--line);
			background: var(--panel-glass-strong);
		}
		.mark {
			display: none;
		}
		ul {
			flex-direction: row;
			flex: 1;
			justify-content: space-around;
		}
		.rail a:not(.mark),
		.search {
			width: 64px;
			height: 56px;
			gap: 2px;
			font-size: 1.35rem;
			align-content: center;
		}
		.search {
			margin-top: 0;
		}
		.rail a[aria-current='page']::before {
			left: 18px;
			right: 18px;
			top: -9px;
			bottom: auto;
			width: auto;
			height: 3px;
			border-radius: 0 0 3px 3px;
		}
		.label {
			position: static;
			translate: none;
			padding: 0;
			border: 0;
			background: none;
			opacity: 1;
			font-size: 0.68rem;
			color: inherit;
		}
	}
</style>
