<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import TestimonyCard from '$lib/components/TestimonyCard.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import HeroArt from '$lib/components/art/HeroArt.svelte';
	import { PHOTOS } from '$lib/photos';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import VerseArt from '$lib/components/VerseArt.svelte';
	import SeasonBand from '$lib/components/SeasonBand.svelte';
	import Cover from '$lib/components/art/Cover.svelte';
	import { openSearch } from '$lib/searchUi.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SITE_URL } from '$lib/config';
	import { graphLd, organizationLd, websiteLd } from '$lib/seo';
	import { passageText, resourcePath, whatsappUrl } from '$lib/share';
	import { getPassages } from '$lib/api';
	import { verseFor } from '$lib/dailyVerse';
	import { formatRef } from '$lib/scripture';
	import { localIso } from '$lib/together';
	import type { Passage } from '$lib/types';
	import { onMount } from 'svelte';
	import { loadSaved, saved } from '$lib/saved.svelte';

	let { data } = $props();

	// The verse for today, swapped in by the browser; the prerendered page
	// (and a reader without JavaScript) keeps the site's own verse.
	let today = $state<Passage | null>(null);
	onMount(async () => {
		const ref = verseFor(localIso(new Date()));
		if (ref === data.verse?.ref) return;
		const [found] = await getPassages(fetch, [ref]);
		if (found) today = found;
	});
	const verse = $derived(today ?? data.verse);

	type Item = { slug: string; title: string; summary?: string; href: string };
	const blocks = $derived<[string, () => string, string, Item[]][]>([
		[
			'questions',
			m.home_latest_articles,
			'/questions/',
			data.questions.map((q) => ({ ...q, href: `/questions/${q.slug}/` }))
		],
		['share', m.home_guides, '/share/', data.resources.map((r) => ({ ...r, href: resourcePath(r) }))]
	]);

	// The hero's line in two beats; the second set in italic oxblood. A beat
	// ends at a full stop: ". " in most scripts, 。 in Chinese and Japanese
	// (no space after it), । in Hindi.
	const [lead, ...rest] = $derived(m.home_hero_title().split(/(?<=\.)\s+|(?<=[。।])\s*(?=\S)/));

	// Sections with nothing in this language yet are left out ($lib/menu).
	const storiesOn = $derived(!(data.empty ?? []).includes('testimonies'));
	const tiles = $derived<[IconName, string, () => string, () => string][]>([
		['questions', '/questions/', m.nav_questions, m.home_tile_questions],
		storiesOn
			? ['testimonies', '/testimonies/', m.nav_testimonies, m.home_tile_testimonies]
			: ['plans', '/plans/', m.nav_plans, m.menu_text_plans],
		['courses', '/courses/', m.nav_courses, m.home_tile_courses],
		['share', '/share/', m.nav_share, m.home_tile_share]
	]);

	// Three front doors, by where the reader is.
	// Four front doors, by where the reader is. "I need hope" goes to the
	// psalms plan where this language has it, else to the questions.
	const hopeHref = $derived(data.plans.some((p) => p.slug === 'psalms-for-hard-days') ? '/plans/psalms-for-hard-days/' : '/questions/');
	const paths = $derived<[IconName, string, () => string, () => string][]>([
		['questions', '/why-i-believe/', m.home_path_questions, m.home_path_questions_text],
		['about', '/new/', m.home_path_new, m.home_path_new_text],
		['share', '/share/', m.home_path_share, m.home_path_share_text],
		['prayer', hopeHref, m.home_path_hope, m.home_path_hope_text]
	]);
	const shelf = $derived([
		...data.courses.map((c) => ({ slug: c.slug, title: c.title, href: `/courses/${c.slug}/`, kind: m.nav_courses(), meta: m.course_lessons({ count: c.lessons }) })),
		...data.plans.map((p) => ({ slug: p.slug, title: p.title, href: `/plans/${p.slug}/`, kind: m.nav_plans(), meta: m.plan_days({ count: p.days }) }))
	]);

	// The last page saved on this device, to come back to.
	onMount(loadSaved);
	const lastSaved = $derived(saved.items[0]);
</script>

<Seo description={m.site_tagline()} jsonLd={graphLd(websiteLd(SITE_URL, getLocale()), organizationLd(SITE_URL))} />

<section class="hero-full" class:has-photo={PHOTOS.hero}>
	{#if PHOTOS.hero}
		<img
			class="hero-photo"
			src={PHOTOS.hero.src}
			width={PHOTOS.hero.width}
			height={PHOTOS.hero.height}
			alt={PHOTOS.hero.alt}
			fetchpriority="high"
		/>
	{/if}
	<div class="hero-inner">
		<p class="eyebrow">{m.home_eyebrow()}</p>
		<h1>{lead}{#if rest.length}{' '}<em>{rest.join(' ')}</em>{/if}</h1>
		<p class="hero-sub">{m.home_sub()}</p>
		<button type="button" class="hero-search" onclick={() => openSearch()} aria-haspopup="dialog"
			><Icon name="search" size={20} /><span>{m.home_search_placeholder()}</span></button
		>
		<div class="actions">
			<a class="button" href={localizeHref('/questions/')}>{m.home_cta_questions()}</a>
			{#if storiesOn}
				<a class="button ghost" href={localizeHref('/testimonies/')}>{m.home_cta_stories()}</a>
			{:else}
				<a class="button ghost" href={localizeHref('/share/')}>{m.home_cta_share()}</a>
			{/if}
		</div>
		{#if data.topics.length}
			<div class="hero-try">
				<span id="start-here">{m.home_start_here()}:</span>
				<ul aria-labelledby="start-here">
					{#each data.topics as topic (topic.slug)}
						<li><a class="pill" href={localizeHref(`/topics/${topic.slug}/`)}>{topic.question || topic.name}</a></li>
					{/each}
				</ul>
			</div>
		{/if}
	</div>
	<HeroArt />
	{#if PHOTOS.hero}
		<p class="photo-credit">
			{m.photo_credit()} <a href={PHOTOS.hero.creditUrl} rel="noopener">{PHOTOS.hero.credit}</a>
		</p>
	{/if}
</section>

<section class="block paths-block" aria-labelledby="home-paths">
	<div class="block-head"><h2 id="home-paths">{m.home_paths_title()}</h2></div>
	<ul class="paths">
		{#each paths as [icon, href, title, text] (href)}
			<li>
				<a class="path" href={localizeHref(href)}>
					<span class="icon-badge"><Icon name={icon} size={20} /></span>
					<span class="path-text">
						<span class="path-title">{title()}</span>
						<span class="path-line">{text()}</span>
					</span>
					<span class="path-go" aria-hidden="true"><span class="flip">→</span></span>
				</a>
			</li>
		{/each}
	</ul>
</section>

{#if lastSaved}
	<section class="continue" aria-labelledby="home-continue">
		<h2 id="home-continue">{m.home_continue_title()}</h2>
		<a class="continue-item" href={lastSaved.path}>{lastSaved.title}</a>
		{#if saved.items.length > 1}<a class="more" href={localizeHref('/saved/')}>{m.home_continue_all()} ({saved.items.length}) <span class="flip">→</span></a>{/if}
	</section>
{/if}

<SeasonBand questions={data.questionTitles} />

{#if shelf.length}
	<section class="block" aria-labelledby="home-shelf">
		<div class="block-head">
			<h2 id="home-shelf">{m.home_shelf_title()}</h2>
			<a class="more" href={localizeHref('/courses/')}>{m.see_all()} <span class="flip">→</span></a>
		</div>
		<ul class="home-shelf swipe-row">
			{#each shelf as item, i (item.href)}
				<li>
					<a class="shelf-item" href={localizeHref(item.href)}>
						<Cover slug={item.slug} title={item.title} label={item.kind} size="sm" offset={i} />
						<span class="card-title">{item.title}</span>
						<span class="card-meta">{item.kind} · {item.meta}</span>
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}

<section class="block" aria-labelledby="home-sections">
	<div class="block-head"><h2 id="home-sections">{m.home_sections()}</h2></div>
	<ul class="tiles tiles-home">
		{#each tiles as [icon, href, title, text] (href)}
			<li>
				<a class="tile" href={localizeHref(href)}>
					<span class="icon-badge"><Icon name={icon} /></span>
					<span class="tile-title">{title()}</span>
					<span class="tile-text">{text()}</span>
					<span class="tile-go" aria-hidden="true"><span class="flip">→</span></span>
				</a>
			</li>
		{/each}
	</ul>
</section>

{#if data.featured}
	<section class="block" aria-labelledby="home-featured">
		<div class="block-head"><h2 id="home-featured">{m.home_featured_testimony()}</h2></div>
		<TestimonyCard testimony={data.featured} large />
	</section>
{/if}

{#if data.testimonies.length > 0}
	<section class="block" aria-labelledby="home-testimonies">
		<div class="block-head">
			<h2 id="home-testimonies">{m.home_latest_testimonies()}</h2>
			<a class="more" href={localizeHref('/testimonies/')}>{m.see_all()} <span class="flip">→</span></a>
		</div>
		<TestimonyGrid testimonies={data.testimonies} />
	</section>
{/if}

{#if verse}
	<section aria-label={today ? m.daily_verse_label() : m.home_verse_heading()}>
		<VerseArt passage={verse} label={today ? m.daily_verse_label() : ''}>
			{#if today}
				<span class="no-print">
					<a
						href={whatsappUrl(`${passageText(today)} (${formatRef(today.ref, getLocale())})`, SITE_URL + localizeHref('/'))}
						rel="noopener">{m.daily_verse_send()}</a
					>
				</span>
			{/if}
		</VerseArt>
	</section>
{/if}

{#each blocks.filter(([, , , items]) => items.length > 0) as [kind, title, more, items] (kind)}
	<section class="block" aria-labelledby="home-{kind}">
		<div class="block-head">
			<h2 id="home-{kind}">{title()}</h2>
			<a class="more" href={localizeHref(more)}>{m.see_all()} <span class="flip">→</span></a>
		</div>
		<ul class="cards cards-tight">
				{#each items as item (item.slug)}
					<li>
						<a href={localizeHref(item.href)} class="card">
							<span class="card-title">{item.title}</span>
							{#if item.summary}<span class="card-summary">{item.summary}</span>{/if}
						</a>
					</li>
				{/each}
			</ul>
	</section>
{/each}

<p class="trust-line">{m.home_trust()}</p>
