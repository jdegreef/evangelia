<script lang="ts">
	import HelpNow from '$lib/components/HelpNow.svelte';
	import { showsHelp } from '$lib/crisis';
	import Seo from '$lib/components/Seo.svelte';
	import Cover from '$lib/components/art/Cover.svelte';
	import ReadTogether from '$lib/components/ReadTogether.svelte';
	import KeepOffline from '$lib/components/KeepOffline.svelte';
	import { renderMarkdown } from '$lib/markdown';
	import { page } from '$app/state';
	import { auth, signInUrl } from '$lib/auth.svelte';
	import { OWB_SITE_URL } from '$lib/config';
	import { planProgress, setPlanDay } from '$lib/learn';
	import { owbReadUrl } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import { getPassages } from '$lib/api';
	import type { Passage } from '$lib/types';

	let { data } = $props();
	const plan = $derived(data.plan);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const html = $derived(renderMarkdown(plan.body, getLocale(), localizeHref));
	const text = $derived(new Map(data.passages.map((p) => [p.ref, p])));
	// A long plan's text is not in the page: fetch a passage when it is opened.
	let fetched = $state<Record<string, Passage>>({});
	async function open(ref: string, event: Event) {
		if (!(event.currentTarget as HTMLDetailsElement).open || fetched[ref] || text.has(ref)) return;
		const [found] = await getPassages(fetch, [ref]);
		if (found) fetched = { ...fetched, [ref]: found };
	}

	let groupDay = $state(0);
	let completed = $state<number[] | null>(null);
	$effect(() => {
		if (auth.token) planProgress(plan.slug).then((found) => (completed = found?.completed ?? null));
	});

	async function toggle(day: number, done: boolean) {
		const found = await setPlanDay(plan.slug, day, done);
		if (found) completed = found.completed;
	}
</script>

<Seo title={plan.title} description={plan.summary} type="article" />

<article class="mx-auto max-w-2xl">
	<div class="course-head">
		<Cover slug={plan.slug} title={plan.title} label={m.nav_plans()} size="lg" />
		<header class="page-head">
			<p class="eyebrow"><a href={localizeHref('/plans/')}>{m.plans_title()}</a></p>
			<h1>{plan.title}</h1>
			{#if plan.summary}<p class="dek">{plan.summary}</p>{/if}
		</header>
	</div>
	{#if showsHelp('plans', plan.slug)}<HelpNow />{/if}
	<div class="reading">{@html html}</div>
	<KeepOffline paths={[localizeHref(`/plans/${plan.slug}/`)]} />
	<ReadTogether titles={plan.days.map((d) => d.title)} defaultPace="daily" unit="day" bind:current={groupDay} />

	<p class="no-print mt-4 text-muted">
		{#if completed}
			{m.plan_progress({ done: completed.length, total: plan.days.length })}
		{:else if !auth.token}
			<a class="button" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
		{/if}
	</p>

	<ol class="mt-8 space-y-4">
		{#each plan.days as day (day.day)}
			{@const isDone = completed?.includes(day.day) ?? false}
			<li class="panel" id={`item-${day.day}`} class:opacity-70={isDone} class:group-today={groupDay === day.day}>
				<div class="flex items-start justify-between gap-4">
					<div>
						<p class="text-small text-muted">{m.plan_day({ day: day.day })}</p>
						<h2 class="text-xl">{day.title}</h2>
					</div>
					{#if completed}
						<label class="no-print flex shrink-0 items-center gap-2 text-small">
							<input type="checkbox" checked={isDone} onchange={(e) => toggle(day.day, e.currentTarget.checked)} />
							{m.plan_mark_read()}
						</label>
					{/if}
				</div>
				<p class="mt-2 text-small">
					{#each day.passages as ref, i (ref)}
						{#if i > 0}·{/if}
						<a class="font-semibold" href={owbReadUrl(ref, getLocale(), OWB_SITE_URL)} rel="noopener"
							>{formatRef(ref, getLocale())}</a
						>
					{/each}
				</p>
				{#if day.note}<p class="mt-3 text-text">{day.note}</p>{/if}
				{#each day.passages as ref (ref)}
					{@const passage = text.get(ref) ?? fetched[ref]}
					{#if passage || data.passages.length === 0}
						<details class="mt-3" ontoggle={(e) => open(ref, e)}>
							<summary class="cursor-pointer text-small text-accent">{m.plan_show_text()}: {formatRef(ref, getLocale())}</summary>
							{#if passage}
								<blockquote class="passage mt-2">
									{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
								</blockquote>
							{/if}
						</details>
					{/if}
				{/each}
			</li>
		{/each}
	</ol>
	<p class="mt-6 text-xs text-muted">{m.scripture_credit()}</p>
</article>

<style>
	.group-today {
		border-color: var(--accent);
		box-shadow: 0 0 0 1px var(--accent);
		scroll-margin-top: calc(var(--header-h) + 1rem);
	}
</style>
