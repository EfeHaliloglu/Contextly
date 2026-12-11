<!--
	Landing: hero (title + context field), a live demo question, how it works,
	the plain-English promise, and a call to start. No made-up numbers.
-->
<script lang="ts">
	import ArrowDown from 'phosphor-svelte/lib/ArrowDown';
	import ArrowRight from 'phosphor-svelte/lib/ArrowRight';
	import { onMount } from 'svelte';
	import { session } from '#lib/auth/session.svelte.ts';
	import AuroraField from '#lib/components/AuroraField.svelte';
	import Button from '#lib/components/Button.svelte';
	import GlassPanel from '#lib/components/GlassPanel.svelte';
	import ContextField from '#lib/components/landing/ContextField.svelte';
	import DemoQuestion from '#lib/components/landing/DemoQuestion.svelte';
	import HowItWorks from '#lib/components/landing/HowItWorks.svelte';
	import { copy } from '#lib/copy/en.ts';

	const t = copy.landing;
	let signedIn = $state(false);

	onMount(() => {
		session.ensure().then(
			() => (signedIn = session.status === 'authenticated'),
			() => {}
		);
	});
</script>

<svelte:head>
	<title>{copy.app.name} · {copy.app.tagline}</title>
	<meta property="og:title" content="{copy.app.name} · {copy.app.tagline}" />
	<meta property="og:description" content={t.lead} />
</svelte:head>

<AuroraField />

<header class="top">
	<a class="brand" href="/" aria-label={copy.app.name}>
		<svg viewBox="0 0 64 64" aria-hidden="true">
			<path d="M42 21a15 15 0 1 0 0 22" />
			<circle cx="44" cy="32" r="5" />
		</svg>
		<span aria-hidden="true">{copy.app.name}</span>
	</a>
	<nav aria-label={copy.nav.label}>
		{#if signedIn}
			<Button href="/hub" size="sm">{t.hub}</Button>
		{:else}
			<a class="login" href="/login">{copy.auth.login}</a>
			<Button href="/signup" size="sm">{t.start}</Button>
		{/if}
	</nav>
</header>

<main id="main">
	<section class="hero" aria-labelledby="hero-title">
		<div class="copy">
			<p class="mono eyebrow">{t.eyebrow}</p>
			<h1 id="hero-title">{t.title}</h1>
			<p class="lead">{t.lead}</p>
			<div class="ctas">
				{#if signedIn}
					<Button href="/hub" size="lg">
						{t.hub}
						<ArrowRight weight="bold" aria-hidden="true" />
					</Button>
				{:else}
					<Button href="/signup" size="lg">
						{t.start}
						<ArrowRight weight="bold" aria-hidden="true" />
					</Button>
				{/if}
				<Button href="#demo" size="lg" variant="secondary">
					{t.try}
					<ArrowDown weight="bold" aria-hidden="true" />
				</Button>
			</div>
		</div>
		<ContextField />
	</section>

	<section id="demo" class="band" aria-labelledby="demo-title">
		<div class="head">
			<p class="mono eyebrow">{t.demoEyebrow}</p>
			<h2 id="demo-title">{t.demoTitle}</h2>
			<p class="lead">{t.demoLead}</p>
		</div>
		<div class="demo">
			<DemoQuestion />
		</div>
	</section>

	<section class="band" aria-labelledby="how-title">
		<div class="head">
			<p class="mono eyebrow">{t.howEyebrow}</p>
			<h2 id="how-title">{t.howTitle}</h2>
		</div>
		<HowItWorks />
	</section>

	<section class="band" aria-labelledby="plain-title">
		<GlassPanel as="div" padding="clamp(24px, 5vw, 56px)">
			<div class="plain">
				<p class="quote" aria-hidden="true">“</p>
				<div>
					<h2 id="plain-title">{t.plainTitle}</h2>
					<p class="lead">{t.plainBody}</p>
				</div>
			</div>
		</GlassPanel>
	</section>

	<section class="band cta" aria-labelledby="cta-title">
		<h2 id="cta-title">{t.ctaTitle}</h2>
		<p class="lead">{t.ctaBody}</p>
		<div class="ctas">
			{#if signedIn}
				<Button href="/hub" size="lg">{t.hub}</Button>
			{:else}
				<Button href="/signup" size="lg">
					{t.start}
					<ArrowRight weight="bold" aria-hidden="true" />
				</Button>
				<Button href="/login" size="lg" variant="ghost">{copy.auth.login}</Button>
			{/if}
		</div>
	</section>
</main>

<footer class="foot mono">{t.footer}</footer>

<style>
	.top,
	/* The hero's floating words may bleed into the side padding, never past the screen. */
	main {
		overflow-x: clip;
	}
	main,
	.foot {
		position: relative;
		z-index: var(--z-content);
		width: min(1180px, 100%);
		margin: 0 auto;
		padding-inline: clamp(var(--sp-4), 4vw, var(--sp-6));
	}
	.top {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-4);
		padding-block: var(--sp-4);
	}
	.brand {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-3);
		color: var(--text);
		text-decoration: none;
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--fs-lg);
		letter-spacing: -0.02em;
	}
	.brand svg {
		width: 32px;
	}
	.brand path {
		fill: none;
		stroke: var(--ion);
		stroke-width: 6;
		stroke-linecap: round;
	}
	.brand circle {
		fill: var(--signal-ink);
	}
	nav {
		display: flex;
		align-items: center;
		gap: var(--sp-4);
	}
	.login {
		color: var(--text);
		font-weight: 700;
		font-size: var(--fs-sm);
		text-decoration: none;
	}
	.login:hover {
		color: var(--ion);
	}

	.hero {
		display: grid;
		grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
		align-items: center;
		gap: var(--sp-6);
		min-height: calc(100dvh - 80px);
		padding-block: var(--sp-6) var(--sp-8);
	}
	.eyebrow {
		color: var(--ion);
		margin-bottom: var(--sp-4);
	}
	h1 {
		font-size: clamp(2.6rem, 6.4vw, 5.25rem);
		line-height: 1.02;
		letter-spacing: -0.045em;
		max-width: 12ch;
		background: linear-gradient(180deg, var(--text) 55%, color-mix(in srgb, var(--text) 62%, var(--ion)));
		-webkit-background-clip: text;
		background-clip: text;
		color: transparent;
	}
	.lead {
		margin-top: var(--sp-4);
		max-width: 52ch;
		font-size: var(--fs-lg);
		color: var(--text-muted);
	}
	.ctas {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: var(--sp-6);
	}

	.band {
		padding-block: var(--sp-8);
		scroll-margin-top: var(--sp-5);
	}
	.head {
		margin-bottom: var(--sp-6);
		max-width: 720px;
	}
	h2 {
		font-size: clamp(1.9rem, 4vw, 2.75rem);
		letter-spacing: -0.03em;
	}
	.demo {
		max-width: 820px;
	}
	.plain {
		display: grid;
		grid-template-columns: auto 1fr;
		gap: var(--sp-5);
	}
	.quote {
		font-family: var(--font-display);
		font-size: 6rem;
		line-height: 0.8;
		color: var(--signal-ink);
	}
	.cta {
		text-align: center;
		display: grid;
		justify-items: center;
	}
	.cta .lead {
		margin-inline: auto;
	}
	.foot {
		padding-block: var(--sp-6);
		border-top: 1px solid var(--line);
		color: var(--text-muted);
		font-size: 0.7rem;
	}

	@media (max-width: 900px) {
		.hero {
			grid-template-columns: 1fr;
			min-height: auto;
			padding-block: var(--sp-5) var(--sp-7);
		}
	}
	@media (max-width: 560px) {
		.plain {
			grid-template-columns: 1fr;
		}
		.quote {
			font-size: 4rem;
		}
	}
</style>
