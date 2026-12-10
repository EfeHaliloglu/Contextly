import { describe, expect, it, vi } from 'vitest';
import { ApiError, NETWORK_MESSAGE, createClient } from './client.ts';

type Call = { url: string; init: RequestInit };

function json(status: number, body: unknown): Response {
	return new Response(status === 204 ? null : JSON.stringify(body), {
		status,
		headers: { 'content-type': 'application/json' }
	});
}

function setup(responses: Response[], cookies: Record<string, string> = {}) {
	const calls: Call[] = [];
	const queue = [...responses];
	const client = createClient({
		fetch: (async (url: string, init: RequestInit) => {
			calls.push({ url, init });
			const next = queue.shift();
			if (!next) throw new Error('no more responses');
			return next;
		}) as typeof fetch,
		cookie: (name) => cookies[name] ?? null,
		now: () => 1000
	});
	return { client, calls };
}

const header = (call: Call, name: string) => (call.init.headers as Record<string, string>)[name];

describe('api client', () => {
	it('sends the CSRF cookie as a header on unsafe methods only', async () => {
		const { client, calls } = setup([json(200, { ok: 1 }), json(200, { ok: 2 })], {
			ctx_csrf: 'abc'
		});
		await client.get('/tests');
		await client.post('/attempts/1/answers', { option_id: 3 });

		expect(header(calls[0], 'X-CSRF-Token')).toBeUndefined();
		expect(header(calls[1], 'X-CSRF-Token')).toBe('abc');
		expect(calls[1].init.body).toBe('{"option_id":3}');
		expect(calls[1].url).toBe('/api/v1/attempts/1/answers');
	});

	it('turns the error body into an ApiError', async () => {
		const { client } = setup([
			json(409, { error: { code: 'email_taken', message: 'An account with this email already exists.' } })
		]);
		const error = await client.post('/auth/register', {}).catch((e: unknown) => e);
		expect(error).toBeInstanceOf(ApiError);
		expect(error).toMatchObject({ status: 409, code: 'email_taken' });
	});

	it('reports a network failure in plain English', async () => {
		const client = createClient({
			fetch: (async () => {
				throw new TypeError('Failed to fetch');
			}) as typeof fetch,
			cookie: () => null,
			now: () => 0
		});
		await expect(client.get('/tests')).rejects.toMatchObject({
			status: 0,
			code: 'network',
			message: NETWORK_MESSAGE
		});
	});

	it('refreshes once on 401 and retries the request', async () => {
		const { client, calls } = setup([
			json(401, { error: { code: 'access_expired', message: 'x' } }),
			json(200, { id: 1 })
		]);
		const handler = vi.fn(async () => true);
		client.setUnauthorizedHandler(handler);

		expect(await client.get('/attempts/1')).toEqual({ id: 1 });
		expect(handler).toHaveBeenCalledWith(1000);
		expect(calls).toHaveLength(2);
	});

	it('does not loop when the retry is also 401', async () => {
		const { client, calls } = setup([
			json(401, { error: { code: 'access_expired', message: 'x' } }),
			json(401, { error: { code: 'not_authenticated', message: 'Please log in.' } })
		]);
		const handler = vi.fn(async () => true);
		client.setUnauthorizedHandler(handler);

		await expect(client.get('/attempts/1')).rejects.toMatchObject({ code: 'not_authenticated' });
		expect(handler).toHaveBeenCalledTimes(1);
		expect(calls).toHaveLength(2);
	});

	it('does not refresh for login, register or refresh itself', async () => {
		const { client } = setup([
			json(401, { error: { code: 'invalid_credentials', message: 'Email or password is incorrect.' } })
		]);
		const handler = vi.fn(async () => true);
		client.setUnauthorizedHandler(handler);

		await expect(client.post('/auth/login', {})).rejects.toMatchObject({
			code: 'invalid_credentials'
		});
		expect(handler).not.toHaveBeenCalled();
	});

	it('returns undefined for 204', async () => {
		const { client } = setup([json(204, null)]);
		expect(await client.post('/auth/logout')).toBeUndefined();
	});
});
