<script lang="ts">
	// A verse set as a printed Bible sets a key text: large, centred, with
	// room around it and fine rules above and below. The words are always the
	// bundled Open Word Bible's, fetched by reference, never typed here.
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';
	import type { Passage } from '$lib/types';
	import Ornament from './Ornament.svelte';

	import type { Snippet } from 'svelte';

	let {
		passage,
		compact = false,
		label = '',
		children
	}: { passage: Passage; compact?: boolean; label?: string; children?: Snippet } = $props();
	const text = $derived(passage.verses.map((v) => v.text).join(' '));
</script>

<figure class="verse-art" class:compact>
	{#if label}<span class="eyebrow verse-label">{label}</span>{/if}
	<Ornament />
	<blockquote lang={getLocale()}><p>{text}</p></blockquote>
	<figcaption>
		<a href={owbUrl(passage.ref, getLocale())} title={m.scripture_credit()}>{formatRef(passage.ref, getLocale())}</a>
		{#if children}<span class="verse-after">{@render children()}</span>{/if}
	</figcaption>
</figure>
