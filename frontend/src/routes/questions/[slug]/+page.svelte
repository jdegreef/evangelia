<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
	const topic = $derived(data.topic);
	const blocks = $derived(
		[
			['articles', m.topic_articles, topic.articles],
			['guides', m.topic_guides, topic.guides]
		] as const
	);
</script>

<Seo title={topic.question || topic.name} description={topic.summary} />
<PageHead eyebrow={m.questions_title()} title={topic.question || topic.name} dek={topic.summary} />

{#each blocks as [kind, title, entries] (kind)}
	{#if entries.length}
		<section class="block" aria-labelledby="topic-{kind}">
			<div class="block-head"><h2 id="topic-{kind}">{title()}</h2></div>
			<EntryList {kind} {entries} />
		</section>
	{/if}
{/each}

{#if topic.testimonies.length}
	<section class="block" aria-labelledby="topic-testimonies">
		<div class="block-head"><h2 id="topic-testimonies">{m.topic_testimonies()}</h2></div>
		<TestimonyGrid testimonies={topic.testimonies} />
	</section>
{/if}
