<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import TokenAction from '$lib/components/TokenAction.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.newsletter_title()} noindex />
<h1 class="mb-4 font-serif text-4xl font-semibold">{m.newsletter_title()}</h1>
<TokenAction action="unsubscribe" done={m.newsletter_unsubscribed()} />
