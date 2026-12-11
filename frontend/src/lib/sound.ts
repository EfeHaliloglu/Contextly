/**
 * Interface sounds (M11.5): short, quiet tones made with Web Audio, no files to load.
 * Off unless the learner turns them on (Profile → Interface sounds). Nothing is created
 * until the first sound plays, so pages that never play one pay nothing.
 *
 *   select  - a soft tick when an option is chosen
 *   correct - a rising major chord (C–E–G)
 *   wrong   - one low, falling tone
 */

export type Cue = 'select' | 'correct' | 'wrong';

interface Note {
	freq: number;
	to?: number; // glide to this frequency
	at: number; // seconds after the start
	length: number;
	type: OscillatorType;
	gain: number;
}

export const CUES: Record<Cue, Note[]> = {
	select: [{ freq: 880, at: 0, length: 0.05, type: 'triangle', gain: 0.05 }],
	correct: [
		{ freq: 523.25, at: 0, length: 0.32, type: 'sine', gain: 0.07 },
		{ freq: 659.25, at: 0.06, length: 0.3, type: 'sine', gain: 0.06 },
		{ freq: 783.99, at: 0.12, length: 0.34, type: 'sine', gain: 0.06 }
	],
	wrong: [{ freq: 220, to: 160, at: 0, length: 0.3, type: 'triangle', gain: 0.08 }]
};

let context: AudioContext | null = null;

function audio(): AudioContext | null {
	if (typeof window === 'undefined') return null;
	const Ctor =
		window.AudioContext ??
		(window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
	if (!Ctor) return null;
	context ??= new Ctor();
	if (context.state === 'suspended') void context.resume();
	return context;
}

/** Plays a cue if `enabled`. Never throws: sound is a nice extra, not a feature. */
export function play(cue: Cue, enabled: boolean): void {
	if (!enabled) return;
	try {
		const ctx = audio();
		if (!ctx) return;
		const start = ctx.currentTime + 0.01;
		for (const note of CUES[cue]) {
			const osc = ctx.createOscillator();
			const gain = ctx.createGain();
			const t0 = start + note.at;
			const t1 = t0 + note.length;
			osc.type = note.type;
			osc.frequency.setValueAtTime(note.freq, t0);
			if (note.to) osc.frequency.exponentialRampToValueAtTime(note.to, t1);
			// A quick fade in and a soft fade out, so there are no clicks.
			gain.gain.setValueAtTime(0.0001, t0);
			gain.gain.exponentialRampToValueAtTime(note.gain, t0 + 0.012);
			gain.gain.exponentialRampToValueAtTime(0.0001, t1);
			osc.connect(gain).connect(ctx.destination);
			osc.start(t0);
			osc.stop(t1 + 0.02);
		}
	} catch {
		// Some browsers block audio; that is fine.
	}
}
