<script lang="ts">
	// A page's title, description, social card text and structured data. The
	// layout adds what every page shares: canonical URL, hreflang alternates,
	// the default card image and the site name.
	import { m } from '$lib/paraglide/messages';
	import { jsonLdTag } from '$lib/seo';

	let {
		title,
		description = '',
		type = 'website',
		jsonLd,
		noindex = false
	}: {
		/** The page's own title; " · Evangelia" is added. */
		title?: string;
		description?: string;
		type?: 'website' | 'article';
		jsonLd?: unknown;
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
	{#if jsonLd}{@html jsonLdTag(jsonLd)}{/if}
</svelte:head>
