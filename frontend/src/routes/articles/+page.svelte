<script lang="ts">
	import EntryList from '$lib/components/EntryList.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<svelte:head><title>{m.articles_title()} · {m.site_name()}</title></svelte:head>
<h1 class="font-serif text-4xl font-semibold">{m.articles_title()}</h1>
<p class="mt-2 mb-8 text-ink/70">{m.articles_intro()}</p>
<EntryList kind="articles" entries={data.entries} />
