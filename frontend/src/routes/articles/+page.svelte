<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { ARTICLE_GROUPS, inGroups } from '$lib/groups';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();
	const names = {
		passages: m.articles_group_passages,
		background: m.articles_group_background,
		seasons: m.articles_group_seasons,
		sharing: m.articles_group_sharing,
		more: m.group_more
	};
	const groups = $derived(inGroups(ARTICLE_GROUPS, data.entries));
</script>

<Seo title={m.articles_title()} description={m.articles_intro()} />
<PageHead title={m.articles_title()} dek={m.articles_intro()} />
{#if groups.length > 1}
	{#each groups as g (g.key)}
		<section aria-labelledby="articles-{g.key}">
			<h2 class="list-group" id="articles-{g.key}">{names[g.key]()}</h2>
			<EntryList kind="articles" entries={g.rows} />
		</section>
	{/each}
{:else}
	<EntryList kind="articles" entries={data.entries} />
{/if}
