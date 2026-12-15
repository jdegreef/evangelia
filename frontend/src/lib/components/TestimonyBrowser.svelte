<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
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
	const select = 'rounded-sm border border-line bg-surface px-2 py-1 text-small text-text';
</script>

{#if testimonies.length > 1}
	<div class="mb-6 flex flex-wrap items-end gap-4">
		{#if options.backgrounds.length}
			<label class="flex flex-col gap-1 text-eyebrow text-muted"
				>{m.filter_background()}
				<select class={select} bind:value={filters.background}>
					<option value="">{m.filter_any()}</option>
					{#each options.backgrounds as b (b)}<option value={b}>{backgroundLabel(b)}</option>{/each}
				</select>
			</label>
		{/if}
		{#if options.countries.length > 1}
			<label class="flex flex-col gap-1 text-eyebrow text-muted"
				>{m.filter_country()}
				<select class={select} bind:value={filters.country}>
					<option value="">{m.filter_any()}</option>
					{#each options.countries as c (c)}<option value={c}>{countryName(c, getLocale())}</option>{/each}
				</select>
			</label>
		{/if}
		{#if options.decades.length > 1}
			<label class="flex flex-col gap-1 text-eyebrow text-muted"
				>{m.filter_decade()}
				<select class={select} bind:value={filters.decade}>
					<option value="">{m.filter_any()}</option>
					{#each options.decades as d (d)}<option value={String(d)}>{d}s</option>{/each}
				</select>
			</label>
		{/if}
		{#if options.media.length > 1}
			<label class="flex flex-col gap-1 text-eyebrow text-muted"
				>{m.filter_media()}
				<select class={select} bind:value={filters.media}>
					<option value="">{m.filter_any()}</option>
					{#each options.media as x (x)}<option value={x}>{mediaLabel[x]()}</option>{/each}
				</select>
			</label>
		{/if}
		{#if active}
			<button class="more" onclick={() => (filters = { ...NO_FILTERS })}
				>{m.filter_clear()}</button
			>
		{/if}
	</div>
{/if}
<TestimonyGrid testimonies={shown} />
