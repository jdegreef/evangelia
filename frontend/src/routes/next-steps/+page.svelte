<script lang="ts">
	import ResourcePage from '$lib/components/ResourcePage.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

{#if data.resource}
	<ResourcePage resource={data.resource} />
{:else}
	<h1 class="font-serif text-4xl font-semibold">{m.share_next_steps()}</h1>
	<p class="mt-4 italic">{m.empty_list()}</p>
	<p class="mt-4"><a class="underline" href={localizeHref('/share/')}>{m.share_all()}</a></p>
{/if}
