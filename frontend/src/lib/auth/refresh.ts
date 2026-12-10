/**
 * Refresh coordination.
 *
 * The refresh token rotates, and using an old one revokes the whole session
 * (theft protection). So two refreshes must never race:
 * - in one tab, concurrent callers share one in-flight refresh;
 * - across tabs, a Web Lock lets one tab refresh at a time, and a tab that
 *   gets the lock after another tab already refreshed adopts that result
 *   instead of sending its (now old) refresh cookie again.
 */

export type RefreshedSession<U = unknown> = {
	user: U;
	access_expires_at: string;
	/** Seconds left on the access token: timed with the local clock, so skew does not matter. */
	access_expires_in: number;
	session_expires_at?: string | null;
};

/** When the access token runs out, on this device's clock. */
export function localExpiry(session: RefreshedSession, now: number): number {
	return now + session.access_expires_in * 1000;
}

export type RefreshResult<U = unknown> =
	| { kind: 'refreshed'; session: RefreshedSession<U> }
	| { kind: 'adopted'; accessExpiresAt: number }
	| { kind: 'failed'; error: unknown };

export type Shared = { refreshedAt: number; accessExpiresAt: number };

export type RefreshDeps<U> = {
	/** POST /auth/refresh. Throws on failure. */
	post: () => Promise<RefreshedSession<U>>;
	locks: Pick<LockManager, 'request'> | null;
	storage: Pick<Storage, 'getItem' | 'setItem'> | null;
	now: () => number;
};

export const LOCK_NAME = 'ctx-refresh';
export const SHARED_KEY = 'ctx-refresh-state';

export function readShared(storage: Pick<Storage, 'getItem'> | null): Shared | null {
	try {
		const raw = storage?.getItem(SHARED_KEY);
		if (!raw) return null;
		const value = JSON.parse(raw) as Partial<Shared>;
		return typeof value.refreshedAt === 'number' && typeof value.accessExpiresAt === 'number'
			? (value as Shared)
			: null;
	} catch {
		return null;
	}
}

export function createRefresher<U>(deps: RefreshDeps<U>) {
	let inflight: Promise<RefreshResult<U>> | null = null;

	async function underLock(since: number): Promise<RefreshResult<U>> {
		const shared = readShared(deps.storage);
		if (shared && shared.refreshedAt >= since && shared.accessExpiresAt > deps.now()) {
			return { kind: 'adopted', accessExpiresAt: shared.accessExpiresAt };
		}
		try {
			const session = await deps.post();
			const now = deps.now();
			const record: Shared = { refreshedAt: now, accessExpiresAt: localExpiry(session, now) };
			deps.storage?.setItem(SHARED_KEY, JSON.stringify(record));
			return { kind: 'refreshed', session };
		} catch (error) {
			return { kind: 'failed', error };
		}
	}

	/**
	 * Refresh, unless someone (this tab or another) already did it after `since`.
	 * Callers that arrive while a refresh is running get the same result.
	 */
	function refresh(since: number): Promise<RefreshResult<U>> {
		inflight ??= (
			deps.locks
				? (deps.locks.request(LOCK_NAME, () => underLock(since)) as Promise<RefreshResult<U>>)
				: underLock(since)
		).finally(() => {
			inflight = null;
		});
		return inflight;
	}

	return { refresh };
}

/** When to refresh before the access token runs out: 60 s early, never in the past. */
export function refreshDelay(accessExpiresAt: number, now: number, lead = 60_000): number {
	return Math.max(0, accessExpiresAt - lead - now);
}
