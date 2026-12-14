<script lang="ts">
	import { OCHORUS_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
</script>

<svelte:head><title>{m.library_title()} · {m.site_name()}</title></svelte:head>
<h1 class="font-serif text-4xl font-semibold">{m.library_title()}</h1>
<p class="mt-4 max-w-2xl text-lg">{m.library_intro()}</p>
<a class="mt-6 inline-block rounded-lg bg-accent px-5 py-3 text-white" href={ochorus}>{m.library_link()} →</a>
