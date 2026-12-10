import { describe, expect, it } from 'vitest';
import { passwordScore } from './strength.ts';

describe('passwordScore', () => {
	it('is 0 below the minimum length', () => {
		expect(passwordScore('')).toBe(0);
		expect(passwordScore('Short1!')).toBe(0);
	});

	it('keeps common passwords weak, however long', () => {
		expect(passwordScore('password1234')).toBe(1);
		expect(passwordScore('MyContextlyPassword!!')).toBe(1);
	});

	it('punishes runs and repeats', () => {
		expect(passwordScore('abcd123456')).toBe(1);
		expect(passwordScore('aaaaaaaaaaaa')).toBe(1);
	});

	it('rewards length and variety', () => {
		expect(passwordScore('tulip garden')).toBeGreaterThanOrEqual(2);
		expect(passwordScore('Rainy night, old detective 7')).toBe(4);
	});

	it('is never above 4', () => {
		expect(passwordScore('A very long sentence with Many words & 42 numbers in it')).toBe(4);
	});
});
