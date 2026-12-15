<script lang="ts">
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
<p class="text-sm"><a class="text-accent underline" href={localizeHref('/testimonies/')}>{m.testimonies_title()}</a></p>
<h1 class="mt-2 font-serif text-4xl font-semibold">{c.title}</h1>
{#if c.description}<p class="mt-3 mb-8 max-w-2xl text-lg text-ink/80">{c.description}</p>{/if}
<TestimonyGrid testimonies={c.testimonies ?? []} />
<ShareBar {url} title={c.title} />
<ShareStoryCta />
