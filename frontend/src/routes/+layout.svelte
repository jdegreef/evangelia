<script lang="ts">
	import '../app.css';
	import { onMount, tick } from 'svelte';
	import { page } from '$app/state';
	import { afterNavigate, beforeNavigate } from '$app/navigation';
	import { install } from '$lib/offline.svelte';
	import { askEnabled } from '$lib/ask';
	import Mark from '$lib/components/Mark.svelte';
	import { auth, restore, signInUrl, signOut } from '$lib/auth.svelte';
	import NewsletterSignup from '$lib/components/NewsletterSignup.svelte';
	import VerseArt from '$lib/components/VerseArt.svelte';
	import { watchReveals } from '$lib/reveal';
	import SearchDialog from '$lib/components/SearchDialog.svelte';
	import VersePreview from '$lib/components/VersePreview.svelte';
	import FeedbackLink from '$lib/components/FeedbackLink.svelte';
	import AppearanceMenu from '$lib/components/AppearanceMenu.svelte';
	import { initAppearance } from '$lib/appearance.svelte';
	import { isSearchShortcut, openSearch, searchUi } from '$lib/searchUi.svelte';
	import { CF_ANALYTICS_TOKEN, LOGIA_URL, OCHORUS_URL, OWB_SITE_URL, SITE_URL } from '$lib/config';
	import { alternates, analyticsTag } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { deLocalizeHref, getLocale, localizeHref, locales } from '$lib/paraglide/runtime';

	let { children, data } = $props();
	// Ask Evangelia is listed only once the API says it is on (docs/ask.md).
	let askOn = $state(false);
	onMount(() => {
		initAppearance();
		restore();
		askEnabled().then((on) => (askOn = on));
		// The app installs and keeps pages for offline (src/service-worker.ts).
		const keep = (e: Event) => {
			e.preventDefault();
			install.prompt = e as typeof install.prompt;
		};
		window.addEventListener('beforeinstallprompt', keep);
		window.addEventListener('appinstalled', () => (install.prompt = null));
		return () => window.removeEventListener('beforeinstallprompt', keep);
	});
	// Gentle motion for what each page shows (reveal.ts; off for reduced motion).
	afterNavigate(() => watchReveals());
	// Offline, a page's data can't come from the API, so a link loads the
	// saved page whole from the service worker instead.
	beforeNavigate((nav) => {
		if (nav.type === 'link' && nav.to && !navigator.onLine && nav.to.url.origin === location.origin) {
			nav.cancel();
			location.href = nav.to.url.href;
		}
	});
	async function installApp() {
		const prompt = install.prompt;
		if (!prompt) return;
		await prompt.prompt();
		install.prompt = null;
	}

	const nav = [
		['/testimonies/', m.nav_testimonies],
		['/questions/', m.nav_questions],
		['/share/', m.nav_share],
		['/articles/', m.nav_articles],
		['/guides/', m.nav_guides],
		['/courses/', m.nav_courses],
		['/plans/', m.nav_plans],
		['/presentations/', m.nav_presentations],
		['/library/', m.nav_library],
		['/about/', m.nav_about]
	] as const;
	const names: Record<string, string> = { en: 'English', es: 'Español', pt: 'Português' };
	const here = $derived(deLocalizeHref(page.url.pathname));
	const embedded = $derived(here.startsWith('/embed/'));
	const current = (href: string) => (here.startsWith(href) ? 'page' : undefined);
	// A page that exists only in some languages (an article, a story, a topic)
	// lists them; in any other language the switcher goes to the section's index.
	const languages = $derived((page.data as { languages?: string[] }).languages);
	const switchTo = (locale: string) =>
		!languages || languages.includes(locale) ? here : here.replace(/[^/]+\/$/, '');
	// The header's language button goes to the next language in turn, as a
	// phone's header has room for one button; the footer lists them all.
	const other = $derived(locales[(locales.indexOf(getLocale()) + 1) % locales.length]);

	let menuOpen = $state(false);
	afterNavigate(() => (menuOpen = false));

	// Fold the sections into the menu whenever they do not fit on one line.
	let bar = $state<HTMLElement>();
	let compact = $state(false);
	async function fit() {
		if (!bar || window.innerWidth < 1240) return void (compact = false);
		compact = false;
		await tick();
		compact = bar.scrollWidth > bar.clientWidth + 1;
	}
	// The page's width without a scrollbar, for full-bleed sections (app.css --page-w).
	const measure = () =>
		document.documentElement.style.setProperty('--page-w', `${document.documentElement.clientWidth}px`);
	onMount(() => {
		measure();
		window.addEventListener('resize', measure);
		fit();
		const watch = new ResizeObserver(() => fit());
		if (bar) watch.observe(bar);
		return () => {
			watch.disconnect();
			window.removeEventListener('resize', measure);
		};
	});
	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
	const ogLocales: Record<string, string> = { en: 'en_US', es: 'es_LA', pt: 'pt_BR' };

	function onKeydown(event: KeyboardEvent) {
		if (!searchUi.open && isSearchShortcut(event)) {
			event.preventDefault();
			openSearch();
		}
	}
</script>

<svelte:window onkeydown={onKeydown} />

<svelte:head>
	<link rel="canonical" href={SITE_URL + page.url.pathname} />
	{#each alternates(SITE_URL, here, languages ?? locales) as link (link.hreflang)}
		<link rel="alternate" hreflang={link.hreflang} href={link.href} />
	{/each}
	<meta property="og:site_name" content={m.site_name()} />
	<meta property="og:url" content={SITE_URL + page.url.pathname} />
	<meta property="og:locale" content={ogLocales[getLocale()] ?? getLocale()} />
	{#if CF_ANALYTICS_TOKEN}
		<!-- Cloudflare Web Analytics: no cookies, no personal data (docs/analytics.md). -->
		{@html analyticsTag(CF_ANALYTICS_TOKEN)}
	{/if}
</svelte:head>

{#if embedded}
	<!-- The church widget's frame ($lib/embed): the card alone. -->
	{@render children()}
{:else}
<header class="site" class:compact>
	<div class="wrap bar" bind:this={bar}>
		<a class="brand" href={localizeHref('/')} aria-current={here === '/' ? 'page' : undefined}>
			<Mark /><span class="brand-name">{m.site_name()}</span>
		</a>
		<nav class="primary" class:open={menuOpen} id="site-nav" aria-label={m.nav_main()}>
			<ul class="nav-list">
				{#each nav as [href, label] (href)}
					<li><a class="nav-link" href={localizeHref(href)} aria-current={current(href)}>{label()}</a></li>
				{/each}
				<li class="menu-only">
					{#if auth.user}
						<button class="nav-link w-full" onclick={signOut}>{m.nav_sign_out()}</button>
					{:else}
						<a class="nav-link" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
					{/if}
				</li>
			</ul>
		</nav>
		<div class="tools">
			<button
				type="button"
				class="tool-btn search-btn"
				aria-haspopup="dialog"
				aria-keyshortcuts="Control+K Meta+K /"
				aria-label={m.nav_search()}
				title={`${m.nav_search()} (Ctrl K)`}
				onclick={() => openSearch()}
				><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"
					><circle cx="11" cy="11" r="6.5" /><path d="M16 16l4.5 4.5" /></svg
				></button
			>
			<AppearanceMenu />
			<a
				class="tool-btn"
				href={localizeHref(switchTo(other), { locale: other })}
				hreflang={other}
				lang={other}
				data-sveltekit-reload
				aria-label={names[other] ?? other}
				title={names[other] ?? other}><span class="lang-code">{other.toUpperCase()}</span></a
			>
			{#if auth.user}
				<button class="tool-btn signin" onclick={signOut}>{m.nav_sign_out()}</button>
			{:else}
				<a class="tool-btn signin" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
			{/if}
			<button
				class="tool-btn menu-btn"
				aria-expanded={menuOpen}
				aria-controls="site-nav"
				aria-label={m.nav_menu()}
				onclick={() => (menuOpen = !menuOpen)}
			>
				<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
					{#if menuOpen}<path d="M6 6l12 12M18 6L6 18" />{:else}<path d="M4 7h16M4 12h16M4 17h16" />{/if}
				</svg>
			</button>
		</div>
	</div>
</header>

<main class="wrap">
	{@render children()}
	<FeedbackLink />
</main>

<footer class="site">
	<div class="wrap">
		{#if data.footerVerse}
			<section class="foot-verse" aria-label={m.footer_verse_heading()}>
				<VerseArt passage={data.footerVerse} compact />
			</section>
		{/if}
		{#if !here.startsWith('/newsletter/')}<div class="foot-signup"><NewsletterSignup compact /></div>{/if}
		<div class="foot-grid">
			<div class="foot-about">
				<a class="brand" href={localizeHref('/')}><Mark /><span class="brand-name">{m.site_name()}</span></a>
				<p>{m.site_tagline()}</p>
			</div>
			<nav aria-labelledby="foot-learn">
				<h2 id="foot-learn">{m.footer_learn()}</h2>
				<ul>
					{#each nav as [href, label] (href)}<li><a href={localizeHref(href)}>{label()}</a></li>{/each}
					<li><button type="button" class="foot-link" onclick={() => openSearch()}>{m.nav_search()}</button></li>
					{#if askOn}<li><a href={localizeHref('/ask/')}>{m.assistant_title()}</a></li>{/if}
					<li><a href={localizeHref('/newsletter/')}>{m.newsletter_title()}</a></li>
					<li><a href={localizeHref('/saved/')}>{m.saved_title()}</a></li>
					<li><a href={localizeHref('/churches/')}>{m.churches_title()}</a></li>
					<li><a href={localizeHref('/for/')}>{m.hubs_title()}</a></li>
					<li><a href={localizeHref('/settings/')}>{m.appearance_title()}</a></li>
					<li><a href={localizeHref('/style-guide/')}>{m.style_guide_title()}</a></li>
					{#if install.prompt}<li><button type="button" class="foot-link" onclick={installApp}>{m.install_app()}</button></li>{/if}
				</ul>
			</nav>
			<nav aria-labelledby="foot-family">
				<h2 id="foot-family">{m.footer_family()}</h2>
				<ul>
					<li><a href={OWB_SITE_URL}>Open Word Bible</a></li>
					<li><a href={LOGIA_URL}>Logia</a></li>
					<li><a href={ochorus}>Ochorus</a></li>
				</ul>
			</nav>
			<nav aria-labelledby="foot-lang">
				<h2 id="foot-lang">{m.footer_language()}</h2>
				<ul>
					{#each locales as locale (locale)}
						<li>
							<a
								href={localizeHref(switchTo(locale), { locale })}
								hreflang={locale}
								lang={locale}
								data-sveltekit-reload
								aria-current={locale === getLocale() ? 'true' : undefined}>{names[locale] ?? locale}</a
							>
						</li>
					{/each}
				</ul>
			</nav>
		</div>
		<div class="foot-base">
			<p>{m.scripture_credit()}</p>
			<p>© {new Date().getFullYear()} {m.site_name()}</p>
		</div>
	</div>
</footer>

<SearchDialog />
<VersePreview />
{/if}
