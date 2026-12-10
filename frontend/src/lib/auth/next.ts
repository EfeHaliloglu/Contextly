/** Only follow `next` to a page on this site (never //evil.example or https://…). */
export function safeNext(value: string | null, fallback = '/hub'): string {
	if (!value || !value.startsWith('/') || value.startsWith('//') || value.startsWith('/\\')) {
		return fallback;
	}
	return value;
}
