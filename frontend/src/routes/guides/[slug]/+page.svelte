<script lang="ts">
	import EntryPage from '$lib/components/EntryPage.svelte';

	let { data } = $props();
</script>

<EntryPage entry={data.entry} passages={data.passages} printable />
