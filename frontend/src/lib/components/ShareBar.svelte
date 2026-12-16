<script lang="ts">
	// Share a page: one Share button (the phone's own share sheet where there is
	// one, else WhatsApp), Copy link and Save, with the other networks folded
	// under "More ways to share" so the choice stays simple.
	import { onMount } from 'svelte';
	import SaveButton from '$lib/components/SaveButton.svelte';
	import SendToFriend from '$lib/components/SendToFriend.svelte';
	import { m } from '$lib/paraglide/messages';
	import { shareLinks } from '$lib/testimonies';

	let {
		url,
		title,
		heading = m.share_heading(),
		message = m.share_message()
	}: { url: string; title: string; heading?: string; message?: string } = $props();
	let copied = $state(false);
	const text = $derived(`${message} ${title}`);
	const links = $derived(shareLinks(url, text));
	const whatsapp = $derived(links.find(([name]) => name === 'WhatsApp'));
	let canShare = $state(false);
	onMount(() => (canShare = 'share' in navigator));

	async function copy() {
		try {
			await navigator.clipboard.writeText(url);
			copied = true;
			setTimeout(() => (copied = false), 2000);
		} catch {
			/* no clipboard: the address bar still has the link */
		}
	}
</script>

<section class="share-bar no-print mt-10" id="share">
	<h2 class="panel-label">{heading}</h2>
	<div class="share-main">
		{#if canShare}
			<button type="button" class="button" onclick={() => navigator.share({ title, text, url }).catch(() => {})}>{m.action_share()}</button>
		{:else if whatsapp}
			<a class="button" href={whatsapp[1]} target="_blank" rel="noopener">{m.share_whatsapp()}</a>
		{/if}
		<button type="button" class="button ghost" onclick={copy}>{copied ? m.share_copied() : m.share_copy()}</button>
		<SaveButton {title} />
	</div>
	<details class="share-more">
		<summary>{m.share_more_ways()}</summary>
		<ul>
			{#each links as [name, href] (name)}
				<li><a class="pill" {href} target="_blank" rel="noopener">{name}</a></li>
			{/each}
		</ul>
	</details>
	<SendToFriend {title} />
</section>

<style>
	.share-main {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 8px;
	}
	.share-more {
		margin-top: 12px;
	}
	.share-more summary {
		display: inline-flex;
		min-height: 36px;
		align-items: center;
		color: var(--accent);
		font-size: 15px;
		font-weight: 600;
		cursor: pointer;
	}
	.share-more ul {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		list-style: none;
		margin: 8px 0 0;
		padding: 0;
	}
</style>
