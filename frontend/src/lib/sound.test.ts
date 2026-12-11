import { afterEach, describe, expect, it, vi } from 'vitest';
import { CUES, play } from './sound.ts';

function fakeAudio() {
	const oscillators: { type: string; started: number }[] = [];
	const param = () => ({
		setValueAtTime: vi.fn(),
		exponentialRampToValueAtTime: vi.fn()
	});
	class FakeContext {
		currentTime = 1;
		state = 'running';
		destination = {};
		resume = vi.fn();
		createOscillator() {
			const osc = {
				type: 'sine',
				frequency: param(),
				connect: (node: unknown) => node,
				start: (t: number) => oscillators.push({ type: osc.type, started: t }),
				stop: vi.fn()
			};
			return osc;
		}
		createGain() {
			return { gain: param(), connect: (node: unknown) => node };
		}
	}
	vi.stubGlobal('window', { AudioContext: FakeContext });
	return oscillators;
}

describe('interface sounds', () => {
	afterEach(() => vi.unstubAllGlobals());

	it('stay silent when sound is off', () => {
		const played = fakeAudio();
		play('correct', false);
		expect(played).toEqual([]);
	});

	it('play one note per part of the cue', () => {
		const played = fakeAudio();
		play('correct', true);
		expect(played).toHaveLength(CUES.correct.length);
		expect(played.map((p) => p.started)).toEqual([...played.map((p) => p.started)].sort());
	});

	it('keep every cue short and quiet', () => {
		for (const notes of Object.values(CUES)) {
			for (const n of notes) {
				expect(n.at + n.length).toBeLessThanOrEqual(0.5);
				expect(n.gain).toBeLessThanOrEqual(0.1);
			}
		}
	});

	it('never throw without Web Audio', () => {
		vi.stubGlobal('window', {});
		expect(() => play('wrong', true)).not.toThrow();
	});
});
