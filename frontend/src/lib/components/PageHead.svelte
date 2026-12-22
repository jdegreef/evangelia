<script lang="ts">
	import { localizeHref } from '$lib/paraglide/runtime';

	let {
		title,
		dek = '',
		eyebrow = '',
		eyebrowHref = ''
	}: { title: string; dek?: string; eyebrow?: string; /** Links the eyebrow, e.g. to the section above. */ eyebrowHref?: string } =
		$props();
</script>

<header class="page-head">
	{#if eyebrow}<p class="eyebrow">{#if eyebrowHref}<a href={localizeHref(eyebrowHref)}>{eyebrow}</a>{:else}{eyebrow}{/if}</p>{/if}
	<h1>{title}</h1>
	{#if dek}<p class="dek">{dek}</p>{/if}
</header>
