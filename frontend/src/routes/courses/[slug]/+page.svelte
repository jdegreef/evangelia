<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import Cover from '$lib/components/art/Cover.svelte';
	import ReadTogether from '$lib/components/ReadTogether.svelte';
	import KeepOffline from '$lib/components/KeepOffline.svelte';
	import { renderMarkdown } from '$lib/markdown';
	import { page } from '$app/state';
	import { auth, signInUrl } from '$lib/auth.svelte';
	import Passages from '$lib/components/Passages.svelte';
	import { claimDeviceProgress, deviceDone } from '$lib/deviceProgress';
	import { courseProgress, type CourseProgress } from '$lib/learn';
	import { onMount } from 'svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SITE_URL } from '$lib/config';
	import { breadcrumbLd, courseLd, graphLd } from '$lib/seo';

	let { data } = $props();
	const course = $derived(data.course);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const html = $derived(renderMarkdown(course.body, getLocale(), localizeHref));
	const minutes = $derived(course.lessons.reduce((sum, l) => sum + l.minutes, 0));

	let groupLesson = $state(0);
	let progress = $state<CourseProgress | null>(null);
	$effect(() => {
		if (auth.token)
			claimDeviceProgress(course.slug)
				.then(() => courseProgress(course.slug))
				.then((found) => (progress = found));
	});
	// Lessons passed before signing in ($lib/deviceProgress).
	let onDevice = $state<string[]>([]);
	onMount(() => (onDevice = deviceDone(course.slug)));
	const done = (slug: string) => (progress ? progress.completed.includes(slug) : onDevice.includes(slug));
	const nextLesson = $derived(course.lessons.find((l) => !done(l.slug)) ?? course.lessons[0]);
</script>

<Seo
	title={`${course.title} · ${m.course_free_online()}`}
	description={course.summary}
	type="article"
	jsonLd={graphLd(
		courseLd({
			siteUrl: SITE_URL,
			url: SITE_URL + page.url.pathname,
			title: course.title,
			summary: course.summary,
			language: getLocale(),
			minutes,
			lessons: course.lessons
		}),
		breadcrumbLd(SITE_URL, getLocale(), m.nav_home(), [
			{ name: m.courses_title(), path: '/courses/' },
			{ name: course.title, path: `/courses/${course.slug}/` }
		])
	)}
/>

<article class="mx-auto max-w-2xl">
	<div class="course-head">
		<Cover slug={course.slug} title={course.title} label={m.nav_courses()} size="lg" />
		<header class="page-head">
			<p class="eyebrow"><a href={localizeHref('/courses/')}>{m.courses_title()}</a></p>
			<h1>{course.title}</h1>
			{#if course.summary}<p class="dek">{course.summary}</p>{/if}
			<p class="mt-4 text-small text-muted">
				{m.course_lessons({ count: course.lessons.length })} · {m.course_minutes({ minutes })}
			</p>
		</header>
	</div>

	<div class="no-print panel">
		{#if progress?.certificate}
			<p class="font-semibold">{m.course_certificate_ready()}</p>
			<a
				class="mt-2 inline-block font-semibold"
				href={localizeHref(`/certificate/?code=${progress.certificate.code}`)}>{m.certificate_view()} <span class="flip">→</span></a
			>
		{:else if progress}
			<p>{m.course_progress({ done: progress.completed.length, total: course.lessons.length })}</p>
		{:else if !auth.token && onDevice.length}
			<p class="text-text">{m.course_device_progress({ done: onDevice.length, total: course.lessons.length })}</p>
			<a class="mt-2 inline-block font-semibold" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
		{:else if !auth.token}
			<p class="text-text">{m.course_sign_in_prompt()}</p>
			<a class="mt-2 inline-block font-semibold" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()}</a>
		{/if}
		{#if nextLesson}
			<a
				class="button mt-4"
				href={localizeHref(`/courses/${course.slug}/${nextLesson.slug}/`)}
				>{progress?.completed.length || (!progress && onDevice.length) ? m.course_continue() : m.course_start()} <span class="flip">→</span></a
			>
		{/if}
	</div>

	<KeepOffline
		paths={[localizeHref(`/courses/${course.slug}/`), ...course.lessons.map((l) => localizeHref(`/courses/${course.slug}/${l.slug}/`))]}
	/>
	<p class="no-print mt-3"><a class="pill" href={localizeHref(`/courses/${course.slug}/guide/`)}>{m.guide_link()} <span class="flip">→</span></a></p>
	<ReadTogether titles={course.lessons.map((l) => l.title)} defaultPace="weekly" unit="lesson" bind:current={groupLesson} />

	<div class="reading mt-8">{@html html}</div>

	<h2 class="mt-12 mb-4 text-2xl">{m.course_lessons_heading()}</h2>
	<ol class="grid gap-3">
		{#each course.lessons as lesson, i (lesson.slug)}
			<li id={`item-${i + 1}`}>
				<a href={localizeHref(`/courses/${course.slug}/${lesson.slug}/`)} class="card" class:group-today={groupLesson === i + 1}>
					<span class="card-kind">
						{m.lesson_of({ number: i + 1, count: course.lessons.length })} · {m.minutes_short({
							minutes: lesson.minutes
						})}
						{#if done(lesson.slug)}<span class="text-accent"> · ✓ {m.lesson_done()}</span>{/if}
					</span>
					<span class="card-title">{lesson.title}</span>
					{#if lesson.summary}<span class="card-summary">{lesson.summary}</span>{/if}
				</a>
			</li>
		{/each}
	</ol>

	<Passages passages={data.passages} />
</article>

<style>
	.group-today {
		border-color: var(--accent);
		box-shadow: 0 0 0 1px var(--accent);
	}
	li {
		scroll-margin-top: calc(var(--header-h) + 1rem);
	}
</style>
