import { redirect } from '@sveltejs/kit';
import { session } from '#lib/auth/session.svelte.ts';
import { safeNext } from '#lib/auth/next.ts';
import type { LayoutLoad } from './$types';

/** Already logged in? Skip the form. */
export const load: LayoutLoad = async ({ url }) => {
	try {
		await session.ensure();
	} catch {
		// API down: still show the form; submitting will explain.
	}
	if (session.status === 'authenticated') redirect(307, safeNext(url.searchParams.get('next')));
};
