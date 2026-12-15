<script lang="ts">
	// A hairline under the header that fills as the reader moves down the page.
	// It follows the scroll position itself, so it is not motion to switch off.
	let progress = $state(0);
	function update() {
		const max = document.documentElement.scrollHeight - window.innerHeight;
		progress = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
	}
	$effect(() => {
		update();
	});
</script>

<svelte:window onscroll={update} onresize={update} />

<div class="reading-progress no-print" aria-hidden="true">
	<span style:transform="scaleX({progress})"></span>
</div>
