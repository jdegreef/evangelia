<script lang="ts">
	/**
	 * "Send to a friend with a note": the page and the sender's own words in
	 * one link to /gift/ ($lib/gift). Nothing leaves the browser until the
	 * sender shares the link themselves.
	 */
	import { page } from '$app/state';
	import { SITE_URL } from '$lib/config';
	import { giftUrl, NAME_MAX, NOTE_MAX } from '$lib/gift';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { whatsappUrl } from '$lib/share';

	let { title }: { title: string } = $props();
	let from = $state('');
	let note = $state('');
	let copied = $state(false);
	const id = $props.id();
	const url = $derived(giftUrl(SITE_URL, localizeHref('/gift/'), { path: page.url.pathname, title, from, note }));
	const canShare = typeof navigator !== 'undefined' && 'share' in navigator;

	async function copy() {
		await navigator.clipboard.writeText(url);
		copied = true;
		setTimeout(() => (copied = false), 2000);
	}
</script>

<details class="gift-send no-print">
	<summary>{m.gift_send()}</summary>
	<p class="gift-intro">{m.gift_send_intro()}</p>
	<label class="gift-label" for={`${id}-from`}>{m.gift_your_name()}</label>
	<input id={`${id}-from`} class="field" autocomplete="given-name" maxlength={NAME_MAX} bind:value={from} />
	<label class="gift-label" for={`${id}-note`}>{m.gift_your_note()}</label>
	<textarea
		id={`${id}-note`}
		class="field"
		rows="3"
		maxlength={NOTE_MAX}
		placeholder={m.gift_note_placeholder()}
		bind:value={note}
	></textarea>
	<div class="mt-3 flex flex-wrap gap-2">
		<a class="pill" href={whatsappUrl(m.gift_whatsapp_text(), url)} target="_blank" rel="noopener">WhatsApp</a>
		<button type="button" class="pill" onclick={copy}>{copied ? m.share_copied() : m.share_copy()}</button>
		{#if canShare}
			<button
				type="button"
				class="pill"
				onclick={() => navigator.share({ title, text: m.gift_whatsapp_text(), url }).catch(() => {})}
				>{m.share_more()}</button
			>
		{/if}
	</div>
</details>

<style>
	.gift-send {
		margin-top: 1rem;
		padding: 0.75rem 1rem;
		border: 1px solid var(--line);
		border-radius: var(--radius-card);
		background: var(--surface);
	}
	.gift-send summary {
		cursor: pointer;
		font-weight: 600;
		color: var(--accent);
	}
	.gift-intro {
		margin: 0.5rem 0 0.75rem;
		font-size: 0.875rem;
		color: var(--muted);
	}
	.gift-label {
		display: block;
		margin: 0.75rem 0 0.25rem;
		font-size: 0.875rem;
		font-weight: 600;
	}
	.gift-send .field {
		width: 100%;
	}
</style>
