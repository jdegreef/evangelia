<script lang="ts">
	import { renderMarkdown } from '$lib/markdown';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	let { source, dropcap = false }: { source: string; dropcap?: boolean } = $props();
	const html = $derived(renderMarkdown(source, getLocale(), (href) => localizeHref(href)));
</script>

<div class="reading" class:dropcap>{@html html}</div>
