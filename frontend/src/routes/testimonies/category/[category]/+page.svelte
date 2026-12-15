<script lang="ts">
	import CategoryTabs from '$lib/components/CategoryTabs.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import ShareStoryCta from '$lib/components/ShareStoryCta.svelte';
	import TestimonyBrowser from '$lib/components/TestimonyBrowser.svelte';
	import { m } from '$lib/paraglide/messages';
	import { categoryLabel } from '$lib/testimonies';

	let { data } = $props();
	const label = $derived(categoryLabel(data.category));
</script>

<svelte:head><title>{label} · {m.testimonies_title()} · {m.site_name()}</title></svelte:head>
<PageHead eyebrow={m.testimonies_title()} title={label} dek={m.testimonies_intro()} />
<CategoryTabs current={data.category} />
<TestimonyBrowser testimonies={data.testimonies} />
<ShareStoryCta />
