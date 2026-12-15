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
</script>

<Seo title={m.plans_title()} description={m.plans_intro()} />

<PageHead title={m.plans_title()} dek={m.plans_intro()} />

{#if data.plans.length === 0}
	<Empty />
{:else}
	<ul class="shelf">
		{#each data.plans as plan (plan.slug)}
			<li>
				<a href={localizeHref(`/plans/${plan.slug}/`)} class="cover-item">
					<Cover slug={plan.slug} title={plan.title} label={m.plan_days({ count: plan.days })} />
					<span class="card-kind">{audiences[plan.audience]?.() ?? ''}</span>
					<span class="card-title">{plan.title}</span>
					{#if plan.summary}<span class="card-summary">{plan.summary}</span>{/if}
					<span class="card-meta">{m.plan_days({ count: plan.days })}</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}
