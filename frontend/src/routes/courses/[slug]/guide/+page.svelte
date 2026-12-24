<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { keyPoints, sessionMinutes, talkQuestions } from '$lib/leaderGuide';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';

	let { data } = $props();
	const course = $derived(data.course);
</script>

<Seo title={m.guide_title({ course: course.title })} description={m.guide_intro()} />

<article class="guide mx-auto max-w-2xl">
	<PageHead eyebrow={m.guide_eyebrow()} title={course.title} dek={m.guide_intro()} />
	<p class="no-print flex flex-wrap gap-2">
		<button type="button" class="button" onclick={() => window.print()}>{m.print()}</button>
		<a class="button ghost" href={localizeHref(`/courses/${course.slug}/`)}>{m.guide_back()}</a>
	</p>

	<section class="panel mt-8">
		<h2 class="panel-label">{m.guide_how()}</h2>
		<ol class="how">
			<li>{m.guide_how_1()}</li>
			<li>{m.guide_how_2()}</li>
			<li>{m.guide_how_3()}</li>
			<li>{m.guide_how_4()}</li>
		</ol>
	</section>

	{#each data.lessons as lesson, i (lesson.slug)}
		{@const points = keyPoints(lesson.body)}
		{@const talk = talkQuestions(lesson)}
		<section class="session">
			<p class="eyebrow">{m.guide_week({ number: i + 1 })} · {m.guide_minutes({ minutes: sessionMinutes(lesson.minutes) })}</p>
			<h2>{lesson.title}</h2>
			{#if lesson.summary}<p class="dek-sm">{lesson.summary}</p>{/if}

			<h3>{m.guide_before()}</h3>
			<p>
				{m.guide_before_text()}
				<a href={localizeHref(`/courses/${course.slug}/${lesson.slug}/`)}>{lesson.title}</a>.
			</p>

			{#if lesson.passages.length}
				<h3>{m.guide_read()}</h3>
				{#each lesson.passages as ref (ref)}
					{@const p = data.passages[ref]}
					{#if p}
						<blockquote class="passage">
							{#each p.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
							<cite><a href={owbUrl(ref, getLocale())}>{formatRef(ref, getLocale())}</a></cite>
						</blockquote>
					{:else}
						<p><a href={owbUrl(ref, getLocale())}>{formatRef(ref, getLocale())}</a></p>
					{/if}
				{/each}
			{/if}

			{#if points.length}
				<h3>{m.guide_points()}</h3>
				<ul>
					{#each points as point (point)}<li>{point}</li>{/each}
				</ul>
			{/if}

			<h3>{m.guide_talk()}</h3>
			<ol>
				<li>{m.guide_talk_open()}</li>
				{#each talk as question (question)}<li>{question}</li>{/each}
				<li>{m.guide_talk_apply()}</li>
			</ol>

			<h3>{m.guide_pray()}</h3>
			<p>{m.guide_pray_text()}</p>
		</section>
	{/each}

	<p class="text-small text-muted mt-8">{m.scripture_credit()}</p>
</article>

<style>
	.how {
		padding-inline-start: 1.25rem;
		list-style: decimal;
	}
	.how li + li {
		margin-top: 0.35rem;
	}
	.session {
		margin-top: 3rem;
		padding-top: 2rem;
		border-top: 1px solid var(--line);
		break-before: page;
	}
	.session h2 {
		font-family: var(--font-display);
		font-size: var(--text-h2);
		font-weight: 600;
	}
	.session h3 {
		margin: 1.5rem 0 0.5rem;
		font-family: var(--font-sans);
		font-size: 0.8rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--accent);
	}
	.session ul {
		padding-inline-start: 1.25rem;
		list-style: disc;
	}
	.session ol {
		padding-inline-start: 1.25rem;
		list-style: decimal;
	}
	.session li + li {
		margin-top: 0.35rem;
	}
	.dek-sm {
		margin-top: 0.25rem;
		color: var(--muted);
	}
	@media print {
		.session:first-of-type {
			break-before: auto;
		}
	}
</style>
