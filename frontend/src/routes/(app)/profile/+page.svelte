<!-- Profile (first version): account, appearance, sessions. M9 adds level, goal and account deletion. -->
<script lang="ts">
	import SignOut from 'phosphor-svelte/lib/SignOut';
	import { session } from '#lib/auth/session.svelte.ts';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Segmented from '#lib/components/Segmented.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import { prefs, type MotionPref, type ThemePref } from '#lib/prefs/prefs.svelte.ts';

	let busy = $state<'one' | 'all' | null>(null);

	async function logout(everywhere: boolean) {
		busy = everywhere ? 'all' : 'one';
		try {
			await session.logout(everywhere);
			toasts.push(copy.auth.loggedOut); // the shell takes us to /login
		} catch (error) {
			toasts.push((error as Error).message, 'error');
		} finally {
			busy = null;
		}
	}
</script>

<svelte:head><title>{copy.profile.title} · {copy.app.name}</title></svelte:head>

<PageHeader eyebrow={copy.nav.profile} title={session.user?.display_name ?? copy.profile.title} />

<div class="grid">
	<GlassPanel as="section" aria-labelledby="p-account">
		<h2 id="p-account" class="mono section">{copy.profile.account}</h2>
		<dl>
			<dt class="mono">{copy.auth.name}</dt>
			<dd>{session.user?.display_name}</dd>
			<dt class="mono">{copy.auth.email}</dt>
			<dd>{session.user?.email}</dd>
		</dl>
	</GlassPanel>

	<GlassPanel as="section" aria-labelledby="p-look">
		<h2 id="p-look" class="mono section">{copy.profile.appearance}</h2>
		<div class="stack">
			<Segmented
				label={copy.prefs.theme}
				value={prefs.theme}
				onchange={(v: ThemePref) => prefs.setTheme(v)}
				options={[
					{ value: 'system', label: copy.prefs.system },
					{ value: 'dark', label: copy.prefs.dark },
					{ value: 'light', label: copy.prefs.light }
				]}
			/>
			<Segmented
				label={copy.prefs.motion}
				value={prefs.motion}
				onchange={(v: MotionPref) => prefs.setMotion(v)}
				options={[
					{ value: 'system', label: copy.prefs.system },
					{ value: 'reduced', label: copy.prefs.reduced },
					{ value: 'full', label: copy.prefs.full }
				]}
			/>
		</div>
	</GlassPanel>

	<GlassPanel as="section" aria-labelledby="p-session">
		<h2 id="p-session" class="mono section">{copy.profile.session}</h2>
		<div class="row">
			<Button variant="secondary" loading={busy === 'one'} onclick={() => logout(false)}>
				{#snippet icon()}<SignOut weight="bold" />{/snippet}
				{copy.auth.logout}
			</Button>
			<Button variant="danger" loading={busy === 'all'} onclick={() => logout(true)}>
				{copy.auth.logoutAll}
			</Button>
		</div>
	</GlassPanel>
</div>

<style>
	.grid {
		display: grid;
		gap: var(--sp-5);
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 360px), 1fr));
		align-items: start;
	}
	.section {
		margin-bottom: var(--sp-4);
		color: var(--text-muted);
		font-weight: 500;
	}
	dl {
		display: grid;
		gap: var(--sp-1);
		margin: 0;
	}
	dt {
		color: var(--text-muted);
		font-size: 0.7rem;
	}
	dt:not(:first-child) {
		margin-top: var(--sp-3);
	}
	dd {
		margin: 0;
		overflow-wrap: anywhere;
	}
	.stack {
		display: grid;
		gap: var(--sp-5);
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
	}
</style>
