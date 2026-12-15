<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import TokenAction from '$lib/components/TokenAction.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.newsletter_title()} noindex />
<PageHead title={m.newsletter_title()} />
<TokenAction action="unsubscribe" done={m.newsletter_unsubscribed()} />
