import { redirect } from '@sveltejs/kit';
import { session } from '#lib/auth/session.svelte.ts';
import type { LayoutLoad } from './$types';

/** Every page in (app) needs a session. Without one: the login page, then back here. */
export const load: LayoutLoad = async ({ url }) => {
	await session.ensure();
	if (session.status !== 'authenticated') {
		redirect(307, `/login?next=${encodeURIComponent(url.pathname + url.search)}`);
	}
};
