<script lang="ts">
	import { page } from '$app/state';
	import Seo from '$lib/components/Seo.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import { SITE_URL } from '$lib/config';
	import { FIRST_WEEK, HARD_DAYS, type HardDayKey } from '$lib/newFaith';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';

	let { data } = $props();

	const steps = {
		next_steps: [m.new_step_next_steps, m.new_step_next_steps_text],
		plan: [m.new_step_plan, m.new_step_plan_text],
		why: [m.new_step_why, m.new_step_why_text],
		questions: [m.new_step_questions, m.new_step_questions_text]
	} as const;
	const answers: Record<HardDayKey, () => string> = {
		doubt: m.new_hard_doubt,
		guilt: m.new_hard_guilt,
		fell: m.new_hard_fell,
		alone: m.new_hard_alone,
		family: m.new_hard_family,
		prayer: m.new_hard_prayer
	};
	const words: Record<HardDayKey, () => string> = {
		doubt: m.new_hard_doubt_text,
		guilt: m.new_hard_guilt_text,
		fell: m.new_hard_fell_text,
		alone: m.new_hard_alone_text,
		family: m.new_hard_family_text,
		prayer: m.new_hard_prayer_text
	};
	let chosen = $state<HardDayKey | null>(null);
	const day = $derived(HARD_DAYS.find((d) => d.key === chosen));
	const passage = $derived(day ? data.passages[day.ref] : undefined);
</script>

<Seo title={m.new_title()} description={m.new_intro()} />

<div class="mx-auto max-w-2xl">
<header class="page-head">
	<p class="eyebrow">{m.new_eyebrow()}</p>
	<h1>{m.new_title()}</h1>
	<p class="dek">{m.new_intro()}</p>
</header>

	<section aria-labelledby="first-week">
		<h2 id="first-week" class="panel-label">{m.new_first_week()}</h2>
		<ol class="new-steps">
			{#each FIRST_WEEK as step, i (step.key)}
				<li>
					<a class="card new-step" href={localizeHref(step.href)}>
						<span class="new-num" aria-hidden="true">{i + 1}</span>
						<span>
							<span class="card-title">{steps[step.key][0]()}</span>
							<span class="card-summary">{steps[step.key][1]()}</span>
						</span>
					</a>
				</li>
			{/each}
		</ol>
	</section>

	<section class="panel mt-10" aria-labelledby="hard-day">
		<h2 id="hard-day" class="panel-label">{m.new_hard_title()}</h2>
		<p class="mb-3">{m.new_hard_question()}</p>
		<div class="flex flex-wrap gap-2" role="group" aria-label={m.new_hard_question()}>
			{#each HARD_DAYS as d (d.key)}
				<button
					type="button"
					class="pill"
					aria-pressed={chosen === d.key}
					onclick={() => (chosen = chosen === d.key ? null : d.key)}>{answers[d.key]()}</button
				>
			{/each}
		</div>
		{#if day}
			<div class="mt-5" aria-live="polite">
				<p>{words[day.key]()}</p>
				{#if passage}
					<blockquote class="passage">
						{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
						<cite><a href={owbUrl(passage.ref, getLocale())}>{formatRef(passage.ref, getLocale())}</a></cite>
					</blockquote>
				{/if}
				{#if day.questions.some((s) => data.questions[s])}<p class="text-small text-muted mt-3">{m.new_hard_more()}</p>{/if}
				<ul class="mt-2 flex flex-wrap gap-2">
					{#each day.questions.filter((s) => data.questions[s]) as slug (slug)}
						<li><a class="pill" href={localizeHref(`/questions/${slug}/`)}>{data.questions[slug]}</a></li>
					{/each}
				</ul>
			</div>
		{/if}
	</section>

	<section class="mt-10" aria-labelledby="new-church">
		<h2 id="new-church" class="font-display text-h2">{m.new_church_title()}</h2>
		<p class="mt-2">{m.new_church_text()}</p>
		<p class="mt-3"><a class="pill" href={localizeHref('/follow/#talk')}>{m.follow_talk_link()} <span class="flip">→</span></a></p>
	</section>

	<p class="text-small text-muted mt-8">{m.scripture_credit()}</p>
	<ShareBar url={SITE_URL + page.url.pathname} title={m.new_title()} heading={m.new_share_heading()} message={m.new_share_message()} />
</div>

<style>
	.new-steps {
		display: grid;
		gap: 0.75rem;
		list-style: none;
		padding: 0;
	}
	.new-step {
		display: flex;
		flex-direction: row;
		gap: 1rem;
		align-items: flex-start;
		text-decoration: none;
	}
	.new-step .card-summary {
		display: block;
	}
	.new-num {
		flex: none;
		display: grid;
		place-items: center;
		width: 2rem;
		height: 2rem;
		border-radius: 999px;
		background: var(--accent-soft);
		color: var(--accent);
		font-family: var(--font-display);
		font-weight: 600;
	}
	button.pill[aria-pressed='true'] {
		background: var(--accent);
		color: var(--accent-contrast);
		border-color: var(--accent);
	}
</style>
