import { describe, expect, it } from 'vitest';
import { safeNext } from './next.ts';

describe('safeNext', () => {
	it('keeps paths on this site', () => {
		expect(safeNext('/tests?level=B1')).toBe('/tests?level=B1');
	});
	it('refuses other sites and junk', () => {
		for (const bad of [null, '', 'https://evil.example', '//evil.example', '/\\evil.example', 'hub']) {
			expect(safeNext(bad)).toBe('/hub');
		}
	});
});
