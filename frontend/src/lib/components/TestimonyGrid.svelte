<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import type { TestimonySummary } from '$lib/types';
	import TestimonyCard from './TestimonyCard.svelte';

	let { testimonies }: { testimonies: TestimonySummary[] } = $props();
</script>

{#if testimonies.length === 0}
	<p class="empty">{m.empty_list()}</p>
{:else}
	<ul class="cards">
		{#each testimonies as t (t.slug)}<li><TestimonyCard testimony={t} /></li>{/each}
	</ul>
{/if}
