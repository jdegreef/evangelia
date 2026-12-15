<script lang="ts">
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
	const canShare = typeof navigator !== 'undefined' && 'share' in navigator;

	async function copy() {
		await navigator.clipboard.writeText(url);
		copied = true;
		setTimeout(() => (copied = false), 2000);
	}
</script>

<section class="no-print mt-10">
	<h2 class="panel-label">{heading}</h2>
	<div class="flex flex-wrap gap-2">
		<SaveButton {title} />
		{#each shareLinks(url, text) as [name, href] (name)}
			<a class="pill" {href} target="_blank" rel="noopener">{name}</a>
		{/each}
		<button class="pill" onclick={copy}
			>{copied ? m.share_copied() : m.share_copy()}</button
		>
		{#if canShare}
			<button
				class="pill"
				onclick={() => navigator.share({ title, text, url }).catch(() => {})}>{m.share_more()}</button
			>
		{/if}
	</div>
	<SendToFriend {title} />
</section>
