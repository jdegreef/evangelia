<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<Seo title={m.articles_title()} description={m.articles_intro()} />
<h1 class="font-serif text-4xl font-semibold">{m.articles_title()}</h1>
<p class="mt-2 mb-8 text-ink/70">{m.articles_intro()}</p>
<EntryList kind="articles" entries={data.entries} />
