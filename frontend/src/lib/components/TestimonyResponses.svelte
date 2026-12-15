<script lang="ts">
	import { onMount } from 'svelte';
	import { addResponse, getResponses } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import type { Responses } from '$lib/types';

	// The page is prerendered, so it starts from the counts at build time and
	// fetches today's in the browser.
	let { slug, initial }: { slug: string; initial: Responses } = $props();
	let fresh = $state<Responses | null>(null);
	const counts = $derived(fresh ?? initial);
	let done = $state<Record<string, boolean>>({});
	const key = (kind: string) => `evangelia:${kind}:${getLocale()}:${slug}`;

	onMount(async () => {
		for (const kind of ['prayed', 'encouraged']) done[kind] = localStorage.getItem(key(kind)) === '1';
		fresh = (await getResponses(slug)) ?? fresh;
	});

	async function respond(kind: 'prayed' | 'encouraged') {
		if (done[kind]) return;
		done[kind] = true;
		localStorage.setItem(key(kind), '1');
		try {
			fresh = await addResponse(slug, kind);
		} catch {
			fresh = { ...counts, [kind]: counts[kind] + 1 };
		}
	}

	const buttons = [
		['prayed', '🙏', m.testimony_pray],
		['encouraged', '❤', m.testimony_encouraged]
	] as const;
</script>

<div class="no-print mt-10 flex flex-wrap gap-3">
	{#each buttons as [kind, icon, label] (kind)}
		<button
			class="flex items-center gap-2 rounded-full border border-ink/20 bg-white px-4 py-2"
			class:border-accent={done[kind]}
			class:text-accent={done[kind]}
			aria-pressed={done[kind]}
			onclick={() => respond(kind)}
		>
			<span aria-hidden="true">{icon}</span>
			{done[kind] ? m.testimony_thanks() : label()}
			{#if counts[kind]}<span class="text-sm text-ink/60">{counts[kind]}</span>{/if}
		</button>
	{/each}
</div>
