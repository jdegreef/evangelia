<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { resourcePath, type ResourceKind } from '$lib/share';

	let { data } = $props();

	const groups: [ResourceKind, () => string, () => string][] = [
		['presentation', m.share_presentations, m.share_presentations_intro],
		['conversation', m.share_conversations, m.share_conversations_intro],
		['next_steps', m.share_next_steps, m.share_next_steps_intro]
	];
	const ofKind = (kind: ResourceKind) => data.resources.filter((r) => r.kind === kind);
</script>

<Seo title={m.share_title()} description={m.share_intro()} />

<PageHead title={m.share_title()} dek={m.share_intro()} />

{#if data.resources.length === 0}
	<Empty />
{/if}

<a class="card prayer-card" href={localizeHref('/prayer/')}>
	<span class="card-title">{m.prayer_link()}</span>
	<span class="card-summary">{m.prayer_link_text()}</span>
</a>
<a class="card prayer-card" href={localizeHref('/prayer-wall/')}>
	<span class="card-title">{m.wall_title()}</span>
	<span class="card-summary">{m.wall_link_text()}</span>
</a>
<a class="card prayer-card" href={localizeHref('/share/daily/')}>
	<span class="card-title">{m.daily_title()}</span>
	<span class="card-summary">{m.daily_link_text()}</span>
</a>
<a class="card prayer-card" href={localizeHref('/share/verse-cards/')}>
	<span class="card-title">{m.cards_title()}</span>
	<span class="card-summary">{m.cards_link_text()}</span>
</a>

{#each groups as [kind, heading, intro] (kind)}
	{@const rows = ofKind(kind)}
	{#if rows.length}
		<section class="group">
			<h2>{heading()}</h2>
			<p class="group-intro">{intro()}</p>
			<ul class="cards">
				{#each rows as r (r.slug)}
					<li>
						<a class="card" href={localizeHref(resourcePath(r))}>
							<span class="card-title">{r.title}</span>
							{#if r.summary}<span class="card-summary">{r.summary}</span>{/if}
						</a>
					</li>
				{/each}
			</ul>
		</section>
	{/if}
{/each}

<style>
	.prayer-card {
		margin-top: 1.5rem;
		max-width: 36rem;
	}
	.group {
		margin-top: 2.5rem;
	}
	.group h2 {
		font-family: var(--font-display);
		font-size: var(--text-h2);
		font-weight: 600;
	}
	.group-intro {
		margin: 0.25rem 0 1rem;
		color: var(--color-muted);
	}
</style>
