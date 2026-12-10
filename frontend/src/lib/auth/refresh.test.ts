import { describe, expect, it, vi } from 'vitest';
import {
	SHARED_KEY,
	createRefresher,
	localExpiry,
	readShared,
	refreshDelay
} from './refresh.ts';

function memoryStorage() {
	const data = new Map<string, string>();
	return {
		getItem: (k: string) => data.get(k) ?? null,
		setItem: (k: string, v: string) => void data.set(k, v)
	};
}

/** A Web Locks stand-in: one holder at a time, FIFO, shared by every "tab". */
function fakeLocks() {
	let tail: Promise<unknown> = Promise.resolve();
	return {
		request: ((_name: string, callback: () => Promise<unknown>) => {
			const run = tail.then(callback);
			tail = run.catch(() => {});
			return run;
		}) as unknown as LockManager['request']
	};
}

/** A refresh response whose access token lasts until `expiresAt` (given the clock at `now`). */
const SESSION = (expiresAt: number, now = 0) => ({
	user: { id: 'u' },
	access_expires_at: new Date(expiresAt).toISOString(),
	access_expires_in: (expiresAt - now) / 1000
});

describe('createRefresher', () => {
	it('shares one refresh between callers in the same tab', async () => {
		let clock = 1_000;
		const post = vi.fn(async () => SESSION(clock + 600_000));
		const refresher = createRefresher({
			post,
			locks: null,
			storage: memoryStorage(),
			now: () => clock
		});

		const [a, b, c] = await Promise.all([
			refresher.refresh(clock),
			refresher.refresh(clock),
			refresher.refresh(clock)
		]);
		expect(post).toHaveBeenCalledTimes(1);
		expect(a).toBe(b);
		expect(b).toBe(c);
		expect(a.kind).toBe('refreshed');
		clock += 1;
	});

	it('two tabs racing send only one refresh: the second adopts the first', async () => {
		let clock = 10_000;
		const storage = memoryStorage(); // localStorage is shared between tabs
		const locks = fakeLocks(); // so is the lock manager
		const post = vi.fn(async () => {
			clock += 50; // the network takes a moment
			return SESSION(clock + 600_000, clock);
		});
		const tabA = createRefresher({ post, locks, storage, now: () => clock });
		const tabB = createRefresher({ post, locks, storage, now: () => clock });

		const since = clock;
		const [a, b] = await Promise.all([tabA.refresh(since), tabB.refresh(since)]);

		expect(post).toHaveBeenCalledTimes(1);
		expect(a.kind).toBe('refreshed');
		expect(b).toEqual({ kind: 'adopted', accessExpiresAt: clock + 600_000 });
	});

	it('refreshes again when the shared record is older than the request', async () => {
		let clock = 50_000;
		const storage = memoryStorage();
		storage.setItem(SHARED_KEY, JSON.stringify({ refreshedAt: 1_000, accessExpiresAt: 99_000 }));
		const post = vi.fn(async () => SESSION(clock + 600_000, clock));
		const refresher = createRefresher({ post, locks: fakeLocks(), storage, now: () => clock });

		const result = await refresher.refresh(clock);
		expect(result.kind).toBe('refreshed');
		expect(readShared(storage)).toEqual({ refreshedAt: clock, accessExpiresAt: clock + 600_000 });
		clock += 1;
	});

	it('reports failure without throwing, and lets the next call try again', async () => {
		const post = vi
			.fn()
			.mockRejectedValueOnce(new Error('session_revoked'))
			.mockResolvedValueOnce(SESSION(900_000));
		const refresher = createRefresher({ post, locks: null, storage: null, now: () => 0 });

		expect((await refresher.refresh(0)).kind).toBe('failed');
		expect((await refresher.refresh(0)).kind).toBe('refreshed');
	});
});

describe('localExpiry', () => {
	it('uses the seconds left, not the server timestamp (the device clock may be wrong)', () => {
		const session = { user: null, access_expires_at: '2000-01-01T00:00:00Z', access_expires_in: 600 };
		expect(localExpiry(session, 5_000)).toBe(605_000);
	});
});

describe('refreshDelay', () => {
	it('fires 60 seconds before the access token expires', () => {
		expect(refreshDelay(600_000, 0)).toBe(540_000);
	});
	it('fires at once when that moment has passed', () => {
		expect(refreshDelay(600_000, 590_000)).toBe(0);
	});
});

describe('readShared', () => {
	it('ignores junk', () => {
		const storage = memoryStorage();
		storage.setItem(SHARED_KEY, '{nope');
		expect(readShared(storage)).toBeNull();
		storage.setItem(SHARED_KEY, '{"refreshedAt":"x"}');
		expect(readShared(storage)).toBeNull();
	});
});
