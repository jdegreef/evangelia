<script lang="ts">
	import EmbedCard from '$lib/components/EmbedCard.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const items = $derived(
		data.testimonies.map((t) => ({
			title: t.title,
			summary: t.summary,
			href: localizeHref(`/testimonies/${t.slug}/`),
			meta: [t.protect_identity ? '' : t.person_name, t.country].filter(Boolean).join(' · ')
		}))
	);
</script>

<Seo title={m.embed_testimony_label()} noindex />
<EmbedCard {items} label={m.embed_testimony_label()} cta={m.embed_testimony_cta()} />
