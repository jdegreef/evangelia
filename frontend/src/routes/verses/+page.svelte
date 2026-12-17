<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Empty from '$lib/components/Empty.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { resourcePath } from '$lib/share';
	import { SITE_URL } from '$lib/config';
	import { itemListLd } from '$lib/seo';

	let { data } = $props();
</script>

<Seo
	title={m.verses_title()}
	description={m.verses_intro()}
	jsonLd={data.pages.length
		? itemListLd(SITE_URL, getLocale(), m.verses_title(), data.pages.map((p) => ({ name: p.title, path: resourcePath(p) })))
		: undefined}
/>

<PageHead title={m.verses_title()} dek={m.verses_intro()} />

{#if data.pages.length === 0}
	<Empty />
{:else}
	<ul class="cards mt-6">
		{#each data.pages as page (page.slug)}
			<li>
				<a class="card" href={localizeHref(resourcePath(page))}>
					<span class="card-title">{page.title}</span>
					{#if page.summary}<span class="card-summary">{page.summary}</span>{/if}
				</a>
			</li>
		{/each}
	</ul>
{/if}
