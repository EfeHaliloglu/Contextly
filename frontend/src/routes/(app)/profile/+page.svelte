<!--
	Profile: account, learning (level, daily goal), appearance (theme, motion, sound),
	open sessions, password and account deletion. Changes save at once (PATCH /me);
	theme and motion also apply to this device right away.
-->
<script lang="ts">
	import Laptop from 'phosphor-svelte/lib/Laptop';
	import SignOut from 'phosphor-svelte/lib/SignOut';
	import Warning from 'phosphor-svelte/lib/Warning';
	import { goto } from '$app/navigation';
	import { ApiError, api } from '#lib/api/client.ts';
	import { deviceName } from '#lib/auth/device.ts';
	import { session, type User } from '#lib/auth/session.svelte.ts';
	import PasswordMeter from '#lib/components/auth/PasswordMeter.svelte';
	import Button from '#lib/components/Button.svelte';
	import Dialog from '#lib/components/Dialog.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import Input from '#lib/components/Input.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Segmented from '#lib/components/Segmented.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import Tag from '#lib/components/Tag.svelte';
	import { toasts } from '#lib/components/toasts.svelte.ts';
	import { copy } from '#lib/copy/en.ts';
	import { prefs, type MotionPref, type ThemePref } from '#lib/prefs/prefs.svelte.ts';
	import { play } from '#lib/sound.ts';
	import { relativePast } from '#lib/time.ts';
	import type { DeviceSession } from '#lib/types/me.ts';

	const GOALS = [5, 10, 20, 30, 50];
	const user = $derived(session.user);

	// --- saving profile fields ---------------------------------------------------------------
	async function save(patch: Partial<User>, quiet = false) {
		try {
			session.user = await api.request<User>('/me', { method: 'PATCH', body: patch });
			if (!quiet) toasts.push(copy.profile.saved, 'success', 2000);
		} catch (error) {
			toasts.push((error as Error).message, 'error');
		}
	}

	function setTheme(value: ThemePref) {
		prefs.setTheme(value);
		void save({ theme: value }, true);
	}

	function setMotion(value: MotionPref) {
		prefs.setMotion(value);
		void save({ motion: value }, true);
	}

	let name = $state(session.user?.display_name ?? '');
	const nameError = $derived(name.trim() ? null : copy.auth.missingName);
	async function saveName(event: SubmitEvent) {
		event.preventDefault();
		if (nameError || name.trim() === user?.display_name) return;
		await save({ display_name: name.trim() });
	}

	// --- sessions ----------------------------------------------------------------------------
	let devices = $state<DeviceSession[] | null>(null);
	const loadDevices = () =>
		api.get<DeviceSession[]>('/me/sessions').then(
			(list) => (devices = list),
			() => (devices = [])
		);
	void loadDevices();

	let busy = $state<string | null>(null);

	async function endDevice(device: DeviceSession) {
		busy = device.id;
		try {
			await api.request(`/me/sessions/${device.id}`, { method: 'DELETE' });
			toasts.push(copy.profile.ended, 'success');
			await loadDevices();
		} catch (error) {
			toasts.push((error as Error).message, 'error');
		} finally {
			busy = null;
		}
	}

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

	// --- password ----------------------------------------------------------------------------
	let current = $state('');
	let fresh = $state('');
	let passwordError = $state<string | null>(null);
	let changing = $state(false);
	const freshError = $derived(
		fresh.length && fresh.length < 10 ? copy.auth.shortPassword(10 - fresh.length) : null
	);

	async function changePassword(event: SubmitEvent) {
		event.preventDefault();
		passwordError = null;
		if (!current || fresh.length < 10) {
			passwordError = !current ? copy.auth.missingPassword : copy.auth.shortPassword(10 - fresh.length);
			return;
		}
		changing = true;
		try {
			await api.request('/me/password', {
				method: 'PUT',
				body: { current_password: current, new_password: fresh }
			});
			current = fresh = '';
			toasts.push(copy.profile.passwordChanged, 'success');
			await loadDevices();
		} catch (error) {
			passwordError = (error as Error).message;
		} finally {
			changing = false;
		}
	}

	// --- delete --------------------------------------------------------------------------------
	let deleteOpen = $state(false);
	let deletePassword = $state('');
	let deleteError = $state<string | null>(null);
	let deleting = $state(false);

	async function deleteAccount(event: SubmitEvent) {
		event.preventDefault();
		deleteError = null;
		if (!deletePassword) {
			deleteError = copy.auth.missingPassword;
			return;
		}
		deleting = true;
		try {
			await api.request('/me', { method: 'DELETE', body: { password: deletePassword } });
			deleteOpen = false;
			// Leave the app first, so the shell does not send us to the login page.
			await goto('/', { replace: true });
			session.forget();
			toasts.push(copy.profile.deleted, 'info', 8000);
		} catch (error) {
			deleteError =
				error instanceof ApiError && error.status === 403 ? error.message : (error as Error).message;
		} finally {
			deleting = false;
		}
	}
</script>

<svelte:head><title>{copy.profile.title} · {copy.app.name}</title></svelte:head>

<PageHeader eyebrow={copy.nav.profile} title={user?.display_name ?? copy.profile.title} />

<div class="grid">
	<GlassPanel as="section" aria-labelledby="p-account">
		<h2 id="p-account" class="mono section">{copy.profile.account}</h2>
		<form class="stack" onsubmit={saveName} novalidate>
			<Input label={copy.auth.name} bind:value={name} autocomplete="name" maxlength={60} error={nameError} />
			<div class="field">
				<p class="mono small">{copy.auth.email}</p>
				<p class="value">{user?.email}</p>
			</div>
			<div><Button type="submit" variant="secondary" disabled={!!nameError || name.trim() === user?.display_name}>{copy.common.save}</Button></div>
		</form>
	</GlassPanel>

	<GlassPanel as="section" aria-labelledby="p-learning">
		<h2 id="p-learning" class="mono section">{copy.profile.learning}</h2>
		<div class="stack">
			<div class="field">
				<p class="mono small">{copy.profile.level}</p>
				<div class="level-row">
					{#if user?.level}
						<span class="level">{user.level}</span>
						<span class="muted">{copy.placement.levels[user.level as keyof typeof copy.placement.levels].name}</span>
					{:else}
						<span class="muted">{copy.profile.levelNone}</span>
					{/if}
				</div>
				<div><Button href="/placement" variant="ghost" size="sm">{copy.profile.retake}</Button></div>
			</div>
			<Segmented
				label={copy.profile.goal}
				value={String(user?.daily_goal ?? 10)}
				onchange={(v: string) => save({ daily_goal: Number(v) })}
				options={GOALS.map((g) => ({ value: String(g), label: copy.profile.goalOption(g) }))}
			/>
			<p class="hint">{copy.profile.goalHint}</p>
		</div>
	</GlassPanel>

	<GlassPanel as="section" aria-labelledby="p-look">
		<h2 id="p-look" class="mono section">{copy.profile.appearance}</h2>
		<div class="stack">
			<Segmented
				label={copy.prefs.theme}
				value={prefs.theme}
				onchange={setTheme}
				options={[
					{ value: 'system', label: copy.prefs.system },
					{ value: 'dark', label: copy.prefs.dark },
					{ value: 'light', label: copy.prefs.light }
				]}
			/>
			<Segmented
				label={copy.prefs.motion}
				value={prefs.motion}
				onchange={setMotion}
				options={[
					{ value: 'system', label: copy.prefs.system },
					{ value: 'reduced', label: copy.prefs.reduced },
					{ value: 'full', label: copy.prefs.full }
				]}
			/>
			<Segmented
				label={copy.profile.sound}
				value={user?.sound_enabled ? 'on' : 'off'}
				onchange={(v: string) => {
					if (v === 'on') play('correct', true); // a preview of what the learner turns on
					void save({ sound_enabled: v === 'on' }, true);
				}}
				options={[
					{ value: 'off', label: copy.profile.off },
					{ value: 'on', label: copy.profile.on }
				]}
			/>
			<p class="hint">{copy.profile.soundHint}</p>
		</div>
	</GlassPanel>

	<GlassPanel as="section" aria-labelledby="p-devices">
		<h2 id="p-devices" class="mono section">{copy.profile.devices}</h2>
		<p class="hint">{copy.profile.devicesHint}</p>
		{#if !devices}
			<div class="stack"><Skeleton /><Skeleton width="70%" /></div>
		{:else}
			<ul class="devices">
				{#each devices as device (device.id)}
					{@const name = deviceName(device.user_agent)}
					<li>
						<span class="icon" aria-hidden="true"><Laptop weight="duotone" /></span>
						<span class="what">
							<span>{name}</span>
							<span class="mono small">{copy.profile.lastActive(relativePast(device.last_active_at))}</span>
						</span>
						{#if device.current}
							<Tag tone="ion">{copy.profile.thisDevice}</Tag>
						{:else}
							<Button
								variant="ghost"
								size="sm"
								loading={busy === device.id}
								aria-label={copy.profile.endSessionOf(name)}
								onclick={() => endDevice(device)}
							>
								{copy.profile.endSession}
							</Button>
						{/if}
					</li>
				{/each}
			</ul>
		{/if}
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

	<GlassPanel as="section" aria-labelledby="p-password">
		<h2 id="p-password" class="mono section">{copy.profile.password}</h2>
		<form class="stack" onsubmit={changePassword} novalidate>
			<!-- A hidden username field helps password managers save the right account. -->
			<input class="visually-hidden" type="email" autocomplete="username" value={user?.email ?? ''} tabindex="-1" aria-hidden="true" readonly />
			<Input label={copy.profile.currentPassword} type="password" bind:value={current} autocomplete="current-password" />
			<div class="stack-sm">
				<Input label={copy.profile.newPassword} type="password" bind:value={fresh} autocomplete="new-password" hint={copy.auth.passwordHint} error={freshError} />
				<PasswordMeter password={fresh} />
			</div>
			{#if passwordError}<p class="error" role="alert">{passwordError}</p>{/if}
			<div><Button type="submit" variant="secondary" loading={changing}>{copy.profile.changePassword}</Button></div>
		</form>
	</GlassPanel>

	<GlassPanel as="section" aria-labelledby="p-danger" glow="flare">
		<h2 id="p-danger" class="mono section danger-title">{copy.profile.danger}</h2>
		<p class="hint">{copy.profile.deleteBody}</p>
		<div><Button variant="danger" onclick={() => (deleteOpen = true)}>{copy.profile.deleteOpen}</Button></div>
	</GlassPanel>
</div>

<Dialog bind:open={deleteOpen} title={copy.profile.deleteTitle}>
	<form id="delete-form" class="stack" onsubmit={deleteAccount} novalidate>
		<p class="warn"><Warning weight="duotone" aria-hidden="true" /> {copy.profile.deleteBody}</p>
		<Input label={copy.profile.deleteConfirm} type="password" bind:value={deletePassword} autocomplete="current-password" error={deleteError} />
	</form>
	{#snippet actions()}
		<Button variant="ghost" onclick={() => (deleteOpen = false)}>{copy.lexicon.keep}</Button>
		<Button variant="danger" type="submit" form="delete-form" loading={deleting}>{copy.profile.deleteCta}</Button>
	{/snippet}
</Dialog>

<style>
	.grid {
		display: grid;
		gap: var(--sp-5);
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 380px), 1fr));
		align-items: start;
	}
	.section {
		margin-bottom: var(--sp-4);
		color: var(--text-muted);
		font-weight: 500;
	}
	.stack {
		display: grid;
		gap: var(--sp-4);
	}
	.stack-sm {
		display: grid;
		gap: var(--sp-2);
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: var(--sp-4);
	}
	.field {
		display: grid;
		gap: var(--sp-2);
	}
	.small {
		font-size: var(--fs-xs);
		letter-spacing: var(--tracking-mono);
		text-transform: uppercase;
		color: var(--text-muted);
	}
	.value {
		overflow-wrap: anywhere;
	}
	.level-row {
		display: flex;
		align-items: baseline;
		gap: var(--sp-3);
	}
	.level {
		font-family: var(--font-display);
		font-size: var(--fs-2xl);
		line-height: 1;
		color: var(--signal-ink);
	}
	.hint {
		font-size: var(--fs-sm);
		color: var(--text-muted);
	}
	.devices {
		display: grid;
		gap: var(--sp-2);
		list-style: none;
		margin: var(--sp-3) 0 0;
		padding: 0;
	}
	.devices li {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-2) var(--sp-3);
		border-radius: var(--radius);
		border: 1px solid var(--line);
	}
	.devices .icon {
		font-size: 1.4rem;
		color: var(--text-muted);
	}
	.what {
		display: grid;
		gap: 2px;
	}
	.error {
		color: var(--flare);
	}
	.danger-title {
		color: var(--flare);
	}
	.warn {
		display: flex;
		gap: var(--sp-2);
		align-items: start;
		color: var(--text-muted);
	}
</style>
