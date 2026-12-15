<script lang="ts">
	import '../app.css';
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { auth, restore, signInUrl, signOut } from '$lib/auth.svelte';
	import { m } from '$lib/paraglide/messages';
	import { deLocalizeHref, getLocale, localizeHref, locales } from '$lib/paraglide/runtime';

	let { children } = $props();
	onMount(restore);

	const nav = [
		['/questions/', m.nav_questions],
		['/stories/', m.nav_stories],
		['/articles/', m.nav_articles],
		['/guides/', m.nav_guides],
		['/courses/', m.nav_courses],
		['/plans/', m.nav_plans],
		['/presentations/', m.nav_presentations],
		['/library/', m.nav_library],
		['/about/', m.nav_about]
	] as const;
	const names: Record<string, string> = { en: 'English', es: 'Español' };
	const here = $derived(deLocalizeHref(page.url.pathname));
	// A page that exists only in some languages (an article, a story, a topic)
	// lists them; in any other language the switcher goes to the section's index.
	const languages = $derived((page.data as { languages?: string[] }).languages);
	const switchTo = (locale: string) =>
		!languages || languages.includes(locale) ? here : here.replace(/[^/]+\/$/, '');
</script>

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
	<p>{m.site_tagline()}</p>
	<p class="mt-1">{m.scripture_credit()}</p>
</footer>
