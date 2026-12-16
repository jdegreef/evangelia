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
	// Everyday tools come after the gospel presentations and guides.
	const tools = [
		{ href: '/prayer/', title: m.prayer_link, text: m.prayer_link_text },
		{ href: '/prayer-wall/', title: m.wall_title, text: m.wall_link_text },
		{ href: '/share/daily/', title: m.daily_title, text: m.daily_link_text },
		{ href: '/share/verse-cards/', title: m.cards_title, text: m.cards_link_text }
	];
	const ofKind = (kind: ResourceKind) => data.resources.filter((r) => r.kind === kind);
</script>

<Seo title={m.share_title()} description={m.share_intro()} />

<PageHead title={m.share_title()} dek={m.share_intro()} />

{#if data.resources.length === 0}
	<Empty />
{/if}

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

<section class="group tools" aria-labelledby="share-tools">
	<h2 id="share-tools">{m.share_hub_tools()}</h2>
	<ul>
		{#each tools as t (t.href)}
			<li>
				<a href={localizeHref(t.href)}>
					<span class="tool-title">{t.title()}</span>
					<span class="tool-text">{t.text()}</span>
				</a>
			</li>
		{/each}
	</ul>
</section>

<style>
	.tools ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr));
		gap: 0 1.5rem;
		margin: 1rem 0 0;
		padding: 0;
		list-style: none;
		border-top: 1px solid var(--color-line);
	}
	.tools li {
		border-bottom: 1px solid var(--color-line);
	}
	.tools a {
		display: grid;
		gap: 2px;
		padding: 12px 0;
		color: inherit;
		text-decoration: none;
	}
	.tool-title {
		font-weight: 600;
	}
	.tools a:hover .tool-title {
		color: var(--color-accent);
	}
	.tool-text {
		font-size: 0.9rem;
		color: var(--color-muted);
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
