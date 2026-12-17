<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Empty from '$lib/components/Empty.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { resourcePath } from '$lib/share';

	let { data } = $props();
</script>

<Seo title={m.verses_title()} description={m.verses_intro()} />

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
