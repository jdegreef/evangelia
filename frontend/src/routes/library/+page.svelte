<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import { OCHORUS_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
</script>

<svelte:head><title>{m.library_title()} · {m.site_name()}</title></svelte:head>
<PageHead title={m.library_title()} dek={m.library_intro()} />
<a class="button" href={ochorus}>{m.library_link()} →</a>
