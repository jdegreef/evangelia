<script lang="ts">
	// An empty list, said kindly: a quiet lamp and the message.
	import { m } from '$lib/paraglide/messages';
	import Icon from './Icon.svelte';

	let { text = m.empty_list(), noindex = true }: { text?: string; noindex?: boolean } = $props();
</script>

<!-- A page with nothing on it yet (a section not written in this language)
is kept out of search results until it has something; a filter that empties
a list after the page loads passes noindex={false}. -->
<svelte:head>{#if noindex}<meta name="robots" content="noindex" />{/if}</svelte:head>

<div class="empty-state">
	<span class="empty-badge"><Icon name="testimonies" size={26} /></span>
	<p>{text}</p>
</div>
