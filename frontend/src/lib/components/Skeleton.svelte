<!-- Loading placeholder: a quiet block with a thin "data stream" line running across it. -->
<script lang="ts">
	let {
		width = '100%',
		height = '1em',
		radius = 'var(--radius-sm)'
	}: { width?: string; height?: string; radius?: string } = $props();
</script>

<span class="skeleton" style:width style:height style:border-radius={radius} aria-hidden="true"></span>

<style>
	.skeleton {
		position: relative;
		display: block;
		overflow: hidden;
		background: var(--line);
	}
	.skeleton::after {
		content: '';
		position: absolute;
		left: 0;
		right: 0;
		top: 50%;
		height: 1px;
		background: linear-gradient(90deg, transparent, var(--ion), transparent);
		background-size: 40% 100%;
		background-repeat: no-repeat;
		animation: stream 1.6s var(--ease-in-out) infinite;
		opacity: 0.7;
	}
	@keyframes stream {
		from {
			background-position: -40% 0;
		}
		to {
			background-position: 140% 0;
		}
	}
</style>
