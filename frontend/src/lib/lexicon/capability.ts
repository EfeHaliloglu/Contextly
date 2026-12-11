/**
 * Can this device show the Constellation? If not, the Lexicon shows the list and says why.
 * "slow" is decided later, by the running scene (frame rate stays under 24 fps).
 */
export type StarsBlock = 'reduced' | 'webgl' | 'power' | 'slow';

/** The few navigator fields we read (deviceMemory is Chromium-only). */
export type DeviceHints = { hardwareConcurrency?: number; deviceMemory?: number };

export function hasWebGL2(doc: Pick<Document, 'createElement'> = document): boolean {
	try {
		const canvas = doc.createElement('canvas');
		const gl = canvas.getContext('webgl2');
		gl?.getExtension('WEBGL_lose_context')?.loseContext(); // free the probe context now
		return !!gl;
	} catch {
		return false;
	}
}

export function lowPower(hints: DeviceHints): boolean {
	const cores = hints.hardwareConcurrency ?? 8;
	const memory = hints.deviceMemory ?? 8;
	return cores <= 2 || memory <= 2;
}

export function starsBlock(
	reducedMotion: boolean,
	webgl2: () => boolean = hasWebGL2,
	hints: DeviceHints = navigator as DeviceHints
): StarsBlock | null {
	if (reducedMotion) return 'reduced';
	if (!webgl2()) return 'webgl';
	if (lowPower(hints)) return 'power';
	return null;
}

/** Frame-rate watch: true once the average stays under `min` fps for `seconds` in a row. */
export class FpsWatch {
	#frames = 0;
	#since = -1;
	#slow = 0;
	fps = 0;

	constructor(
		private min = 24,
		private seconds = 3,
		private warmup = 1000
	) {}

	/** Call once per frame with a millisecond clock. Returns true when it is too slow. */
	tick(now: number): boolean {
		if (this.#since < 0) {
			this.#since = now + this.warmup; // ignore the first frames (shader compile, layout)
			return false;
		}
		if (now < this.#since) return false;
		this.#frames++;
		const elapsed = now - this.#since;
		if (elapsed < 1000) return false;
		this.fps = Math.round((this.#frames * 1000) / elapsed);
		this.#frames = 0;
		this.#since = now;
		this.#slow = this.fps < this.min ? this.#slow + 1 : 0;
		return this.#slow >= this.seconds;
	}
}
