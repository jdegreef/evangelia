<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { backgroundLabel, categoryLabel, whereWhen } from '$lib/testimonies';
	import type { TestimonySummary } from '$lib/types';

	let { testimony: t, large = false }: { testimony: TestimonySummary; large?: boolean } = $props();
	const where = $derived(whereWhen(t, getLocale()));
</script>

<a href={localizeHref(`/testimonies/${t.slug}/`)} class="card" class:p-7={large}>
	{#if t.image_url && !t.protect_identity}
		<img src={t.image_url} alt="" loading="lazy" class="mb-2 aspect-[16/9] w-full rounded-sm object-cover" />
	{/if}
	<span class="card-kind">
		{categoryLabel(t.category)}{#if t.background}{' · '}{backgroundLabel(t.background)}{/if}{#if t.has_video}{' · '}{m.media_video()}{/if}
	</span>
	<span class="card-title" class:text-h1={large}>{t.title}</span>
	{#if t.summary}<span class="card-summary" class:text-body={large}>{t.summary}</span>{/if}
	{#if where}<span class="card-meta">{where}</span>{/if}
</a>
