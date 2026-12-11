/**
 * Offline support (M11.6): the app opens without a network, and the Lexicon can be read.
 *
 * - App files (hashed JS/CSS, fonts, static files, the SPA shell): cached at install.
 * - Pages: network first; offline, the cached shell renders the route.
 * - Data: only the session and the Lexicon (GET), network first, so the newest copy is
 *   kept for offline reading. Nothing else from the API is stored. Logging out deletes
 *   this data (session.svelte.ts) so the next person on the device never sees it.
 */
import { version } from '$app/env';
import { assets, immutable, prerendered } from '$app/manifest';
import { self as sw } from '$app/service-worker';

const APP_CACHE = `ctx-app-${version}`;
const DATA_CACHE = 'ctx-data-v1'; // also named in session.svelte.ts
const SHELL = '/200.html';
// The manifest paths are relative to the base path ("/" here): make them absolute.
const APP_FILES = [...immutable, ...assets, ...prerendered].map(
	({ path }) => new URL(path, sw.location.origin).pathname
);
APP_FILES.push(SHELL);
const OFFLINE_DATA = ['/api/v1/auth/session', '/api/v1/notebook'];

sw.addEventListener('install', (event) => {
	event.waitUntil(
		caches
			.open(APP_CACHE)
			.then((cache) => cache.addAll(APP_FILES))
			.then(() => sw.skipWaiting())
	);
});

sw.addEventListener('activate', (event) => {
	event.waitUntil(
		caches
			.keys()
			.then((keys) =>
				Promise.all(
					keys
						.filter((key) => key.startsWith('ctx-app-') && key !== APP_CACHE)
						.map((key) => caches.delete(key))
				)
			)
			.then(() => sw.clients.claim())
	);
});

/** Network first; keep a copy of good answers in `cacheName`; offline, use the copy. */
async function networkFirst(request: Request, cacheName: string, fallback?: string) {
	const cache = await caches.open(cacheName);
	try {
		const response = await fetch(request);
		if (response.ok) await cache.put(request, response.clone());
		return response;
	} catch (error) {
		const cached = (await cache.match(request)) ?? (fallback && (await caches.match(fallback)));
		if (cached) return cached;
		throw error;
	}
}

sw.addEventListener('fetch', (event) => {
	const request = event.request;
	if (request.method !== 'GET') return;
	const url = new URL(request.url);
	if (url.origin !== sw.location.origin) return;

	if (url.pathname.startsWith('/api/')) {
		if (OFFLINE_DATA.includes(url.pathname)) {
			event.respondWith(networkFirst(request, DATA_CACHE));
		}
		return; // every other API call goes straight to the network
	}

	if (request.mode === 'navigate') {
		event.respondWith(networkFirst(request, APP_CACHE, SHELL));
		return;
	}

	if (APP_FILES.includes(url.pathname)) {
		event.respondWith(caches.match(request).then((hit) => hit ?? fetch(request)));
	}
});
