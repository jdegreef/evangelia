<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import { nestHeadings, renderMarkdown, sectionsOf } from '$lib/markdown';
	import { linkTerms, type GlossaryTerm } from '$lib/glossaryLinks';
	import { page } from '$app/state';
	import { OCHORUS_URL, SITE_URL } from '$lib/config';
	import { articleLd, breadcrumbLd, graphLd } from '$lib/seo';
	import { formatFullDate } from '$lib/dates';
	import EntryList from './EntryList.svelte';
	import Provenance from './Provenance.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';
	import { readingMinutes } from '$lib/reading';
	import ReadingProgress from './ReadingProgress.svelte';
	import type { Entry, Kind, Passage } from '$lib/types';

	const glossaryHref = (slug: string) => `/glossary/#${slug}`;

	let {
		kind,
		entry,
		passages,
		printable = false,
		terms = []
	}: {
		kind: Exclude<Kind, 'testimonies'>;
		entry: Entry;
		passages: Passage[];
		printable?: boolean;
		/** The glossary, linked where the text first uses a term. */
		terms?: GlossaryTerm[];
	} = $props();

	// Bodies are written by the site's editors in the admin, so their Markdown is trusted.
	// Headings get anchors, and a long piece gets "On this page" links to them.
	const html = $derived(nestHeadings(renderMarkdown(linkTerms(entry.body, terms, glossaryHref), getLocale(), localizeHref), 0));
	const sections = $derived(sectionsOf(html));
	const section = { articles: m.articles_title, guides: m.guides_title };
	const minutes = $derived(readingMinutes(entry.body));
	// When it was last looked over, as search engines read it in dateModified.
	const updated = $derived(entry.updated_at ? formatFullDate(entry.updated_at.slice(0, 10), getLocale()) : '');
	const related = $derived({ articles: entry.related_articles ?? [], guides: entry.related_guides ?? [] });
</script>

<Seo
	title={entry.title}
	description={entry.summary}
	type="article"
	jsonLd={graphLd(
		articleLd({
			url: SITE_URL + page.url.pathname,
			siteUrl: SITE_URL,
			title: entry.title,
			summary: entry.summary,
			language: entry.language,
			published: entry.published_at,
			updated: entry.updated_at,
			citation: entry.passages.map((ref) => owbUrl(ref, entry.language)),
			reviewedBy: entry.reviewed_by,
			reviewedAt: entry.reviewed_at
		}),
		breadcrumbLd(SITE_URL, getLocale(), m.nav_home(), [
			{ name: section[kind](), path: `/${kind}/` },
			{ name: entry.title, path: `/${kind}/${entry.slug}/` }
		])
	)}
/>

<ReadingProgress />

<article class="reading-layout">
	<header class="page-head">
		<p class="eyebrow"><a href={localizeHref(`/${kind}/`)}>{section[kind]()}</a></p>
		<h1>{entry.title}</h1>
		{#if entry.summary}<p class="dek">{entry.summary}</p>{/if}
		<p class="reading-meta">
			{m.reading_time({ minutes })}{#if updated}&ensp;·&ensp;<time datetime={entry.updated_at}>{m.updated_on({ date: updated })}</time>{/if}
		</p>
		<Provenance reviewedBy={entry.reviewed_by} reviewedAt={entry.reviewed_at} aiTranslated={entry.source_type === 'ai_translation'} />
		{#if printable}
			<button class="button ghost no-print mt-6" onclick={() => window.print()}>{m.print()}</button>
		{/if}
	</header>

	{#if sections.length > 2}
		<nav class="toc no-print" aria-label={m.toc_title()}>
			<ul class="pill-row">
				{#each sections as s (s.id)}
					<li><a class="pill" href="#{s.id}">{s.title}</a></li>
				{/each}
			</ul>
		</nav>
	{/if}

	<div class="reading dropcap">{@html html}</div>

	{#if passages.length}
		<aside class="reading-aside"><section class="panel mt-10" aria-labelledby="scripture">
			<h2 id="scripture" class="panel-label">{m.scripture_heading()}</h2>
			{#each passages as passage (passage.ref)}
				<blockquote class="passage">
					{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
					<cite>{formatRef(passage.ref, getLocale())}</cite>
				</blockquote>
			{/each}
			<p class="text-small text-muted">{m.scripture_credit()}</p>
		</section></aside>
	{/if}

	{#if entry.ochorus_links.length}
		<section class="panel mt-6" aria-labelledby="ochorus">
			<h2 id="ochorus" class="panel-label">{m.ochorus_heading()}</h2>
			<ul class="flex flex-wrap gap-2">
				{#each entry.ochorus_links as slug (slug)}
					<li><a class="pill" href={`${OCHORUS_URL}/books/${slug}/`}>{slug}</a></li>
				{/each}
			</ul>
		</section>
	{/if}

	{#if entry.topic_links?.length}
		<ul class="mt-8 flex flex-wrap gap-2">
			{#each entry.topic_links as topic (topic.slug)}
				<li><a class="pill" href={localizeHref(`/topics/${topic.slug}/`)}>{topic.name}</a></li>
			{/each}
		</ul>
	{/if}

	<ShareBar url={SITE_URL + page.url.pathname} title={entry.title} heading={m.share_page_heading()} message={m.share_page_message()} />
</article>

{#if related.articles.length || related.guides.length}
	<section class="block no-print">
		<div class="block-head"><h2>{m.testimony_go_deeper()}</h2></div>
		{#if related.articles.length}<EntryList kind="articles" entries={related.articles} />{/if}
		{#if related.guides.length}<div class="mt-4"><EntryList kind="guides" entries={related.guides} /></div>{/if}
	</section>
{/if}
