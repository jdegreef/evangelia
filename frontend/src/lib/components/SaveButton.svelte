<script lang="ts">
	/** Save this page on this device ($lib/saved). */
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { isSaved, loadSaved, saved, toggleSaved } from '$lib/saved.svelte';
	import { m } from '$lib/paraglide/messages';

	let { title }: { title: string } = $props();
	onMount(loadSaved);
	const on = $derived(saved.loaded && isSaved(page.url.pathname));
</script>

{#if saved.loaded}
	<button type="button" class="pill" aria-pressed={on} onclick={() => toggleSaved(page.url.pathname, title)}
		>{on ? `★ ${m.saved_on()}` : `☆ ${m.saved_save()}`}</button
	>
{/if}
