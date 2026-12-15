<script lang="ts">
	// A verse set as a printed Bible sets a key text: large, centred, with
	// room around it and fine rules above and below. The words are always the
	// bundled Open Word Bible's, fetched by reference, never typed here.
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';
	import type { Passage } from '$lib/types';
	import Ornament from './Ornament.svelte';

	let { passage, compact = false }: { passage: Passage; compact?: boolean } = $props();
	const text = $derived(passage.verses.map((v) => v.text).join(' '));
</script>

<figure class="verse-art" class:compact>
	<Ornament />
	<blockquote lang={getLocale()}><p>{text}</p></blockquote>
	<figcaption>
		<a href={owbUrl(passage.ref, getLocale())} title={m.scripture_credit()}>{formatRef(passage.ref, getLocale())}</a>
	</figcaption>
</figure>
