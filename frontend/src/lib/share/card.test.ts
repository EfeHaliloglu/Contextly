import { describe, expect, it } from 'vitest';
import { wrap } from './card.ts';

// Every character is 10 px wide.
const measure = (s: string) => s.length * 10;

describe('share card text', () => {
	it('keeps a short title on one line', () => {
		expect(wrap(measure, 'Coffee Break', 200, 2)).toEqual(['Coffee Break']);
	});
	it('breaks between words', () => {
		expect(wrap(measure, 'Under the Weather', 100, 2)).toEqual(['Under the', 'Weather']);
	});
	it('ends a cut title with an ellipsis that still fits', () => {
		const lines = wrap(measure, 'one two three four five six', 90, 2);
		expect(lines).toHaveLength(2);
		expect(lines[1].endsWith('…')).toBe(true);
		expect(measure(lines[1])).toBeLessThanOrEqual(90);
	});
	it('never drops a single long word', () => {
		expect(wrap(measure, 'Extraordinarily', 50, 2)).toEqual(['Extraordinarily']);
	});
});
