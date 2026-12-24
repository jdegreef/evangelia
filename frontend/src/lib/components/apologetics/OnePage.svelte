<script lang="ts">
	import { friendSection } from '$lib/markdown';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Passage } from '$lib/types';
	import Prose from './Prose.svelte';

	// An answer on one sheet of paper, to hand to a friend or pin up: the short
	// answer, how to say it, two verses and where to read the rest. Only the
	// printer sees it; the question page adds it when "one page" is pressed.
	let {
		title,
		short,
		body,
		passages,
		url
	}: { title: string; short: string; body: string; passages: Passage[]; url: string } = $props();
	const friend = $derived(friendSection(body));
	// Whole chapters would run over the page.
	const verses = $derived(passages.filter((p) => p.verses.length <= 4).slice(0, 2));
</script>

<div class="one-page">
	<p class="eyebrow">Evangelia</p>
	<h1>{title}</h1>
	<Prose source={short} />
	{#if friend}
		<h2>{friend.title}</h2>
		<Prose source={friend.text} />
	{/if}
	{#each verses as passage (passage.ref)}
		<blockquote class="passage">
			{#each passage.verses as v (v.verse)}{v.text}{' '}{/each}
			<cite>{formatRef(passage.ref, getLocale())}</cite>
		</blockquote>
	{/each}
	<p class="where">{url.replace(/^https?:\/\//, '')}</p>
	{#if verses.length}<p class="text-small">{m.scripture_credit()}</p>{/if}
</div>

<style>
	.one-page {
		display: none;
	}
	@media print {
		.one-page {
			display: block;
			font-size: 10pt;
		}
		/* Smaller than on the screen, so that it all fits one sheet. */
		.one-page :global(.reading),
		.one-page :global(.passage) {
			max-width: none;
			font-size: 11pt;
			line-height: 1.45;
		}
	}
	h1 {
		margin: 0.25rem 0 1rem;
		font-family: var(--font-display);
		font-size: var(--text-h2);
		font-weight: 600;
	}
	h2 {
		margin: 1.25rem 0 0.5rem;
		font-family: var(--font-display);
		font-size: 1.2rem;
		font-weight: 600;
	}
	.where {
		margin-top: 1.25rem;
		font-weight: 600;
	}
</style>
