<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import type { TestimonySummary } from '$lib/types';
	import TestimonyCard from './TestimonyCard.svelte';

	let { testimonies }: { testimonies: TestimonySummary[] } = $props();
</script>

{#if testimonies.length === 0}
	<p class="text-ink/70 italic">{m.empty_list()}</p>
{:else}
	<ul class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
		{#each testimonies as t (t.slug)}<li><TestimonyCard testimony={t} /></li>{/each}
	</ul>
{/if}
