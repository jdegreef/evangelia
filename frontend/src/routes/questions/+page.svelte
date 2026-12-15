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

	let { data } = $props();

	let askOn = $state(false);
	onMount(() => {
		askEnabled().then((on) => (askOn = on));
	});

	const groups = $derived(
		CATEGORIES.map(([category, label]) => ({
			category,
			label,
			questions: data.questions.filter((q) => q.category === category)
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

{#if paths.length}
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

{#if fromReaders.length}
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
		<ul class="cards">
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
