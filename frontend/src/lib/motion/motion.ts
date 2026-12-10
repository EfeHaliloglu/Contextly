/**
 * Motion language (Milestones.md §3.4). Every helper checks reduced motion first:
 * when it is on, changes happen instantly and nothing animates.
 */

import { prefs } from '#lib/prefs/prefs.svelte.ts';

export const DURATION = {
	fast: 150,
	base: 220,
	page: 280,
	decode: 350,
	pulse: 400,
	glitch: 450,
	count: 900
} as const;

export const EASE_OUT = 'cubic-bezier(0.16, 1, 0.3, 1)';

/** A duration that becomes 0 when motion is reduced (for Svelte transitions). */
export function dur(ms: number): number {
	return prefs.reducedMotion ? 0 : ms;
}

export function reduced(): boolean {
	return prefs.reducedMotion;
}

const GLYPHS = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz0123456789/<>[]{}=+*#';

/**
 * Decode: random glyphs settle, left to right, into the real text.
 * Returns a cancel function. Screen readers get the final text at once (aria-label).
 */
export function decodeText(
	node: HTMLElement,
	text: string,
	duration: number = DURATION.decode
): () => void {
	node.setAttribute('aria-label', text);
	if (reduced() || duration <= 0) {
		node.textContent = text;
		return () => {};
	}
	const start = performance.now();
	let frame = 0;
	const tick = (now: number) => {
		const progress = Math.min(1, (now - start) / duration);
		const settled = Math.floor(progress * text.length);
		let out = text.slice(0, settled);
		for (let i = settled; i < text.length; i++) {
			out += text[i] === ' ' ? ' ' : GLYPHS[(Math.random() * GLYPHS.length) | 0];
		}
		node.textContent = out;
		if (progress < 1) frame = requestAnimationFrame(tick);
	};
	frame = requestAnimationFrame(tick);
	return () => {
		cancelAnimationFrame(frame);
		node.textContent = text;
	};
}

/** Svelte action: decode `text` into the node whenever it changes. */
export function decode(node: HTMLElement, text: string) {
	let cancel = decodeText(node, text);
	return {
		update(next: string) {
			cancel();
			cancel = decodeText(node, next);
		},
		destroy() {
			cancel();
		}
	};
}

/**
 * Svelte action: a soft light that follows the pointer.
 * Sets --mx / --my (px) on the node; CSS draws the radial gradient.
 */
export function spotlight(node: HTMLElement) {
	let frame = 0;
	const move = (e: PointerEvent) => {
		if (reduced()) return;
		cancelAnimationFrame(frame);
		frame = requestAnimationFrame(() => {
			const r = node.getBoundingClientRect();
			node.style.setProperty('--mx', `${e.clientX - r.left}px`);
			node.style.setProperty('--my', `${e.clientY - r.top}px`);
		});
	};
	node.addEventListener('pointermove', move);
	return {
		destroy() {
			cancelAnimationFrame(frame);
			node.removeEventListener('pointermove', move);
		}
	};
}

/** Svelte action: a gentle 3D tilt toward the pointer (max `max` degrees). */
export function tilt(node: HTMLElement, max: number = 6) {
	let frame = 0;
	const move = (e: PointerEvent) => {
		if (reduced() || e.pointerType === 'touch') return;
		cancelAnimationFrame(frame);
		frame = requestAnimationFrame(() => {
			const r = node.getBoundingClientRect();
			const x = (e.clientX - r.left) / r.width - 0.5;
			const y = (e.clientY - r.top) / r.height - 0.5;
			node.style.setProperty('--tilt-x', `${(-y * max * 2).toFixed(2)}deg`);
			node.style.setProperty('--tilt-y', `${(x * max * 2).toFixed(2)}deg`);
			node.style.setProperty('--shine-x', `${((x + 0.5) * 100).toFixed(1)}%`);
		});
	};
	const leave = () => {
		cancelAnimationFrame(frame);
		node.style.setProperty('--tilt-x', '0deg');
		node.style.setProperty('--tilt-y', '0deg');
	};
	node.addEventListener('pointermove', move);
	node.addEventListener('pointerleave', leave);
	return {
		destroy() {
			cancelAnimationFrame(frame);
			node.removeEventListener('pointermove', move);
			node.removeEventListener('pointerleave', leave);
		}
	};
}
