<script lang="ts">
	import { page } from '$app/state';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { resourcePath } from '$lib/share';
	import { hubText, pageNames } from '../hubText';

	let { data } = $props();
	const text = $derived(hubText[data.hub.key]);
</script>

<Seo title={text.title()} description={text.intro()} />

<div class="mx-auto max-w-3xl">
	<PageHead eyebrow={m.hubs_eyebrow()} title={text.title()} dek={text.intro()} />

	{#if data.questions.length}
		<section class="block" aria-labelledby="hub-q">
			<h2 id="hub-q" class="hub-h">{text.questions()}</h2>
			<ul class="cards">
				{#each data.questions as q (q.slug)}
					<li>
						<a class="card" href={localizeHref(`/questions/${q.slug}/`)}>
							<span class="card-title">{q.title}</span>
							<span class="card-summary">{q.summary}</span>
						</a>
					</li>
				{/each}
			</ul>
		</section>
	{/if}

	{#if data.resources.length || data.courses.length || data.plans.length}
		<section class="block" aria-labelledby="hub-r">
			<h2 id="hub-r" class="hub-h">{m.hubs_resources()}</h2>
			<ul class="cards">
				{#each data.courses as c (c.slug)}
					<li>
						<a class="card" href={localizeHref(`/courses/${c.slug}/`)}>
							<span class="card-kind">{m.nav_courses()}</span>
							<span class="card-title">{c.title}</span>
							<span class="card-summary">{c.summary}</span>
						</a>
					</li>
				{/each}
				{#each data.resources as r (r.slug)}
					<li>
						<a class="card" href={localizeHref(resourcePath(r))}>
							<span class="card-kind">{m.nav_share()}</span>
							<span class="card-title">{r.title}</span>
							<span class="card-summary">{r.summary}</span>
						</a>
					</li>
				{/each}
				{#each data.plans as p (p.slug)}
					<li>
						<a class="card" href={localizeHref(`/plans/${p.slug}/`)}>
							<span class="card-kind">{m.nav_plans()}</span>
							<span class="card-title">{p.title}</span>
							<span class="card-summary">{p.summary}</span>
						</a>
					</li>
				{/each}
			</ul>
		</section>
	{/if}

	{#if data.testimonies.length}
		<section class="block" aria-labelledby="hub-t">
			<h2 id="hub-t" class="hub-h">{m.hubs_stories()}</h2>
			<ul class="cards">
				{#each data.testimonies as t (t.slug)}
					<li>
						<a class="card" href={localizeHref(`/testimonies/${t.slug}/`)}>
							<span class="card-title">{t.title}</span>
							<span class="card-summary">{t.summary}</span>
						</a>
					</li>
				{/each}
			</ul>
		</section>
	{/if}

	{#if data.hub.pages.length}
		<section class="block" aria-labelledby="hub-p">
			<h2 id="hub-p" class="hub-h">{m.hubs_more()}</h2>
			<ul class="flex flex-wrap gap-2">
				{#each data.hub.pages as href (href)}
					<li><a class="pill" href={localizeHref(href)}>{pageNames[href]?.() ?? href}</a></li>
				{/each}
			</ul>
		</section>
	{/if}

	<ShareBar url={SITE_URL + page.url.pathname} title={text.title()} heading={m.share_page_heading()} message={m.share_page_message()} />
</div>

<style>
	.hub-h {
		margin-bottom: 1rem;
		font-family: var(--font-display);
		font-size: var(--text-h2);
		font-weight: 600;
	}
	.block {
		margin-top: 2.5rem;
	}
</style>
