<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import { page } from '$app/state';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { articleLd, localePath } from '$lib/seo';
	import type { Passage, Study } from '$lib/types';
	import Passages from './Passages.svelte';
	import Prose from './Prose.svelte';
	import RelatedQuestions from './RelatedQuestions.svelte';
	import { SECTIONS } from './sections';
	import ReadingProgress from '../ReadingProgress.svelte';
	import { readingMinutes } from '$lib/reading';

	let { study, passages }: { study: Study; passages: Passage[] } = $props();
	const info = $derived(SECTIONS[study.section]);
	const minutes = $derived(readingMinutes(study.body));
	const ld = $derived(
		articleLd({
			url: SITE_URL + localePath(`${info.path}${study.slug}/`, getLocale()),
			siteUrl: SITE_URL,
			title: study.title,
			summary: study.summary,
			language: getLocale(),
			published: null,
			updated: study.updated_at
		})
	);
</script>

<Seo title={study.title} description={study.summary} type="article" jsonLd={ld} />

<ReadingProgress />

<article class="reading-layout">
	<header class="page-head">
		<p class="eyebrow"><a href={localizeHref(info.path)}>{info.title()}</a></p>
		<h1>{study.title}</h1>
		{#if study.summary}<p class="dek">{study.summary}</p>{/if}
		<p class="reading-meta">{m.reading_time({ minutes })}</p>
	</header>

	<Prose source={study.body} dropcap />
	{#if study.slug === 'what-it-means'}
		<!-- The last step of "Why I believe" asks for an answer: here is the way to give one. -->
		<p class="mt-8 no-print"><a class="button" href={localizeHref('/follow/')}>{m.home_path_follow()} <span class="flip">→</span></a></p>
	{/if}
	<aside class="reading-aside"><Passages {passages} /></aside>
	<RelatedQuestions questions={study.related} />
	<ShareBar url={SITE_URL + page.url.pathname} title={study.title} heading={m.share_page_heading()} message={m.share_page_message()} />

	{#if study.previous || study.next}
		<nav class="mt-10 flex flex-wrap justify-between gap-4 border-t border-line pt-6" aria-label={info.title()}>
			{#if study.previous}
				<a class="button ghost" href={localizeHref(`${info.path}${study.previous.slug}/`)}
					><span class="flip">←</span> {m.previous()}: {study.previous.title}</a
				>
			{:else}<span></span>{/if}
			{#if study.next}
				<a class="button" href={localizeHref(`${info.path}${study.next.slug}/`)}>{m.next()}: {study.next.title} <span class="flip">→</span></a>
			{/if}
		</nav>
	{/if}
</article>
