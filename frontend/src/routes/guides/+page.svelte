<script lang="ts">
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<svelte:head><title>{m.guides_title()} · {m.site_name()}</title></svelte:head>
<PageHead title={m.guides_title()} dek={m.guides_intro()} />
<EntryList kind="guides" entries={data.entries} />
