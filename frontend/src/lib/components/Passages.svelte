<script lang="ts">
	import { OWB_SITE_URL } from '$lib/config';
	import { owbReadUrl } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Passage } from '$lib/types';

	let { passages, heading = m.scripture_heading() }: { passages: Passage[]; heading?: string } = $props();
</script>

{#if passages.length}
	<section class="mt-10 rounded-lg bg-white p-6">
		<h2 class="mb-4 text-lg font-semibold">{heading}</h2>
		{#each passages as passage (passage.ref)}
			<blockquote class="mb-6 font-serif">
				{#each passage.verses as v (v.verse)}<sup class="text-ink/50">{v.verse}</sup>&nbsp;{v.text}
				{/each}
				<cite class="mt-1 block text-sm not-italic text-ink/60">
					{formatRef(passage.ref, getLocale())} ·
					<a class="underline" href={owbReadUrl(passage.ref, getLocale(), OWB_SITE_URL)} rel="noopener"
						>{m.plan_read_owb()}</a
					>
				</cite>
			</blockquote>
		{/each}
		<p class="text-xs text-ink/50">{m.scripture_credit()}</p>
	</section>
{/if}
