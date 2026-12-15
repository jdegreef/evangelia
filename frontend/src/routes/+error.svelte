<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
</script>

<h1 class="font-serif text-3xl font-semibold">{m.not_found()}</h1>
<a class="mt-4 inline-block text-accent underline" href={localizeHref('/')}>{m.site_name()}</a>
