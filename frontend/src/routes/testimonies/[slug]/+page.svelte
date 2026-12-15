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
	<p class="text-sm">
		<a class="text-accent underline" href={localizeHref(`/testimonies/category/${t.category}/`)}
			>{categoryLabel(t.category)}</a
		>
		{#if t.background}<span class="text-ink/60"> · {backgroundLabel(t.background)}</span>{/if}
	</p>
	<h1 class="mt-2 font-serif text-4xl font-semibold">{t.title}</h1>
	{#if where}<p class="mt-2 text-ink/60">{where}</p>{/if}
	{#if t.summary}<p class="mt-4 text-lg text-ink/80">{t.summary}</p>{/if}
	{#if t.protect_identity}
		<p class="mt-4 rounded bg-ink/5 px-4 py-2 text-sm text-ink/70">{m.testimony_protected()}</p>
	{/if}

	{#if image}<img src={image} alt="" class="mt-6 w-full rounded-lg" />{/if}

	{#if t.video_url}
		<section class="mt-8">
			{#if embed}
				<iframe
					class="aspect-video w-full rounded-lg"
					src={embed}
					title={t.title}
					loading="lazy"
					allow="encrypted-media; picture-in-picture; fullscreen"
					allowfullscreen
				></iframe>
			{:else}
				<a class="text-accent underline" href={t.video_url} rel="noopener">{m.testimony_watch()} →</a>
			{/if}
		</section>
	{/if}
	{#if t.audio_url}
		<section class="mt-6">
			<h2 class="mb-2 text-sm font-semibold text-ink/60">{m.testimony_listen()}</h2>
			<audio class="w-full" controls preload="none" src={t.audio_url}></audio>
		</section>
	{/if}

	{#each parts as [heading, html] (heading)}
		<section class="mt-8">
			<h2 class="mb-3 text-sm font-semibold tracking-wide text-accent uppercase">{heading()}</h2>
			<div class="prose-body font-serif text-lg">{@html html}</div>
		</section>
	{/each}
	{#if t.body}<div class="prose-body mt-8 font-serif text-lg">{@html md(t.body)}</div>{/if}

	{#if keyVerse}
		<figure class="mt-10 border-l-4 border-accent bg-white p-6">
			<figcaption class="mb-2 text-sm font-semibold text-ink/60">{m.testimony_key_verse()}</figcaption>
			<blockquote class="font-serif text-xl">
				{#each keyVerse.verses as v (v.verse)}{v.text} {/each}
			</blockquote>
			<p class="mt-2 text-sm text-ink/60">{formatRef(keyVerse.ref, getLocale())} · {m.scripture_credit()}</p>
		</figure>
	{/if}

	<TestimonyResponses slug={t.slug} initial={{ prayed: t.prayed_count, encouraged: t.encouraged_count }} />

	<section class="mt-10 rounded-lg border border-ink/10 p-5 text-sm text-ink/80">
		<h2 class="mb-2 font-semibold">{m.testimony_how_we_know()}</h2>
		<p><strong>{verificationLabel(t.verification)}</strong>{#if t.verification_note}. {t.verification_note}{/if}</p>
		{#if t.source}
			<p class="mt-2">
				{m.story_source()}:
				{#if t.source_url}<a class="underline" href={t.source_url} rel="noopener">{t.source}</a>{:else}{t.source}{/if}
			</p>
		{/if}
	</section>

	{#if otherPassages.length}
		<section class="mt-10 rounded-lg bg-white p-6">
			<h2 class="mb-4 text-lg font-semibold">{m.scripture_heading()}</h2>
			{#each otherPassages as passage (passage.ref)}
				<blockquote class="mb-4 font-serif">
					{#each passage.verses as v (v.verse)}<sup class="text-ink/50">{v.verse}</sup>&nbsp;{v.text}
					{/each}
					<cite class="mt-1 block text-sm text-ink/60 not-italic">{formatRef(passage.ref, getLocale())}</cite>
				</blockquote>
			{/each}
		</section>
	{/if}

	<ShareBar {url} title={t.title} />

	{#if t.ochorus_links.length}
		<section class="mt-8">
			<h2 class="mb-2 text-lg font-semibold">{m.ochorus_heading()}</h2>
			<ul class="list-disc pl-6">
				{#each t.ochorus_links as slug (slug)}
					<li><a class="text-accent underline" href={`${OCHORUS_URL}/books/${slug}/`}>{slug}</a></li>
				{/each}
			</ul>
		</section>
	{/if}
</article>

{#if t.related_articles.length || t.related_guides.length}
	<section class="mt-12">
		<h2 class="mb-4 text-2xl font-semibold">{m.testimony_go_deeper()}</h2>
		{#if t.related_articles.length}<EntryList kind="articles" entries={t.related_articles} />{/if}
		{#if t.related_guides.length}<div class="mt-4"><EntryList kind="guides" entries={t.related_guides} /></div>{/if}
	</section>
{/if}
{#if t.related.length}
	<section class="mt-12">
		<h2 class="mb-4 text-2xl font-semibold">{m.testimony_related()}</h2>
		<TestimonyGrid testimonies={t.related} />
	</section>
{/if}
<ShareStoryCta />
