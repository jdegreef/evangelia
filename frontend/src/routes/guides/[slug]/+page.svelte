<script lang="ts">
	import EntryPage from '$lib/components/EntryPage.svelte';

	let { data } = $props();
</script>

<EntryPage kind="guides" entry={data.entry} passages={data.passages} terms={data.terms} printable />
