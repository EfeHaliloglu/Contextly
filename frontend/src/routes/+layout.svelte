<script lang="ts">
	import '@fontsource-variable/unbounded';
	import '@fontsource-variable/atkinson-hyperlegible-next';
	import '@fontsource-variable/geist-mono';
	import '#lib/styles/tokens.css';
	import '#lib/styles/base.css';
	import atkinson from '@fontsource-variable/atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-wght-normal.woff2?url';
	import unbounded from '@fontsource-variable/unbounded/files/unbounded-latin-wght-normal.woff2?url';
	import favicon from '#lib/assets/favicon.svg';
	import Toaster from '#lib/components/Toaster.svelte';
	import { prefs } from '#lib/prefs/prefs.svelte.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	prefs.start();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<!-- Critical fonts: body text and headings, Latin only. -->
	<link rel="preload" as="font" type="font/woff2" href={atkinson} crossorigin="anonymous" />
	<link rel="preload" as="font" type="font/woff2" href={unbounded} crossorigin="anonymous" />
</svelte:head>

{@render children()}
<Toaster />
