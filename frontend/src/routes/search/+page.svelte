<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	// Search runs in the browser: the page is prerendered empty and asks the
	// API for ?q= when it opens, and again on each new search.
	import { browser } from '$app/environment';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import PageHead from '$lib/components/PageHead.svelte';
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
		questions: m.kind_questions,
		studies: m.kind_studies,
		topics: m.kind_topics,
		articles: m.kind_articles,
		guides: m.kind_guides,
		testimonies: m.kind_testimonies,
		share: m.nav_share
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
<PageHead title={m.search_title()} dek={m.search_intro()} />

<form role="search" class="field-row search-form" onsubmit={submit}>
	<label class="sr-only" for="search-query">{m.search_title()}</label>
	<input
		id="search-query"
		class="field field-lg"
		type="search"
		name="q"
		bind:value={query}
		placeholder={m.search_placeholder()}
	/>
	<button type="submit" class="button">{m.search_button()}</button>
</form>

<div class="search-results" aria-live="polite">
	{#if loading}
		<div class="grid gap-4" role="status" aria-label={m.search_loading()}>
			{#each [0, 1, 2] as i (i)}
				<div class="skeleton-card" aria-hidden="true">
					<span class="skeleton skeleton-line short"></span>
					<span class="skeleton skeleton-line wide"></span>
					<span class="skeleton skeleton-line"></span>
				</div>
			{/each}
		</div>
	{:else if failed}
		<Empty text={m.search_failed()} />
	{:else if empty}
		<Empty text={m.search_none({ query: results?.query ?? '' })} />
	{:else if results}
		{#if results.scripture.passage}
			{@const passage = results.scripture.passage}
			<section class="panel">
				<h2 class="panel-label">{formatRef(passage.ref, getLocale())}</h2>
				<blockquote class="passage">
					{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text} {/each}
				</blockquote>
				<p class="card-meta">{m.scripture_credit()}</p>
			</section>
		{/if}

		{#if results.results.length}
			<ul class="result-list">
				{#each results.results as result (result.kind + result.path)}
					<li>
						<p class="card-kind">{kindLabel(result.kind)}</p>
						<a class="card-title" href={localizeHref(result.path)}>{result.title}</a>
						{#if result.summary}<p class="card-summary">{result.summary}</p>{/if}
					</li>
				{/each}
			</ul>
		{/if}

		{#if results.scripture.verses.length}
			<section class="panel">
				<h2 class="panel-label">{m.search_scripture()}</h2>
				{#each results.scripture.verses as verse (verse.ref)}
					<blockquote class="passage">
						{verse.text}
						<cite>{formatRef(verse.ref, getLocale())}</cite>
					</blockquote>
				{/each}
				<p class="card-meta">{m.scripture_credit()}</p>
			</section>
		{/if}
	{/if}
</div>
