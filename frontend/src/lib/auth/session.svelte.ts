/**
 * The signed-in learner, shared by every page.
 * Tokens live in HttpOnly cookies; this only knows who the user is and when
 * the access token runs out, so it can refresh 60 s before that.
 */

import { ApiError, api, readCookie } from '#lib/api/client.ts';
import { prefs } from '#lib/prefs/prefs.svelte.ts';
import { createRefresher, localExpiry, refreshDelay, type RefreshedSession } from './refresh.ts';

/** The service worker's cache of offline data (see src/service-worker/index.ts). */
const OFFLINE_DATA_CACHE = 'ctx-data-v1';

export type User = {
	id: string;
	email: string;
	display_name: string;
	level: string | null;
	daily_goal: number;
	theme: 'system' | 'dark' | 'light';
	motion: 'system' | 'reduced' | 'full';
	sound_enabled: boolean;
};

type SessionOut = RefreshedSession<User>;
type Status = 'unknown' | 'authenticated' | 'anonymous';
type Message =
	| { type: 'login' }
	| { type: 'logout' }
	| { type: 'refreshed'; accessExpiresAt: number };

const CHANNEL = 'ctx-auth';

class Session {
	status = $state<Status>('unknown');
	user = $state<User | null>(null);
	accessExpiresAt = $state<number | null>(null);
	/** Set when a session ended on its own (expired or revoked): the login page says so. */
	expired = $state(false);

	#timer: ReturnType<typeof setTimeout> | undefined;
	#channel: BroadcastChannel | null = null;
	#loading: Promise<void> | null = null;
	#refresher = createRefresher<User>({
		post: () => api.post<SessionOut>('/auth/refresh'),
		locks: typeof window !== 'undefined' && 'locks' in navigator ? navigator.locks : null,
		storage: typeof window !== 'undefined' ? localStorage : null,
		now: () => Date.now()
	});

	constructor() {
		api.setUnauthorizedHandler((since) => this.refresh(since));
		if (typeof window !== 'undefined' && 'BroadcastChannel' in window) {
			this.#channel = new BroadcastChannel(CHANNEL);
			this.#channel.onmessage = (event: MessageEvent<Message>) => this.#onMessage(event.data);
		}
		if (typeof document !== 'undefined') {
			// Timers sleep in background tabs: catch up when the tab comes back.
			document.addEventListener('visibilitychange', () => {
				if (document.visibilityState !== 'visible' || this.status !== 'authenticated') return;
				if (this.accessExpiresAt !== null && refreshDelay(this.accessExpiresAt, Date.now()) === 0) {
					void this.refresh(Date.now());
				}
			});
		}
	}

	/** Load the session once (first protected page). Later calls reuse the answer. */
	ensure(): Promise<void> {
		if (this.status !== 'unknown') return Promise.resolve();
		// The CSRF cookie lives exactly as long as a session. No cookie: nobody is logged
		// in here, so skip the requests (and the 401s in the console).
		if (typeof document !== 'undefined' && readCookie('ctx_csrf') === null) {
			this.status = 'anonymous';
			return Promise.resolve();
		}
		this.#loading ??= this.load().finally(() => (this.#loading = null));
		return this.#loading;
	}

	async load(): Promise<void> {
		try {
			this.#apply(await api.get<SessionOut>('/auth/session'));
		} catch (error) {
			// 401 = not logged in (the refresh was already tried). Anything else is a real error.
			if (error instanceof ApiError && error.status === 401) this.#clear(this.expired);
			else throw error;
		}
	}

	async login(email: string, password: string): Promise<void> {
		this.#apply(await api.post<SessionOut>('/auth/login', { email, password }));
		this.expired = false;
		this.#post({ type: 'login' });
		// A theme or motion chosen on the account follows the learner to this device.
		const user = this.user;
		if (user?.theme && user.theme !== 'system') prefs.setTheme(user.theme);
		if (user?.motion && user.motion !== 'system') prefs.setMotion(user.motion);
	}

	async register(displayName: string, email: string, password: string): Promise<void> {
		this.#apply(
			await api.post<SessionOut>('/auth/register', { display_name: displayName, email, password })
		);
		this.expired = false;
		this.#post({ type: 'login' });
	}

	async logout(everywhere = false): Promise<void> {
		try {
			await api.post(everywhere ? '/auth/logout-all' : '/auth/logout');
		} catch (error) {
			// Already logged out on the server: still clear here.
			if (!(error instanceof ApiError) || error.status !== 401) throw error;
		}
		this.#clear(false);
		this.#post({ type: 'logout' });
	}

	/** The account is gone (deleted): forget it here and in other tabs. */
	forget(): void {
		this.#clear(false);
		this.#post({ type: 'logout' });
	}

	/** Returns true when the access cookie is fresh again (a retry makes sense). */
	async refresh(since: number): Promise<boolean> {
		const result = await this.#refresher.refresh(since);
		if (result.kind === 'refreshed') {
			this.#apply(result.session);
			this.#post({ type: 'refreshed', accessExpiresAt: this.accessExpiresAt! });
			return true;
		}
		if (result.kind === 'adopted') {
			this.accessExpiresAt = result.accessExpiresAt;
			this.#schedule();
			return true;
		}
		const code = result.error instanceof ApiError ? result.error.code : null;
		if (code === 'network') return false; // offline: keep the session, try again later
		this.#clear(
			this.status === 'authenticated' || code === 'session_expired' || code === 'session_revoked'
		);
		return false;
	}

	#apply(session: SessionOut): void {
		this.user = session.user;
		this.accessExpiresAt = localExpiry(session, Date.now());
		this.status = 'authenticated';
		this.#schedule();
	}

	#clear(expired: boolean): void {
		clearTimeout(this.#timer);
		this.user = null;
		this.accessExpiresAt = null;
		this.status = 'anonymous';
		if (expired) this.expired = true;
		// The offline copy of the session and Lexicon (service-worker.ts) leaves with the user.
		if (typeof caches !== 'undefined') void caches.delete(OFFLINE_DATA_CACHE).catch(() => {});
	}

	#schedule(): void {
		clearTimeout(this.#timer);
		if (this.accessExpiresAt === null) return;
		this.#timer = setTimeout(
			() => void this.refresh(Date.now()),
			refreshDelay(this.accessExpiresAt, Date.now())
		);
	}

	#post(message: Message): void {
		this.#channel?.postMessage(message);
	}

	#onMessage(message: Message): void {
		if (message.type === 'logout') this.#clear(false);
		else if (message.type === 'login') void this.load();
		else if (message.type === 'refreshed' && this.status === 'authenticated') {
			this.accessExpiresAt = message.accessExpiresAt;
			this.#schedule();
		}
	}
}

export const session = new Session();
