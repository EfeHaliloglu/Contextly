<!-- Solving a test: the runner does the work; progress lives on the server. -->
<script lang="ts">
	import { page } from '$app/state';
	import AttemptRunner from '#lib/components/quiz/AttemptRunner.svelte';

	const slug = $derived(page.params.slug ?? '');
</script>

<AttemptRunner startUrl="/tests/{encodeURIComponent(slug)}/attempts" exitHref="/tests" />
