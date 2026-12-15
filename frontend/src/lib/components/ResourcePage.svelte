<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { marked } from 'marked';
	import ShareTools from '$lib/components/ShareTools.svelte';
	import SendToFriend from '$lib/components/SendToFriend.svelte';
	import SaveButton from '$lib/components/SaveButton.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Resource } from '$lib/share';

	let { resource }: { resource: Resource } = $props();

	// Written by the site's editors (or loaded from the repository's seed files), so trusted.
	const md = (text: string) => marked.parse(text, { async: false }) as string;
</script>

<Seo title={resource.title} description={resource.summary} />

<article class="resource mx-auto max-w-2xl">
	<header class="page-head">
		<p class="eyebrow no-print"><a href={localizeHref('/share/')}>{m.share_title()}</a></p>
		<h1>{resource.title}</h1>
		{#if resource.summary}<p class="dek">{resource.summary}</p>{/if}
		<ShareTools {resource} />
		<p class="no-print mt-3"><SaveButton title={resource.title} /></p>
		<SendToFriend title={resource.title} />
	</header>

	{#if resource.intro}<div class="reading">{@html md(resource.intro)}</div>{/if}

	<ol class="sections">
		{#each resource.sections as section, i (i)}
			<li class="section">
				<h2><span class="num">{i + 1}</span> {section.heading}</h2>
				{#each section.passages as passage (passage.ref)}
					<blockquote class="passage">
						{#each passage.verses as v (v.verse)}{#if passage.verses.length > 1}<sup>{v.verse}</sup>{/if}{v.text}{' '}{/each}
						<cite>{formatRef(passage.ref, getLocale())}</cite>
					</blockquote>
				{/each}
				<div class="reading">{@html md(section.body)}</div>
			</li>
		{/each}
	</ol>

	{#if resource.closing}<div class="panel reading closing">{@html md(resource.closing)}</div>{/if}

	<p class="credit">{m.share_scripture_credit()}</p>
	<p class="tract-url">{m.site_name()} · evangelia.life</p>
</article>

<style>
	.sections {
		margin-top: 2rem;
		list-style: none;
		padding: 0;
	}
	.section {
		margin-bottom: 2.25rem;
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
		margin-right: 0.35rem;
		border-radius: 999px;
		background: var(--color-accent);
		color: var(--color-accent-contrast);
		font-family: var(--font-sans);
		font-size: 0.95rem;
		vertical-align: 0.15em;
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
	}
	@page tract {
		size: landscape;
		margin: 10mm;
	}
</style>
