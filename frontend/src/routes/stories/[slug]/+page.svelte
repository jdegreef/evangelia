<script lang="ts">
	import EntryPage from '$lib/components/EntryPage.svelte';

	let { data } = $props();
</script>

<EntryPage kind="stories" entry={data.entry} passages={data.passages} />
