<script lang="ts">
	// A page's title, description, social card text and structured data. The
	// layout adds what every page shares: canonical URL, hreflang alternates,
	// the default card image and the site name.
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { jsonLdTag } from '$lib/seo';

	let {
		title,
		description = '',
		type = 'website',
		jsonLd,
		image = '',
		noindex = false
	}: {
		/** The page's own title; " · Evangelia" is added. */
		title?: string;
		description?: string;
		type?: 'website' | 'article';
		jsonLd?: unknown;
		/** The social card picture; the site's own card (static/og.png) when empty. */
		image?: string;
		noindex?: boolean;
	} = $props();

	const full = $derived(title ? `${title} · ${m.site_name()}` : `${m.site_name()}: ${m.site_tagline()}`);
</script>

<svelte:head>
	<title>{full}</title>
	{#if description}<meta name="description" content={description} />{/if}
	{#if noindex}<meta name="robots" content="noindex" />{/if}
	<meta property="og:type" content={type} />
	<meta property="og:title" content={title ?? m.site_name()} />
	<meta property="og:description" content={description || m.site_tagline()} />
	<meta property="og:image" content={image || `${SITE_URL}/og.png`} />
	{#if !image}
		<meta property="og:image:width" content="1200" />
		<meta property="og:image:height" content="630" />
	{/if}
	<meta name="twitter:card" content="summary_large_image" />
	{#if jsonLd}{@html jsonLdTag(jsonLd)}{/if}
</svelte:head>
