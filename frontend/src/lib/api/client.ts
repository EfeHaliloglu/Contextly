/**
 * Fetch wrapper for /api/v1.
 * - same origin, cookies only (no tokens in JS)
 * - CSRF: echoes the ctx_csrf cookie in X-CSRF-Token on unsafe methods
 * - one silent refresh + retry on 401 (see auth/refresh.ts for the cross-tab lock)
 * - every failure becomes an ApiError with a plain-English message
 */

export const API_BASE = '/api/v1';
const CSRF_COOKIE = 'ctx_csrf';
const CSRF_HEADER = 'X-CSRF-Token';
const SAFE = new Set(['GET', 'HEAD', 'OPTIONS']);
/** These answer 401 on purpose; refreshing would not help. */
const NO_REFRESH = ['/auth/login', '/auth/register', '/auth/refresh'];

export const NETWORK_MESSAGE = 'We could not reach Contextly. Check your connection and try again.';

export class ApiError extends Error {
	constructor(
		readonly status: number,
		readonly code: string,
		message: string,
		readonly fields: string[] = []
	) {
		super(message);
		this.name = 'ApiError';
	}
}

export type RequestOptions = {
	method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
	body?: unknown;
	signal?: AbortSignal;
};

export type ClientDeps = {
	fetch: typeof fetch;
	/** Reads a cookie by name (document.cookie in the browser). */
	cookie: (name: string) => string | null;
	now: () => number;
};

export function readCookie(name: string): string | null {
	if (typeof document === 'undefined') return null;
	for (const part of document.cookie.split(';')) {
		const [key, ...rest] = part.trim().split('=');
		if (key === name) return decodeURIComponent(rest.join('='));
	}
	return null;
}

async function toError(response: Response): Promise<ApiError> {
	try {
		const data = (await response.json()) as {
			error?: { code?: string; message?: string; fields?: string[] };
		};
		if (data.error?.code) {
			return new ApiError(
				response.status,
				data.error.code,
				data.error.message ?? 'Something went wrong.',
				data.error.fields ?? []
			);
		}
	} catch {
		// not JSON: fall through
	}
	return new ApiError(response.status, 'error', 'Something went wrong. Please try again.');
}

export function createClient(deps: ClientDeps) {
	/**
	 * Called once when a request gets 401. `since` is when that request started,
	 * so a refresh finished by another tab after it counts. Resolves true if a
	 * retry is worth it.
	 */
	let onUnauthorized: ((since: number) => Promise<boolean>) | null = null;

	async function send(path: string, options: RequestOptions): Promise<Response> {
		const method = options.method ?? 'GET';
		const headers: Record<string, string> = { accept: 'application/json' };
		if (options.body !== undefined) headers['content-type'] = 'application/json';
		if (!SAFE.has(method)) {
			const csrf = deps.cookie(CSRF_COOKIE);
			if (csrf) headers[CSRF_HEADER] = csrf;
		}
		try {
			return await deps.fetch(API_BASE + path, {
				method,
				headers,
				body: options.body === undefined ? undefined : JSON.stringify(options.body),
				credentials: 'same-origin',
				signal: options.signal
			});
		} catch (error) {
			if (error instanceof DOMException && error.name === 'AbortError') throw error;
			throw new ApiError(0, 'network', NETWORK_MESSAGE);
		}
	}

	async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
		const startedAt = deps.now();
		let response = await send(path, options);
		if (
			response.status === 401 &&
			onUnauthorized &&
			!NO_REFRESH.some((p) => path.startsWith(p)) &&
			(await onUnauthorized(startedAt))
		) {
			response = await send(path, options);
		}
		if (!response.ok) throw await toError(response);
		if (response.status === 204) return undefined as T;
		return (await response.json()) as T;
	}

	return {
		request,
		get: <T>(path: string, signal?: AbortSignal) => request<T>(path, { signal }),
		post: <T>(path: string, body?: unknown) => request<T>(path, { method: 'POST', body }),
		setUnauthorizedHandler(handler: ((since: number) => Promise<boolean>) | null) {
			onUnauthorized = handler;
		}
	};
}

export type ApiClient = ReturnType<typeof createClient>;

export const api: ApiClient = createClient({
	fetch: (...args) => fetch(...args),
	cookie: readCookie,
	now: () => Date.now()
});
