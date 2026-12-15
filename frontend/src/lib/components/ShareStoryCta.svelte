<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
</script>

<aside class="panel no-print mt-12 text-center">
	<h2 class="text-h2">{m.story_cta_title()}</h2>
	<p class="mx-auto mt-2 max-w-xl text-muted">{m.story_cta_body()}</p>
	<a class="button mt-5" href={localizeHref('/testimonies/share/')}>{m.story_cta_button()}</a>
</aside>
