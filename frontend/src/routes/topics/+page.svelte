<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import LinkCards from '$lib/components/LinkCards.svelte';
	import { SITE_URL } from '$lib/config';
	import { itemListLd } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let { data } = $props();
	// Each topic as its question ("Does God exist?"), the way people search.
	const cards = $derived(
		data.topics.map((t) => ({ href: `/topics/${t.slug}/`, kind: t.name, title: t.question || t.name, summary: t.summary }))
	);
</script>

<Seo
	title={m.topics_title()}
	description={m.topics_intro()}
	noindex={!data.topics.some((t) => t.summary)}
	jsonLd={cards.length
		? itemListLd(SITE_URL, getLocale(), m.topics_title(), cards.map((c) => ({ name: c.title, path: c.href })))
		: undefined}
/>
<PageHead title={m.topics_title()} dek={m.topics_intro()} />

{#if cards.length === 0}
	<Empty />
{:else}
	<LinkCards {cards} />
{/if}
