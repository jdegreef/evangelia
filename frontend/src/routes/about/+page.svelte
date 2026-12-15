<script lang="ts">
	import { m } from '$lib/paraglide/messages';
</script>

<svelte:head><title>{m.about_title()} · {m.site_name()}</title></svelte:head>
<h1 class="font-serif text-4xl font-semibold">{m.about_title()}</h1>
<p class="mt-4 max-w-2xl font-serif text-lg leading-relaxed">{m.about_body()}</p>
