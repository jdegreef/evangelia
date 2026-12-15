<script lang="ts">
	import EmbedCard from '$lib/components/EmbedCard.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const items = $derived(
		data.questions.map((q) => ({ title: q.title, summary: q.summary, href: localizeHref(`/questions/${q.slug}/`) }))
	);
</script>

<Seo title={m.embed_question_label()} noindex />
<EmbedCard {items} label={m.embed_question_label()} cta={m.embed_question_cta()} />
