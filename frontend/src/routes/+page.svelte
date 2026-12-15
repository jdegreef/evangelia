<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SITE_URL } from '$lib/config';
	import { websiteLd } from '$lib/seo';

	let { data } = $props();
</script>

<Seo description={m.site_tagline()} jsonLd={websiteLd(SITE_URL, getLocale())} />

<section class="py-8">
	<h1 class="max-w-3xl font-serif text-4xl font-semibold sm:text-5xl">{m.site_tagline()}</h1>
</section>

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
	<h2 class="mb-4 text-2xl font-semibold">{m.home_latest_stories()}</h2>
	<EntryList kind="stories" entries={data.stories} />
</section>
<section class="mt-12">
	<h2 class="mb-4 text-2xl font-semibold">{m.home_latest_articles()}</h2>
	<EntryList kind="articles" entries={data.articles} />
</section>
<section class="mt-12">
	<h2 class="mb-4 text-2xl font-semibold">{m.home_guides()}</h2>
	<EntryList kind="guides" entries={data.guides} />
</section>
