<script lang="ts">
	import { nestHeadings, renderMarkdown } from '$lib/markdown';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	// `nested`: the text sits under a heading of the page's own, so its headings
	// move down a level and get anchors ($lib/markdown nestHeadings).
	let { source, dropcap = false, nested = false }: { source: string; dropcap?: boolean; nested?: boolean } = $props();
	const html = $derived.by(() => {
		const out = renderMarkdown(source, getLocale(), (href) => localizeHref(href));
		return nested ? nestHeadings(out) : out;
	});
</script>

<div class="reading" class:dropcap>{@html html}</div>
