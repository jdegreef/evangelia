<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
</script>

<!-- Unknown addresses are answered by the fallback page (404.html), which draws
this one. Search engines are told not to index it either way. -->
<Seo title={m.not_found()} noindex />
<PageHead title={m.not_found()} />
<a class="button" href={localizeHref('/')}>{m.site_name()}</a>
