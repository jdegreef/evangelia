<script lang="ts">
	import ResourcePage from '$lib/components/ResourcePage.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

{#if data.resource}
	<p class="mx-auto max-w-2xl no-print"><a class="pill" href={localizeHref('/new/')}>{m.new_link()} <span class="flip">→</span></a></p>
	<ResourcePage resource={data.resource} />
{:else}
	<h1 class="font-display text-h1 font-semibold">{m.share_next_steps()}</h1>
	<p class="empty mt-4">{m.empty_list()}</p>
	<p class="mt-4"><a href={localizeHref('/share/')}>{m.share_all()}</a></p>
{/if}
