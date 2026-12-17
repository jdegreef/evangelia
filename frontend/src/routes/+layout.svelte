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
	import Icon from '$lib/components/Icon.svelte';
	import { groupSections, visibleSections, type Group } from '$lib/menu';
	import SearchDialog from '$lib/components/SearchDialog.svelte';
	import VersePreview from '$lib/components/VersePreview.svelte';
	import FeedbackLink from '$lib/components/FeedbackLink.svelte';
	import AppearanceMenu from '$lib/components/AppearanceMenu.svelte';
	import LanguageMenu from '$lib/components/LanguageMenu.svelte';
	import NavMenu from '$lib/components/NavMenu.svelte';
	import { appearance, initAppearance, setAppearance } from '$lib/appearance.svelte';
	import { resolveTheme } from '$lib/appearance';
	import { isSearchShortcut, openSearch, searchUi } from '$lib/searchUi.svelte';
	import { CF_ANALYTICS_TOKEN, LOGIA_URL, OCHORUS_URL, OWB_SITE_URL, SITE_URL } from '$lib/config';
	import { alternates, analyticsTag } from '$lib/seo';
	import { SCRIPT_FONTS } from '$lib/fontSheets';
	import { textDirection } from '$lib/languages';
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

	// The sections, grouped, less any that hold nothing yet in this language ($lib/menu).
	const words: Record<string, [() => string, () => string]> = {
		questions: [m.nav_questions, m.menu_text_questions],
		courses: [m.nav_courses, m.menu_text_courses],
		plans: [m.nav_plans, m.menu_text_plans],
		verses: [m.verses_title, m.menu_text_verses],
		articles: [m.nav_articles, m.menu_text_articles],
		guides: [m.nav_guides, m.menu_text_guides],
		presentations: [m.nav_presentations, m.menu_text_presentations],
		library: [m.nav_library, m.menu_text_library],
		share: [m.share_title, m.menu_text_share],
		testimonies: [m.nav_testimonies, m.menu_text_testimonies],
		wall: [m.wall_title, m.menu_text_wall],
		prayer: [m.prayer_title, m.menu_text_prayer],
		saved: [m.saved_title, m.menu_text_saved],
		newsletter: [m.newsletter_title, m.menu_text_newsletter],
		hubs: [m.hubs_title, m.menu_text_hubs],
		churches: [m.churches_title, m.menu_text_churches],
		about: [m.nav_about, m.menu_text_about]
	};
	const groupNames: Record<Group, () => string> = {
		learn: m.menu_group_learn,
		share: m.menu_group_share,
		yours: m.menu_group_yours,
		about: m.menu_group_about
	};
	const empty = $derived<string[]>(data.empty ?? []);
	// The wide header's five doors: Questions, Testimonies, Learn and Share
	// (each a panel of its sections) and About.
	const shown = $derived(visibleSections(empty));
	const has = (key: string) => shown.some((s) => s.key === key);
	const item = (s: (typeof shown)[number]) => ({ href: s.href, icon: s.icon, title: words[s.key][0](), line: words[s.key][1]() });
	const learnItems = $derived(shown.filter((s) => s.group === 'learn' && s.key !== 'questions').map(item));
	const shareItems = $derived(shown.filter((s) => s.group === 'share' && s.key !== 'testimonies').map(item));
	const groups = $derived(groupSections(empty));
	const here = $derived(deLocalizeHref(page.url.pathname));
	const embedded = $derived(here.startsWith('/embed/'));
	const current = (href: string) => (here.startsWith(href) ? 'page' : undefined);
	// A page that exists only in some languages (an article, a story, a topic)
	// lists them; in any other language the switcher goes to the section's index.
	const languages = $derived((page.data as { languages?: string[] }).languages);
	const switchTo = (locale: string) =>
		!languages || languages.includes(locale) ? here : here.replace(/[^/]+\/$/, '');
	let menuOpen = $state(false);
	let sheet = $state<HTMLDialogElement>();
	afterNavigate(() => (menuOpen = false));
	// The menu is a modal sheet: the page behind is inert and does not scroll,
	// Escape or a tap outside closes it.
	$effect(() => {
		if (!sheet) return;
		if (menuOpen && !sheet.open) sheet.showModal();
		else if (!menuOpen && sheet.open) sheet.close();
	});
	// Pages not prerendered start from the fallback page, which says English
	// and left to right: give <html> the page's own language and direction, so
	// the :lang() type rules and right-to-left layout apply.
	$effect(() => {
		const locale = getLocale();
		document.documentElement.lang = locale;
		document.documentElement.dir = textDirection(locale);
	});
	// Search and the menu never show at once.
	$effect(() => {
		if (searchUi.open) menuOpen = false;
	});
	function search() {
		menuOpen = false;
		openSearch();
	}
	// Tapping the tab you are already on goes back to the top, as phone apps do.
	function tabTap(event: MouseEvent, href: string) {
		if (here !== href) return;
		event.preventDefault();
		window.scrollTo({ top: 0, behavior: document.documentElement.dataset.motion === 'reduce' ? 'auto' : 'smooth' });
	}
	const testimoniesOn = $derived(!empty.includes('testimonies'));
	// The footer's quick light and dark; the full choice is under Aa.
	let deviceDark = $state(false);
	onMount(() => {
		const dark = window.matchMedia('(prefers-color-scheme: dark)');
		const set = () => (deviceDark = dark.matches);
		set();
		dark.addEventListener('change', set);
		return () => dark.removeEventListener('change', set);
	});
	const resolvedTheme = $derived(resolveTheme(appearance.theme, deviceDark));
	let copied = $state(false);
	async function copySite() {
		try {
			await navigator.clipboard.writeText(`${SITE_URL}/`);
			copied = true;
			setTimeout(() => (copied = false), 2000);
		} catch {
			/* no clipboard: the link is still in the address bar */
		}
	}
	// On a phone the footer's groups fold into rows you open one at a time;
	// a wider screen shows them all. Prerendered open, so they read without script.
	let footOpen = $state(true);
	onMount(() => {
		const phone = window.matchMedia('(max-width: 559.98px)');
		const set = () => (footOpen = !phone.matches);
		set();
		phone.addEventListener('change', set);
		return () => phone.removeEventListener('change', set);
	});

	// On a phone the header slims once the page scrolls, to give the reading room.
	// Reading down the page, the tab bar steps aside (a reading page's own
	// actions take its place, ActionBar.svelte); scrolling up brings it back.
	let scrolled = $state(false);
	let lastY = 0;
	function onScroll() {
		const y = window.scrollY;
		scrolled = y > 40;
		if (Math.abs(y - lastY) < 8) return;
		document.documentElement.dataset.scrolling = y > lastY && y > 120 ? 'down' : 'up';
		lastY = y;
	}
	afterNavigate(() => {
		lastY = 0;
		document.documentElement.dataset.scrolling = 'up';
	});

	// Fold the sections into the menu whenever they do not fit on one line.
	let bar = $state<HTMLElement>();
	let compact = $state(false);
	async function fit() {
		if (!bar || window.innerWidth < 960) return void (compact = false);
		compact = false;
		await tick();
		compact = bar.scrollWidth > bar.clientWidth + 1;
	}
	// The page's width without a scrollbar, for full-bleed sections (app.css --page-w).
	const measure = () =>
		document.documentElement.style.setProperty('--page-w', `${document.documentElement.clientWidth}px`);
	onMount(() => {
		measure();
		onScroll();
		window.addEventListener('resize', measure);
		window.addEventListener('scroll', onScroll, { passive: true });
		fit();
		const watch = new ResizeObserver(() => fit());
		if (bar) watch.observe(bar);
		return () => {
			watch.disconnect();
			window.removeEventListener('resize', measure);
			window.removeEventListener('scroll', onScroll);
		};
	});
	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
	const ogLocales: Record<string, string> = { en: 'en_US', es: 'es_LA', pt: 'pt_BR', fr: 'fr_FR', id: 'id_ID', sw: 'sw_KE', hi: 'hi_IN', zh: 'zh_CN', ar: 'ar_AR', fa: 'fa_IR', tl: 'tl_PH', ko: 'ko_KR', ru: 'ru_RU', ja: 'ja_JP' };

	function onKeydown(event: KeyboardEvent) {
		if (event.key === 'Escape' && menuOpen) {
			menuOpen = false;
			document.querySelector<HTMLElement>('.menu-btn')?.focus();
			return;
		}
		if (!searchUi.open && isSearchShortcut(event)) {
			event.preventDefault();
			openSearch();
		}
	}
</script>

<svelte:window onkeydown={onKeydown} />

<svelte:head>
	{#if SCRIPT_FONTS[getLocale()]}
		<link rel="stylesheet" href={SCRIPT_FONTS[getLocale()]} />
	{/if}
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
<a class="skip-link" href="#main">{m.skip_to_content()}</a>

<header class="site" class:compact class:scrolled>
	<div class="wrap bar" bind:this={bar}>
		<a class="brand" href={localizeHref('/')} aria-current={here === '/' ? 'page' : undefined}>
			<Mark /><span class="brand-name">{m.site_name()}</span>
		</a>
		<nav class="primary" aria-label={m.nav_main()}>
			<ul class="nav-list">
				<li><a class="nav-link" href={localizeHref('/questions/')} aria-current={current('/questions/')}>{m.nav_questions()}</a></li>
				{#if has('testimonies')}
					<li><a class="nav-link" href={localizeHref('/testimonies/')} aria-current={current('/testimonies/')}>{m.nav_testimonies()}</a></li>
				{/if}
				<li><NavMenu label={m.menu_group_learn()} items={learnItems} id="nav-learn" {current} /></li>
				<li><NavMenu label={m.nav_share()} items={shareItems} id="nav-share" {current} /></li>
				<li><a class="nav-link" href={localizeHref('/about/')} aria-current={current('/about/')}>{m.nav_about()}</a></li>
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
				onclick={search}><Icon name="search" size={20} /><span class="search-label">{m.menu_search()}</span><kbd class="search-key">/</kbd></button
			>
			<AppearanceMenu />
			<LanguageMenu path={switchTo} />
			{#if auth.user}
				<button class="tool-btn signin" onclick={signOut}>{m.nav_sign_out()}</button>
			{:else}
				<a class="tool-btn signin" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
			{/if}
			<button
				class="tool-btn menu-btn"
				aria-expanded={menuOpen}
				aria-controls="site-menu"
				aria-label={m.nav_menu()}
				onclick={() => (menuOpen = !menuOpen)}><Icon name="more" size={22} /></button
			>
		</div>
	</div>
</header>

<!-- The menu: the sections in groups, each with a line on what it holds. A
     sheet from the bottom on a phone, a panel under the header elsewhere. -->
<dialog
	class="menu-sheet"
	id="site-menu"
	aria-label={m.nav_menu()}
	bind:this={sheet}
	onclose={() => (menuOpen = false)}
	onclick={(e) => e.target === sheet && (menuOpen = false)}
>
	<div class="menu-body">
		<div class="menu-top">
			<h2>{m.nav_menu()}</h2>
			<button type="button" class="tool-btn" aria-label={m.menu_close()} onclick={() => (menuOpen = false)}
				><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"
					><path d="M6 6l12 12M18 6L6 18" /></svg
				></button
			>
		</div>
			<button type="button" class="menu-search" onclick={search}
				><Icon name="search" size={18} /><span>{m.menu_search()}</span></button
			>
			{#each groups as { group, sections } (group)}
			<section class="menu-group" aria-labelledby="menu-{group}">
				<h3 id="menu-{group}">{groupNames[group]()}</h3>
				<ul>
					{#each sections as section (section.href)}
						<li>
							<a class="menu-item" href={localizeHref(section.href)} aria-current={current(section.href)}>
								<Icon name={section.icon} size={20} />
								<span class="menu-item-text">
									<span class="menu-item-title">{words[section.key][0]()}</span>
									<span class="menu-item-line">{words[section.key][1]()}</span>
								</span>
							</a>
						</li>
					{/each}
				</ul>
			</section>
		{/each}
			<div class="menu-foot">
				<AppearanceMenu up />
				<LanguageMenu path={switchTo} up label id="menu-language-list" />
				{#if auth.user}
				<button type="button" class="button ghost" onclick={signOut}>{m.nav_sign_out()}</button>
			{:else}
				<a class="button" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
			{/if}
			{#if askOn}<a class="button ghost" href={localizeHref('/ask/')}>{m.assistant_title()}</a>{/if}
		</div>
	</div>
</dialog>

<main class="wrap" id="main" tabindex="-1">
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
		<div class="foot-cards">
			{#if !here.startsWith('/newsletter/')}<div class="card foot-signup"><NewsletterSignup compact /></div>{/if}
			<a class="card foot-prayer" href={localizeHref('/prayer-wall/')}>
				<span class="foot-prayer-icon"><Icon name="prayer" size={22} /></span>
				<span class="foot-prayer-text"><strong>{m.footer_prayer_title()}</strong><span>{m.footer_prayer_text()}</span></span>
				<span class="foot-arrow" aria-hidden="true"><span class="flip">→</span></span>
			</a>
		</div>
		<div class="foot-grid">
			<div class="foot-about">
				<a class="brand" href={localizeHref('/')}><Mark /><span class="brand-name">{m.site_name()}</span></a>
				<p>{m.site_tagline()}</p>
			</div>
				{#each groups as { group, sections } (group)}
					<details class="foot-col" bind:open={footOpen}>
						<summary><h2 id="foot-{group}">{groupNames[group]()}</h2></summary>
						<nav aria-labelledby="foot-{group}">
							<ul>
								{#each sections as section (section.href)}<li><a href={localizeHref(section.href)}>{words[section.key][0]()}</a></li>{/each}
								{#if group === 'yours'}
									<li><button type="button" class="foot-link" onclick={() => openSearch()}>{m.nav_search()}</button></li>
									{#if askOn}<li><a href={localizeHref('/ask/')}>{m.assistant_title()}</a></li>{/if}
									<li><a href={localizeHref('/settings/')}>{m.appearance_title()}</a></li>
									<li><a href={localizeHref('/style-guide/')}>{m.style_guide_title()}</a></li>
									{#if install.prompt}<li><button type="button" class="foot-link" onclick={installApp}>{m.install_app()}</button></li>{/if}
								{/if}
							</ul>
						</nav>
					</details>
				{/each}
			</div>
			<section class="foot-family" aria-labelledby="foot-family">
				<h2 id="foot-family">{m.footer_family()}</h2>
				<ul>
					<li><a class="card" href={OWB_SITE_URL}><strong>Open Word Bible</strong><span>{m.footer_owb_line()}</span></a></li>
					<li><a class="card" href={LOGIA_URL}><strong>Logia</strong><span>{m.footer_logia_line()}</span></a></li>
					<li><a class="card" href={ochorus}><strong>Ochorus</strong><span>{m.footer_ochorus_line()}</span></a></li>
				</ul>
			</section>
			<div class="foot-tools">
				<LanguageMenu path={switchTo} up label id="foot-language-list" />
				<div class="foot-theme" role="group" aria-label={m.appearance_title()}>
					<button type="button" class="tool-btn" aria-pressed={resolvedTheme === 'light'} onclick={() => setAppearance({ theme: 'light' })}
						>{m.footer_light()}</button
					>
					<button type="button" class="tool-btn" aria-pressed={resolvedTheme === 'dark'} onclick={() => setAppearance({ theme: 'dark' })}
						>{m.footer_dark()}</button
					>
				</div>
				<div class="foot-share">
					<a class="tool-btn" href={`https://wa.me/?text=${encodeURIComponent(`${m.footer_share_text()} ${SITE_URL}/`)}`} rel="noopener"
						>{m.footer_share_site()}</a
					>
					<button type="button" class="tool-btn" onclick={copySite}>{copied ? m.footer_copied() : m.footer_copy_link()}</button>
				</div>
				<a class="foot-top" href="#main">↑ {m.footer_top()}</a>
			</div>
		<div class="foot-base">
			<p>{m.scripture_credit()}</p>
			<p>© {new Date().getFullYear()} {m.site_name()}</p>
		</div>
	</div>
</footer>

<!-- On a phone the main sections sit at the bottom, in reach of a thumb. -->
	<nav class="tabbar" aria-label={m.nav_tabs()}>
		<a href={localizeHref('/')} aria-current={here === '/' ? 'page' : undefined} onclick={(e) => tabTap(e, '/')}
			><span class="tab-icon"><Icon name="home" size={22} /></span><span class="tab-label">{m.nav_home()}</span></a
		>
		<a href={localizeHref('/questions/')} aria-current={current('/questions/')} onclick={(e) => tabTap(e, '/questions/')}
			><span class="tab-icon"><Icon name="questions" size={22} /></span><span class="tab-label">{m.nav_questions()}</span></a
		>
		{#if testimoniesOn}
		<a href={localizeHref('/testimonies/')} aria-current={current('/testimonies/')} onclick={(e) => tabTap(e, '/testimonies/')}
			><span class="tab-icon"><Icon name="testimonies" size={22} /></span><span class="tab-label">{m.nav_testimonies()}</span></a
		>
		{:else}
		<a href={localizeHref('/courses/')} aria-current={current('/courses/')} onclick={(e) => tabTap(e, '/courses/')}
			><span class="tab-icon"><Icon name="courses" size={22} /></span><span class="tab-label">{m.nav_courses()}</span></a
		>
		{/if}
		<a href={localizeHref('/share/')} aria-current={current('/share/')} onclick={(e) => tabTap(e, '/share/')}
			><span class="tab-icon"><Icon name="share" size={22} /></span><span class="tab-label">{m.nav_share()}</span></a
		>
		<button type="button" aria-haspopup="dialog" aria-expanded={menuOpen} aria-controls="site-menu" onclick={() => (menuOpen = !menuOpen)}
			><span class="tab-icon"><Icon name="more" size={22} /></span><span class="tab-label">{m.nav_more()}</span></button
		>
	</nav>

<SearchDialog />
<VersePreview />
{/if}
