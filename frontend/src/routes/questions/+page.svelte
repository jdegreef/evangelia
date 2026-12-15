<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import { CATEGORIES, SECTIONS } from '$lib/components/apologetics/sections';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import type { StudySection } from '$lib/types';

	let { data } = $props();

	const groups = $derived(
		CATEGORIES.map(([category, label]) => ({
			category,
			label,
			questions: data.questions.filter((q) => q.category === category)
		})).filter((g) => g.questions.length)
	);
	// The ways in beyond single questions; a section shows once it has a page.
	const paths = $derived(
		(['path', 'compare', 'evidence'] as StudySection[])
			.filter((s) => data.studies.some((study) => study.section === s))
			.map((s) => ({ href: SECTIONS[s].path, title: SECTIONS[s].title(), intro: SECTIONS[s].intro() }))
	);
</script>

<svelte:head>
	<title>{m.questions_title()} · {m.site_name()}</title>
	<meta name="description" content={m.questions_intro()} />
</svelte:head>
<PageHead title={m.questions_title()} dek={m.questions_intro()} />

{#if data.questions.length === 0}
	<p class="empty">{m.empty_list()}</p>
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
