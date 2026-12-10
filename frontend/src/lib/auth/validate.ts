import { copy } from '#lib/copy/en.ts';
import { PASSWORD_MIN } from './strength.ts';

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function emailError(value: string): string | null {
	return EMAIL.test(value.trim()) ? null : copy.auth.badEmail;
}

export function newPasswordError(value: string): string | null {
	return value.length >= PASSWORD_MIN ? null : copy.auth.shortPassword(PASSWORD_MIN - value.length);
}

export function nameError(value: string): string | null {
	return value.trim() ? null : copy.auth.missingName;
}
