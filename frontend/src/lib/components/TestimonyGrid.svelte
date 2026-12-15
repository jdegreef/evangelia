<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import { m } from '$lib/paraglide/messages';
	import type { TestimonySummary } from '$lib/types';
	import TestimonyCard from './TestimonyCard.svelte';

	let { testimonies }: { testimonies: TestimonySummary[] } = $props();
</script>

{#if testimonies.length === 0}
	<Empty />
{:else}
	<ul class="cards">
		{#each testimonies as t (t.slug)}<li><TestimonyCard testimony={t} /></li>{/each}
	</ul>
{/if}
