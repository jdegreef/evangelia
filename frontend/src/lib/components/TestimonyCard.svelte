<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { backgroundLabel, categoryLabel, whereWhen } from '$lib/testimonies';
	import type { TestimonySummary } from '$lib/types';

	// Each of the five kinds keeps one family hue (app.css .cat-*): on the
	// card's top edge, and as the ground of the large card's panel.
	let { testimony: t, large = false }: { testimony: TestimonySummary; large?: boolean } = $props();
	const where = $derived(whereWhen(t, getLocale()));
	const kind = $derived(
		`${categoryLabel(t.category)}${t.background ? ` · ${backgroundLabel(t.background)}` : ''}`
	);
	const media = $derived([t.has_video && m.media_video(), t.has_audio && m.media_audio()].filter(Boolean).join(' · '));
</script>

{#if large}
	<a href={localizeHref(`/testimonies/${t.slug}/`)} class="card testimony-spread cat-{t.category}">
		<span class="spread-panel" aria-hidden={!(t.image_url && !t.protect_identity)}>
			{#if t.image_url && !t.protect_identity}
				<img src={t.image_url} alt="" loading="lazy" />
			{:else}
				<span class="spread-quote">“</span>
			{/if}
			<span class="spread-kind">{kind}</span>
		</span>
		<span class="spread-text">
			<span class="card-title">{t.title}</span>
			{#if t.summary}<span class="card-summary">{t.summary}</span>{/if}
			{#if where || media}<span class="card-meta">{[where, media].filter(Boolean).join(' · ')}</span>{/if}
			<span class="button spread-go">{m.testimony_read()}</span>
		</span>
	</a>
{:else}
	<a href={localizeHref(`/testimonies/${t.slug}/`)} class="card testimony-card cat-{t.category}">
		{#if t.image_url && !t.protect_identity}
			<img src={t.image_url} alt="" loading="lazy" class="mb-2 aspect-[16/9] w-full rounded-sm object-cover" />
		{/if}
		<span class="card-kind"><span class="cat-dot" aria-hidden="true"></span>{kind}</span>
		<span class="card-title">{t.title}</span>
		{#if t.summary}<span class="card-summary">{t.summary}</span>{/if}
		{#if where || media}<span class="card-meta">{[where, media].filter(Boolean).join(' · ')}</span>{/if}
	</a>
{/if}
