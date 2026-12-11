import { describe, expect, it } from 'vitest';
import { kindsFor, mixHref, mixKind, mixLevel } from './mix.ts';

describe('mix', () => {
	it('reads a level and a type from the URL and ignores anything else', () => {
		expect(mixLevel('B1')).toBe('B1');
		expect(mixLevel('C2')).toBeNull();
		expect(mixLevel('b1')).toBeNull();
		expect(mixLevel(null)).toBeNull();
		expect(mixKind('idiom')).toBe('idiom');
		expect(mixKind('poem')).toBeNull();
	});

	it('links to a level, a type, both or neither', () => {
		expect(mixHref('A2')).toBe('/mix?level=A2');
		expect(mixHref(null)).toBe('/mix');
		expect(mixHref('C1', 'grammar')).toBe('/mix?level=C1&kind=grammar');
		expect(mixHref(null, 'vocab')).toBe('/mix?kind=vocab');
	});

	it('offers error hunts only from B1 up', () => {
		expect(kindsFor('A2')).not.toContain('error_hunt');
		expect(kindsFor('B1')).toContain('error_hunt');
		expect(kindsFor(null)).toContain('error_hunt');
		expect(kindsFor('A1')).toHaveLength(5);
	});
});
