<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
</script>

<aside class="no-print mt-12 rounded-lg bg-white p-6 text-center shadow-sm">
	<h2 class="font-serif text-2xl font-semibold">{m.story_cta_title()}</h2>
	<p class="mx-auto mt-2 max-w-xl text-ink/70">{m.story_cta_body()}</p>
	<a class="mt-4 inline-block rounded-lg bg-accent px-5 py-3 text-white" href={localizeHref('/testimonies/share/')}
		>{m.story_cta_button()}</a
	>
</aside>
