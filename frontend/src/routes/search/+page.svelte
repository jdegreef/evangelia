<script lang="ts">
	// Search is a pop-up (SearchDialog in the layout). This address stays for
	// links to /search/?q=… (the home page's search box for search engines, old
	// shares): it opens the pop-up with the query, and closing it goes home.
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { openSearch, searchUi } from '$lib/searchUi.svelte';

	let opened = $state(false);

	onMount(() => {
		openSearch(new URLSearchParams(location.search).get('q')?.trim() ?? '');
		opened = true;
	});

	$effect(() => {
		if (opened && !searchUi.open) goto(localizeHref('/'), { replaceState: true });
	});
</script>

<Seo title={m.search_title()} description={m.search_intro()} noindex />
<PageHead title={m.search_title()} dek={m.search_intro()} />
<button type="button" class="button" onclick={() => openSearch()}>{m.search_button()}</button>
