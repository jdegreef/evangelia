<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { resourcePath, type ResourceKind } from '$lib/share';
	import { CONVERSATION_GROUPS, inGroups } from '$lib/groups';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import Cover from '$lib/components/art/Cover.svelte';

	let { data } = $props();

	const groups: [ResourceKind, () => string, () => string][] = [
		['presentation', m.share_presentations, m.share_presentations_intro],
		['conversation', m.share_conversations, m.share_conversations_intro],
		['next_steps', m.share_next_steps, m.share_next_steps_intro]
	];
	// Everyday tools come after the gospel presentations and guides.
	const tools: { href: string; icon: IconName; title: () => string; text: () => string }[] = [
		{ href: '/prayer/', icon: 'friends', title: m.prayer_link, text: m.prayer_link_text },
		{ href: '/share/daily/', icon: 'mail', title: m.daily_title, text: m.daily_link_text },
		{ href: '/share/verse-cards/', icon: 'saved', title: m.cards_title, text: m.cards_link_text },
		{ href: '/presentations/', icon: 'presentations', title: m.nav_presentations, text: m.menu_text_presentations }
	];
	const talkNames = {
		close: m.share_group_close,
		beliefs: m.share_group_beliefs,
		hurting: m.share_group_hurting,
		more: m.group_more
	};
	const ofKind = (kind: ResourceKind) => data.resources.filter((r) => r.kind === kind);
	// Three steps, in order: start a conversation, explain the good news,
	// help a next step. Each goes to its group below.
	const steps = $derived(
		(
			[
				['conversation', m.share_step_talk, m.share_step_talk_text],
				['presentation', m.share_step_explain, m.share_step_explain_text],
				['next_steps', m.share_step_next, m.share_step_next_text]
			] as [ResourceKind, () => string, () => string][]
		).filter(([kind]) => ofKind(kind).length)
	);
</script>

<Seo title={m.share_title()} description={m.share_intro()} />

<PageHead title={m.share_title()} dek={m.share_intro()} />

{#snippet cards(rows: typeof data.resources)}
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
{/snippet}

{#if data.resources.length === 0}
	<Empty />
{/if}

{#if steps.length}
	<ol class="share-steps">
		{#each steps as [kind, title, text], i (kind)}
			<li>
				<a class="card" href="#group-{kind}">
					<span class="share-step-n">{i + 1}</span>
					<span class="card-title">{title()}</span>
					<span class="card-summary">{text()}</span>
				</a>
			</li>
		{/each}
	</ol>
{/if}

{#each groups as [kind, heading, intro] (kind)}
	{@const rows = ofKind(kind)}
	{#if rows.length}
		<section class="group" id="group-{kind}">
			<h2>{heading()}</h2>
			<p class="group-intro">{intro()}</p>
			{#if kind === 'conversation'}
				{#each inGroups(CONVERSATION_GROUPS, rows) as g (g.key)}
					<h3 class="list-group">{talkNames[g.key]()}</h3>
					{@render cards(g.rows)}
				{/each}
			{:else}
				{@render cards(rows)}
			{/if}
		</section>
	{/if}
{/each}

<section class="group tools" aria-labelledby="share-tools">
	<h2 id="share-tools">{m.share_hub_tools()}</h2>
	<ul>
		{#each tools as t (t.href)}
			<li>
				<a class="card" href={localizeHref(t.href)}>
					<span class="icon-badge"><Icon name={t.icon} size={20} /></span>
					<span class="tool-title">{t.title()}</span>
					<span class="tool-text">{t.text()}</span>
				</a>
			</li>
		{/each}
	</ul>
</section>

{#if data.course}
	<a class="card course-promo" href={localizeHref(`/courses/${data.course.slug}/`)}>
		<Cover slug={data.course.slug} title={data.course.title} label={m.nav_courses()} size="sm" />
		<span class="course-promo-text">
			<span class="card-kind">{m.nav_courses()} · {m.course_lessons({ count: data.course.lessons })}</span>
			<span class="card-title">{data.course.title}</span>
			{#if data.course.summary}<span class="card-summary">{data.course.summary}</span>{/if}
		</span>
		<span class="button">{m.course_start()}</span>
	</a>
{/if}

<style>
	.tools ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(13rem, 1fr));
		gap: 12px;
		margin: 1rem 0 0;
		padding: 0;
		list-style: none;
	}
	.tools a {
		display: grid;
		align-content: start;
		gap: 4px;
		height: 100%;
		box-sizing: border-box;
	}
	.tools .icon-badge {
		margin-bottom: 6px;
	}
	.share-steps {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
		gap: 12px;
		margin: 0 0 1rem;
		padding: 0;
		list-style: none;
	}
	.share-steps a {
		height: 100%;
		box-sizing: border-box;
	}
	.share-step-n {
		font-family: var(--font-display);
		font-size: 34px;
		font-weight: 600;
		line-height: 1;
		color: var(--gold);
	}
	.course-promo {
		display: flex !important;
		flex-direction: row !important;
		align-items: center;
		gap: 20px;
		margin-top: 2.5rem;
	}
	.course-promo :global(.cover) {
		flex: none;
		width: 96px;
	}
	.course-promo-text {
		display: grid;
		gap: 4px;
		flex: 1;
	}
	@media (max-width: 639.98px) {
		.course-promo {
			flex-wrap: wrap;
		}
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
