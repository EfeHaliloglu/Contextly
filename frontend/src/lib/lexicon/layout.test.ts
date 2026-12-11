import { describe, expect, it } from 'vitest';
import { layout, type StarInput } from './layout.ts';

function words(n: number, tests: (i: number) => string[]): StarInput[] {
	return Array.from({ length: n }, (_, i) => ({
		id: i + 1,
		tests: tests(i),
		status: 'learning' as const,
		mastery: 0.2
	}));
}

describe('constellation layout', () => {
	it('is deterministic and keeps every word', () => {
		const input = words(30, (i) => [`t${i % 4}`]);
		const a = layout(input);
		const b = layout([...input].reverse());
		expect(a.stars).toHaveLength(30);
		expect(a.stars.map((s) => [s.id, s.x, s.y, s.z])).toEqual(b.stars.map((s) => [s.id, s.x, s.y, s.z]));
		expect(a.stars.every((s) => [s.x, s.y, s.z].every(Number.isFinite))).toBe(true);
	});

	it('links only words that share a test, a few per word', () => {
		const input = words(40, (i) => [`t${i % 3}`]);
		const { stars, links } = layout(input, 2);
		const byId = new Map(stars.map((s) => [s.id, s]));
		for (const [a, b] of links) expect(byId.get(a)!.group).toBe(byId.get(b)!.group);
		expect(links.length).toBeLessThanOrEqual(40 * 2);
		expect(new Set(links.map(([a, b]) => `${a}-${b}`)).size).toBe(links.length);
	});

	it('keeps clusters apart: a word is closer to its own cluster', () => {
		const { stars } = layout(words(60, (i) => [`t${i % 3}`]));
		const centre = (g: string) => {
			const m = stars.filter((s) => s.group === g);
			return [m.reduce((a, s) => a + s.x, 0) / m.length, m.reduce((a, s) => a + s.y, 0) / m.length, m.reduce((a, s) => a + s.z, 0) / m.length];
		};
		const centres = Object.fromEntries(['t0', 't1', 't2'].map((g) => [g, centre(g)]));
		const d = (s: { x: number; y: number; z: number }, c: number[]) => Math.hypot(s.x - c[0], s.y - c[1], s.z - c[2]);
		const own = stars.filter((s) => Object.entries(centres).every(([g, c]) => g === s.group || d(s, centres[s.group]) < d(s, c)));
		expect(own.length / stars.length).toBeGreaterThan(0.9);
	});

	it('handles one word and words without a test', () => {
		expect(layout(words(1, () => [])).stars[0]).toMatchObject({ x: expect.any(Number), group: '·' });
		expect(layout([]).stars).toEqual([]);
	});
});
