<script lang="ts">
	import HelpNow from '$lib/components/HelpNow.svelte';
	import { showsHelp } from '$lib/crisis';
	import Seo from '$lib/components/Seo.svelte';
	import { renderMarkdown } from '$lib/markdown';
	import ShareTools from '$lib/components/ShareTools.svelte';
	import SendToFriend from '$lib/components/SendToFriend.svelte';
	import ActionBar from '$lib/components/ActionBar.svelte';
	import ShowAFriend from '$lib/components/ShowAFriend.svelte';
	import GospelDiagram, { hasDiagram } from '$lib/components/art/GospelDiagram.svelte';
	import { page } from '$app/state';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';
	import { articleLd, breadcrumbLd, graphLd } from '$lib/seo';
	import { resourcePath } from '$lib/share';
	import type { Resource } from '$lib/share';

	let { resource }: { resource: Resource } = $props();

	let friend = $state<ShowAFriend>();
	const friendMode = $derived(resource.kind === 'presentation' && resource.sections.length > 1);
	// A "Bible verses about…" page is a set of themes, not steps to walk through.
	const verses = $derived(resource.kind === 'verses');
	const stepped = $derived(!verses && resource.sections.length > 2);

	// The step in view, marked in the step links.
	let current = $state(1);
	$effect(() => {
		const sections = [...document.querySelectorAll<HTMLElement>('.resource .section')];
		const seen = new IntersectionObserver(
			(entries) => {
				for (const e of entries) if (e.isIntersecting) current = sections.indexOf(e.target as HTMLElement) + 1;
			},
			{ rootMargin: '-35% 0px -55% 0px' }
		);
		sections.forEach((el) => seen.observe(el));
		return () => seen.disconnect();
	});

	// Written by the site's editors (or loaded from the repository's seed files), so trusted.
	const md = (text: string) => renderMarkdown(text, getLocale(), localizeHref);
</script>

<Seo
	title={resource.title}
	description={resource.summary}
	type="article"
	jsonLd={graphLd(
		articleLd({
			url: SITE_URL + page.url.pathname,
			siteUrl: SITE_URL,
			title: resource.title,
			summary: resource.summary,
			language: resource.language,
			published: null,
			updated: resource.updated_at,
			citation: [
				...new Set(resource.sections.flatMap((s) => s.passages.map((p) => owbUrl(p.ref, resource.language))))
			]
		}),
		breadcrumbLd(SITE_URL, getLocale(), m.nav_home(), [
			verses ? { name: m.verses_title(), path: '/verses/' } : { name: m.share_title(), path: '/share/' },
			{ name: resource.title, path: resourcePath(resource) }
		])
	)}
/>

<article class="resource mx-auto max-w-2xl">
	<header class="page-head">
		<p class="eyebrow no-print">
			{#if verses}<a href={localizeHref('/verses/')}>{m.verses_title()}</a>{:else}<a href={localizeHref('/share/')}>{m.share_title()}</a>{/if}
		</p>
		<h1>{resource.title}</h1>
		{#if resource.summary}<p class="dek">{resource.summary}</p>{/if}
		<ShareTools {resource} />
		{#if friendMode}
			<p class="no-print mt-3">
				<button type="button" class="button ghost friend-open" onclick={() => friend?.open()}>{m.friend_mode_open()}</button>
			</p>
		{/if}
	</header>
	{#if showsHelp('resources', resource.slug)}<HelpNow />{/if}
	{#if friendMode}<ShowAFriend {resource} bind:this={friend} />{/if}

	{#if stepped}
		<nav class="steps no-print" aria-label={m.steps_title()}>
			<ol>
				{#each resource.sections as section, i (i)}
					<li>
						<a
							href="#step-{i + 1}"
							title={section.heading}
							aria-label={m.step_of({ n: i + 1, total: resource.sections.length })}
							aria-current={current === i + 1 ? 'step' : undefined}>{i + 1}</a
						>
					</li>
				{/each}
			</ol>
		</nav>
	{/if}

	{#if resource.intro}<div class="reading">{@html md(resource.intro)}</div>{/if}

	<ol class="sections">
		{#each resource.sections as section, i (i)}
			<li class="section" id="step-{i + 1}">
				<h2>
					{#if !verses}
						<span class="num" aria-hidden="true">{i + 1}</span>
						<span class="sr-only">{m.step_of({ n: i + 1, total: resource.sections.length })}:</span>
					{/if}
					{section.heading}
				</h2>
				{#if hasDiagram(resource.slug)}
					<GospelDiagram slug={resource.slug} step={i} label={section.heading} />
				{/if}
				{#each section.passages as passage (passage.ref)}
					<blockquote class="passage">
						{#each passage.verses as v (v.verse)}{#if passage.verses.length > 1}<sup>{v.verse}</sup>{/if}{v.text}{' '}{/each}
						<cite>{formatRef(passage.ref, getLocale())}</cite>
					</blockquote>
				{/each}
				<div class="reading">{@html md(section.body)}</div>
				{#if stepped && i + 1 < resource.sections.length}
					<a class="step-next no-print" href="#step-{i + 2}">
						{m.step_next({ title: resource.sections[i + 1].heading })} ↓
					</a>
				{/if}
			</li>
		{/each}
	</ol>

	{#if resource.closing}<div class="panel reading closing">{@html md(resource.closing)}</div>{/if}

	<SendToFriend title={resource.title} />

	<p class="credit">{m.share_scripture_credit()}</p>
	<p class="tract-url">{m.site_name()} · evangelia.life</p>
	<ActionBar url={SITE_URL + page.url.pathname} title={resource.title} message={resource.share_text} />
</article>

<style>
	.sections {
		margin-top: 2rem;
		list-style: none;
		padding: 0;
	}
	.section {
		margin-bottom: 2.25rem;
		scroll-margin-top: calc(var(--header-h) + 72px);
	}
	/* The steps as numbered jump links, kept in view on a phone. */
	.steps {
		position: sticky;
		top: var(--header-h);
		z-index: 5;
		margin: 1.25rem -20px 0;
		padding: 10px 20px;
		background: var(--color-bg);
	}
	.steps ol {
		display: flex;
		gap: 8px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.steps a {
		display: grid;
		place-items: center;
		width: 36px;
		height: 36px;
		border: 1px solid var(--color-line-strong);
		border-radius: 999px;
		color: var(--color-text);
		font-weight: 600;
		text-decoration: none;
	}
	.steps a[aria-current] {
		border-color: var(--color-accent);
		background: var(--color-accent);
		color: var(--color-accent-contrast);
	}
	.steps a:hover {
		border-color: var(--color-accent);
		color: var(--color-accent);
	}
	@media (max-width: 767.98px) {
		.steps {
			top: 52px;
		}
	}
	.step-next {
		display: inline-block;
		margin-top: 0.75rem;
		font-weight: 600;
		text-decoration: none;
	}
	.section h2 {
		margin-bottom: 0.75rem;
		font-family: var(--font-display);
		font-size: var(--text-h3);
		font-weight: 600;
	}
	.num {
		display: inline-grid;
		place-items: center;
		width: 1.8rem;
		height: 1.8rem;
		margin-inline-end: 0.35rem;
		border-radius: 999px;
		background: var(--color-accent);
		color: var(--color-accent-contrast);
		font-family: var(--font-sans);
		font-size: 0.95rem;
		vertical-align: 0.15em;
	}
	/* Each stop's key verse stands out as a card. */
	.section .passage {
		padding: 16px 18px;
		border: 1px solid var(--color-line);
		border-inline-start: 3px solid var(--color-accent);
		border-radius: var(--radius-sm);
		background: var(--color-surface);
		font-size: 1.15rem;
	}
	.closing {
		margin-top: 1rem;
		background: var(--color-accent-soft);
		border-color: var(--color-accent-soft-border);
	}
	.credit {
		margin-top: 2rem;
		font-size: 0.8rem;
		color: var(--color-muted);
	}
	.tract-url {
		display: none;
	}

	/* Printed as a tract: landscape pages in two columns, to fold in half. */
	@media print {
		:global(html.tract) {
			font-size: 9.5pt;
		}
		:global(html.tract main) {
			page: tract;
			padding: 0 !important;
			max-width: none !important;
		}
		:global(html.tract) .resource {
			max-width: none;
			column-count: 2;
			column-gap: 14mm;
		}
		:global(html.tract) .section {
			break-inside: avoid;
			margin-bottom: 0.9rem;
		}
		:global(html.tract) .tract-url {
			display: block;
			font-weight: 600;
		}
		.closing {
			background: none;
		}
		.section .passage {
			padding: 0 0 0 10px;
			border-width: 0 0 0 2px;
			background: none;
		}
	}
	@page tract {
		size: landscape;
		margin: 10mm;
	}
</style>
