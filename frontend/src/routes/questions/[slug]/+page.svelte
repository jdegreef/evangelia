<script lang="ts">
	import Passages from '$lib/components/apologetics/Passages.svelte';
	import Prose from '$lib/components/apologetics/Prose.svelte';
	import RelatedQuestions from '$lib/components/apologetics/RelatedQuestions.svelte';
	import { CATEGORIES } from '$lib/components/apologetics/sections';
	import Seo from '$lib/components/Seo.svelte';
	import ReadingProgress from '$lib/components/ReadingProgress.svelte';
	import { readingMinutes } from '$lib/reading';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import ActionBar from '$lib/components/ActionBar.svelte';
	import { nestHeadings, renderMarkdown, sectionsOf } from '$lib/markdown';
	import { page } from '$app/state';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { breadcrumbLd, faqLd, graphLd, plainText } from '$lib/seo';
	import { videoEmbedUrl } from '$lib/learnHelpers';
	import { markQuestionRead } from '$lib/readQuestions';

	let { data } = $props();
	const q = $derived(data.question);
	const minutes = $derived(readingMinutes(q.short_answer, q.body ?? ''));
	const category = $derived(CATEGORIES.find(([c]) => c === q.category)?.[1]);
	const video = $derived(q.video_url ? videoEmbedUrl(q.video_url) : null);
	// Ticked on the Questions hub, on this device only ($lib/readQuestions).
	$effect(() => markQuestionRead(q.slug));
	const sections = $derived(
		q.body ? sectionsOf(nestHeadings(renderMarkdown(q.body, getLocale(), localizeHref))) : []
	);
</script>

<Seo
	title={q.title}
	description={q.summary}
	type="article"
	jsonLd={graphLd(
		faqLd(q.title, plainText(q.short_answer), getLocale()),
		breadcrumbLd(SITE_URL, getLocale(), m.nav_home(), [
			{ name: m.questions_title(), path: '/questions/' },
			{ name: q.title, path: `/questions/${q.slug}/` }
		])
	)}
/>

<ReadingProgress {minutes} />

<article class="reading-layout">
	<header class="page-head">
		<p class="eyebrow">
			<a href={localizeHref('/questions/')}>{m.questions_title()}</a>{#if category}&ensp;·&ensp;{category()}{/if}
		</p>
		<h1>{q.title}</h1>
		<p class="reading-meta">
			{#if q.from_reader}{m.ask_a_reader_asked()}&ensp;·&ensp;{/if}{m.reading_time({ minutes })}
		</p>
	</header>

	{#if sections.length > 1}
		<nav class="toc no-print" aria-label={m.toc_title()}>
			<ul class="pill-row">
				<li><a class="pill" href="#short-answer">{m.short_answer()}</a></li>
				{#each sections as s (s.id)}
					<li><a class="pill" href="#{s.id}">{s.title}</a></li>
				{/each}
			</ul>
		</nav>
	{/if}

	{#if video}
		<div class="mb-8 aspect-video overflow-hidden rounded-[12px] bg-surface-2">
			<iframe
				class="h-full w-full"
				src={video}
				title={q.title}
				loading="lazy"
				allow="encrypted-media; picture-in-picture; fullscreen"
				referrerpolicy="strict-origin-when-cross-origin"
			></iframe>
		</div>
	{/if}

	<section class="panel" aria-labelledby="short-answer">
		<h2 id="short-answer" class="panel-label">{m.short_answer()}</h2>
		<Prose source={q.short_answer} />
	</section>

	{#if q.body}
		<section class="mt-10" aria-labelledby="long-answer">
			<h2 id="long-answer" class="font-serif text-2xl font-semibold">{m.long_answer()}</h2>
			<Prose source={q.body} dropcap nested />
		</section>
	{/if}

	<aside class="reading-aside"><Passages passages={data.passages} /></aside>
	<RelatedQuestions questions={q.related} />
	<p class="no-print mt-10 text-center text-muted">
		{m.ask_still()} <a href={localizeHref('/questions/ask/')}>{m.ask_title()}</a>
	</p>
	<ShareBar url={SITE_URL + page.url.pathname} title={q.title} heading={m.share_page_heading()} message={m.share_page_message()} />
	<ActionBar url={SITE_URL + page.url.pathname} title={q.title} message={m.share_page_message()} />
</article>
