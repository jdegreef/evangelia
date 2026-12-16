<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { onMount } from 'svelte';
	import { askEnabled } from '$lib/ask';
	import { CATEGORIES, SECTIONS } from '$lib/components/apologetics/sections';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import type { StudySection } from '$lib/types';
	import { matchesAll, openSearch } from '$lib/searchUi.svelte';

	let { data } = $props();

	let askOn = $state(false);
	onMount(() => {
		askEnabled().then((on) => (askOn = on));
	});

	let filter = $state('');
	const shown = $derived(
		filter.trim()
			? data.questions.filter((q) => matchesAll(`${q.title} ${q.summary ?? ''}`, filter))
			: data.questions
	);
	const groups = $derived(
		CATEGORIES.map(([category, label]) => ({
			category,
			label,
			questions: shown.filter((q) => q.category === category)
		})).filter((g) => g.questions.length)
	);
	const fromReaders = $derived(data.questions.filter((q) => q.from_reader));
	// The ways in beyond single questions; a section shows once it has a page.
	const paths = $derived(
		(['path', 'compare', 'evidence'] as StudySection[])
			.filter((s) => data.studies.some((study) => study.section === s))
			.map((s) => ({ href: SECTIONS[s].path, title: SECTIONS[s].title(), intro: SECTIONS[s].intro() }))
	);
</script>

<Seo title={m.questions_title()} description={m.questions_intro()} />
<PageHead title={m.questions_title()} dek={m.questions_intro()} />

{#if data.questions.length === 0}
	<Empty />
{/if}

{#if data.questions.length}
	<div class="questions-tools no-print">
		<label class="questions-filter">
			<span class="sr-only">{m.questions_filter()}</span>
			<input type="search" bind:value={filter} placeholder={m.questions_filter()} autocomplete="off" />
		</label>
		{#if !filter.trim()}
			<nav aria-label={m.questions_topics()}>
				<ul class="pill-row topic-chips">
					{#if paths.length}<li><a class="pill" href="#go-deeper">{m.hub_go_deeper()}</a></li>{/if}
					{#each groups as group (group.category)}
						<li>
							<a class="pill" href="#cat-{group.category}"
								>{group.label()} <span class="search-chip-n">{group.questions.length}</span></a
							>
						</li>
					{/each}
				</ul>
			</nav>
		{/if}
	</div>
{/if}

{#if filter.trim() && !shown.length}
	<div class="panel text-center text-muted" role="status">
		<p>{m.questions_no_match({ query: filter.trim() })}</p>
		<button type="button" class="button mt-4" onclick={() => openSearch(filter.trim())}>{m.search_button()}</button>
	</div>
{/if}

{#if paths.length && !filter.trim()}
	<section class="block" aria-labelledby="go-deeper">
		<div class="block-head"><h2 id="go-deeper">{m.hub_go_deeper()}</h2></div>
		<ul class="cards">
			{#each paths as p (p.href)}
				<li>
					<a class="card" href={localizeHref(p.href)}>
						<span class="card-title">{p.title}</span>
						<span class="card-summary">{p.intro}</span>
					</a>
				</li>
			{/each}
			{#if data.questions.length}
				<li>
					<a class="card" href={localizeHref('/glossary/')}>
						<span class="card-title">{m.glossary_title()}</span>
						<span class="card-summary">{m.glossary_intro()}</span>
					</a>
				</li>
			{/if}
		</ul>
	</section>
{/if}

{#if fromReaders.length && !filter.trim()}
	<section class="block" aria-labelledby="readers-asked">
		<div class="block-head"><h2 id="readers-asked">{m.ask_readers_asked()}</h2></div>
		<ul class="cards">
			{#each fromReaders as q (q.slug)}
				<li>
					<a class="card" href={localizeHref(`/questions/${q.slug}/`)}>
						<span class="card-title">{q.title}</span>
						{#if q.summary}<span class="card-summary">{q.summary}</span>{/if}
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}

{#each groups as group (group.category)}
	<section class="block" aria-labelledby="cat-{group.category}">
		<div class="block-head"><h2 id="cat-{group.category}">{group.label()}</h2></div>
		<ul class="cards question-list">
			{#each group.questions as q (q.slug)}
				<li>
					<a class="card" href={localizeHref(`/questions/${q.slug}/`)}>
						<span class="card-title">{q.title}</span>
						{#if q.summary}<span class="card-summary">{q.summary}</span>{/if}
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/each}

<aside class="panel no-print mt-12 text-center">
	<h2 class="text-h2">{m.ask_cta_title()}</h2>
	<p class="mx-auto mt-2 max-w-xl text-muted">{m.ask_cta_body()}</p>
	<div class="mt-5 flex flex-wrap justify-center gap-2">
		<a class="button" href={localizeHref('/questions/ask/')}>{m.ask_title()}</a>
		{#if askOn}<a class="button ghost" href={localizeHref('/ask/')}>{m.assistant_title()}</a>{/if}
	</div>
	{#if askOn}<p class="mx-auto mt-3 max-w-xl text-small text-muted">{m.assistant_cta_text()}</p>{/if}
</aside>
