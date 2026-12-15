<script lang="ts">
	import EntryList from '$lib/components/EntryList.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();

	const blocks = $derived([
		['stories', m.home_latest_stories, data.stories],
		['articles', m.home_latest_articles, data.articles],
		['guides', m.home_guides, data.guides]
	] as const);
</script>

<svelte:head>
	<title>{m.site_name()}: {m.site_tagline()}</title>
	<meta name="description" content={m.site_tagline()} />
</svelte:head>

<section class="hero">
	<p class="eyebrow">{m.home_eyebrow()}</p>
	<h1>{m.site_tagline()}</h1>
	<p class="hero-sub">{m.home_sub()}</p>
	<div class="actions">
		<a class="button" href={localizeHref('/questions/')}>{m.home_cta_questions()}</a>
		<a class="button ghost" href={localizeHref('/stories/')}>{m.home_cta_stories()}</a>
	</div>
	{#if data.topics.length}
		<div class="hero-try">
			<span id="start-here">{m.home_start_here()}:</span>
			<ul aria-labelledby="start-here">
				{#each data.topics as topic (topic.slug)}
					<li><a class="pill" href={localizeHref(`/questions/${topic.slug}/`)}>{topic.question || topic.name}</a></li>
				{/each}
			</ul>
		</div>
	{/if}
</section>

{#each blocks as [kind, title, entries] (kind)}
	<section class="block" aria-labelledby="home-{kind}">
		<div class="block-head">
			<h2 id="home-{kind}">{title()}</h2>
			<a class="more" href={localizeHref(`/${kind}/`)}>{m.see_all()} →</a>
		</div>
		<EntryList {kind} {entries} />
	</section>
{/each}
