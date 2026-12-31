<script lang="ts">
	// The site-wide search pop-up. A native <dialog> shown modally, so focus
	// stays inside, Escape closes it and the page behind is inert. Results come
	// as you type (GET /api/search/), grouped by kind, with the Bible last; the
	// arrow keys move through them and Enter opens one.
	import HelpNow from '$lib/components/HelpNow.svelte';
	import { soundsLikeCrisis } from '$lib/crisis';
	import { tick } from 'svelte';
	import { goto } from '$app/navigation';
	import { listQuestions, search } from '$lib/api';
	import { askEnabled } from '$lib/ask';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';
	import {
		addRecent,
		closeSearch,
		groupHits,
		highlight,
		readRecent,
		searchUi,
		storeRecent,
		type Hit
	} from '$lib/searchUi.svelte';
	import type { SearchResponse } from '$lib/types';

	const DEBOUNCE_MS = 180;

	let dialog: HTMLDialogElement;
	let input = $state<HTMLInputElement>();
	let results = $state<SearchResponse | null>(null);
	let loading = $state(false);
	let failed = $state(false);
	let active = $state(0);
	let opener: Element | null = null;

	const kindLabels: Record<string, () => string> = {
		questions: m.kind_questions,
		studies: m.kind_studies,
		topics: m.kind_topics,
		articles: m.kind_articles,
		guides: m.kind_guides,
		testimonies: m.kind_testimonies,
		courses: m.nav_courses,
		lessons: m.kind_lessons,
		plans: m.nav_plans,
		presentations: m.nav_presentations,
		share: m.nav_share,
		bible: m.search_scripture
	};
	const kindLabel = (kind: string) => kindLabels[kind]?.() ?? kind;

	// Everything the arrow keys move through, in display order.
	const hits = $derived.by((): Hit[] => {
		if (!results) return [];
		const site = results.results.map((r) => ({
			kind: r.kind,
			title: r.title,
			summary: r.summary,
			href: localizeHref(r.path)
		}));
		// A typed reference shows as the verse card above the list instead.
		const bible: Hit[] = [];
		for (const v of results.scripture.verses) {
			bible.push({
				kind: 'bible',
				title: formatRef(v.ref, getLocale()),
				summary: v.text,
				href: owbUrl(v.ref, getLocale()),
				external: true
			});
		}
		return [...site, ...bible];
	});
	// A reference typed on purpose ("John 3:16"): its text at once, to share.
	const verse = $derived.by(() => {
		const passage = results?.scripture.passage;
		if (!passage) return null;
		const ref = formatRef(passage.ref, getLocale());
		return { ref, text: passage.verses.map((v) => v.text).join(' '), href: owbUrl(passage.ref, getLocale()) };
	});
	let verseCopied = $state(false);
	async function shareVerse() {
		if (!verse) return;
		const text = `“${verse.text}” ${verse.ref}`;
		if (typeof navigator.share === 'function') return navigator.share({ text, url: verse.href }).catch(() => {});
		await navigator.clipboard.writeText(`${text}\n${verse.href}`).catch(() => {});
		verseCopied = true;
		setTimeout(() => (verseCopied = false), 2000);
	}

	// A kind picked from the chips over the results narrows them to that kind.
	let only = $state('all');
	const allGroups = $derived(groupHits(hits));
	const shown = $derived(only === 'all' ? hits : hits.filter((h) => h.kind === only));
	const groups = $derived(groupHits(shown));
	const indexOf = (hit: Hit) => shown.indexOf(hit);

	// Before anything is typed: the reader's recent searches, a few to try and
	// some good first questions, so search never opens on a blank page.
	const STARTERS = ['does-god-exist', 'did-jesus-rise', 'problem-of-evil', 'has-the-bible-changed', 'shame'];
	let recent = $state<string[]>([]);
	let starters = $state<{ slug: string; title: string }[]>([]);
	const tries = $derived(m.search_try_terms().split('|'));
	let startersAsked = false;
	$effect(() => {
		if (!searchUi.open) return;
		recent = readRecent();
		if (startersAsked) return;
		startersAsked = true;
		listQuestions(fetch).then((all) => {
			const bySlug = new Map(all.map((q) => [q.slug, q]));
			starters = STARTERS.map((s) => bySlug.get(s)).filter((q) => q !== undefined);
		});
	});
	function remember() {
		// Someone else may use this phone: a cry for help is not kept in the list.
		if (soundsLikeCrisis(searchUi.query)) return;
		recent = addRecent(recent, searchUi.query);
		storeRecent(recent);
	}
	function clearRecent() {
		recent = [];
		storeRecent([]);
	}
	function fill(q: string) {
		searchUi.query = q;
		input?.focus();
	}

	// Open and close the native dialog with the shared state.
	$effect(() => {
		if (searchUi.open && !dialog.open) {
			opener = document.activeElement;
			dialog.showModal();
			tick().then(() => input?.select());
		} else if (!searchUi.open && dialog.open) {
			dialog.close();
		}
	});

	// Search as the reader types, ignoring answers to older queries.
	let seq = 0;
	$effect(() => {
		const q = searchUi.query.trim();
		const mine = ++seq;
		if (!q) {
			results = null;
			loading = false;
			failed = false;
			return;
		}
		loading = true;
		const timer = setTimeout(async () => {
			const found = await search(fetch, q);
			if (mine !== seq) return;
			results = found;
			failed = found === null;
			loading = false;
			active = 0;
			only = 'all';
		}, DEBOUNCE_MS);
		return () => clearTimeout(timer);
	});

	function onClose() {
		searchUi.open = false;
		if (opener instanceof HTMLElement) opener.focus();
	}

	function scrollActive() {
		tick().then(() => document.getElementById(`search-hit-${active}`)?.scrollIntoView({ block: 'nearest' }));
	}

	// Ask Evangelia, offered under the results once the API says it is on.
	let askOn = $state(false);
	$effect(() => {
		if (searchUi.open) askEnabled().then((on) => (askOn = on));
	});

	async function askInstead(event: MouseEvent) {
		event.preventDefault();
		const q = searchUi.query.trim();
		closeSearch();
		await tick();
		await goto(`${localizeHref('/ask/')}?q=${encodeURIComponent(q)}`);
	}

	async function choose(hit: Hit) {
		remember();
		closeSearch();
		if (hit.external) window.open(hit.href, '_blank', 'noopener');
		else await goto(hit.href);
	}

	function onKeydown(event: KeyboardEvent) {
		// A search field would only clear itself on Escape; close the box instead.
		if (event.key === 'Escape') {
			event.preventDefault();
			closeSearch();
			return;
		}
		if (!shown.length) return;
		if (event.key === 'ArrowDown') {
			event.preventDefault();
			active = (active + 1) % shown.length;
			scrollActive();
		} else if (event.key === 'ArrowUp') {
			event.preventDefault();
			active = (active - 1 + shown.length) % shown.length;
			scrollActive();
		} else if (event.key === 'Enter') {
			event.preventDefault();
			choose(shown[active]);
		}
	}

	// A click on the backdrop (the dialog element itself, outside its panel) closes it.
	function onBackdrop(event: MouseEvent) {
		if (event.target === dialog) closeSearch();
	}

	// What the results were found by: the words typed, or their corrected spelling.
	const matched = $derived(results?.corrected ?? searchUi.query);
	const empty = $derived(results !== null && hits.length === 0);
</script>

<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
<dialog bind:this={dialog} class="search-dialog" aria-labelledby="search-dialog-title" onclose={onClose} onclick={onBackdrop}>
	<div class="search-panel">
		<h2 id="search-dialog-title" class="sr-only">{m.search_title()}</h2>
		<div class="search-bar">
			<svg class="search-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"
				><circle cx="11" cy="11" r="6.5" /><path d="M16 16l4.5 4.5" /></svg
			>
			<input
				bind:this={input}
				bind:value={searchUi.query}
				onkeydown={onKeydown}
				type="search"
				class="search-input"
				placeholder={m.search_placeholder()}
				aria-label={m.search_title()}
				role="combobox"
				aria-expanded={shown.length > 0}
				aria-controls="search-hits"
				aria-activedescendant={shown.length ? `search-hit-${active}` : undefined}
				aria-autocomplete="list"
				autocomplete="off"
				spellcheck="false"
			/>
			<button type="button" class="search-close" onclick={closeSearch}>
				<span class="search-esc" aria-hidden="true">Esc</span><span class="sr-only">{m.search_close()}</span>
				<svg class="search-x" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"
					><path d="M6 6l12 12M18 6L6 18" /></svg
				>
			</button>
		</div>

		<div class="search-body">
			<p class="sr-only" role="status" aria-live="polite">
				{#if loading}{m.search_loading()}{:else if results}{m.search_count({ count: hits.length })}{/if}
			</p>
			{#if soundsLikeCrisis(searchUi.query)}
				<div class="search-help"><HelpNow onclick={closeSearch} /></div>
			{/if}
			{#if !searchUi.query.trim()}
				<div class="search-start">
					{#if recent.length}
						<section aria-labelledby="search-recent">
							<div class="search-start-head">
								<h3 id="search-recent">{m.search_recent()}</h3>
								<button type="button" class="search-text-btn" onclick={clearRecent}>{m.search_recent_clear()}</button>
							</div>
							<ul class="search-recent">
								{#each recent as q (q)}
									<li><button type="button" onclick={() => fill(q)}>{q}</button></li>
								{/each}
							</ul>
						</section>
					{/if}
					<section aria-labelledby="search-try">
						<h3 id="search-try">{m.search_try()}</h3>
						<ul class="search-tries">
							{#each tries as q (q)}<li><button type="button" class="pill" onclick={() => fill(q)}>{q}</button></li>{/each}
						</ul>
					</section>
					{#if starters.length}
						<section aria-labelledby="search-starters">
							<h3 id="search-starters">{m.search_start()}</h3>
							<ul class="search-starters">
								{#each starters as q (q.slug)}
									<li>
										<a
											href={localizeHref(`/questions/${q.slug}/`)}
											onclick={(event) => {
												event.preventDefault();
												closeSearch();
												goto(localizeHref(`/questions/${q.slug}/`));
											}}>{q.title}</a
										>
									</li>
								{/each}
							</ul>
						</section>
					{/if}
					<p class="search-hint">{m.search_intro()}</p>
				</div>
			{:else if failed}
				<p class="search-hint">{m.search_failed()}</p>
			{:else if empty && !verse}
				<p class="search-hint">{m.search_none({ query: searchUi.query.trim() })}</p>
			{:else if results}
				{#if verse}
					<div class="search-verse">
						<blockquote>{verse.text}<cite>{verse.ref}</cite></blockquote>
						<div class="search-verse-actions">
							<button type="button" class="button" onclick={shareVerse}
								>{verseCopied ? m.verse_copied() : m.verse_share()}</button
							>
							<a class="button ghost" href={verse.href} target="_blank" rel="noopener">{m.verse_sheet_open()}</a>
						</div>
					</div>
				{/if}
				{#if results.corrected}
					<p class="search-hint" role="status">{m.search_corrected({ query: results.corrected })}</p>
				{/if}
				{#if hits.length}
				<div class="search-filters">
					<p class="search-count">{m.search_count({ count: hits.length })}</p>
					{#if allGroups.length > 1}
						<ul class="search-chips" aria-label={m.search_filter()}>
							<li><button type="button" class="pill" aria-pressed={only === 'all'} onclick={() => ((only = 'all'), (active = 0))}>{m.search_filter_all()}</button></li>
							{#each allGroups as g (g.kind)}
								<li>
									<button type="button" class="pill" aria-pressed={only === g.kind} onclick={() => ((only = g.kind), (active = 0))}
										>{kindLabel(g.kind)} <span class="search-chip-n">{g.hits.length}</span></button
									>
								</li>
							{/each}
						</ul>
					{/if}
				</div>
				{/if}
				<div id="search-hits" role="listbox" aria-label={m.search_title()} class:stale={loading}>
					{#each groups as group (group.kind)}
						<div role="group" aria-labelledby={`search-group-${group.kind}`} class="search-group">
							<p class="search-group-label" id={`search-group-${group.kind}`}>{kindLabel(group.kind)}</p>
							{#each group.hits as hit (hit.href + hit.title)}
								{@const i = indexOf(hit)}
								<a
									id={`search-hit-${i}`}
									role="option"
									aria-selected={i === active}
									class="search-hit"
									class:active={i === active}
									href={hit.href}
									target={hit.external ? '_blank' : undefined}
									rel={hit.external ? 'noopener' : undefined}
									onclick={(event) => {
										event.preventDefault();
										choose(hit);
									}}
									onmousemove={() => (active = i)}
								>
									<span class="search-hit-title"
										>{#each highlight(hit.title, matched) as part, n (n)}{#if part.hit}<mark>{part.text}</mark>{:else}{part.text}{/if}{/each}</span
									>
									{#if hit.summary}<span class="search-hit-summary" class:verse={hit.kind === 'bible'}
											>{#each highlight(hit.summary, matched) as part, n (n)}{#if part.hit}<mark>{part.text}</mark>{:else}{part.text}{/if}{/each}</span
										>{/if}
								</a>
							{/each}
						</div>
					{/each}
					{#if results.scripture.passage || results.scripture.verses.length}
						<p class="search-credit">{m.scripture_credit()}</p>
					{/if}
				</div>
			{:else}
				<div class="grid gap-3 p-4" aria-hidden="true">
					{#each [0, 1, 2] as i (i)}
						<div class="grid gap-2">
							<span class="skeleton skeleton-line wide"></span>
							<span class="skeleton skeleton-line"></span>
						</div>
					{/each}
				</div>
			{/if}
			{#if askOn && searchUi.query.trim().length >= 3 && (results || failed)}
				<a class="search-ask" href={localizeHref('/ask/')} onclick={askInstead}>{m.assistant_in_search({ query: searchUi.query.trim() })}</a>
			{/if}
		</div>

		<p class="search-keys" aria-hidden="true">
			<span><kbd>↑</kbd><kbd>↓</kbd> {m.search_keys_move()}</span>
			<span><kbd>↵</kbd> {m.search_keys_open()}</span>
			<span><kbd>Esc</kbd> {m.search_keys_close()}</span>
		</p>
	</div>
</dialog>
