<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { marked } from 'marked';
	import { page } from '$app/state';
	import { OCHORUS_URL, SITE_URL } from '$lib/config';
	import { articleLd } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Entry, Kind, Passage } from '$lib/types';

	let {
		kind,
		entry,
		passages,
		printable = false
	}: { kind: Kind; entry: Entry; passages: Passage[]; printable?: boolean } = $props();

	// Bodies are written by the site's editors in the admin, so their Markdown is trusted.
	const html = $derived(marked.parse(entry.body, { async: false }) as string);
	const section = { articles: m.articles_title, guides: m.guides_title, stories: m.stories_title };
</script>

<Seo
	title={entry.title}
	description={entry.summary}
	type="article"
	jsonLd={articleLd({
		url: SITE_URL + page.url.pathname,
		siteUrl: SITE_URL,
		title: entry.title,
		summary: entry.summary,
		language: entry.language,
		published: entry.published_at,
		updated: entry.updated_at
	})}
/>

<article class="mx-auto max-w-2xl">
	<header class="page-head">
		<p class="eyebrow"><a href={localizeHref(`/${kind}/`)}>{section[kind]()}</a></p>
		<h1>{entry.title}</h1>
		{#if entry.summary}<p class="dek">{entry.summary}</p>{/if}
		{#if entry.place || entry.year}
			<p class="mt-4 text-small text-muted">{[entry.place, entry.year].filter(Boolean).join(' · ')}</p>
		{/if}
		{#if printable}
			<button class="button ghost no-print mt-6" onclick={() => window.print()}>{m.print()}</button>
		{/if}
	</header>

	<div class="reading">{@html html}</div>

	{#if entry.source}
		<p class="mt-8 border-t border-line pt-4 text-small text-muted">
			<strong class="text-text">{m.story_source()}:</strong>
			{#if entry.source_url}<a href={entry.source_url} rel="noopener">{entry.source}</a>{:else}{entry.source}{/if}
		</p>
	{/if}

	{#if passages.length}
		<section class="panel mt-10" aria-labelledby="scripture">
			<h2 id="scripture" class="panel-label">{m.scripture_heading()}</h2>
			{#each passages as passage (passage.ref)}
				<blockquote class="passage">
					{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
					<cite>{formatRef(passage.ref, getLocale())}</cite>
				</blockquote>
			{/each}
			<p class="text-small text-muted">{m.scripture_credit()}</p>
		</section>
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

	{#if entry.topics.length}
		<ul class="mt-8 flex flex-wrap gap-2">
			{#each entry.topics as topic (topic)}
				<li><a class="pill" href={localizeHref(`/questions/${topic}/`)}>{topic}</a></li>
			{/each}
		</ul>
	{/if}
</article>
