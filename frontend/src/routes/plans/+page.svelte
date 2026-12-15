<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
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
	<p class="empty">{m.empty_list()}</p>
{:else}
	<ul class="cards">
		{#each data.plans as plan (plan.slug)}
			<li>
				<a href={localizeHref(`/plans/${plan.slug}/`)} class="card">
					<span class="card-kind">{audiences[plan.audience]?.() ?? ''}</span>
					<span class="card-title">{plan.title}</span>
					{#if plan.summary}<span class="card-summary">{plan.summary}</span>{/if}
					<span class="card-meta">{m.plan_days({ count: plan.days })}</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}
