<script lang="ts">
	let { title, dek = '', eyebrow = '' }: { title: string; dek?: string; eyebrow?: string } = $props();
</script>

<header class="page-head">
	{#if eyebrow}<p class="eyebrow">{eyebrow}</p>{/if}
	<h1>{title}</h1>
	{#if dek}<p class="dek">{dek}</p>{/if}
</header>
