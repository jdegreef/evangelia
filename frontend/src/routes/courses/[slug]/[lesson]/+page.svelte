<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import ReadingProgress from '$lib/components/ReadingProgress.svelte';
	import { readingMinutes } from '$lib/reading';
	import { marked } from 'marked';
	import { auth } from '$lib/auth.svelte';
	import Passages from '$lib/components/Passages.svelte';
	import Quiz from '$lib/components/Quiz.svelte';
	import { claimDeviceProgress } from '$lib/deviceProgress';
	import { courseProgress, type CourseProgress, type QuizResult } from '$lib/learn';
	import { videoEmbedUrl } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const lesson = $derived(data.lesson);
	const course = $derived(lesson.course.slug);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const html = $derived(marked.parse(lesson.body, { async: false }) as string);
	const minutes = $derived(readingMinutes(lesson.body));
	const embed = $derived(lesson.video_url ? videoEmbedUrl(lesson.video_url) : null);

	let progress = $state<CourseProgress | null>(null);
	$effect(() => {
		if (auth.token)
			claimDeviceProgress(course)
				.then(() => courseProgress(course))
				.then((found) => (progress = found));
	});
	const done = $derived(progress?.completed.includes(lesson.slug) ?? false);

	function onresult(result: QuizResult) {
		if (!result.passed || !progress) return;
		if (!progress.completed.includes(lesson.slug)) progress.completed.push(lesson.slug);
		if (result.certificate) progress.certificate = result.certificate;
	}
</script>

<Seo title={`${lesson.title} · ${lesson.course.title}`} description={lesson.summary} type="article" />

<ReadingProgress {minutes} />

<article class="reading-layout">
	<header class="page-head">
		<p class="eyebrow"><a href={localizeHref(`/courses/${course}/`)}>{lesson.course.title}</a></p>
		<h1>{lesson.title}</h1>
		{#if lesson.summary}<p class="dek">{lesson.summary}</p>{/if}
		<p class="mt-4 text-small text-muted">
			{m.lesson_of({ number: lesson.number, count: lesson.count })} · {m.minutes_short({ minutes: lesson.minutes })}
			{#if done}· <span class="font-semibold text-accent">✓ {m.lesson_done()}</span>{/if}
		</p>
	</header>

	{#if embed}
		<div class="mb-8 aspect-video overflow-hidden rounded-[12px] bg-surface-2">
			<iframe
				class="h-full w-full"
				src={embed}
				title={lesson.title}
				loading="lazy"
				allow="encrypted-media; picture-in-picture; fullscreen"
				referrerpolicy="strict-origin-when-cross-origin"
			></iframe>
		</div>
	{:else if lesson.video_url}
		<p class="mt-6"><a class="text-accent underline" href={lesson.video_url} rel="noopener">{lesson.video_url}</a></p>
	{/if}

	<div class="reading dropcap">{@html html}</div>

	<aside class="reading-aside"><Passages passages={data.passages} heading={m.lesson_read_first()} /></aside>

	<Quiz {course} lesson={lesson.slug} questions={lesson.questions} {done} {onresult} />

	{#if progress?.certificate}
		<div class="no-print mt-6 panel bg-accent-soft">
			<p class="font-semibold">{m.lesson_course_done()}</p>
			<a class="mt-2 inline-block font-semibold" href={localizeHref(`/certificate/?code=${progress.certificate.code}`)}
				>{m.certificate_view()} <span class="flip">→</span></a
			>
		</div>
	{/if}

	<nav class="no-print mt-10 flex flex-wrap justify-between gap-4 border-t border-line pt-6">
		{#if lesson.previous}
			<a class="font-semibold" href={localizeHref(`/courses/${course}/${lesson.previous.slug}/`)}
				><span class="flip">←</span> {m.lesson_previous()}: {lesson.previous.title}</a
			>
		{:else}
			<a class="font-semibold" href={localizeHref(`/courses/${course}/`)}><span class="flip">←</span> {m.lesson_back()}</a>
		{/if}
		{#if lesson.next}
			<a class="font-semibold" href={localizeHref(`/courses/${course}/${lesson.next.slug}/`)}
				>{m.lesson_next()}: {lesson.next.title} <span class="flip">→</span></a
			>
		{:else}
			<a class="font-semibold" href={localizeHref(`/courses/${course}/`)}>{m.lesson_back()} <span class="flip">→</span></a>
		{/if}
	</nav>
</article>
