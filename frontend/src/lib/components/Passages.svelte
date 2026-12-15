<script lang="ts">
	import { OWB_SITE_URL } from '$lib/config';
	import { owbReadUrl } from '$lib/learnHelpers';
	import { logiaUrl } from '$lib/logia';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Passage } from '$lib/types';

	let { passages, heading = m.scripture_heading() }: { passages: Passage[]; heading?: string } = $props();
</script>

{#if passages.length}
	<section class="panel mt-10">
		<h2 class="panel-label">{heading}</h2>
		{#each passages as passage (passage.ref)}
			<blockquote class="passage">
				{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
				<cite>
					{formatRef(passage.ref, getLocale())} ·
					<a href={owbReadUrl(passage.ref, getLocale(), OWB_SITE_URL)} rel="noopener">{m.plan_read_owb()}</a>
					{#if logiaUrl(passage.ref, getLocale())}
						· <a href={logiaUrl(passage.ref, getLocale())} rel="noopener">{m.logia_link()}</a>
					{/if}
				</cite>
			</blockquote>
		{/each}
		<p class="text-small text-muted">{m.scripture_credit()}</p>
	</section>
{/if}
