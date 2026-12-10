import { redirect } from '@sveltejs/kit';
import { session } from './session.svelte.ts';

/** For load functions of pages that need a session: no session, go to log in, then come back. */
export async function requireSession(url: URL): Promise<void> {
	await session.ensure();
	if (session.status !== 'authenticated') {
		redirect(307, `/login?next=${encodeURIComponent(url.pathname + url.search)}`);
	}
}
