<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();

	const audiences: Record<string, () => string> = {
		seekers: m.audience_seekers,
		new_believers: m.audience_new_believers,
		everyone: m.audience_everyone
	};
</script>

<svelte:head>
	<title>{m.plans_title()} · {m.site_name()}</title>
	<meta name="description" content={m.plans_intro()} />
</svelte:head>

<h1 class="font-serif text-4xl font-semibold">{m.plans_title()}</h1>
<p class="mt-2 mb-8 max-w-2xl text-ink/70">{m.plans_intro()}</p>

{#if data.plans.length === 0}
	<p class="text-ink/70 italic">{m.empty_list()}</p>
{:else}
	<ul class="grid gap-4 sm:grid-cols-2">
		{#each data.plans as plan (plan.slug)}
			<li class="rounded-lg border border-ink/10 bg-white p-5">
				<a href={localizeHref(`/plans/${plan.slug}/`)} class="block">
					<p class="text-sm text-ink/60">
						{audiences[plan.audience]?.() ?? ''} · {m.plan_days({ count: plan.days })}
					</p>
					<h2 class="mt-1 font-serif text-2xl font-semibold">{plan.title}</h2>
					{#if plan.summary}<p class="mt-2 text-ink/80">{plan.summary}</p>{/if}
					<span class="mt-3 inline-block text-accent">{m.read_more()} →</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}
