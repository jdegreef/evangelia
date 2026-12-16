<script lang="ts">
	/**
	 * A reading page's actions, pinned to the bottom of a phone's screen: Save,
	 * Share and Send with a note. It takes the tab bar's place while the reader
	 * scrolls down the page, and gives it back when they scroll up (the layout
	 * sets data-scrolling on the root).
	 */
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { isSaved, loadSaved, saved, toggleSaved } from '$lib/saved.svelte';
	import Icon from '$lib/components/Icon.svelte';
	import { m } from '$lib/paraglide/messages';

	let { url, title, message }: { url: string; title: string; message: string } = $props();
	let canShare = $state(false);
	let copied = $state(false);
	onMount(() => {
		loadSaved();
		canShare = 'share' in navigator;
	});
	const on = $derived(saved.loaded && isSaved(page.url.pathname));

	async function share() {
		if (canShare) return navigator.share({ title, text: `${message} ${title}`, url }).catch(() => {});
		try {
			await navigator.clipboard.writeText(url);
			copied = true;
			setTimeout(() => (copied = false), 2000);
		} catch {
			document.getElementById('share')?.scrollIntoView({ behavior: 'smooth' });
		}
	}
	// The note form (SendToFriend) lives further down the page; open it there.
	function sendNote() {
		const form = document.querySelector<HTMLDetailsElement>('#share .gift-send') ?? document.querySelector<HTMLDetailsElement>('.gift-send');
		if (!form) return;
		form.open = true;
		form.scrollIntoView({ behavior: 'smooth', block: 'center' });
		form.querySelector<HTMLElement>('input, textarea')?.focus({ preventScroll: true });
	}
</script>

<div class="action-bar no-print" role="toolbar" aria-label={m.action_bar()}>
	<button
		type="button"
		class="action-save"
		aria-pressed={on}
		aria-label={on ? m.saved_on() : m.saved_save()}
		title={on ? m.saved_on() : m.saved_save()}
		onclick={() => toggleSaved(page.url.pathname, title)}><Icon name="saved" size={20} /></button
	>
	<button type="button" class="action-share" onclick={share}>
		<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"
			><path d="M12 15V3.5M7.5 8 12 3.5 16.5 8M5 13v7h14v-7" /></svg
		>{copied ? m.share_copied() : m.action_share()}
	</button>
	<button type="button" class="action-note" onclick={sendNote}>{m.action_send_note()}</button>
</div>
