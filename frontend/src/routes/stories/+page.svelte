<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';

	let { data } = $props();

	const themes = [
		['evangelism', m.story_theme_evangelism],
		['prayer', m.story_theme_prayer],
		['miracle', m.story_theme_miracle],
		['conversion', m.story_theme_conversion]
	] as const;
	let theme = $state<string | null>(null);
	const shown = $derived(theme ? data.entries.filter((e) => e.theme === theme) : data.entries);
</script>

<Seo title={m.stories_title()} description={m.stories_intro()} />
<PageHead title={m.stories_title()} dek={m.stories_intro()} />
<div class="mb-8 flex flex-wrap gap-2">
	{#each themes as [value, label] (value)}
		<button class="pill" aria-pressed={theme === value} onclick={() => (theme = theme === value ? null : value)}
			>{label()}</button
		>
	{/each}
</div>
<EntryList kind="stories" entries={shown} />
