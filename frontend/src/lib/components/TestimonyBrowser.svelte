<script lang="ts">
	import { goto } from '$app/navigation';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { applyFilters, backgroundLabel, countryName, filterOptions, NO_FILTERS, type Filters } from '$lib/testimonies';
	import type { TestimonySummary } from '$lib/types';
	import TestimonyGrid from './TestimonyGrid.svelte';

	// Filters run in the browser over the prerendered list, so every page stays static.
	let { testimonies }: { testimonies: TestimonySummary[] } = $props();

	let filters = $state<Filters>({ ...NO_FILTERS });
	const options = $derived(filterOptions(testimonies));
	const shown = $derived(applyFilters(testimonies, filters));
	const active = $derived(Object.values(filters).some(Boolean));
	const mediaLabel = { video: m.media_video, audio: m.media_audio, written: m.media_written };

	// For people who browse: any one of those shown, at random.
	function another() {
		const pool = shown.length ? shown : testimonies;
		const pick = pool[Math.floor(Math.random() * pool.length)];
		if (pick) goto(localizeHref(`/testimonies/${pick.slug}/`));
	}
</script>

{#if testimonies.length > 1}
	<div class="filter-bar">
		{#if options.backgrounds.length}
			<label class="filter-select">
				<span class="sr-only">{m.filter_background()}</span>
				<select bind:value={filters.background}>
					<option value="">{m.filter_background()}: {m.filter_any()}</option>
					{#each options.backgrounds as b (b)}<option value={b}>{backgroundLabel(b)}</option>{/each}
				</select>
			</label>
		{/if}
		{#if options.countries.length > 1}
			<label class="filter-select">
				<span class="sr-only">{m.filter_country()}</span>
				<select bind:value={filters.country}>
					<option value="">{m.filter_country()}: {m.filter_any()}</option>
					{#each options.countries as c (c)}<option value={c}>{countryName(c, getLocale())}</option>{/each}
				</select>
			</label>
		{/if}
		{#if options.decades.length > 1}
			<label class="filter-select">
				<span class="sr-only">{m.filter_decade()}</span>
				<select bind:value={filters.decade}>
					<option value="">{m.filter_decade()}: {m.filter_any()}</option>
					{#each options.decades as d (d)}<option value={String(d)}>{d}s</option>{/each}
				</select>
			</label>
		{/if}
		{#if options.media.length > 1}
			<label class="filter-select">
				<span class="sr-only">{m.filter_media()}</span>
				<select bind:value={filters.media}>
					<option value="">{m.filter_media()}: {m.filter_any()}</option>
					{#each options.media as x (x)}<option value={x}>{mediaLabel[x]()}</option>{/each}
				</select>
			</label>
		{/if}
		{#if active}
			<button type="button" class="more" onclick={() => (filters = { ...NO_FILTERS })}>{m.filter_clear()}</button>
		{/if}
		<button type="button" class="pill filter-another" onclick={another}>{m.testimony_another()}</button>
	</div>
{/if}
<TestimonyGrid testimonies={shown} />
