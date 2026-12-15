<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import EntryList from '$lib/components/EntryList.svelte';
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
<h1 class="font-serif text-4xl font-semibold">{m.stories_title()}</h1>
<p class="mt-2 mb-6 text-ink/70">{m.stories_intro()}</p>
<div class="mb-8 flex flex-wrap gap-2">
	{#each themes as [value, label] (value)}
		<button
			class="rounded-full border border-ink/20 px-3 py-1 text-sm"
			class:bg-ink={theme === value}
			class:text-white={theme === value}
			onclick={() => (theme = theme === value ? null : value)}>{label()}</button
		>
	{/each}
</div>
<EntryList kind="stories" entries={shown} />
