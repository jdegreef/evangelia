<script lang="ts">
	import { localizeHref } from '$lib/paraglide/runtime';
	import { m } from '$lib/paraglide/messages';
	import type { EntrySummary, Kind } from '$lib/types';

	let { kind, entries }: { kind: Kind; entries: EntrySummary[] } = $props();
	const label = { articles: m.kind_articles, guides: m.kind_guides, stories: m.kind_stories };
</script>

{#if entries.length === 0}
	<p class="empty">{m.empty_list()}</p>
{:else}
	<ul class="cards">
		{#each entries as entry (entry.slug)}
			<li>
				<a href={localizeHref(`/${kind}/${entry.slug}/`)} class="card">
					<span class="card-kind">{label[kind]()}</span>
					<span class="card-title">{entry.title}</span>
					{#if entry.summary}<span class="card-summary">{entry.summary}</span>{/if}
					{#if entry.place || entry.year}
						<span class="card-meta">{[entry.place, entry.year].filter(Boolean).join(' · ')}</span>
					{/if}
				</a>
			</li>
		{/each}
	</ul>
{/if}
