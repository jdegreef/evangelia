<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { m } from '$lib/paraglide/messages';
	import type { EntrySummary, Kind } from '$lib/types';

	let { kind, entries }: { kind: Exclude<Kind, 'testimonies'>; entries: EntrySummary[] } = $props();
	const label = { articles: m.kind_articles, guides: m.kind_guides };
</script>

{#if entries.length === 0}
	<Empty />
{:else}
	<ul class="cards">
		{#each entries as entry (entry.slug)}
			<li>
				<a href={localizeHref(`/${kind}/${entry.slug}/`)} class="card">
					<span class="card-kind">{label[kind]()}</span>
					<span class="card-title">{entry.title}</span>
					{#if entry.summary}<span class="card-summary">{entry.summary}</span>{/if}
				</a>
			</li>
		{/each}
	</ul>
{/if}
