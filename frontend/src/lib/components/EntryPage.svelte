<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { marked } from 'marked';
	import { page } from '$app/state';
	import { OCHORUS_URL, SITE_URL } from '$lib/config';
	import { articleLd } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Entry, Passage } from '$lib/types';

	let { entry, passages, printable = false }: { entry: Entry; passages: Passage[]; printable?: boolean } =
		$props();

	// Bodies are written by the site's editors in the admin, so their Markdown is trusted.
	const html = $derived(marked.parse(entry.body, { async: false }) as string);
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
	<h1 class="font-serif text-4xl font-semibold">{entry.title}</h1>
	{#if entry.place || entry.year}
		<p class="mt-2 text-ink/60">{[entry.place, entry.year].filter(Boolean).join(' · ')}</p>
	{/if}
	{#if entry.summary}<p class="mt-4 text-lg text-ink/80">{entry.summary}</p>{/if}
	{#if printable}
		<button class="no-print mt-4 text-accent underline" onclick={() => window.print()}>{m.print()}</button>
	{/if}

	<div class="prose-body mt-8 font-serif text-lg">{@html html}</div>

	{#if entry.source}
		<p class="mt-8 text-sm text-ink/70">
			<strong>{m.story_source()}:</strong>
			{#if entry.source_url}<a class="underline" href={entry.source_url} rel="noopener">{entry.source}</a
				>{:else}{entry.source}{/if}
		</p>
	{/if}

	{#if passages.length}
		<section class="mt-10 rounded-lg bg-white p-6">
			<h2 class="mb-4 text-lg font-semibold">{m.scripture_heading()}</h2>
			{#each passages as passage (passage.ref)}
				<blockquote class="mb-4 font-serif">
					{#each passage.verses as v (v.verse)}<sup class="text-ink/50">{v.verse}</sup>&nbsp;{v.text}
					{/each}
					<cite class="mt-1 block text-sm not-italic text-ink/60">{formatRef(passage.ref, getLocale())}</cite>
				</blockquote>
			{/each}
			<p class="text-xs text-ink/50">{m.scripture_credit()}</p>
		</section>
	{/if}

	{#if entry.ochorus_links.length}
		<section class="mt-8">
			<h2 class="mb-2 text-lg font-semibold">{m.ochorus_heading()}</h2>
			<ul class="list-disc pl-6">
				{#each entry.ochorus_links as slug (slug)}
					<li><a class="text-accent underline" href={`${OCHORUS_URL}/books/${slug}/`}>{slug}</a></li>
				{/each}
			</ul>
		</section>
	{/if}

	{#if entry.topics.length}
		<p class="mt-8 flex flex-wrap gap-2">
			{#each entry.topics as topic (topic)}
				<a class="rounded-full bg-ink/5 px-3 py-1 text-sm" href={localizeHref(`/questions/${topic}/`)}>{topic}</a>
			{/each}
		</p>
	{/if}
</article>
