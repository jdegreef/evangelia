<script lang="ts">
	/**
	 * A gift link's landing page ($lib/gift): who sent it, their note, the
	 * page's title and one button to read it. The gift is read from the
	 * fragment in the browser; the prerendered page holds no gift. The
	 * sender's words are shown as text, set apart as theirs, and kept out of
	 * the page's title.
	 */
	import { onMount } from 'svelte';
	import Mark from '$lib/components/Mark.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { decodeGift, type Gift } from '$lib/gift';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let gift = $state<Gift | null>(null);
	let ready = $state(false);
	onMount(() => {
		gift = decodeGift(location.hash);
		ready = true;
	});
</script>

<Seo title={m.gift_page_title()} description={m.gift_about()} noindex />

<section class="gift mx-auto max-w-xl">
	{#if !ready}
		<p class="sr-only" role="status">…</p>
	{:else if gift}
		<div class="gift-card card">
			<p class="eyebrow">{gift.from ? m.gift_from({ name: gift.from }) : m.gift_from_someone()}</p>
			{#if gift.note}
				<blockquote class="gift-note" aria-label={m.gift_note_label()}>{gift.note}</blockquote>
			{/if}
			<h1 class="gift-title">{gift.title}</h1>
			<a class="button" href={gift.path}>{m.gift_open()} <span class="flip">→</span></a>
		</div>
		<p class="gift-about"><Mark /> {m.gift_about()}</p>
	{:else}
		<div class="page-head">
			<h1>{m.gift_page_title()}</h1>
			<p class="dek">{m.gift_broken()}</p>
		</div>
		<a class="button" href={localizeHref('/')}>{m.gift_explore()}</a>
	{/if}
</section>

<style>
	.gift {
		padding-block: 2rem 3rem;
	}
	.gift-card {
		padding: 2rem;
		text-align: center;
	}
	.gift-note {
		margin: 1rem 0 1.25rem;
		font-family: var(--font-serif);
		font-size: 1.15rem;
		font-style: italic;
		white-space: pre-line;
		color: var(--text);
	}
	.gift-title {
		margin: 0 0 1.5rem;
		font-family: var(--font-display);
		font-size: 1.563rem;
		line-height: 1.2;
	}
	.gift-about {
		display: flex;
		gap: 0.75rem;
		align-items: flex-start;
		margin-top: 1.5rem;
		font-size: 0.875rem;
		color: var(--muted);
	}
</style>
