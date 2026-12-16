<script lang="ts">
	// A hairline under the header that fills as the reader moves down the page.
	// It follows the scroll position itself, so it is not motion to switch off.
	// Given the page's reading time, it also says how many minutes are left.
	import { m } from '$lib/paraglide/messages';

	let { minutes = 0 }: { minutes?: number } = $props();
	let progress = $state(0);
	function update() {
		const max = document.documentElement.scrollHeight - window.innerHeight;
		progress = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
	}
	$effect(() => {
		update();
	});
	const left = $derived(Math.max(1, Math.ceil(minutes * (1 - progress))));
	const showLeft = $derived(minutes >= 3 && progress > 0.04 && progress < 0.9);
</script>

<svelte:window onscroll={update} onresize={update} />

<div class="reading-progress no-print" aria-hidden="true">
	<span style:transform="scaleX({progress})"></span>
	{#if minutes}<b class="reading-left" class:on={showLeft}>{m.reading_left({ minutes: left })}</b>{/if}
</div>
