import { describe, expect, it } from 'vitest';
import { mixHref, mixLevel, mixStartUrl } from './mix.ts';

describe('mix', () => {
	it('reads a level from the URL and ignores anything else', () => {
		expect(mixLevel('B1')).toBe('B1');
		expect(mixLevel('C2')).toBeNull();
		expect(mixLevel('b1')).toBeNull();
		expect(mixLevel(null)).toBeNull();
	});

	it('links to one level or to every level', () => {
		expect(mixHref('A2')).toBe('/mix?level=A2');
		expect(mixHref(null)).toBe('/mix');
		expect(mixStartUrl('C1')).toBe('/mix?level=C1');
		expect(mixStartUrl(null)).toBe('/mix');
	});
});
