<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.offline_title()} noindex />

<div class="page-head mx-auto max-w-xl">
	<h1>{m.offline_title()}</h1>
	<p class="dek">{m.offline_text()}</p>
	<button class="button mt-6" onclick={() => location.reload()}>{m.offline_retry()}</button>
</div>
