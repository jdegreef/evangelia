<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Cover from '$lib/components/art/Cover.svelte';
	import Empty from '$lib/components/Empty.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();

	const audiences: Record<string, () => string> = {
		seekers: m.audience_seekers,
		new_believers: m.audience_new_believers,
		everyone: m.audience_everyone
	};
	// Filters by who a plan is for and how long it runs, in the browser over
	// the prerendered list.
	let audience = $state('');
	let short = $state(false);
	const present = $derived(Object.keys(audiences).filter((a) => data.plans.some((p) => p.audience === a)));
	const shown = $derived(data.plans.filter((p) => (!audience || p.audience === audience) && (!short || p.days <= 7)));
</script>

<Seo title={m.plans_title()} description={m.plans_intro()} />

<PageHead title={m.plans_title()} dek={m.plans_intro()} />

{#if data.plans.length === 0}
	<Empty />
{:else}
	<div class="pill-row plan-filters" role="group" aria-label={m.plans_filter()}>
		<button type="button" class="pill" aria-pressed={!audience && !short} onclick={() => ((audience = ''), (short = false))}
			>{m.testimony_category_all()}</button
		>
		{#if present.length > 1}
			{#each present as a (a)}
				<button type="button" class="pill" aria-pressed={audience === a} onclick={() => (audience = audience === a ? '' : a)}
					>{audiences[a]()}</button
				>
			{/each}
		{/if}
		<button type="button" class="pill" aria-pressed={short} onclick={() => (short = !short)}>{m.plans_week_or_less()}</button>
	</div>
	<ul class="shelf">
		{#each shown as plan (plan.slug)}
			<li>
				<a href={localizeHref(`/plans/${plan.slug}/`)} class="cover-item">
					<Cover slug={plan.slug} title={plan.title} label={m.plan_days({ count: plan.days })} />
					<span class="card-kind">{audiences[plan.audience]?.() ?? ''}</span>
					<span class="card-title">{plan.title}</span>
					{#if plan.summary}<span class="card-summary">{plan.summary}</span>{/if}
					<span class="card-meta">{m.plan_days({ count: plan.days })} · {m.plans_minutes_day()}</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}

<style>
	.plan-filters {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-bottom: 24px;
	}
	.plan-filters [aria-pressed='true'] {
		border-color: var(--accent);
		background: var(--accent-soft);
		color: var(--accent);
	}
</style>
