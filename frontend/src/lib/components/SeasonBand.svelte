<script lang="ts">
	/** The season of the Christian year, under the home page's hero ($lib/seasons). */
	import { onMount } from 'svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SEASON_LINKS, seasonOn, seasonPages, type Season } from '$lib/seasons';

	let { questions }: { questions: Record<string, string> } = $props();
	let season = $state<Season | null>(null);
	onMount(() => (season = seasonOn(new Date())));

	const words: Record<Season, [() => string, () => string]> = {
		advent: [m.season_advent, m.season_advent_text],
		christmas: [m.season_christmas, m.season_christmas_text],
		lent: [m.season_lent, m.season_lent_text],
		holy_week: [m.season_holy_week, m.season_holy_week_text],
		easter: [m.season_easter, m.season_easter_text],
		pentecost: [m.season_pentecost, m.season_pentecost_text]
	};
	const pageNames: Record<string, () => string> = {
		'/share/the-big-story/': m.season_page_story,
		'/plans/meet-jesus/': m.season_page_meet_jesus,
		'/guides/easter-invitation/': m.season_page_easter_invite,
		'/articles/what-is-easter/': m.season_page_what_is_easter,
		'/articles/why-was-jesus-born/': m.season_page_why_born,
		'/evidence/': m.hubs_page_evidence,
		'/new/': m.new_title,
		'/share/': m.share_title,
		'/courses/sharing-your-faith/': m.season_page_course
	};
</script>

{#if season}
	{@const links = SEASON_LINKS[season]}
	<section class="season wrap" aria-labelledby="season-h">
		<p class="eyebrow">{m.season_eyebrow()}</p>
		<h2 id="season-h">{words[season][0]()}</h2>
		<p class="season-text">{words[season][1]()}</p>
		<ul class="flex flex-wrap gap-2 pill-row">
			{#each links.questions.filter((s) => questions[s]) as slug (slug)}
				<li><a class="pill" href={localizeHref(`/questions/${slug}/`)}>{questions[slug]}</a></li>
			{/each}
			{#each seasonPages(season, getLocale()) as href (href)}
				<li><a class="pill" href={localizeHref(href)}>{pageNames[href]?.() ?? href}</a></li>
			{/each}
		</ul>
	</section>
{/if}

<style>
	.season {
		margin-top: 2rem;
		padding: 1.5rem 1.75rem;
		background: var(--accent-soft);
		border: 1px solid var(--accent-soft-border);
		border-radius: var(--radius-card);
	}
	.season h2 {
		margin: 0.25rem 0 0.5rem;
		font-family: var(--font-display);
		font-size: var(--text-h2);
		font-weight: 600;
	}
	@media (max-width: 767.98px) {
		.season {
			padding: 1.1rem 1.25rem;
		}
	}
	.season-text {
		max-width: 46rem;
		margin-bottom: 1rem;
		font-family: var(--font-serif);
		font-size: 1.1rem;
		line-height: 1.6;
	}
</style>
