<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { auth } from '$lib/auth.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Cover from '$lib/components/art/Cover.svelte';
	import Empty from '$lib/components/Empty.svelte';
	import { myLearning } from '$lib/learn';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();

	const levels: Record<string, () => string> = {
		beginner: m.course_level_beginner,
		intermediate: m.course_level_intermediate,
		advanced: m.course_level_advanced
	};

	let mine = $state<Awaited<ReturnType<typeof myLearning>>>(null);
	$effect(() => {
		if (auth.token) myLearning().then((found) => (mine = found));
	});
	const progress = (slug: string) => mine?.courses.find((c) => c.slug === slug);
</script>

<Seo title={m.courses_title()} description={m.courses_intro()} />

<PageHead title={m.courses_title()} dek={m.courses_intro()} />

{#if data.courses.length === 0}
	<Empty />
{:else}
	<ul class="shelf">
		{#each data.courses as course (course.slug)}
			{@const mineHere = progress(course.slug)}
			<li>
				<a href={localizeHref(`/courses/${course.slug}/`)} class="cover-item">
					<Cover slug={course.slug} title={course.title} label={m.nav_courses()} />
					<span class="card-kind">{levels[course.level]?.() ?? course.level}</span>
					<span class="card-title">{course.title}</span>
					{#if course.summary}<span class="card-summary">{course.summary}</span>{/if}
					{#if mineHere}
						<span class="text-small font-semibold text-accent">
							{mineHere.certificate
								? m.course_certificate_ready()
								: m.course_progress({ done: mineHere.completed, total: mineHere.lessons })}
						</span>
					{/if}
					<span class="card-meta"
						>{m.course_lessons({ count: course.lessons })} · {m.course_minutes({ minutes: course.minutes })}</span
					>
				</a>
			</li>
		{/each}
	</ul>
{/if}

<p class="mt-12 flex flex-wrap gap-2">
	<a class="pill" href={localizeHref('/plans/')}>{m.plans_title()}</a>
	<a class="pill" href={localizeHref('/presentations/')}>{m.presentations_title()}</a>
</p>
