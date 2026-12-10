<!-- Focus mode: nothing but the test. The aurora stays; navigation goes away. -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { session } from '#lib/auth/session.svelte.ts';
	import AuroraField from '#lib/components/AuroraField.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	$effect(() => {
		if (session.status !== 'anonymous') return;
		const next = encodeURIComponent(page.url.pathname);
		void goto(session.expired ? `/login?next=${next}` : '/login', { replace: true });
	});
</script>

<AuroraField />
<div class="focus">
	{@render children()}
</div>

<style>
	.focus {
		position: relative;
		z-index: var(--z-content);
		min-height: 100dvh;
		view-transition-name: page;
	}
</style>
