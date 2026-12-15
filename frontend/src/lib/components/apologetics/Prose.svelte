<script lang="ts">
	import { renderMarkdown } from '$lib/markdown';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	let { source }: { source: string } = $props();
	const html = $derived(renderMarkdown(source, getLocale(), (href) => localizeHref(href)));
</script>

<div class="reading">{@html html}</div>
