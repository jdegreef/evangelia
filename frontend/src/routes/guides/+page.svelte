<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
</script>

<Seo title={m.guides_title()} description={m.guides_intro()} />
<h1 class="font-serif text-4xl font-semibold">{m.guides_title()}</h1>
<p class="mt-2 mb-8 text-ink/70">{m.guides_intro()}</p>
<EntryList kind="guides" entries={data.entries} />
