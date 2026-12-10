export type Health = { status: 'ok' | 'degraded'; database: 'ok' | 'unreachable' };

/** Reads /api/v1/health. A network failure is reported as "unreachable" instead of throwing. */
export async function fetchHealth(fetcher: typeof fetch = fetch): Promise<Health> {
	try {
		const response = await fetcher('/api/v1/health', { headers: { accept: 'application/json' } });
		return (await response.json()) as Health;
	} catch {
		return { status: 'degraded', database: 'unreachable' };
	}
}
