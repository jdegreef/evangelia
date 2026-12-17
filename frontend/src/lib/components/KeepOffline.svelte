<script lang="ts">
	/** "Keep for offline": a course's or plan's pages, saved on this device ($lib/offline). */
	import { onMount } from 'svelte';
	import { forget, isKept, keepOffline, offlineSupported } from '$lib/offline.svelte';
	import { m } from '$lib/paraglide/messages';

	let { paths }: { paths: string[] } = $props();
	let state = $state<'unsupported' | 'idle' | 'saving' | 'kept' | 'failed'>('unsupported');

	onMount(async () => {
		if (!offlineSupported()) return;
		state = (await isKept(paths)) ? 'kept' : 'idle';
	});

	async function keep() {
		state = 'saving';
		state = (await keepOffline(paths)) ? 'kept' : 'failed';
	}
	async function drop() {
		await forget(paths);
		state = 'idle';
	}
</script>

{#if state !== 'unsupported'}
	<p class="no-print mt-3 text-small" role="status">
		{#if state === 'kept'}
			✓ {m.offline_kept()}
			<button type="button" class="link-btn" onclick={drop}>{m.offline_forget()}</button>
		{:else}
			<button type="button" class="pill" disabled={state === 'saving'} onclick={keep}
				>{state === 'saving' ? m.offline_saving() : m.offline_keep()}</button
			>
			{#if state === 'failed'}<span class="text-muted">{m.offline_failed()}</span>{/if}
		{/if}
	</p>
{/if}

<style>
	.link-btn {
		margin-inline-start: 0.5rem;
		color: var(--accent);
		text-decoration: underline;
		background: none;
		border: 0;
		cursor: pointer;
		font: inherit;
	}
</style>
