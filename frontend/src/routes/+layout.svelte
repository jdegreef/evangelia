<script lang="ts">
	import '../app.css';
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { auth, restore, signInUrl, signOut } from '$lib/auth.svelte';
	import NewsletterSignup from '$lib/components/NewsletterSignup.svelte';
	import { CF_ANALYTICS_TOKEN, SITE_URL } from '$lib/config';
	import { alternates, analyticsTag } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { deLocalizeHref, getLocale, localizeHref, locales } from '$lib/paraglide/runtime';

	let { children } = $props();
	onMount(restore);

	const nav = [
		['/questions/', m.nav_questions],
		['/stories/', m.nav_stories],
		['/articles/', m.nav_articles],
		['/guides/', m.nav_guides],
		['/library/', m.nav_library],
		['/about/', m.nav_about],
		['/search/', m.nav_search]
	] as const;
	const names: Record<string, string> = { en: 'English', es: 'Español' };
	const here = $derived(deLocalizeHref(page.url.pathname));
	// A page that exists only in some languages (an article, a story, a topic)
	// lists them; in any other language the switcher goes to the section's index.
	const languages = $derived((page.data as { languages?: string[] }).languages);
	const switchTo = (locale: string) =>
		!languages || languages.includes(locale) ? here : here.replace(/[^/]+\/$/, '');
	const ogLocales: Record<string, string> = { en: 'en_US', es: 'es_LA' };
</script>

<svelte:head>
	<link rel="canonical" href={SITE_URL + page.url.pathname} />
	{#each alternates(SITE_URL, here, languages ?? locales) as link (link.hreflang)}
		<link rel="alternate" hreflang={link.hreflang} href={link.href} />
	{/each}
	<meta property="og:site_name" content={m.site_name()} />
	<meta property="og:url" content={SITE_URL + page.url.pathname} />
	<meta property="og:locale" content={ogLocales[getLocale()] ?? getLocale()} />
	<meta property="og:image" content={`${SITE_URL}/og.png`} />
	<meta property="og:image:width" content="1200" />
	<meta property="og:image:height" content="630" />
	<meta name="twitter:card" content="summary_large_image" />
	{#if CF_ANALYTICS_TOKEN}
		<!-- Cloudflare Web Analytics: no cookies, no personal data (docs/analytics.md). -->
		{@html analyticsTag(CF_ANALYTICS_TOKEN)}
	{/if}
</svelte:head>

<header class="border-b border-ink/10 bg-white">
	<div class="mx-auto flex max-w-5xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-4">
		<a href={localizeHref('/')} class="font-serif text-2xl font-semibold text-accent">{m.site_name()}</a>
		<nav class="flex flex-wrap gap-4 text-sm">
			{#each nav as [href, label] (href)}<a href={localizeHref(href)}>{label()}</a>{/each}
		</nav>
		<div class="ml-auto flex items-center gap-4 text-sm">
			<nav aria-label={m.language_label()} class="flex gap-2">
				{#each locales as locale (locale)}
					<a
						href={localizeHref(switchTo(locale), { locale })}
						hreflang={locale}
						data-sveltekit-reload
						class:font-semibold={locale === getLocale()}>{names[locale] ?? locale}</a
					>
				{/each}
			</nav>
			{#if auth.user}
				<button onclick={signOut}>{m.nav_sign_out()}</button>
			{:else}
				<a href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
			{/if}
		</div>
	</div>
</header>

<main class="mx-auto max-w-5xl px-4 py-10">
	{@render children()}
</main>

<footer class="border-t border-ink/10 py-8 text-center text-sm text-ink/60">
	{#if !here.startsWith('/newsletter/')}<NewsletterSignup compact />{/if}
	<p class="mt-8">{m.site_tagline()}</p>
	<p class="mt-1">{m.scripture_credit()}</p>
</footer>
