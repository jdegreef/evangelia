<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<Seo title={m.articles_title()} description={m.articles_intro()} />
<PageHead title={m.articles_title()} dek={m.articles_intro()} />
<EntryList kind="articles" entries={data.entries} />
