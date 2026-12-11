import { describe, expect, it } from 'vitest';
import { relativeDay } from './time.ts';

const now = new Date(2026, 11, 11, 21, 0);
const at = (days: number, hour = 9) => new Date(2026, 11, 11 + days, hour).toISOString();

describe('relativeDay', () => {
	it('counts calendar days, not hours', () => {
		expect(relativeDay(at(0), now)).toBe('today');
		expect(relativeDay(at(-3), now)).toBe('today');
		expect(relativeDay(at(1, 2), now)).toBe('tomorrow');
		expect(relativeDay(at(3), now)).toBe('in 3 days');
	});
	it('uses weeks and months for long gaps', () => {
		expect(relativeDay(at(20), now)).toBe('in 3 weeks');
		expect(relativeDay(at(90), now)).toBe('in 3 months');
	});
});
