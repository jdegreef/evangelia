<script lang="ts">
	import { tick } from 'svelte';
	import OnePage from '$lib/components/apologetics/OnePage.svelte';
	import Passages from '$lib/components/apologetics/Passages.svelte';
	import Prose from '$lib/components/apologetics/Prose.svelte';
	import RelatedQuestions from '$lib/components/apologetics/RelatedQuestions.svelte';
	import LinkCards, { type LinkCard } from '$lib/components/LinkCards.svelte';
	import Provenance from '$lib/components/Provenance.svelte';
	import { CATEGORIES } from '$lib/components/apologetics/sections';
	import HelpNow from '$lib/components/HelpNow.svelte';
	import { showsHelp } from '$lib/crisis';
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
	import { linkTerms } from '$lib/glossaryLinks';

	let { data } = $props();
	const q = $derived(data.question);
	const minutes = $derived(readingMinutes(q.short_answer, q.body ?? ''));
	const category = $derived(CATEGORIES.find(([c]) => c === q.category)?.[1]);
	const video = $derived(q.video_url ? videoEmbedUrl(q.video_url) : null);
	// Ticked on the Questions hub, on this device only ($lib/readQuestions).
	$effect(() => markQuestionRead(q.slug));
	// Where the answer leads on to: the lesson on the same question, the
	// courses, Bible verses, articles and guides on its topics (content/links.py).
	const onward = $derived.by((): LinkCard[] => {
		const l = q.links;
		if (!l) return [];
		const card = (href: string, kind: string, r: { title: string; summary?: string }) => ({ href, kind, title: r.title, summary: r.summary });
		return [
			...(l.lesson
				? [{ href: `/courses/${l.lesson.course.slug}/${l.lesson.slug}/`, kind: `${m.kind_lessons()} · ${l.lesson.course.title}`, title: l.lesson.title }]
				: []),
			...l.courses.filter((c) => c.slug !== l.lesson?.course.slug).map((c) => card(`/courses/${c.slug}/`, m.kind_courses(), c)),
			...(l.verses ? [card(`/verses/${l.verses.slug}/`, m.kind_verses(), l.verses)] : []),
			...l.articles.map((a) => card(`/articles/${a.slug}/`, m.kind_articles(), a)),
			...l.guides.map((g) => card(`/guides/${g.slug}/`, m.kind_guides(), g))
		];
	});
	// Glossary words linked where the answer first uses them ($lib/glossaryLinks).
	const linked = $derived.by(() => {
		const seen = new Set<string>();
		const href = (slug: string) => `/glossary/#${slug}`;
		return { short: linkTerms(q.short_answer, data.terms, href, seen), body: linkTerms(q.body ?? '', data.terms, href, seen) };
	});
	const sections = $derived(
		q.body ? sectionsOf(nestHeadings(renderMarkdown(q.body, getLocale(), localizeHref))) : []
	);

	// "Print on one page": the sheet takes the page's place while it prints.
	let onePage = $state(false);
	async function printOnePage() {
		onePage = true;
		await tick();
		window.addEventListener('afterprint', () => (onePage = false), { once: true });
		window.print();
	}
</script>

<Seo
	title={q.title}
	description={q.summary}
	type="article"
	jsonLd={graphLd(
		{
			...faqLd(q.title, plainText(q.short_answer), getLocale()),
			...(q.reviewed_by ? { reviewedBy: { '@type': 'Person', name: q.reviewed_by }, lastReviewed: q.reviewed_at ?? undefined } : {})
		},
		breadcrumbLd(SITE_URL, getLocale(), m.nav_home(), [
			{ name: m.questions_title(), path: '/questions/' },
			{ name: q.title, path: `/questions/${q.slug}/` }
		])
	)}
/>

<ReadingProgress {minutes} />

{#if onePage}
	<OnePage title={q.title} short={q.short_answer} body={q.body ?? ''} passages={data.passages} url={SITE_URL + page.url.pathname} />
{/if}

<article class="reading-layout" class:no-print={onePage}>
	<header class="page-head">
		<p class="eyebrow">
			<a href={localizeHref('/questions/')}>{m.questions_title()}</a>{#if category}&ensp;·&ensp;{category()}{/if}
		</p>
		<h1>{q.title}</h1>
		<p class="reading-meta">
			{#if q.from_reader}{m.ask_a_reader_asked()}&ensp;·&ensp;{/if}{m.reading_time({ minutes })}
		</p>
		<Provenance reviewedBy={q.reviewed_by} reviewedAt={q.reviewed_at} />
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
		<Prose source={linked.short} />
		<p class="no-print mt-4">
			<button type="button" class="button ghost" onclick={printOnePage}>{m.print_one_page()}</button>
		</p>
	</section>

	{#if showsHelp('questions', q.slug)}<HelpNow />{/if}

	{#if q.body}
		<section class="mt-10" aria-labelledby="long-answer">
			<h2 id="long-answer" class="font-serif text-2xl font-semibold">{m.long_answer()}</h2>
			<Prose source={linked.body} dropcap nested />
		</section>
	{/if}

	{#if q.slug === 'become-a-christian'}
		<!-- Someone who has just said yes: the way on, before anything else to read. -->
		<section class="panel mt-10 no-print" aria-labelledby="become-next">
			<h2 id="become-next" class="font-serif text-2xl font-semibold">{m.become_next()}</h2>
			<p class="mt-4 flex flex-wrap gap-2"><a class="button" href={localizeHref('/new/')}>{m.new_step_next_steps()}</a>
				<a class="button ghost" href={localizeHref('/follow/#talk')}>{m.follow_talk_link()}</a></p>
		</section>
	{:else}
		<p class="mt-10 no-print"><a class="pill" href={localizeHref('/follow/')}>{m.follow_link()} <span class="flip">→</span></a></p>
	{/if}

	<aside class="reading-aside"><Passages passages={data.passages} /></aside>
	<RelatedQuestions questions={q.related} />
	{#if onward.length}
		<section class="mt-10 no-print" aria-labelledby="go-deeper">
			<h2 id="go-deeper" class="panel-label">{m.testimony_go_deeper()}</h2>
			<LinkCards cards={onward} />
		</section>
	{/if}
	{#if q.links?.topics.length}
		<ul class="no-print mt-8 flex flex-wrap gap-2" aria-label={m.topics_title()}>
			{#each q.links.topics as t (t.slug)}
				<li><a class="pill" href={localizeHref(`/topics/${t.slug}/`)}>{t.name}</a></li>
			{/each}
		</ul>
	{/if}
	<p class="no-print mt-10 text-center text-muted">
		{m.ask_still()} <a href={localizeHref('/questions/ask/')}>{m.ask_title()}</a>
	</p>
	<ShareBar url={SITE_URL + page.url.pathname} title={q.title} heading={m.share_page_heading()} message={m.share_page_message()} />
	<ActionBar url={SITE_URL + page.url.pathname} title={q.title} message={m.share_page_message()} />
</article>
