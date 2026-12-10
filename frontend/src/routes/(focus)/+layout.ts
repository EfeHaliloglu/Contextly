import { requireSession } from '#lib/auth/guard.ts';
import type { LayoutLoad } from './$types';

/** Focus mode (a test and its results): no navigation, but a session is needed. */
export const load: LayoutLoad = ({ url }) => requireSession(url);
