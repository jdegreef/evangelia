<script lang="ts">
	/**
	 * The card inside the church widget's iframe ($lib/embed): this week's
	 * pick, chosen in the browser so a page built once still changes on
	 * Mondays. It tells embed.js its height.
	 */
	import { onMount } from 'svelte';
	import Mark from '$lib/components/Mark.svelte';
	import { SITE_URL } from '$lib/config';
	import { EMBED_HEIGHT_MESSAGE, pickOfWeek } from '$lib/embed';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	type Item = { title: string; summary: string; href: string; meta?: string };
	let { items, label, cta }: { items: Item[]; label: string; cta: string } = $props();

	let picked = $state<Item | undefined>();
	const item = $derived(picked ?? items[0]);
	let card = $state<HTMLElement>();
	onMount(() => {
		picked = pickOfWeek(items, new Date());
		const send = () =>
			card && parent !== window && parent.postMessage({ type: EMBED_HEIGHT_MESSAGE, height: card.offsetHeight + 4 }, '*');
		const observer = new ResizeObserver(send);
		if (card) observer.observe(card);
		send();
		return () => observer.disconnect();
	});
</script>

<article class="embed-card" bind:this={card}>
	<p class="embed-label"><Mark /> {label}</p>
	{#if item}
		<h1 class="embed-title"><a href={SITE_URL + item.href} target="_blank" rel="noopener">{item.title}</a></h1>
		{#if item.meta}<p class="embed-meta">{item.meta}</p>{/if}
		{#if item.summary}<p class="embed-summary">{item.summary}</p>{/if}
		<a class="button embed-cta" href={SITE_URL + item.href} target="_blank" rel="noopener">{cta} <span class="flip">→</span></a>
	{:else}
		<a href={SITE_URL + localizeHref('/')} target="_blank" rel="noopener">{m.site_tagline()}</a>
	{/if}
	<p class="embed-foot"><a href={SITE_URL + localizeHref('/')} target="_blank" rel="noopener">evangelia.life</a></p>
</article>

<style>
	:global(html:has(.embed-card)),
	:global(body:has(.embed-card)) {
		background: transparent;
	}
	.embed-card {
		box-sizing: border-box;
		margin: 2px;
		padding: 1.25rem 1.5rem;
		background: var(--surface);
		color: var(--text);
		border: 1px solid var(--line);
		border-radius: var(--radius-card);
	}
	.embed-label {
		display: flex;
		gap: 0.5rem;
		align-items: center;
		margin: 0 0 0.75rem;
		font-size: 0.75rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--accent);
	}
	.embed-label :global(svg) {
		width: 22px;
		height: 22px;
	}
	.embed-title {
		margin: 0;
		font-family: var(--font-display);
		font-size: 1.4rem;
		line-height: 1.2;
	}
	.embed-title a {
		color: inherit;
		text-decoration: none;
	}
	.embed-meta {
		margin: 0.25rem 0 0;
		font-size: 0.875rem;
		color: var(--muted);
	}
	.embed-summary {
		margin: 0.5rem 0 1rem;
		font-family: var(--font-serif);
		line-height: 1.55;
	}
	.embed-foot {
		margin: 0.75rem 0 0;
		font-size: 0.75rem;
		color: var(--muted);
	}
	.embed-foot a {
		color: inherit;
	}
</style>
