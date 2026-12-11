<!--
	The Constellation's scene (inside a Threlte Canvas). One Points draw call for the words,
	one for the background dust, one LineSegments for the links: cheap at hundreds of stars.
	Brightness = mastery, an ion pulse = due now, lines = words from the same test.
-->
<script lang="ts">
	import { useTask, useThrelte } from '@threlte/core';
	import { untrack } from 'svelte';
	import {
		AdditiveBlending,
		BufferAttribute,
		BufferGeometry,
		Group,
		LineBasicMaterial,
		LineSegments,
		PerspectiveCamera,
		Points,
		ShaderMaterial,
		Vector3
	} from 'three';
	import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
	import { FpsWatch } from './capability.ts';
	import type { Layout } from './layout.ts';

	let {
		layout: layoutProp,
		active,
		label,
		onhover,
		onpick,
		onfps,
		onslow
	}: {
		layout: Layout;
		/** The star to mark (hover or keyboard), or null. */
		active: number | null;
		/** Element moved to the active star's screen position every frame. */
		label: HTMLElement | undefined;
		onhover: (id: number | null) => void;
		onpick: (id: number) => void;
		onfps: (fps: number) => void;
		onslow: () => void;
	} = $props();

	const { scene, camera, dom, size, renderer } = useThrelte();
	// The parent re-creates this scene ({#key}) when the layout changes.
	const layout = untrack(() => layoutProp);

	// Colours are sRGB on purpose: the shader writes them straight to the screen.
	const COLOR = {
		due: [0.31, 0.89, 0.94], // ion
		learning: [0.91, 0.93, 0.96], // starlight
		learned: [0.83, 1.0, 0.42] // signal
	} as const;

	const VERTEX = /* glsl */ `
		uniform float uTime;
		uniform float uScale; // device pixels per CSS pixel × camera distance
		attribute vec3 aColor;
		attribute float aSize;
		attribute float aBright;
		attribute float aDue;
		attribute float aActive;
		attribute float aSeed;
		varying vec3 vColor;
		varying float vAlpha;
		varying float vActive;
		void main() {
			vec4 mv = modelViewMatrix * vec4(position, 1.0);
			float pulse = aDue * (0.5 + 0.5 * sin(uTime * 2.6 + aSeed * 6.2831));
			float twinkle = 0.9 + 0.1 * sin(uTime * 1.1 + aSeed * 40.0);
			gl_PointSize = aSize * (1.0 + 0.5 * pulse + 0.6 * aActive) * uScale / -mv.z;
			gl_Position = projectionMatrix * mv;
			vColor = aColor;
			vAlpha = aBright * twinkle * (1.0 + 0.5 * pulse);
			vActive = aActive;
		}
	`;
	const FRAGMENT = /* glsl */ `
		varying vec3 vColor;
		varying float vAlpha;
		varying float vActive;
		void main() {
			float d = length(gl_PointCoord - 0.5);
			if (d > 0.5) discard;
			float core = smoothstep(0.16, 0.05, d);
			float halo = pow(1.0 - d * 2.0, 2.4);
			float ring = vActive * smoothstep(0.03, 0.0, abs(d - 0.42));
			vec3 color = mix(vColor, vec3(1.0), core * 0.55);
			gl_FragColor = vec4(color, clamp(core * vAlpha + halo * 0.5 * vAlpha + ring, 0.0, 1.0));
		}
	`;

	function starMaterial(): ShaderMaterial {
		return new ShaderMaterial({
			uniforms: { uTime: { value: 0 }, uScale: { value: 600 } },
			vertexShader: VERTEX,
			fragmentShader: FRAGMENT,
			transparent: true,
			depthWrite: false,
			blending: AdditiveBlending
		});
	}

	function seeded(n: number): () => number {
		let s = n >>> 0;
		return () => ((s = Math.imul(s ^ (s >>> 15), 0x2c1b3c6d) + 0x9e3779b9) >>> 0) / 4294967296;
	}

	// --- words -------------------------------------------------------------------------
	const stars = layout.stars;
	const index = new Map(stars.map((s, i) => [s.id, i]));
	const n = stars.length;

	const words = new BufferGeometry();
	const pos = new Float32Array(n * 3);
	const color = new Float32Array(n * 3);
	const sizes = new Float32Array(n);
	const bright = new Float32Array(n);
	const due = new Float32Array(n);
	const seed = new Float32Array(n);
	const activeAttr = new BufferAttribute(new Float32Array(n), 1);
	const rand = seeded(7);
	stars.forEach((s, i) => {
		pos.set([s.x, s.y, s.z], i * 3);
		color.set(COLOR[s.status], i * 3);
		sizes[i] = 26 + s.mastery * 14; // CSS px at the camera's distance
		bright[i] = s.status === 'due' ? 1 : 0.42 + s.mastery * 0.58;
		due[i] = s.status === 'due' ? 1 : 0;
		seed[i] = rand();
	});
	words.setAttribute('position', new BufferAttribute(pos, 3));
	words.setAttribute('aColor', new BufferAttribute(color, 3));
	words.setAttribute('aSize', new BufferAttribute(sizes, 1));
	words.setAttribute('aBright', new BufferAttribute(bright, 1));
	words.setAttribute('aDue', new BufferAttribute(due, 1));
	words.setAttribute('aSeed', new BufferAttribute(seed, 1));
	words.setAttribute('aActive', activeAttr);
	const wordMaterial = starMaterial();
	const wordPoints = new Points(words, wordMaterial);

	// --- dust: faint far stars for depth -------------------------------------------------
	const DUST = 700;
	const dust = new BufferGeometry();
	const dPos = new Float32Array(DUST * 3);
	const dRand = seeded(11);
	for (let i = 0; i < DUST; i++) {
		const u = dRand() * 2 - 1;
		const t = dRand() * Math.PI * 2;
		const r = layout.radius * (2.2 + dRand() * 3);
		const k = Math.sqrt(1 - u * u);
		dPos.set([Math.cos(t) * k * r, u * r, Math.sin(t) * k * r], i * 3);
	}
	const fill = (v: number) => new BufferAttribute(new Float32Array(DUST).fill(v), 1);
	const dSeed = new Float32Array(DUST).map(() => dRand());
	dust.setAttribute('position', new BufferAttribute(dPos, 3));
	dust.setAttribute(
		'aColor',
		new BufferAttribute(new Float32Array(DUST * 3).map((_, i) => [0.62, 0.74, 0.86][i % 3]), 3)
	);
	dust.setAttribute('aSize', fill(5));
	dust.setAttribute('aBright', new BufferAttribute(dSeed.map((v) => 0.12 + v * 0.22), 1));
	dust.setAttribute('aDue', fill(0));
	dust.setAttribute('aActive', fill(0));
	dust.setAttribute('aSeed', new BufferAttribute(dSeed, 1));
	const dustMaterial = starMaterial();
	const dustPoints = new Points(dust, dustMaterial);

	// --- links ---------------------------------------------------------------------------
	const lPos = new Float32Array(layout.links.length * 6);
	layout.links.forEach(([a, b], i) => {
		const p = stars[index.get(a)!];
		const q = stars[index.get(b)!];
		lPos.set([p.x, p.y, p.z, q.x, q.y, q.z], i * 6);
	});
	const lines = new BufferGeometry();
	lines.setAttribute('position', new BufferAttribute(lPos, 3));
	const lineMaterial = new LineBasicMaterial({
		color: '#4fe3f0',
		transparent: true,
		opacity: 0.16,
		depthWrite: false,
		blending: AdditiveBlending
	});
	const linkLines = new LineSegments(lines, lineMaterial);

	const group = new Group();
	group.add(dustPoints, linkLines, wordPoints);

	// --- camera and controls ---------------------------------------------------------------
	const cam = camera.current as PerspectiveCamera;
	cam.fov = 50;
	cam.near = 0.1;
	cam.far = layout.radius * 20;
	const DISTANCE = layout.radius * 2.25 + 2;
	cam.position.set(0, layout.radius * 0.3, DISTANCE);
	cam.lookAt(0, 0, 0);
	cam.updateProjectionMatrix();

	const controls = new OrbitControls(cam, dom);
	controls.enableDamping = true;
	controls.dampingFactor = 0.08;
	controls.rotateSpeed = 0.6;
	controls.enablePan = false;
	controls.enableZoom = false; // the page keeps the mouse wheel
	controls.autoRotate = true;
	controls.autoRotateSpeed = 0.35;

	$effect(() => {
		scene.add(group);
		return () => {
			scene.remove(group);
			controls.dispose();
			for (const g of [words, dust, lines]) g.dispose();
			for (const m of [wordMaterial, dustMaterial, lineMaterial]) m.dispose();
		};
	});

	// A star is aSize CSS px at the camera's distance, larger nearer, smaller farther.
	// Small panels (phones) scale stars down a little with the view.
	$effect(() => {
		const { height } = $size;
		const fit = Math.min(1, Math.max(0.6, height / 560));
		const scale = renderer.getPixelRatio() * DISTANCE * fit;
		wordMaterial.uniforms.uScale.value = scale;
		dustMaterial.uniforms.uScale.value = scale;
	});

	$effect(() => {
		const arr = activeAttr.array as Float32Array;
		arr.fill(0);
		const i = active === null ? undefined : index.get(active);
		if (i !== undefined) arr[i] = 1;
		activeAttr.needsUpdate = true;
		controls.autoRotate = active === null;
	});

	// --- picking: nearest star on screen, within a finger's reach ----------------------------
	const v = new Vector3();
	let pointer: { x: number; y: number } | null = null;
	let pointerMoved = false;
	let down: { x: number; y: number } | null = null;
	let hovered: number | null = null;

	function nearest(px: number, py: number): number | null {
		const { width, height } = dom.getBoundingClientRect();
		let best: number | null = null;
		let bestD = 22 * 22;
		for (const s of stars) {
			v.set(s.x, s.y, s.z).project(cam);
			if (v.z > 1) continue;
			const dx = ((v.x + 1) / 2) * width - px;
			const dy = ((1 - v.y) / 2) * height - py;
			const d = dx * dx + dy * dy;
			if (d < bestD) [best, bestD] = [s.id, d];
		}
		return best;
	}

	function local(e: PointerEvent) {
		const r = dom.getBoundingClientRect();
		return { x: e.clientX - r.left, y: e.clientY - r.top };
	}

	$effect(() => {
		const move = (e: PointerEvent) => {
			pointer = local(e);
			pointerMoved = true;
		};
		const leave = () => {
			pointer = null;
			pointerMoved = true;
		};
		const press = (e: PointerEvent) => (down = local(e));
		const release = (e: PointerEvent) => {
			const up = local(e);
			if (down && Math.hypot(up.x - down.x, up.y - down.y) < 6) {
				const id = nearest(up.x, up.y);
				if (id !== null) onpick(id);
			}
			down = null;
		};
		dom.addEventListener('pointermove', move);
		dom.addEventListener('pointerleave', leave);
		dom.addEventListener('pointerdown', press);
		dom.addEventListener('pointerup', release);
		return () => {
			dom.removeEventListener('pointermove', move);
			dom.removeEventListener('pointerleave', leave);
			dom.removeEventListener('pointerdown', press);
			dom.removeEventListener('pointerup', release);
		};
	});

	// --- every frame -------------------------------------------------------------------------
	const watch = new FpsWatch();
	let lastFps = -1;
	let gaveUp = false;

	useTask((delta) => {
		wordMaterial.uniforms.uTime.value += delta;
		dustMaterial.uniforms.uTime.value += delta;
		controls.update(delta);

		if (pointerMoved && !down) {
			pointerMoved = false;
			const id = pointer ? nearest(pointer.x, pointer.y) : null;
			if (id !== hovered) {
				hovered = id;
				dom.style.cursor = id === null ? '' : 'pointer';
				onhover(id);
			}
		}

		if (label) {
			const i = active === null ? undefined : index.get(active);
			if (i === undefined) {
				label.hidden = true;
			} else {
				const s = stars[i];
				v.set(s.x, s.y, s.z).project(cam);
				const { width, height } = $size;
				label.hidden = false;
				label.style.transform = `translate(${((v.x + 1) / 2) * width}px, ${((1 - v.y) / 2) * height}px)`;
			}
		}

		const slow = watch.tick(performance.now());
		if (watch.fps !== lastFps) onfps((lastFps = watch.fps));
		if (slow && !gaveUp) {
			gaveUp = true;
			onslow();
		}
	});
</script>
