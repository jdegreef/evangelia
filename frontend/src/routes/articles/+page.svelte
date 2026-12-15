<script lang="ts">
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<svelte:head><title>{m.articles_title()} · {m.site_name()}</title></svelte:head>
<PageHead title={m.articles_title()} dek={m.articles_intro()} />
<EntryList kind="articles" entries={data.entries} />
