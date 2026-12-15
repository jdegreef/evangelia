<script lang="ts">
	import { marked } from 'marked';
	import { auth } from '$lib/auth.svelte';
	import Passages from '$lib/components/Passages.svelte';
	import Quiz from '$lib/components/Quiz.svelte';
	import { courseProgress, type CourseProgress, type QuizResult } from '$lib/learn';
	import { videoEmbedUrl } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const lesson = $derived(data.lesson);
	const course = $derived(lesson.course.slug);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const html = $derived(marked.parse(lesson.body, { async: false }) as string);
	const embed = $derived(lesson.video_url ? videoEmbedUrl(lesson.video_url) : null);

	let progress = $state<CourseProgress | null>(null);
	$effect(() => {
		if (auth.token) courseProgress(course).then((found) => (progress = found));
	});
	const done = $derived(progress?.completed.includes(lesson.slug) ?? false);

	function onresult(result: QuizResult) {
		if (!result.passed || !progress) return;
		if (!progress.completed.includes(lesson.slug)) progress.completed.push(lesson.slug);
		if (result.certificate) progress.certificate = result.certificate;
	}
</script>

<svelte:head>
	<title>{lesson.title} · {lesson.course.title} · {m.site_name()}</title>
	{#if lesson.summary}<meta name="description" content={lesson.summary} />{/if}
</svelte:head>

<article class="mx-auto max-w-2xl">
	<p class="text-sm text-ink/60">
		<a class="underline" href={localizeHref(`/courses/${course}/`)}>{lesson.course.title}</a> ·
		{m.lesson_of({ number: lesson.number, count: lesson.count })} · {m.minutes_short({ minutes: lesson.minutes })}
		{#if done}· <span class="font-semibold text-accent">✓ {m.lesson_done()}</span>{/if}
	</p>
	<h1 class="mt-2 font-serif text-4xl font-semibold">{lesson.title}</h1>
	{#if lesson.summary}<p class="mt-4 text-lg text-ink/80">{lesson.summary}</p>{/if}

	{#if embed}
		<div class="mt-8 aspect-video overflow-hidden rounded-lg bg-ink/5">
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

	<div class="prose-body mt-8 font-serif text-lg">{@html html}</div>

	<Passages passages={data.passages} heading={m.lesson_read_first()} />

	<Quiz {course} lesson={lesson.slug} questions={lesson.questions} {done} {onresult} />

	{#if progress?.certificate}
		<div class="no-print mt-6 rounded-lg bg-accent/10 p-5">
			<p class="font-semibold">{m.lesson_course_done()}</p>
			<a class="mt-2 inline-block text-accent underline" href={localizeHref(`/certificate/?code=${progress.certificate.code}`)}
				>{m.certificate_view()} →</a
			>
		</div>
	{/if}

	<nav class="no-print mt-10 flex flex-wrap justify-between gap-4 border-t border-ink/10 pt-6">
		{#if lesson.previous}
			<a class="text-accent" href={localizeHref(`/courses/${course}/${lesson.previous.slug}/`)}
				>← {m.lesson_previous()}: {lesson.previous.title}</a
			>
		{:else}
			<a class="text-accent" href={localizeHref(`/courses/${course}/`)}>← {m.lesson_back()}</a>
		{/if}
		{#if lesson.next}
			<a class="text-accent" href={localizeHref(`/courses/${course}/${lesson.next.slug}/`)}
				>{m.lesson_next()}: {lesson.next.title} →</a
			>
		{:else}
			<a class="text-accent" href={localizeHref(`/courses/${course}/`)}>{m.lesson_back()} →</a>
		{/if}
	</nav>
</article>
