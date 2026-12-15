<script lang="ts">
	import NewsletterSignup from '$lib/components/NewsletterSignup.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
</script>

<Seo title={m.newsletter_title()} description={m.newsletter_pitch()} />

<div class="max-w-2xl">
	<h1 class="font-serif text-4xl font-semibold">{m.newsletter_title()}</h1>
	<p class="mt-4 font-serif text-lg leading-relaxed">{m.newsletter_about()}</p>
	<div class="mt-8"><NewsletterSignup /></div>
</div>
