<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { shareLinks } from '$lib/testimonies';

	let { url, title }: { url: string; title: string } = $props();
	let copied = $state(false);
	const text = $derived(`${m.share_message()} ${title}`);
	const canShare = typeof navigator !== 'undefined' && 'share' in navigator;

	async function copy() {
		await navigator.clipboard.writeText(url);
		copied = true;
		setTimeout(() => (copied = false), 2000);
	}
</script>

<section class="no-print mt-10">
	<h2 class="mb-3 text-lg font-semibold">{m.share_heading()}</h2>
	<div class="flex flex-wrap gap-2 text-sm">
		{#each shareLinks(url, text) as [name, href] (name)}
			<a class="rounded-full border border-ink/20 bg-white px-3 py-1" {href} target="_blank" rel="noopener">{name}</a>
		{/each}
		<button class="rounded-full border border-ink/20 bg-white px-3 py-1" onclick={copy}
			>{copied ? m.share_copied() : m.share_copy()}</button
		>
		{#if canShare}
			<button
				class="rounded-full border border-ink/20 bg-white px-3 py-1"
				onclick={() => navigator.share({ title, text, url }).catch(() => {})}>{m.share_more()}</button
			>
		{/if}
	</div>
</section>
