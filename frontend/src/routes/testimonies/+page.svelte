<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import CategoryTabs from '$lib/components/CategoryTabs.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import ShareStoryCta from '$lib/components/ShareStoryCta.svelte';
	import TestimonyBrowser from '$lib/components/TestimonyBrowser.svelte';
	import TestimonyCard from '$lib/components/TestimonyCard.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<Seo title={m.testimonies_title()} description={m.testimonies_intro()} />
<PageHead title={m.testimonies_title()} dek={m.testimonies_intro()} />

{#if data.featured}
	<section class="block" aria-labelledby="featured">
		<h2 id="featured" class="panel-label">{m.testimony_featured()}</h2>
		<TestimonyCard testimony={data.featured} large />
	</section>
{/if}

{#if data.collections.length}
	<section class="block" aria-labelledby="collections">
		<div class="block-head"><h2 id="collections">{m.testimony_collections()}</h2></div>
		<ul class="cards">
			{#each data.collections as c (c.slug)}
				<li>
					<a class="card" href={localizeHref(`/testimonies/collections/${c.slug}/`)}>
						<span class="card-kind">{m.testimony_count({ count: c.count })}</span>
						<span class="card-title">{c.title}</span>
						{#if c.description}<span class="card-summary">{c.description}</span>{/if}
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}

{#if data.testimonies.length}
	<section class="block" aria-labelledby="all">
		<div class="block-head"><h2 id="all">{m.testimony_all()}</h2></div>
		<CategoryTabs />
		<TestimonyBrowser testimonies={data.testimonies} />
	</section>
	<ShareStoryCta />
{:else}
	<section class="panel block text-center" aria-labelledby="none-yet">
		<h2 id="none-yet" class="text-h2">{m.testimonies_empty_title()}</h2>
		<p class="mx-auto mt-2 max-w-xl text-muted">{m.testimonies_empty_body()}</p>
		<div class="mt-5 flex flex-wrap justify-center gap-2">
			<a class="button" href={localizeHref('/testimonies/share/')}>{m.story_cta_button()}</a>
			<a class="button ghost" href={localizeHref('/questions/')}>{m.testimonies_empty_questions()}</a>
		</div>
	</section>
{/if}
