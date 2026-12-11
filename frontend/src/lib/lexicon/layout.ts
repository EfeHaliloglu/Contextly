/**
 * Constellation layout: deterministic 3D positions for the Lexicon's words.
 * Words from the same test form a cluster; clusters sit on a large sphere.
 * Links join each word to its nearest neighbours in the same test (no n² web).
 */
import type { EntryStatus } from '#lib/types/lexicon.ts';

export type StarInput = { id: number; tests: string[]; status: EntryStatus; mastery: number };
export type Star = StarInput & { x: number; y: number; z: number; group: string };
export type Layout = { stars: Star[]; links: [number, number][]; radius: number };

const GOLDEN = Math.PI * (3 - Math.sqrt(5));
const LOOSE = '·'; // words that no published test teaches

/** Point i of n spread evenly on a unit sphere. */
function fibonacci(i: number, n: number): [number, number, number] {
	if (n === 1) return [0, 0, 0];
	const y = 1 - (i / (n - 1)) * 2;
	const r = Math.sqrt(1 - y * y);
	const t = GOLDEN * i;
	return [Math.cos(t) * r, y, Math.sin(t) * r];
}

/** Small stable pseudo-random number in [-0.5, 0.5) from an integer. */
function jitter(seed: number): number {
	let x = (seed | 0) ^ 0x9e3779b9;
	x = Math.imul(x ^ (x >>> 16), 0x85ebca6b);
	x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35);
	return ((x ^ (x >>> 16)) >>> 0) / 4294967296 - 0.5;
}

const dist2 = (a: Star, b: Star) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2;

export function layout(input: StarInput[], neighbours = 2): Layout {
	const groups = new Map<string, StarInput[]>();
	for (const s of [...input].sort((a, b) => a.id - b.id)) {
		const key = s.tests[0] ?? LOOSE;
		groups.set(key, [...(groups.get(key) ?? []), s]);
	}
	const keys = [...groups.keys()].sort();
	const outer = keys.length === 1 ? 0 : 3 + Math.sqrt(input.length) * 0.55;

	const stars: Star[] = [];
	keys.forEach((key, g) => {
		const [cx, cy, cz] = fibonacci(g, keys.length).map((v) => v * outer);
		const members = groups.get(key)!;
		const inner = 0.9 + Math.sqrt(members.length) * 0.42;
		members.forEach((s, i) => {
			const [px, py, pz] = fibonacci(i, members.length);
			const spread = inner * (0.75 + jitter(s.id) * 0.5);
			stars.push({
				...s,
				group: key,
				x: cx + px * spread + jitter(s.id * 3 + 1) * 0.35,
				y: cy + py * spread + jitter(s.id * 3 + 2) * 0.35,
				z: cz + pz * spread + jitter(s.id * 3 + 3) * 0.35
			});
		});
	});

	// Links: every pair of words that share a test, kept only to the nearest few.
	const seen = new Set<string>();
	const links: [number, number][] = [];
	for (const a of stars) {
		const mates = stars
			.filter((b) => b.id !== a.id && b.tests.some((t) => a.tests.includes(t)))
			.sort((p, q) => dist2(a, p) - dist2(a, q))
			.slice(0, neighbours);
		for (const b of mates) {
			const key = a.id < b.id ? `${a.id}-${b.id}` : `${b.id}-${a.id}`;
			if (seen.has(key)) continue;
			seen.add(key);
			links.push([a.id, b.id]);
		}
	}

	const radius = Math.max(2, ...stars.map((s) => Math.hypot(s.x, s.y, s.z)));
	return { stars, links, radius };
}
