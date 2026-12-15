<script lang="ts">
	import { marked } from 'marked';
	import ShareTools from '$lib/components/ShareTools.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Resource } from '$lib/share';

	let { resource }: { resource: Resource } = $props();

	// Written by the site's editors (or loaded from the repository's seed files), so trusted.
	const md = (text: string) => marked.parse(text, { async: false }) as string;
</script>

<svelte:head>
	<title>{resource.title} · {m.site_name()}</title>
	{#if resource.summary}
		<meta name="description" content={resource.summary} />
		<meta property="og:title" content={resource.title} />
		<meta property="og:description" content={resource.summary} />
	{/if}
</svelte:head>

<article class="resource mx-auto max-w-2xl">
	<p class="eyebrow no-print"><a href={localizeHref('/share/')}>{m.share_title()}</a></p>
	<h1 class="title">{resource.title}</h1>
	{#if resource.summary}<p class="summary">{resource.summary}</p>{/if}

	<ShareTools {resource} />

	{#if resource.intro}<div class="prose-body intro">{@html md(resource.intro)}</div>{/if}

	<ol class="sections">
		{#each resource.sections as section, i (i)}
			<li class="section">
				<h2><span class="num">{i + 1}</span> {section.heading}</h2>
				{#each section.passages as passage (passage.ref)}
					<blockquote class="verse">
						{#each passage.verses as v (v.verse)}{#if passage.verses.length > 1}<sup>{v.verse}</sup>&nbsp;{/if}{v.text}
						{/each}
						<cite>{formatRef(passage.ref, getLocale())}</cite>
					</blockquote>
				{/each}
				<div class="prose-body">{@html md(section.body)}</div>
			</li>
		{/each}
	</ol>

	{#if resource.closing}<div class="prose-body closing">{@html md(resource.closing)}</div>{/if}

	<p class="credit">{m.share_scripture_credit()}</p>
	<p class="tract-url">{m.site_name()} · evangelia.life</p>
</article>

<style>
	.eyebrow {
		font-size: 0.8rem;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--color-gold, var(--color-accent));
	}
	.title {
		margin-top: 0.25rem;
		font-family: var(--font-display, var(--font-serif));
		font-size: 2.25rem;
		font-weight: 600;
		line-height: 1.15;
	}
	.summary {
		margin-top: 0.75rem;
		font-size: 1.15rem;
		color: var(--color-muted, rgb(31 36 48 / 0.75));
	}
	.intro {
		margin-top: 2rem;
		font-family: var(--font-serif);
		font-size: 1.1rem;
	}
	.sections {
		margin-top: 2rem;
		list-style: none;
		padding: 0;
	}
	.section {
		margin-bottom: 2rem;
	}
	.section h2 {
		font-family: var(--font-display, var(--font-serif));
		font-size: 1.4rem;
		font-weight: 600;
		margin-bottom: 0.75rem;
	}
	.num {
		display: inline-grid;
		place-items: center;
		width: 1.8rem;
		height: 1.8rem;
		margin-right: 0.35rem;
		border-radius: 999px;
		background: var(--color-accent);
		color: var(--color-accent-contrast, #fff);
		font-size: 0.95rem;
		vertical-align: 0.15em;
	}
	.verse {
		margin: 0 0 0.75rem;
		padding: 0.75rem 1rem;
		border-left: 3px solid var(--color-accent);
		background: var(--color-surface, #fff);
		border-radius: 0 9px 9px 0;
		font-family: var(--font-serif);
		font-size: 1.05rem;
		line-height: 1.6;
	}
	.verse sup {
		color: var(--color-muted, rgb(31 36 48 / 0.5));
	}
	.verse cite {
		display: block;
		margin-top: 0.25rem;
		font-style: normal;
		font-size: 0.85rem;
		color: var(--color-muted, rgb(31 36 48 / 0.6));
	}
	.section .prose-body {
		font-family: var(--font-serif);
		font-size: 1.1rem;
	}
	.closing {
		margin-top: 1rem;
		padding: 1.25rem 1.5rem;
		border-radius: 12px;
		background: var(--color-accent-soft, rgb(154 59 38 / 0.07));
		font-family: var(--font-serif);
		font-size: 1.1rem;
	}
	.credit {
		margin-top: 2rem;
		font-size: 0.8rem;
		color: var(--color-muted, rgb(31 36 48 / 0.6));
	}
	.tract-url {
		display: none;
	}

	/* Printed as a tract: one landscape sheet, two columns, folded in half. */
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
		:global(html.tract) .title {
			font-size: 1.7rem;
		}
		:global(html.tract) .section {
			break-inside: avoid;
			margin-bottom: 0.9rem;
		}
		:global(html.tract) .verse {
			padding: 0.3rem 0.6rem;
			font-size: 0.95rem;
		}
		:global(html.tract) .intro,
		:global(html.tract) .section .prose-body,
		:global(html.tract) .closing {
			font-size: 0.95rem;
		}
		:global(html.tract) .tract-url {
			display: block;
			font-weight: 600;
		}
		.verse,
		.closing {
			background: none;
		}
	}
	@page tract {
		size: landscape;
		margin: 10mm;
	}
</style>
