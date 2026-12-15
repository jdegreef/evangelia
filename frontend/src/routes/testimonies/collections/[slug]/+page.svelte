<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import ShareStoryCta from '$lib/components/ShareStoryCta.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const c = $derived(data.collection);
	const url = $derived(`${SITE_URL}${localizeHref(`/testimonies/collections/${c.slug}/`)}`);
</script>

<svelte:head>
	<title>{c.title} · {m.site_name()}</title>
	{#if c.description}<meta name="description" content={c.description} />{/if}
	<meta property="og:title" content={c.title} />
	<meta property="og:url" content={url} />
	{#if c.description}<meta property="og:description" content={c.description} />{/if}
</svelte:head>
<PageHead eyebrow={m.testimonies_title()} title={c.title} dek={c.description} />
<TestimonyGrid testimonies={c.testimonies ?? []} />
<ShareBar {url} title={c.title} />
<ShareStoryCta />
