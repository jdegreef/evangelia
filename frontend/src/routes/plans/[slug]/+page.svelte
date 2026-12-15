<script lang="ts">
	import { marked } from 'marked';
	import { page } from '$app/state';
	import { auth, signInUrl } from '$lib/auth.svelte';
	import { OWB_SITE_URL } from '$lib/config';
	import { planProgress, setPlanDay } from '$lib/learn';
	import { owbReadUrl } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';

	let { data } = $props();
	const plan = $derived(data.plan);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const html = $derived(marked.parse(plan.body, { async: false }) as string);
	const text = $derived(new Map(data.passages.map((p) => [p.ref, p])));

	let completed = $state<number[] | null>(null);
	$effect(() => {
		if (auth.token) planProgress(plan.slug).then((found) => (completed = found?.completed ?? null));
	});

	async function toggle(day: number, done: boolean) {
		const found = await setPlanDay(plan.slug, day, done);
		if (found) completed = found.completed;
	}
</script>

<svelte:head>
	<title>{plan.title} · {m.site_name()}</title>
	{#if plan.summary}<meta name="description" content={plan.summary} />{/if}
</svelte:head>

<article class="mx-auto max-w-2xl">
	<h1 class="font-serif text-4xl font-semibold">{plan.title}</h1>
	{#if plan.summary}<p class="mt-4 text-lg text-ink/80">{plan.summary}</p>{/if}
	<div class="prose-body mt-6 font-serif text-lg">{@html html}</div>

	<p class="no-print mt-4 text-ink/70">
		{#if completed}
			{m.plan_progress({ done: completed.length, total: plan.days.length })}
		{:else if !auth.token}
			<a class="text-accent underline" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
		{/if}
	</p>

	<ol class="mt-8 space-y-4">
		{#each plan.days as day (day.day)}
			{@const isDone = completed?.includes(day.day) ?? false}
			<li class="rounded-lg border border-ink/10 bg-white p-5" class:opacity-70={isDone}>
				<div class="flex items-start justify-between gap-4">
					<div>
						<p class="text-sm text-ink/60">{m.plan_day({ day: day.day })}</p>
						<h2 class="font-serif text-xl font-semibold">{day.title}</h2>
					</div>
					{#if completed}
						<label class="no-print flex shrink-0 items-center gap-2 text-sm">
							<input type="checkbox" checked={isDone} onchange={(e) => toggle(day.day, e.currentTarget.checked)} />
							{m.plan_mark_read()}
						</label>
					{/if}
				</div>
				<p class="mt-2 text-sm">
					{#each day.passages as ref, i (ref)}
						{#if i > 0}·{/if}
						<a class="text-accent underline" href={owbReadUrl(ref, getLocale(), OWB_SITE_URL)} rel="noopener"
							>{formatRef(ref, getLocale())}</a
						>
					{/each}
				</p>
				{#if day.note}<p class="mt-3 text-ink/80">{day.note}</p>{/if}
				{#each day.passages as ref (ref)}
					{@const passage = text.get(ref)}
					{#if passage}
						<details class="mt-3">
							<summary class="cursor-pointer text-sm text-accent">{m.plan_show_text()}: {formatRef(ref, getLocale())}</summary>
							<blockquote class="mt-2 font-serif">
								{#each passage.verses as v (v.verse)}<sup class="text-ink/50">{v.verse}</sup>&nbsp;{v.text}
								{/each}
							</blockquote>
						</details>
					{/if}
				{/each}
			</li>
		{/each}
	</ol>
	<p class="mt-6 text-xs text-ink/50">{m.scripture_credit()}</p>
</article>
