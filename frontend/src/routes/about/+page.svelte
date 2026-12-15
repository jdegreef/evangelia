<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.about_title()} description={m.about_body()} />
<PageHead title={m.about_title()} />
<div class="reading"><p>{m.about_body()}</p></div>
