<script lang="ts">
	import { marked } from 'marked';
	import EntryList from '$lib/components/EntryList.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import ShareStoryCta from '$lib/components/ShareStoryCta.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import TestimonyResponses from '$lib/components/TestimonyResponses.svelte';
	import { OCHORUS_URL, SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import { backgroundLabel, categoryLabel, embedUrl, verificationLabel, whereWhen } from '$lib/testimonies';

	let { data } = $props();
	const t = $derived(data.testimony);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const md = (text: string) => (text ? (marked.parse(text, { async: false }) as string) : '');
	const parts = $derived(
		[
			[m.testimony_before, md(t.before)],
			[m.testimony_turning_point, md(t.turning_point)],
			[m.testimony_after, md(t.after)]
		].filter(([, html]) => html) as [() => string, string][]
	);
	const keyVerse = $derived(data.passages.find((p) => p.ref === t.key_verse));
	const otherPassages = $derived(data.passages.filter((p) => p.ref !== t.key_verse));
	const embed = $derived(t.video_url ? embedUrl(t.video_url) : null);
	const url = $derived(`${SITE_URL}${localizeHref(`/testimonies/${t.slug}/`)}`);
	const image = $derived(t.protect_identity ? '' : t.image_url);
	const where = $derived(whereWhen(t, getLocale()));
</script>

<svelte:head>
	<title>{t.title} · {m.site_name()}</title>
	{#if t.summary}<meta name="description" content={t.summary} />{/if}
	<link rel="canonical" href={url} />
	<meta property="og:type" content="article" />
	<meta property="og:site_name" content={m.site_name()} />
	<meta property="og:title" content={t.title} />
	<meta property="og:url" content={url} />
	{#if t.summary}<meta property="og:description" content={t.summary} />{/if}
	{#if image}<meta property="og:image" content={image} />{/if}
	<meta name="twitter:card" content={image ? 'summary_large_image' : 'summary'} />
</svelte:head>

<article class="mx-auto max-w-2xl">
	<header class="page-head">
		<p class="eyebrow">
			<a href={localizeHref(`/testimonies/category/${t.category}/`)}>{categoryLabel(t.category)}</a>
			{#if t.background}· {backgroundLabel(t.background)}{/if}
		</p>
		<h1>{t.title}</h1>
		{#if t.summary}<p class="dek">{t.summary}</p>{/if}
		{#if where}<p class="mt-4 text-small text-muted">{where}</p>{/if}
		{#if t.protect_identity}
			<p class="mt-4 rounded-sm border border-accent-soft-border bg-accent-soft px-4 py-2 text-small">
				{m.testimony_protected()}
			</p>
		{/if}
	</header>

	{#if image}<img src={image} alt="" class="mb-8 w-full rounded-card" />{/if}

	{#if t.video_url}
		<section class="mb-8">
			{#if embed}
				<iframe
					class="aspect-video w-full rounded-card"
					src={embed}
					title={t.title}
					loading="lazy"
					allow="encrypted-media; picture-in-picture; fullscreen"
					allowfullscreen
				></iframe>
			{:else}
				<a class="button ghost" href={t.video_url} rel="noopener">{m.testimony_watch()} →</a>
			{/if}
		</section>
	{/if}
	{#if t.audio_url}
		<section class="mb-8">
			<h2 class="panel-label">{m.testimony_listen()}</h2>
			<audio class="w-full" controls preload="none" src={t.audio_url}></audio>
		</section>
	{/if}

	{#each parts as [heading, html] (heading)}
		<section class="mt-8">
			<h2 class="eyebrow font-sans">{heading()}</h2>
			<div class="reading mt-2">{@html html}</div>
		</section>
	{/each}
	{#if t.body}<div class="reading mt-8">{@html md(t.body)}</div>{/if}

	{#if keyVerse}
		<figure class="panel mt-10 border-s-4 border-s-gold">
			<figcaption class="panel-label">{m.testimony_key_verse()}</figcaption>
			<blockquote class="passage">
				{#each keyVerse.verses as v (v.verse)}{v.text}{' '}{/each}
				<cite>{formatRef(keyVerse.ref, getLocale())}</cite>
			</blockquote>
			<p class="text-small text-muted">{m.scripture_credit()}</p>
		</figure>
	{/if}

	<TestimonyResponses slug={t.slug} initial={{ prayed: t.prayed_count, encouraged: t.encouraged_count }} />

	<section class="panel mt-10 text-small">
		<h2 class="panel-label">{m.testimony_how_we_know()}</h2>
		<p><strong>{verificationLabel(t.verification)}</strong>{#if t.verification_note}. {t.verification_note}{/if}</p>
		{#if t.source}
			<p class="mt-2">
				{m.story_source()}:
				{#if t.source_url}<a href={t.source_url} rel="noopener">{t.source}</a>{:else}{t.source}{/if}
			</p>
		{/if}
	</section>

	{#if otherPassages.length}
		<section class="panel mt-6">
			<h2 class="panel-label">{m.scripture_heading()}</h2>
			{#each otherPassages as passage (passage.ref)}
				<blockquote class="passage">
					{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
					<cite>{formatRef(passage.ref, getLocale())}</cite>
				</blockquote>
			{/each}
		</section>
	{/if}

	<ShareBar {url} title={t.title} />

	{#if t.ochorus_links.length}
		<section class="panel mt-6">
			<h2 class="panel-label">{m.ochorus_heading()}</h2>
			<ul class="flex flex-wrap gap-2">
				{#each t.ochorus_links as slug (slug)}
					<li><a class="pill" href={`${OCHORUS_URL}/books/${slug}/`}>{slug}</a></li>
				{/each}
			</ul>
		</section>
	{/if}
</article>

{#if t.related_articles.length || t.related_guides.length}
	<section class="block">
		<div class="block-head"><h2>{m.testimony_go_deeper()}</h2></div>
		{#if t.related_articles.length}<EntryList kind="articles" entries={t.related_articles} />{/if}
		{#if t.related_guides.length}<div class="mt-4"><EntryList kind="guides" entries={t.related_guides} /></div>{/if}
	</section>
{/if}
{#if t.related.length}
	<section class="block">
		<div class="block-head"><h2>{m.testimony_related()}</h2></div>
		<TestimonyGrid testimonies={t.related} />
	</section>
{/if}
<ShareStoryCta />
