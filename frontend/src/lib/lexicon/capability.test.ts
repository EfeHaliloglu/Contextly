import { describe, expect, it } from 'vitest';
import { FpsWatch, lowPower, starsBlock } from './capability.ts';

describe('constellation capability', () => {
	it('prefers the list for reduced motion, no WebGL2 and weak devices', () => {
		const strong = { hardwareConcurrency: 8, deviceMemory: 8 };
		expect(starsBlock(true, () => true, strong)).toBe('reduced');
		expect(starsBlock(false, () => false, strong)).toBe('webgl');
		expect(starsBlock(false, () => true, { hardwareConcurrency: 2 })).toBe('power');
		expect(starsBlock(false, () => true, strong)).toBeNull();
	});

	it('treats unknown hints as a normal device', () => {
		expect(lowPower({})).toBe(false);
		expect(lowPower({ deviceMemory: 1 })).toBe(true);
	});
});

describe('fps watch', () => {
	function run(watch: FpsWatch, fps: number, seconds: number, start: number): [boolean, number] {
		let t = start;
		let slow = false;
		const step = 1000 / fps;
		for (let i = 0; i < fps * seconds; i++) {
			t += step;
			slow = watch.tick(t) || slow;
		}
		return [slow, t];
	}

	it('measures the frame rate after the warm-up', () => {
		const watch = new FpsWatch();
		const [slow] = run(watch, 60, 3, 0);
		expect(slow).toBe(false);
		expect(watch.fps).toBeGreaterThanOrEqual(58);
		expect(watch.fps).toBeLessThanOrEqual(62);
	});

	it('gives up only when it stays slow', () => {
		const watch = new FpsWatch(24, 3);
		let [slow, t] = run(watch, 15, 3, 0); // warm-up + 2 slow seconds
		expect(slow).toBe(false);
		[slow, t] = run(watch, 60, 1, t); // recovers: the count starts again
		[slow, t] = run(watch, 15, 2.5, t);
		expect(slow).toBe(false);
		[slow] = run(watch, 15, 2, t);
		expect(slow).toBe(true);
	});
});
