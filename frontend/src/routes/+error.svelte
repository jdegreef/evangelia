<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
</script>

<PageHead title={m.not_found()} />
<a class="button" href={localizeHref('/')}>{m.site_name()}</a>
