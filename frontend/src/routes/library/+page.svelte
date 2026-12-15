<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { OCHORUS_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
</script>

<Seo title={m.library_title()} description={m.library_intro()} />
<PageHead title={m.library_title()} dek={m.library_intro()} />
<a class="button" href={ochorus}>{m.library_link()} →</a>
