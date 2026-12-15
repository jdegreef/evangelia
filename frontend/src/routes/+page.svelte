<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import Empty from '$lib/components/Empty.svelte';
	import TestimonyCard from '$lib/components/TestimonyCard.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import HeroArt from '$lib/components/art/HeroArt.svelte';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import VerseArt from '$lib/components/VerseArt.svelte';
	import SeasonBand from '$lib/components/SeasonBand.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SITE_URL } from '$lib/config';
	import { websiteLd } from '$lib/seo';
	import { resourcePath } from '$lib/share';

	let { data } = $props();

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

	// The hero's line in two beats; the second set in italic oxblood.
	const [lead, ...rest] = $derived(m.home_hero_title().split(/(?<=\.)\s+/));

	const tiles: [IconName, string, () => string, () => string][] = [
		['questions', '/questions/', m.nav_questions, m.home_tile_questions],
		['testimonies', '/testimonies/', m.nav_testimonies, m.home_tile_testimonies],
		['courses', '/courses/', m.nav_courses, m.home_tile_courses],
		['share', '/share/', m.nav_share, m.home_tile_share]
	];
</script>

<Seo description={m.site_tagline()} jsonLd={websiteLd(SITE_URL, getLocale())} />

<section class="hero-full">
	<div class="hero-inner">
		<p class="eyebrow">{m.home_eyebrow()}</p>
		<h1>{lead}{#if rest.length}{' '}<em>{rest.join(' ')}</em>{/if}</h1>
		<p class="hero-sub">{m.home_sub()}</p>
		<div class="actions">
			<a class="button" href={localizeHref('/questions/')}>{m.home_cta_questions()}</a>
			<a class="button ghost" href={localizeHref('/testimonies/')}>{m.home_cta_stories()}</a>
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
</section>

<SeasonBand questions={data.questionTitles} />

<section class="block" aria-labelledby="home-sections">
	<div class="block-head"><h2 id="home-sections">{m.home_sections()}</h2></div>
	<ul class="tiles">
		{#each tiles as [icon, href, title, text] (href)}
			<li>
				<a class="tile" href={localizeHref(href)}>
					<span class="icon-badge"><Icon name={icon} /></span>
					<span class="tile-title">{title()}</span>
					<span class="tile-text">{text()}</span>
					<span class="tile-go" aria-hidden="true">→</span>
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
			<a class="more" href={localizeHref('/testimonies/')}>{m.see_all()} →</a>
		</div>
		<TestimonyGrid testimonies={data.testimonies} />
	</section>
{/if}

{#if data.verse}
	<section aria-label={m.home_verse_heading()}><VerseArt passage={data.verse} /></section>
{/if}

{#each blocks as [kind, title, more, items] (kind)}
	<section class="block" aria-labelledby="home-{kind}">
		<div class="block-head">
			<h2 id="home-{kind}">{title()}</h2>
			<a class="more" href={localizeHref(more)}>{m.see_all()} →</a>
		</div>
		{#if items.length === 0}
			<Empty />
		{:else}
			<ul class="cards">
				{#each items as item (item.slug)}
					<li>
						<a href={localizeHref(item.href)} class="card">
							<span class="card-title">{item.title}</span>
							{#if item.summary}<span class="card-summary">{item.summary}</span>{/if}
						</a>
					</li>
				{/each}
			</ul>
		{/if}
	</section>
{/each}
