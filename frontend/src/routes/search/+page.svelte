<script lang="ts">
	// Search runs in the browser: the page is prerendered empty and asks the
	// API for ?q= when it opens, and again on each new search.
	import { browser } from '$app/environment';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import Seo from '$lib/components/Seo.svelte';
	import { search } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { SearchResponse } from '$lib/types';

	let query = $state('');
	let results = $state<SearchResponse | null>(null);
	let loading = $state(false);
	let failed = $state(false);

	const kindLabels: Record<string, () => string> = {
		questions: m.nav_questions,
		articles: m.nav_articles,
		guides: m.nav_guides,
		stories: m.nav_stories
	};
	const kindLabel = (kind: string) => kindLabels[kind]?.() ?? kind;

	$effect(() => {
		if (!browser) return;
		const q = page.url.searchParams.get('q')?.trim() ?? '';
		query = q;
		if (!q) {
			results = null;
			return;
		}
		loading = true;
		failed = false;
		search(fetch, q).then((found) => {
			// Ignore an answer to a search that is no longer the current one.
			if (q !== (page.url.searchParams.get('q')?.trim() ?? '')) return;
			results = found;
			failed = found === null;
			loading = false;
		});
	});

	function submit(event: SubmitEvent) {
		event.preventDefault();
		const q = query.trim();
		goto(q ? `?q=${encodeURIComponent(q)}` : '?', { keepFocus: true, noScroll: true });
	}

	const empty = $derived(
		results !== null &&
			!results.results.length &&
			!results.scripture.passage &&
			!results.scripture.verses.length
	);
</script>

<Seo title={m.search_title()} description={m.search_intro()} noindex />

<h1 class="font-serif text-4xl font-semibold">{m.search_title()}</h1>
<p class="mt-2 text-ink/70">{m.search_intro()}</p>

<form role="search" class="mt-6 flex max-w-2xl gap-2" onsubmit={submit}>
	<label class="sr-only" for="search-query">{m.search_title()}</label>
	<input
		id="search-query"
		type="search"
		name="q"
		bind:value={query}
		placeholder={m.search_placeholder()}
		class="min-w-0 flex-1 rounded-md border border-ink/20 bg-white px-4 py-3 text-lg"
	/>
	<button type="submit" class="rounded-md bg-accent px-5 py-3 text-white">{m.search_button()}</button>
</form>

<div class="mt-8 max-w-2xl" aria-live="polite">
	{#if loading}
		<p class="text-ink/60">{m.search_loading()}</p>
	{:else if failed}
		<p class="text-accent">{m.search_failed()}</p>
	{:else if empty}
		<p>{m.search_none({ query: results?.query ?? '' })}</p>
	{:else if results}
		{#if results.scripture.passage}
			{@const passage = results.scripture.passage}
			<section class="mb-8 rounded-lg bg-white p-6">
				<h2 class="mb-2 text-lg font-semibold">{formatRef(passage.ref, getLocale())}</h2>
				<blockquote class="font-serif">
					{#each passage.verses as v (v.verse)}<sup class="text-ink/50">{v.verse}</sup>&nbsp;{v.text} {/each}
				</blockquote>
				<p class="mt-2 text-xs text-ink/50">{m.scripture_credit()}</p>
			</section>
		{/if}

		{#if results.results.length}
			<ul class="space-y-6">
				{#each results.results as result (result.kind + result.path)}
					<li>
						<p class="text-xs font-semibold tracking-wide text-accent uppercase">{kindLabel(result.kind)}</p>
						<a class="font-serif text-xl font-semibold hover:underline" href={localizeHref(result.path)}>{result.title}</a>
						{#if result.summary}<p class="mt-1 text-ink/80">{result.summary}</p>{/if}
					</li>
				{/each}
			</ul>
		{/if}

		{#if results.scripture.verses.length}
			<section class="mt-10">
				<h2 class="mb-4 text-lg font-semibold">{m.search_scripture()}</h2>
				<ul class="space-y-3">
					{#each results.scripture.verses as verse (verse.ref)}
						<li class="font-serif">
							{verse.text}
							<span class="block text-sm text-ink/60">{formatRef(verse.ref, getLocale())}</span>
						</li>
					{/each}
				</ul>
				<p class="mt-2 text-xs text-ink/50">{m.scripture_credit()}</p>
			</section>
		{/if}
	{/if}
</div>
