<script lang="ts">
	import CategoryTabs from '$lib/components/CategoryTabs.svelte';
	import ShareStoryCta from '$lib/components/ShareStoryCta.svelte';
	import TestimonyBrowser from '$lib/components/TestimonyBrowser.svelte';
	import TestimonyCard from '$lib/components/TestimonyCard.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<svelte:head>
	<title>{m.testimonies_title()} · {m.site_name()}</title>
	<meta name="description" content={m.testimonies_intro()} />
</svelte:head>
<h1 class="font-serif text-4xl font-semibold">{m.testimonies_title()}</h1>
<p class="mt-2 mb-8 max-w-2xl text-lg text-ink/70">{m.testimonies_intro()}</p>

{#if data.featured}
	<section class="mb-10">
		<h2 class="mb-3 text-sm font-semibold tracking-wide text-ink/60 uppercase">{m.testimony_featured()}</h2>
		<TestimonyCard testimony={data.featured} large />
	</section>
{/if}

{#if data.collections.length}
	<section class="mb-10">
		<h2 class="mb-4 text-2xl font-semibold">{m.testimony_collections()}</h2>
		<ul class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
			{#each data.collections as c (c.slug)}
				<li>
					<a
						class="block h-full rounded-lg bg-ink p-5 text-white"
						href={localizeHref(`/testimonies/collections/${c.slug}/`)}
					>
						<h3 class="font-serif text-xl font-semibold">{c.title}</h3>
						{#if c.description}<p class="mt-2 text-sm text-white/80">{c.description}</p>{/if}
						<p class="mt-3 text-sm text-white/60">{m.testimony_count({ count: c.count })}</p>
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}

<h2 class="mb-4 text-2xl font-semibold">{m.testimony_all()}</h2>
<CategoryTabs />
<TestimonyBrowser testimonies={data.testimonies} />
<ShareStoryCta />
