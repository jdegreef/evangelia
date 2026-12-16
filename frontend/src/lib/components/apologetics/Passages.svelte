<script lang="ts">
	import { onMount } from 'svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { logiaUrl } from '$lib/logia';
	import { formatRef, owbUrl } from '$lib/scripture';
	import type { Passage } from '$lib/types';

	let { passages }: { passages: Passage[] } = $props();
	// On a wide screen the verses sit open in the margin beside the answer. On
	// a phone they come after it, folded, as the answer has already quoted them.
	let open = $state(true);
	onMount(() => {
		open = matchMedia('(min-width: 1180px)').matches;
	});
</script>

{#if passages.length}
	<details class="panel passages-fold mt-10" bind:open>
		<summary class="panel-label">
			{m.scripture_heading()} <span class="passages-count">({passages.length})</span>
		</summary>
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
	</details>
{/if}

<style>
	.passages-fold summary {
		display: flex;
		align-items: center;
		gap: 6px;
		cursor: pointer;
		list-style: none;
		margin-bottom: 0;
	}
	.passages-fold summary::-webkit-details-marker {
		display: none;
	}
	.passages-fold summary::after {
		content: '';
		width: 7px;
		height: 7px;
		margin-inline-start: auto;
		border-right: 1.6px solid currentColor;
		border-bottom: 1.6px solid currentColor;
		transform: rotate(45deg);
		transition: transform var(--fast) ease;
	}
	.passages-fold[open] summary {
		margin-bottom: 12px;
	}
	.passages-fold[open] summary::after {
		transform: rotate(-135deg);
	}
	.passages-count {
		font-weight: 400;
	}
</style>
