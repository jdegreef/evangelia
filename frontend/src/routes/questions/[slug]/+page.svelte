<script lang="ts">
	import EntryList from '$lib/components/EntryList.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
	const topic = $derived(data.topic);
</script>

<svelte:head>
	<title>{topic.question || topic.name} · {m.site_name()}</title>
	{#if topic.summary}<meta name="description" content={topic.summary} />{/if}
</svelte:head>
<h1 class="font-serif text-4xl font-semibold">{topic.question || topic.name}</h1>
{#if topic.summary}<p class="mt-3 max-w-2xl text-lg text-ink/80">{topic.summary}</p>{/if}

{#if topic.articles.length}
	<h2 class="mt-10 mb-4 text-2xl font-semibold">{m.topic_articles()}</h2>
	<EntryList kind="articles" entries={topic.articles} />
{/if}
{#if topic.guides.length}
	<h2 class="mt-10 mb-4 text-2xl font-semibold">{m.topic_guides()}</h2>
	<EntryList kind="guides" entries={topic.guides} />
{/if}
{#if topic.testimonies.length}
	<h2 class="mt-10 mb-4 text-2xl font-semibold">{m.topic_testimonies()}</h2>
	<TestimonyGrid testimonies={topic.testimonies} />
{/if}
