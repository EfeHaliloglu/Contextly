import { requireSession } from '#lib/auth/guard.ts';
import type { LayoutLoad } from './$types';

/** Every page in (app) needs a session. */
export const load: LayoutLoad = ({ url }) => requireSession(url);
