<script lang="ts">
	import { onMount } from 'svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { loadSaved, removeSaved, saved } from '$lib/saved.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	onMount(loadSaved);
	const sections: Record<string, () => string> = {
		questions: m.nav_questions,
		testimonies: m.nav_testimonies,
		articles: m.nav_articles,
		guides: m.nav_guides,
		share: m.nav_share,
		'next-steps': m.nav_share,
		courses: m.nav_courses,
		plans: m.nav_plans,
		presentations: m.nav_presentations
	};
</script>

<Seo title={m.saved_title()} description={m.saved_intro()} noindex />
<PageHead title={m.saved_title()} dek={m.saved_intro()} />

{#if saved.loaded}
	{#if saved.items.length}
		<ul class="cards">
			{#each saved.items as item (item.path)}
				<li class="card saved-item">
					<span class="card-kind">{sections[item.section]?.() ?? m.saved_other()}</span>
					<a class="card-title" href={item.path}>{item.title}</a>
					<button type="button" class="saved-remove" onclick={() => removeSaved(item.path)}
						>{m.saved_remove()}</button
					>
				</li>
			{/each}
		</ul>
	{:else}
		<p class="empty">{m.saved_empty()}</p>
		<a class="button mt-4" href={localizeHref('/questions/')}>{m.nav_questions()} <span class="flip">→</span></a>
	{/if}
{/if}

<style>
	.saved-item {
		position: relative;
	}
	.saved-remove {
		align-self: flex-start;
		margin-top: 0.5rem;
		padding: 0;
		font: inherit;
		font-size: 0.875rem;
		color: var(--muted);
		text-decoration: underline;
		background: none;
		border: 0;
		cursor: pointer;
	}
</style>
