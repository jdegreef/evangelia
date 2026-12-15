<script lang="ts">
	import EntryList from '$lib/components/EntryList.svelte';
	import TestimonyCard from '$lib/components/TestimonyCard.svelte';
	import TestimonyGrid from '$lib/components/TestimonyGrid.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<svelte:head>
	<title>{m.site_name()}: {m.site_tagline()}</title>
	<meta name="description" content={m.site_tagline()} />
</svelte:head>

<section class="py-8">
	<h1 class="max-w-3xl font-serif text-4xl font-semibold sm:text-5xl">{m.site_tagline()}</h1>
</section>

{#if data.featured}
	<section class="mt-6">
		<h2 class="mb-4 text-2xl font-semibold">{m.home_featured_testimony()}</h2>
		<TestimonyCard testimony={data.featured} large />
	</section>
{/if}

{#if data.topics.length}
	<section class="mt-6">
		<h2 class="mb-4 text-2xl font-semibold">{m.home_start_here()}</h2>
		<ul class="flex flex-wrap gap-3">
			{#each data.topics as topic (topic.slug)}
				<li>
					<a class="rounded-full bg-white px-4 py-2 shadow-sm" href={localizeHref(`/questions/${topic.slug}/`)}
						>{topic.question || topic.name}</a
					>
				</li>
			{/each}
		</ul>
	</section>
{/if}

<section class="mt-12">
	<h2 class="mb-4 text-2xl font-semibold">
		<a href={localizeHref('/testimonies/')}>{m.home_latest_testimonies()} →</a>
	</h2>
	<TestimonyGrid testimonies={data.testimonies} />
</section>
<section class="mt-12">
	<h2 class="mb-4 text-2xl font-semibold">{m.home_latest_articles()}</h2>
	<EntryList kind="articles" entries={data.articles} />
</section>
<section class="mt-12">
	<h2 class="mb-4 text-2xl font-semibold">{m.home_guides()}</h2>
	<EntryList kind="guides" entries={data.guides} />
</section>
