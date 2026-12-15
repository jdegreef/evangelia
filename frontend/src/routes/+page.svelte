<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import TestimonyCard from '$lib/components/TestimonyCard.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import HeroArt from '$lib/components/art/HeroArt.svelte';
	import { PHOTOS } from '$lib/photos';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import VerseArt from '$lib/components/VerseArt.svelte';
	import SeasonBand from '$lib/components/SeasonBand.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SITE_URL } from '$lib/config';
	import { websiteLd } from '$lib/seo';

	let { data } = $props();

	const blocks = $derived([
		['articles', m.home_latest_articles, data.articles],
		['guides', m.home_guides, data.guides]
	] as const);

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
	{#if PHOTOS.hero}
		<p class="photo-credit">
			{m.photo_credit()} <a href={PHOTOS.hero.creditUrl} rel="noopener">{PHOTOS.hero.credit}</a>
		</p>
	{/if}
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

<section class="block" aria-labelledby="home-testimonies">
	<div class="block-head">
		<h2 id="home-testimonies">{m.home_latest_testimonies()}</h2>
		<a class="more" href={localizeHref('/testimonies/')}>{m.see_all()} →</a>
	</div>
	<TestimonyGrid testimonies={data.testimonies} />
</section>

{#if data.verse}
	<section aria-label={m.home_verse_heading()}><VerseArt passage={data.verse} /></section>
{/if}

{#each blocks as [kind, title, entries] (kind)}
	<section class="block" aria-labelledby="home-{kind}">
		<div class="block-head">
			<h2 id="home-{kind}">{title()}</h2>
			<a class="more" href={localizeHref(`/${kind}/`)}>{m.see_all()} →</a>
		</div>
		<EntryList {kind} {entries} />
	</section>
{/each}
