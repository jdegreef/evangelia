<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { logiaUrl } from '$lib/logia';
	import { formatRef, owbUrl } from '$lib/scripture';
	import type { Passage } from '$lib/types';

	let { passages }: { passages: Passage[] } = $props();
</script>

{#if passages.length}
	<section class="panel mt-10" aria-labelledby="scripture">
		<h2 id="scripture" class="panel-label">{m.scripture_heading()}</h2>
		{#each passages as passage (passage.ref)}
			{@const logia = logiaUrl(passage.ref, getLocale())}
			<blockquote class="passage">
				{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
				<cite>
					<a href={owbUrl(passage.ref, getLocale())}>{formatRef(passage.ref, getLocale())}</a>
					{#if logia}· <a href={logia} rel="noopener">{m.logia_link()}</a>{/if}
				</cite>
			</blockquote>
		{/each}
		<p class="text-small text-muted">{m.scripture_credit()}</p>
	</section>
{/if}
