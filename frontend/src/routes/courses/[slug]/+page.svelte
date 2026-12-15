<script lang="ts">
	import { marked } from 'marked';
	import { page } from '$app/state';
	import { auth, signInUrl } from '$lib/auth.svelte';
	import Passages from '$lib/components/Passages.svelte';
	import { courseProgress, type CourseProgress } from '$lib/learn';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const course = $derived(data.course);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const html = $derived(marked.parse(course.body, { async: false }) as string);
	const minutes = $derived(course.lessons.reduce((sum, l) => sum + l.minutes, 0));

	let progress = $state<CourseProgress | null>(null);
	$effect(() => {
		if (auth.token) courseProgress(course.slug).then((found) => (progress = found));
	});
	const done = (slug: string) => progress?.completed.includes(slug) ?? false;
	const nextLesson = $derived(course.lessons.find((l) => !done(l.slug)) ?? course.lessons[0]);
</script>

<svelte:head>
	<title>{course.title} · {m.site_name()}</title>
	{#if course.summary}<meta name="description" content={course.summary} />{/if}
</svelte:head>

<article class="mx-auto max-w-2xl">
	<p class="text-sm text-ink/60">
		<a class="underline" href={localizeHref('/courses/')}>{m.courses_title()}</a> ·
		{m.course_lessons({ count: course.lessons.length })} · {m.course_minutes({ minutes })}
	</p>
	<h1 class="mt-2 font-serif text-4xl font-semibold">{course.title}</h1>
	{#if course.summary}<p class="mt-4 text-lg text-ink/80">{course.summary}</p>{/if}

	<div class="no-print mt-6 rounded-lg bg-white p-5">
		{#if progress?.certificate}
			<p class="font-semibold">{m.course_certificate_ready()}</p>
			<a
				class="mt-2 inline-block text-accent underline"
				href={localizeHref(`/certificate/?code=${progress.certificate.code}`)}>{m.certificate_view()} →</a
			>
		{:else if progress}
			<p>{m.course_progress({ done: progress.completed.length, total: course.lessons.length })}</p>
		{:else if !auth.token}
			<p class="text-ink/80">{m.course_sign_in_prompt()}</p>
			<a class="mt-2 inline-block text-accent underline" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
		{/if}
		{#if nextLesson}
			<a
				class="mt-4 inline-block rounded-lg bg-accent px-5 py-2 text-white"
				href={localizeHref(`/courses/${course.slug}/${nextLesson.slug}/`)}
				>{progress?.completed.length ? m.course_continue() : m.course_start()} →</a
			>
		{/if}
	</div>

	<div class="prose-body mt-8 font-serif text-lg">{@html html}</div>

	<h2 class="mt-10 mb-4 text-2xl font-semibold">{m.course_lessons_heading()}</h2>
	<ol class="space-y-3">
		{#each course.lessons as lesson, i (lesson.slug)}
			<li class="rounded-lg border border-ink/10 bg-white p-4">
				<a href={localizeHref(`/courses/${course.slug}/${lesson.slug}/`)} class="flex items-start gap-4">
					<span
						class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-semibold {done(lesson.slug)
							? 'bg-accent text-white'
							: 'bg-ink/10'}"
						aria-label={done(lesson.slug) ? m.lesson_done() : undefined}>{done(lesson.slug) ? '✓' : i + 1}</span
					>
					<span>
						<span class="block font-semibold">{lesson.title}</span>
						{#if lesson.summary}<span class="block text-ink/70">{lesson.summary}</span>{/if}
						<span class="text-sm text-ink/50">{m.minutes_short({ minutes: lesson.minutes })}</span>
					</span>
				</a>
			</li>
		{/each}
	</ol>

	<Passages passages={data.passages} />
</article>
