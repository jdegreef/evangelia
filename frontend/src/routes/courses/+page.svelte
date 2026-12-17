<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { auth } from '$lib/auth.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Cover, { coverStyle } from '$lib/components/art/Cover.svelte';
	import Empty from '$lib/components/Empty.svelte';
	import { myLearning } from '$lib/learn';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { SITE_URL } from '$lib/config';
	import { itemListLd } from '$lib/seo';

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
	// Shift a cover whose colour or pattern repeats one already on the shelf.
	const offsets = $derived.by(() => {
		const used: { tone: number; pattern: number }[] = [];
		return data.courses.map((course) => {
			const base = coverStyle(course.slug);
			let offset = 0;
			while (
				offset < 12 &&
				used.some((u) => u.tone === (base.tone + offset) % 6 || u.pattern === (base.pattern + offset) % 4)
			)
				offset++;
			used.push({ tone: (base.tone + offset) % 6, pattern: (base.pattern + offset) % 4 });
			return offset;
		});
	});
</script>

<Seo
	title={m.courses_title()}
	description={m.courses_intro()}
	jsonLd={data.courses.length
		? itemListLd(SITE_URL, getLocale(), m.courses_title(), data.courses.map((c) => ({ name: c.title, path: `/courses/${c.slug}/` })))
		: undefined}
/>

<PageHead title={m.courses_title()} dek={m.courses_intro()} />

{#if data.courses.length === 0}
	<Empty />
{:else}
	<ul class="shelf shelf-courses">
		{#each data.courses as course, i (course.slug)}
			{@const mineHere = progress(course.slug)}
			<li>
				<a href={localizeHref(`/courses/${course.slug}/`)} class="cover-item">
					<Cover slug={course.slug} title={course.title} label={m.nav_courses()} offset={offsets[i]} />
					<span class="cover-item-text">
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
					<span class="button course-go">{mineHere ? m.course_continue() : m.course_start()}</span>
					</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}

<p class="mt-12 flex flex-wrap gap-2">
	<a class="pill" href={localizeHref('/plans/')}>{m.plans_title()}</a>
	<a class="pill" href={localizeHref('/presentations/')}>{m.presentations_title()}</a>
</p>
