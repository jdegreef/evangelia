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

	$effect(() => {
		url = window.location.href.split('#')[0];
	});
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
	<a class="share-btn primary" href={whatsappUrl(resource.share_text, url)} target="_blank" rel="noopener"
		>{m.share_whatsapp()}</a
	>
	{#if resource.card}
		<button class="share-btn" onclick={card}>{m.share_card()}</button>
	{/if}
	<button class="share-btn" onclick={copy}>{copied ? m.share_copied() : m.share_copy_link()}</button>
	<button class="share-btn" onclick={() => window.print()}>{m.share_print()}</button>
	<button class="share-btn" onclick={printTract}>{m.share_print_tract()}</button>
	<p class="hint">{m.share_print_hint()}</p>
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
	.share-btn {
		border: 1px solid var(--color-line, rgb(31 36 48 / 0.15));
		border-radius: 999px;
		padding: 0.45rem 1rem;
		font-size: 0.9rem;
		background: var(--color-surface, #fff);
		color: inherit;
		cursor: pointer;
		text-decoration: none;
	}
	.share-btn.primary {
		background: var(--color-accent);
		border-color: var(--color-accent);
		color: var(--color-accent-contrast, #fff);
	}
	.hint {
		flex-basis: 100%;
		font-size: 0.8rem;
		color: var(--color-muted, rgb(31 36 48 / 0.6));
	}
	.card-preview {
		flex-basis: 100%;
		margin-top: 0.5rem;
	}
	.card-preview img {
		max-width: min(100%, 360px);
		height: auto;
		border-radius: 12px;
		box-shadow: 0 6px 20px -12px rgb(90 70 40 / 0.35);
	}
	.card-preview a {
		color: var(--color-accent);
		text-decoration: underline;
		font-size: 0.9rem;
	}
</style>
