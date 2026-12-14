<script lang="ts">
	import { localizeHref } from '$lib/paraglide/runtime';
	import { m } from '$lib/paraglide/messages';
	import type { EntrySummary, Kind } from '$lib/types';

	let { kind, entries }: { kind: Kind; entries: EntrySummary[] } = $props();
</script>

{#if entries.length === 0}
	<p class="text-ink/70 italic">{m.empty_list()}</p>
{:else}
	<ul class="grid gap-4 sm:grid-cols-2">
		{#each entries as entry (entry.slug)}
			<li class="rounded-lg border border-ink/10 bg-white p-5">
				<a href={localizeHref(`/${kind}/${entry.slug}/`)} class="block">
					<h3 class="font-serif text-xl font-semibold">{entry.title}</h3>
					{#if entry.place || entry.year}
						<p class="mt-1 text-sm text-ink/60">{[entry.place, entry.year].filter(Boolean).join(' · ')}</p>
					{/if}
					{#if entry.summary}<p class="mt-2 text-ink/80">{entry.summary}</p>{/if}
					<span class="mt-3 inline-block text-accent">{m.read_more()} →</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}
