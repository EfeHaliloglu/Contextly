/**
 * Theme and motion preferences. "system" follows the OS; the choice is kept in
 * localStorage so the inline script in app.html can apply it before first paint.
 * (M9 also stores it on the account.)
 */

export type ThemePref = 'system' | 'dark' | 'light';
export type MotionPref = 'system' | 'reduced' | 'full';

const THEME_KEY = 'ctx-theme';
const MOTION_KEY = 'ctx-motion';

function read<T extends string>(key: string, allowed: readonly T[], fallback: T): T {
	if (typeof localStorage === 'undefined') return fallback;
	const value = localStorage.getItem(key);
	return (allowed as readonly string[]).includes(value ?? '') ? (value as T) : fallback;
}

function media(query: string): MediaQueryList | null {
	return typeof matchMedia === 'undefined' ? null : matchMedia(query);
}

class Prefs {
	theme = $state<ThemePref>(read(THEME_KEY, ['system', 'dark', 'light'] as const, 'system'));
	motion = $state<MotionPref>(read(MOTION_KEY, ['system', 'reduced', 'full'] as const, 'system'));
	systemLight = $state(media('(prefers-color-scheme: light)')?.matches ?? false);
	systemReduced = $state(media('(prefers-reduced-motion: reduce)')?.matches ?? false);

	resolvedTheme = $derived<'dark' | 'light'>(
		this.theme === 'system' ? (this.systemLight ? 'light' : 'dark') : this.theme
	);
	reducedMotion = $derived(
		this.motion === 'system' ? this.systemReduced : this.motion === 'reduced'
	);

	#started = false;

	/** Call once from the root layout. Keeps <html data-theme/data-motion> in sync. */
	start(): void {
		if (this.#started || typeof document === 'undefined') return;
		this.#started = true;
		media('(prefers-color-scheme: light)')?.addEventListener('change', (e) => {
			this.systemLight = e.matches;
		});
		media('(prefers-reduced-motion: reduce)')?.addEventListener('change', (e) => {
			this.systemReduced = e.matches;
		});
		$effect.root(() => {
			$effect(() => {
				const root = document.documentElement;
				root.dataset.theme = this.resolvedTheme;
				root.dataset.motion = this.reducedMotion ? 'reduced' : 'full';
			});
		});
	}

	setTheme(value: ThemePref): void {
		this.theme = value;
		localStorage.setItem(THEME_KEY, value);
	}

	setMotion(value: MotionPref): void {
		this.motion = value;
		localStorage.setItem(MOTION_KEY, value);
	}
}

export const prefs = new Prefs();
