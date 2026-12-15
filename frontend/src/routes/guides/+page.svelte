<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<Seo title={m.guides_title()} description={m.guides_intro()} />
<PageHead title={m.guides_title()} dek={m.guides_intro()} />
<EntryList kind="guides" entries={data.entries} />
