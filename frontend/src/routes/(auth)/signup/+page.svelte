<script lang="ts">
	import { tick } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { safeNext } from '#lib/auth/next.ts';
	import { session } from '#lib/auth/session.svelte.ts';
	import { emailError, nameError, newPasswordError } from '#lib/auth/validate.ts';
	import AuthForm from '#lib/components/auth/AuthForm.svelte';
	import PasswordMeter from '#lib/components/auth/PasswordMeter.svelte';
	import Button from '#lib/components/Button.svelte';
	import Input from '#lib/components/Input.svelte';
	import { copy } from '#lib/copy/en.ts';

	let name = $state('');
	let email = $state('');
	let password = $state('');
	let tried = $state(false);
	let busy = $state(false);
	let serverError = $state<string | null>(null);

	const errors = $derived({
		name: nameError(name),
		email: emailError(email),
		password: newPasswordError(password)
	});
	const next = $derived(page.url.searchParams.get('next'));

	async function submit() {
		tried = true;
		serverError = null;
		if (errors.name || errors.email || errors.password) {
			await tick();
			document.querySelector<HTMLInputElement>('[aria-invalid="true"]')?.focus();
			return;
		}
		busy = true;
		try {
			await session.register(name.trim(), email, password);
			// A new learner starts by finding their level (unless they came for a page).
			await goto(safeNext(next, '/placement'), { replace: true });
		} catch (error) {
			serverError = (error as Error).message;
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head><title>{copy.auth.signup} · {copy.app.name}</title></svelte:head>

<AuthForm
	title={copy.auth.signupTitle}
	lead={copy.auth.signupLead}
	error={serverError}
	onsubmit={submit}
>
	<Input
		label={copy.auth.name}
		name="name"
		autocomplete="nickname"
		maxlength={60}
		bind:value={name}
		hint={copy.auth.nameHint}
		error={tried ? errors.name : null}
	/>
	<Input
		label={copy.auth.email}
		type="email"
		name="email"
		autocomplete="email"
		inputmode="email"
		bind:value={email}
		error={tried ? errors.email : null}
	/>
	<div class="password">
		<Input
			label={copy.auth.password}
			type="password"
			name="password"
			autocomplete="new-password"
			maxlength={128}
			bind:value={password}
			hint={copy.auth.passwordHint}
			error={tried ? errors.password : null}
		/>
		<PasswordMeter {password} />
	</div>
	<Button type="submit" size="lg" loading={busy}>{copy.auth.signup}</Button>

	{#snippet footer()}
		{copy.auth.toLogin}
		<a href="/login{next ? `?next=${encodeURIComponent(next)}` : ''}">{copy.auth.toLoginLink}</a>
	{/snippet}
</AuthForm>

<style>
	.password {
		display: grid;
		gap: var(--sp-2);
	}
</style>
