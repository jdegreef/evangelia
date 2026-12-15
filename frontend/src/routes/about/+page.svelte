<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<svelte:head><title>{m.about_title()} · {m.site_name()}</title></svelte:head>
<PageHead title={m.about_title()} />
<div class="reading"><p>{m.about_body()}</p></div>
