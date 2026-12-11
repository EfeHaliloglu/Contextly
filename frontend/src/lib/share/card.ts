/**
 * Share card (M11.6): a 1200×630 picture of a result, in the dark Signal colors whatever
 * the theme, so it looks the same wherever it is posted. Shared with the system sheet
 * when the browser can share files, else downloaded as a PNG.
 */

export type CardData = {
	/** Small line at the top, e.g. "A2 · Everyday talk test". */
	eyebrow: string;
	/** Big line: the test title, or "My English level". */
	title: string;
	/** In the ring: "6/8" or "B1". */
	big: string;
	/** 0–1: how much of the ring is lit. */
	progress: number;
	/** One line under the title. */
	line: string;
	/** Footer, e.g. "contextly-svj7.onrender.com". */
	site: string;
};

export const CARD = { width: 1200, height: 630 } as const;

const COLORS = {
	void: '#070a0f',
	panel: '#0e141d',
	line: '#1f2a37',
	text: '#e8eef6',
	muted: '#9aa8b8',
	ion: '#4fe3f0',
	signal: '#d4ff6a'
};
const DISPLAY = "'Unbounded Variable', 'Segoe UI', system-ui, sans-serif";
const BODY = "'Atkinson Hyperlegible Next Variable', 'Segoe UI', system-ui, sans-serif";
const MONO = "'Geist Mono Variable', ui-monospace, monospace";

/** Breaks `text` into at most `max` lines that fit `width`; the last one ends with "…". */
export function wrap(
	measure: (s: string) => number,
	text: string,
	width: number,
	max: number
): string[] {
	const lines: string[] = [];
	let current = '';
	for (const word of text.split(/\s+/).filter(Boolean)) {
		const next = current ? `${current} ${word}` : word;
		if (measure(next) <= width || !current) current = next;
		else {
			lines.push(current);
			current = word;
		}
	}
	if (current) lines.push(current);
	if (lines.length <= max) return lines;
	const kept = lines.slice(0, max);
	let last = kept[max - 1];
	while (last && measure(`${last}…`) > width) last = last.slice(0, -1).trimEnd();
	kept[max - 1] = `${last}…`;
	return kept;
}

export function drawCard(ctx: CanvasRenderingContext2D, data: CardData): void {
	const { width: W, height: H } = CARD;
	ctx.fillStyle = COLORS.void;
	ctx.fillRect(0, 0, W, H);

	// Aurora light in two corners, like the app.
	for (const [x, y, r, color] of [
		[180, 0, 620, 'rgba(79, 227, 240, 0.20)'],
		[W, H, 560, 'rgba(212, 255, 106, 0.12)']
	] as const) {
		const glow = ctx.createRadialGradient(x, y, 0, x, y, r);
		glow.addColorStop(0, color);
		glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
		ctx.fillStyle = glow;
		ctx.fillRect(0, 0, W, H);
	}

	// Brand mark (the favicon) and name.
	ctx.save();
	ctx.translate(72, 64);
	ctx.scale(0.75, 0.75);
	ctx.lineWidth = 6;
	ctx.lineCap = 'round';
	ctx.strokeStyle = COLORS.ion;
	ctx.beginPath();
	ctx.arc(32, 32, 15, -Math.PI * 0.32, Math.PI * 0.32, true);
	ctx.stroke();
	ctx.fillStyle = COLORS.signal;
	ctx.beginPath();
	ctx.arc(44, 32, 5, 0, Math.PI * 2);
	ctx.fill();
	ctx.restore();
	ctx.fillStyle = COLORS.text;
	ctx.font = `600 30px ${DISPLAY}`;
	ctx.textBaseline = 'middle';
	ctx.fillText('Contextly', 130, 88);

	// Left column: eyebrow, title, line.
	ctx.textBaseline = 'alphabetic';
	ctx.fillStyle = COLORS.ion;
	ctx.font = `500 24px ${MONO}`;
	ctx.fillText(data.eyebrow.toUpperCase(), 72, 220);

	ctx.fillStyle = COLORS.text;
	ctx.font = `600 64px ${DISPLAY}`;
	const titleLines = wrap((s) => ctx.measureText(s).width, data.title, 660, 2);
	titleLines.forEach((t, i) => ctx.fillText(t, 72, 300 + i * 76));

	ctx.fillStyle = COLORS.muted;
	ctx.font = `400 30px ${BODY}`;
	const lineTop = 300 + titleLines.length * 76 + 10;
	wrap((s) => ctx.measureText(s).width, data.line, 660, 2).forEach((t, i) =>
		ctx.fillText(t, 72, lineTop + i * 42)
	);

	// Right: the ring.
	const cx = 960;
	const cy = 330;
	const r = 150;
	ctx.lineWidth = 18;
	ctx.strokeStyle = COLORS.line;
	ctx.beginPath();
	ctx.arc(cx, cy, r, 0, Math.PI * 2);
	ctx.stroke();
	const p = Math.min(1, Math.max(0, data.progress));
	if (p > 0) {
		ctx.strokeStyle = p >= 1 ? COLORS.signal : COLORS.ion;
		ctx.shadowColor = ctx.strokeStyle;
		ctx.shadowBlur = 24;
		ctx.lineCap = 'round';
		ctx.beginPath();
		ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p);
		ctx.stroke();
		ctx.shadowBlur = 0;
	}
	ctx.fillStyle = COLORS.text;
	ctx.textAlign = 'center';
	ctx.textBaseline = 'middle';
	ctx.font = `600 ${data.big.length > 4 ? 72 : 96}px ${DISPLAY}`;
	ctx.fillText(data.big, cx, cy + 4);

	// Footer.
	ctx.textAlign = 'left';
	ctx.textBaseline = 'alphabetic';
	ctx.fillStyle = COLORS.line;
	ctx.fillRect(72, H - 96, W - 144, 1);
	ctx.fillStyle = COLORS.muted;
	ctx.font = `500 22px ${MONO}`;
	ctx.fillText(data.site, 72, H - 52);
}

/** Draws the card, then shares or downloads it. Returns what happened. */
export async function shareCard(
	data: CardData,
	fileName: string,
	text: string
): Promise<'shared' | 'downloaded' | 'cancelled'> {
	await document.fonts.ready;
	const canvas = document.createElement('canvas');
	canvas.width = CARD.width;
	canvas.height = CARD.height;
	const ctx = canvas.getContext('2d');
	if (!ctx) throw new Error('No 2D canvas');
	drawCard(ctx, data);
	const blob = await new Promise<Blob | null>((done) => canvas.toBlob(done, 'image/png'));
	if (!blob) throw new Error('Could not make the picture');

	const file = new File([blob], fileName, { type: 'image/png' });
	if (navigator.canShare?.({ files: [file] })) {
		try {
			await navigator.share({ files: [file], title: data.title, text });
			return 'shared';
		} catch (error) {
			if (error instanceof DOMException && error.name === 'AbortError') return 'cancelled';
			// Anything else (no permission, sheet failed): fall back to a download.
		}
	}
	const url = URL.createObjectURL(blob);
	const link = Object.assign(document.createElement('a'), { href: url, download: fileName });
	document.body.append(link);
	link.click();
	link.remove();
	setTimeout(() => URL.revokeObjectURL(url), 10_000);
	return 'downloaded';
}
