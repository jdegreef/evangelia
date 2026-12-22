<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import LinkCards, { type LinkCard } from '$lib/components/LinkCards.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import { SITE_URL } from '$lib/config';
	import { breadcrumbLd, graphLd, itemListLd } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let { data } = $props();
	const topic = $derived(data.topic);
	const title = $derived(topic.question || topic.name);
	// The topic's pieces, kind by kind: the questions first (the answers), then
	// the ways to go deeper.
	const blocks = $derived(
		(
			[
				['questions', m.questions_title(), m.kind_questions(), topic.questions ?? [], (s: string) => `/questions/${s}/`],
				['courses', m.courses_title(), m.kind_courses(), topic.courses ?? [], (s: string) => `/courses/${s}/`],
				['plans', m.plans_title(), m.kind_plans(), topic.plans ?? [], (s: string) => `/plans/${s}/`],
				['articles', m.topic_articles(), m.kind_articles(), topic.articles, (s: string) => `/articles/${s}/`],
				['guides', m.topic_guides(), m.kind_guides(), topic.guides, (s: string) => `/guides/${s}/`]
			] as const
		)
			.map(([key, heading, kind, rows, path]) => ({
				key,
				heading,
				cards: rows.map((r): LinkCard => ({ href: path(r.slug), kind, title: r.title, summary: r.summary }))
			}))
			.filter((b) => b.cards.length)
	);
	const everything = $derived(blocks.flatMap((b) => b.cards));
</script>

<!-- Without a summary in this language the page is only a list: it stays
out of search results until one is written (content/apps.py). -->
<Seo
	{title}
	description={topic.summary}
	noindex={!topic.summary}
	jsonLd={graphLd(
		everything.length ? itemListLd(SITE_URL, getLocale(), title, everything.map((c) => ({ name: c.title, path: c.href }))) : null,
		breadcrumbLd(SITE_URL, getLocale(), m.nav_home(), [
			{ name: m.topics_title(), path: '/topics/' },
			{ name: topic.name, path: `/topics/${topic.slug}/` }
		])
	)}
/>
<PageHead eyebrow={m.topics_title()} eyebrowHref="/topics/" title={title} dek={topic.summary} />

{#each blocks as block (block.key)}
	<section class="block" aria-labelledby="topic-{block.key}">
		<div class="block-head"><h2 id="topic-{block.key}">{block.heading}</h2></div>
		<LinkCards cards={block.cards} />
	</section>
{/each}

{#if topic.testimonies.length}
	<section class="block" aria-labelledby="topic-testimonies">
		<div class="block-head"><h2 id="topic-testimonies">{m.topic_testimonies()}</h2></div>
		<TestimonyGrid testimonies={topic.testimonies} />
	</section>
{/if}
