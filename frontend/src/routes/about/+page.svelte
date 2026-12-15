<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.about_title()} description={m.about_body()} />
<h1 class="font-serif text-4xl font-semibold">{m.about_title()}</h1>
<p class="mt-4 max-w-2xl font-serif text-lg leading-relaxed">{m.about_body()}</p>
