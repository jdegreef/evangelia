<script lang="ts">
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

<svelte:head>
	<title>{m.share_title()} · {m.site_name()}</title>
	<meta name="description" content={m.share_intro()} />
</svelte:head>

<h1 class="title">{m.share_title()}</h1>
<p class="intro">{m.share_intro()}</p>

{#if data.resources.length === 0}
	<p class="empty">{m.empty_list()}</p>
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
						<a href={localizeHref(resourcePath(r))}>
							<h3>{r.title}</h3>
							{#if r.summary}<p>{r.summary}</p>{/if}
							<span class="more">{m.read_more()} →</span>
						</a>
					</li>
				{/each}
			</ul>
		</section>
	{/if}
{/each}

<style>
	.title {
		font-family: var(--font-display, var(--font-serif));
		font-size: 2.25rem;
		font-weight: 600;
	}
	.intro {
		max-width: 42rem;
		margin-top: 0.5rem;
		color: var(--color-muted, rgb(31 36 48 / 0.7));
	}
	.empty {
		margin-top: 2rem;
		font-style: italic;
		color: var(--color-muted, rgb(31 36 48 / 0.7));
	}
	.group {
		margin-top: 2.5rem;
	}
	.group h2 {
		font-family: var(--font-display, var(--font-serif));
		font-size: 1.5rem;
		font-weight: 600;
	}
	.group-intro {
		margin: 0.25rem 0 1rem;
		color: var(--color-muted, rgb(31 36 48 / 0.7));
	}
	.cards {
		display: grid;
		gap: 1rem;
		grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr));
		list-style: none;
		padding: 0;
	}
	.cards a {
		display: block;
		height: 100%;
		padding: 1.25rem;
		border: 1px solid var(--color-line, rgb(31 36 48 / 0.1));
		border-radius: 12px;
		background: var(--color-surface, #fff);
		color: inherit;
		text-decoration: none;
	}
	.cards h3 {
		font-family: var(--font-display, var(--font-serif));
		font-size: 1.2rem;
		font-weight: 600;
	}
	.cards p {
		margin-top: 0.4rem;
		color: var(--color-muted, rgb(31 36 48 / 0.8));
	}
	.more {
		display: inline-block;
		margin-top: 0.75rem;
		color: var(--color-accent);
	}
</style>
