<!--
	Aurora: a slow field of light behind the app (raw WebGL2, no library).
	- 30 fps cap, half resolution, stops while the tab is hidden
	- reduced motion: one still frame; no WebGL2: a CSS gradient
	Colors come from --aurora-a/b/c, so the theme decides the light.
-->
<script lang="ts">
	import { prefs } from '#lib/prefs/prefs.svelte.ts';

	let { fixed = true }: { fixed?: boolean } = $props();

	let canvas: HTMLCanvasElement | undefined = $state();
	let mode = $state<'running' | 'static' | 'fallback'>('static');

	const VERTEX = `#version 300 es
in vec2 p;
void main() { gl_Position = vec4(p, 0.0, 1.0); }`;

	const FRAGMENT = `#version 300 es
precision mediump float;
uniform vec2 u_res;
uniform float u_time;
uniform vec3 u_a;
uniform vec3 u_b;
uniform vec3 u_c;
out vec4 o;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x),
	           mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) {
	float v = 0.0, a = 0.5;
	mat2 m = mat2(1.6, 1.2, -1.2, 1.6);
	for (int i = 0; i < 5; i++) { v += a * noise(p); p = m * p; a *= 0.5; }
	return v;
}
void main() {
	vec2 uv = gl_FragCoord.xy / u_res;
	vec2 p = uv * vec2(u_res.x / u_res.y, 1.0) * 1.5;
	float t = u_time * 0.03;
	vec2 q = vec2(fbm(p + vec2(0.0, t)), fbm(p + vec2(5.2, 1.3) - t));
	vec2 r = vec2(fbm(p + 3.0 * q + vec2(1.7, 9.2) + 1.5 * t), fbm(p + 3.0 * q + vec2(8.3, 2.8) - t));
	float f = fbm(p + 2.5 * r);
	float ribbons = smoothstep(0.38, 0.92, f) * smoothstep(0.05, 0.95, uv.y);
	vec3 col = mix(u_c, u_a, clamp(f * f * 1.9, 0.0, 1.0));
	col = mix(col, u_b, clamp(length(q) * r.x * 0.95 - 0.28, 0.0, 1.0));
	float vignette = smoothstep(1.3, 0.15, length((uv - vec2(0.5, 0.75)) * vec2(1.0, 1.4)));
	float a = ribbons * (0.55 + 0.45 * f) * vignette;
	o = vec4(col * a, a);
}`;

	function readColor(style: CSSStyleDeclaration, name: string): [number, number, number] {
		const parts = style.getPropertyValue(name).split(',').map(Number);
		return parts.length === 3 && parts.every((n) => !Number.isNaN(n))
			? [parts[0], parts[1], parts[2]]
			: [0.3, 0.9, 0.95];
	}

	function compile(gl: WebGL2RenderingContext, type: number, source: string): WebGLShader | null {
		const shader = gl.createShader(type);
		if (!shader) return null;
		gl.shaderSource(shader, source);
		gl.compileShader(shader);
		return gl.getShaderParameter(shader, gl.COMPILE_STATUS) ? shader : null;
	}

	// Start after the page is interactive: compiling the shader blocks the main thread.
	let ready = $state(false);
	$effect(() => {
		const idle = window.requestIdleCallback ?? ((cb: () => void) => setTimeout(cb, 200));
		const cancel = window.cancelIdleCallback ?? clearTimeout;
		const handle = idle(() => (ready = true), { timeout: 2500 });
		return () => cancel(handle);
	});

	$effect(() => {
		if (!canvas || !ready) return;
		const gl = canvas.getContext('webgl2', { premultipliedAlpha: true, antialias: false });
		const vs = gl && compile(gl, gl.VERTEX_SHADER, VERTEX);
		const fs = gl && compile(gl, gl.FRAGMENT_SHADER, FRAGMENT);
		const program = gl?.createProgram();
		if (!gl || !vs || !fs || !program) {
			mode = 'fallback';
			return;
		}
		gl.attachShader(program, vs);
		gl.attachShader(program, fs);
		gl.linkProgram(program);
		if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
			mode = 'fallback';
			return;
		}
		gl.useProgram(program);
		const buffer = gl.createBuffer();
		gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
		gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
		const loc = gl.getAttribLocation(program, 'p');
		gl.enableVertexAttribArray(loc);
		gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

		const u = {
			res: gl.getUniformLocation(program, 'u_res'),
			time: gl.getUniformLocation(program, 'u_time'),
			a: gl.getUniformLocation(program, 'u_a'),
			b: gl.getUniformLocation(program, 'u_b'),
			c: gl.getUniformLocation(program, 'u_c')
		};

		const el = canvas;
		const resize = () => {
			const scale = Math.min(window.devicePixelRatio || 1, 2) * 0.5;
			el.width = Math.max(1, Math.round(el.clientWidth * scale));
			el.height = Math.max(1, Math.round(el.clientHeight * scale));
			gl.viewport(0, 0, el.width, el.height);
		};
		const draw = (seconds: number) => {
			gl.uniform2f(u.res, el.width, el.height);
			gl.uniform1f(u.time, seconds);
			gl.drawArrays(gl.TRIANGLES, 0, 3);
		};
		const applyColors = () => {
			const style = getComputedStyle(document.documentElement);
			gl.uniform3fv(u.a, readColor(style, '--aurora-a'));
			gl.uniform3fv(u.b, readColor(style, '--aurora-b'));
			gl.uniform3fv(u.c, readColor(style, '--aurora-c'));
		};

		let frame = 0;
		let last = 0;
		const offset = 40 + Math.random() * 400; // each visit starts at a different shape
		const loop = (now: number) => {
			frame = requestAnimationFrame(loop);
			if (now - last < 1000 / 30) return;
			last = now;
			draw(offset + now / 1000);
		};
		const sync = () => {
			cancelAnimationFrame(frame);
			if (prefs.reducedMotion || document.hidden) {
				mode = 'static';
				draw(offset);
			} else {
				mode = 'running';
				frame = requestAnimationFrame(loop);
			}
		};

		const observer = new ResizeObserver(() => {
			resize();
			if (mode !== 'running') draw(offset);
		});
		observer.observe(el);
		document.addEventListener('visibilitychange', sync);

		// Nested effect: re-runs (only this part) when theme or motion changes.
		$effect(() => {
			void prefs.resolvedTheme;
			void prefs.reducedMotion;
			// Wait a tick so the new theme's CSS variables are applied.
			queueMicrotask(() => {
				applyColors();
				resize();
				sync();
			});
		});

		return () => {
			cancelAnimationFrame(frame);
			observer.disconnect();
			document.removeEventListener('visibilitychange', sync);
			gl.getExtension('WEBGL_lose_context')?.loseContext();
		};
	});
</script>

<div class="aurora" class:fixed data-state={mode} aria-hidden="true">
	{#if mode !== 'fallback'}
		<canvas bind:this={canvas}></canvas>
	{/if}
</div>

<style>
	.aurora {
		position: absolute;
		inset: 0;
		z-index: var(--z-aurora);
		pointer-events: none;
		opacity: var(--aurora-opacity);
		overflow: hidden;
	}
	.aurora.fixed {
		position: fixed;
	}
	canvas {
		width: 100%;
		height: 100%;
	}
	/* No WebGL2: the same idea in plain CSS. */
	.aurora[data-state='fallback'] {
		background:
			radial-gradient(60% 40% at 25% 10%, rgb(var(--aurora-a-rgb, 79 227 240) / 0.35), transparent 70%),
			radial-gradient(50% 35% at 80% 0%, rgb(var(--aurora-b-rgb, 212 255 106) / 0.22), transparent 70%);
	}
</style>
