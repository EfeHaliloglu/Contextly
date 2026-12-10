import { describe, expect, it } from 'vitest';
import { fetchHealth } from './health';

describe('fetchHealth', () => {
	it('returns the API body', async () => {
		const fake = (async () =>
			new Response(JSON.stringify({ status: 'ok', database: 'ok' }))) as typeof fetch;
		expect(await fetchHealth(fake)).toEqual({ status: 'ok', database: 'ok' });
	});

	it('reports unreachable when the request fails', async () => {
		const failing = (async () => {
			throw new TypeError('network');
		}) as typeof fetch;
		expect(await fetchHealth(failing)).toEqual({ status: 'degraded', database: 'unreachable' });
	});
});
