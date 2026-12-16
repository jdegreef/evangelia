<script lang="ts">
	import { onDestroy } from 'svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import { passageText, whatsappUrl, type Resource } from '$lib/share';
	import { drawCard } from '$lib/shareCard';

	let { resource }: { resource: Resource } = $props();

	let url = $state('');
	let copied = $state(false);
	let cardUrl = $state('');
	let cardFile: File | null = null;
	let canShare = $state(false);

	$effect(() => {
		url = window.location.href.split('#')[0];
		canShare = 'share' in navigator;
	});

	function share() {
		navigator.share({ title: resource.title, text: resource.share_text, url }).catch(() => {});
	}
	onDestroy(() => cardUrl && URL.revokeObjectURL(cardUrl));

	async function copy() {
		await navigator.clipboard.writeText(url);
		copied = true;
		setTimeout(() => (copied = false), 2500);
	}

	async function card() {
		const passage = resource.card;
		if (!passage) return;
		if (!cardFile) {
			const blob = await drawCard({
				verse: passageText(passage),
				reference: formatRef(passage.ref, getLocale()),
				title: resource.title,
				site: new URL(url).host
			});
			cardFile = new File([blob], `${resource.slug}.png`, { type: 'image/png' });
			cardUrl = URL.createObjectURL(blob);
		}
		// On a phone, the system share sheet sends the picture straight to WhatsApp.
		const data = { files: [cardFile], text: `${resource.share_text}\n${url}` };
		if (navigator.canShare?.(data)) {
			try {
				await navigator.share(data);
			} catch {
				// Closed the share sheet: the download link below stays.
			}
		}
	}

	// A tract prints on one landscape sheet in two columns (ResourcePage's named
	// page): the class is set only while this print runs.
	function printTract() {
		const root = document.documentElement;
		root.classList.add('tract');
		window.addEventListener('afterprint', () => root.classList.remove('tract'), { once: true });
		window.print();
	}
</script>

<section class="share-tools no-print" aria-label={m.share_tools()}>
	{#if canShare}
		<button class="button" onclick={share}>{m.action_share()}</button>
	{:else}
		<a class="button" href={whatsappUrl(resource.share_text, url)} target="_blank" rel="noopener"
			>{m.share_whatsapp()}</a
		>
	{/if}
	{#if resource.card}
		<button class="button ghost" onclick={card}>{m.share_card()}</button>
	{/if}
	<details class="share-tools-more">
		<summary>{m.share_more_tools()}</summary>
		<div class="share-tools-menu">
			{#if canShare}
				<a class="pill" href={whatsappUrl(resource.share_text, url)} target="_blank" rel="noopener"
					>{m.share_whatsapp()}</a
				>
			{/if}
			<button class="pill" onclick={copy}>{copied ? m.share_copied() : m.share_copy_link()}</button>
			<button class="pill" onclick={() => window.print()}>{m.share_print()}</button>
			<button class="pill" onclick={printTract}>{m.share_print_tract()}</button>
			<p class="hint">{m.share_print_hint()}</p>
		</div>
	</details>
	{#if cardUrl}
		<figure class="card-preview">
			<img src={cardUrl} alt={m.share_card_alt()} width="540" height="540" />
			<figcaption><a href={cardUrl} download={`${resource.slug}.png`}>{m.share_card_download()}</a></figcaption>
		</figure>
	{/if}
</section>

<style>
	.share-tools {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin-top: 1.5rem;
		align-items: center;
	}
	.share-tools-more {
		display: contents;
	}
	.share-tools-more summary {
		padding: 8px 4px;
		list-style: none;
		color: var(--color-accent);
		font-weight: 600;
		cursor: pointer;
	}
	.share-tools-more summary::after {
		content: ' ▾';
	}
	.share-tools-more[open] summary::after {
		content: ' ▴';
	}
	.share-tools-more summary::-webkit-details-marker {
		display: none;
	}
	.share-tools-menu {
		display: flex;
		flex-basis: 100%;
		flex-wrap: wrap;
		gap: 0.5rem;
		padding-top: 0.25rem;
	}
	@media (max-width: 767.98px) {
		.share-tools > :global(.button) {
			flex: 1 1 auto;
			justify-content: center;
			white-space: nowrap;
			min-height: 44px;
		}
	}
	.hint {
		flex-basis: 100%;
		margin: 0;
		font-size: 0.8rem;
		color: var(--color-muted);
	}
	.card-preview {
		flex-basis: 100%;
		margin: 0.5rem 0 0;
	}
	.card-preview img {
		max-width: min(100%, 360px);
		height: auto;
		border-radius: var(--radius-card);
		box-shadow: var(--shadow-card);
	}
	.card-preview figcaption {
		margin-top: 0.4rem;
		font-size: 0.9rem;
	}
</style>
