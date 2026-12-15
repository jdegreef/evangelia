<script lang="ts">
	import NewsletterSignup from '$lib/components/NewsletterSignup.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.newsletter_title()} description={m.newsletter_pitch()} />
<PageHead title={m.newsletter_title()} dek={m.newsletter_pitch()} />
<div class="reading"><p>{m.newsletter_about()}</p></div>
<div class="panel signup-panel"><NewsletterSignup /></div>
