/** "today", "tomorrow", "in 3 days", "in 2 weeks", in plain English. */
const rtf = new Intl.RelativeTimeFormat('en', { numeric: 'auto' });
const DAY = 86_400_000;

function startOfDay(d: Date): number {
	return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
}

export function relativeDay(iso: string, now: Date = new Date()): string {
	const days = Math.round((startOfDay(new Date(iso)) - startOfDay(now)) / DAY);
	if (days <= 0) return 'today';
	if (days < 14) return rtf.format(days, 'day');
	if (days < 60) return rtf.format(Math.round(days / 7), 'week');
	return rtf.format(Math.round(days / 30), 'month');
}
