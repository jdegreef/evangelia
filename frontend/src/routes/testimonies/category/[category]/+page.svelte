<script lang="ts">
	import CategoryTabs from '$lib/components/CategoryTabs.svelte';
	import ShareStoryCta from '$lib/components/ShareStoryCta.svelte';
	import TestimonyBrowser from '$lib/components/TestimonyBrowser.svelte';
	import { m } from '$lib/paraglide/messages';
	import { categoryLabel } from '$lib/testimonies';

	let { data } = $props();
	const label = $derived(categoryLabel(data.category));
</script>

<svelte:head><title>{label} · {m.testimonies_title()} · {m.site_name()}</title></svelte:head>
<h1 class="font-serif text-4xl font-semibold">{m.testimonies_title()}: {label}</h1>
<p class="mt-2 mb-8 max-w-2xl text-lg text-ink/70">{m.testimonies_intro()}</p>
<CategoryTabs current={data.category} />
<TestimonyBrowser testimonies={data.testimonies} />
<ShareStoryCta />
