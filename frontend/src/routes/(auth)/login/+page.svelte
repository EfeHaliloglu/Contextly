<script lang="ts">
	import { tick } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { safeNext } from '#lib/auth/next.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import { emailError } from '#lib/auth/validate.ts';
	import AuthForm from '#lib/components/auth/AuthForm.svelte';
	import Button from '#lib/components/Button.svelte';
	import Input from '#lib/components/Input.svelte';
	import { copy } from '#lib/copy/en.ts';

	let email = $state('');
	let password = $state('');
	let tried = $state(false);
	let busy = $state(false);
	let serverError = $state<string | null>(null);

	const errors = $derived({
		email: emailError(email),
		password: password ? null : copy.auth.missingPassword
	});
	const next = $derived(page.url.searchParams.get('next'));

	async function submit() {
		tried = true;
		serverError = null;
		if (errors.email || errors.password) {
			await tick();
			document.querySelector<HTMLInputElement>('[aria-invalid="true"]')?.focus();
			return;
		}
		busy = true;
		try {
			await session.login(email, password);
			await goto(safeNext(next), { replaceState: true });
		} catch (error) {
			serverError = (error as Error).message;
			password = '';
			tried = false; // an empty field after a refused login is not a mistake
			await tick();
			document.querySelector<HTMLInputElement>('input[name="password"]')?.focus();
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head><title>{copy.auth.login} · {copy.app.name}</title></svelte:head>

<AuthForm
	title={copy.auth.loginTitle}
	lead={copy.auth.loginLead}
	notice={session.expired ? copy.auth.expired : null}
	error={serverError}
	onsubmit={submit}
>
	<Input
		label={copy.auth.email}
		type="email"
		name="email"
		autocomplete="email"
		inputmode="email"
		bind:value={email}
		error={tried ? errors.email : null}
	/>
	<Input
		label={copy.auth.password}
		type="password"
		name="password"
		autocomplete="current-password"
		bind:value={password}
		error={tried ? errors.password : null}
	/>
	<Button type="submit" size="lg" loading={busy}>{copy.auth.login}</Button>

	{#snippet footer()}
		{copy.auth.toSignup}
		<a href="/signup{next ? `?next=${encodeURIComponent(next)}` : ''}">{copy.auth.toSignupLink}</a>
	{/snippet}
</AuthForm>
