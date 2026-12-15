<script lang="ts">
	import { auth } from '$lib/auth.svelte';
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

<svelte:head>
	<title>{m.courses_title()} · {m.site_name()}</title>
	<meta name="description" content={m.courses_intro()} />
</svelte:head>

<h1 class="font-serif text-4xl font-semibold">{m.courses_title()}</h1>
<p class="mt-2 mb-8 max-w-2xl text-ink/70">{m.courses_intro()}</p>

{#if data.courses.length === 0}
	<p class="text-ink/70 italic">{m.empty_list()}</p>
{:else}
	<ul class="grid gap-4 sm:grid-cols-2">
		{#each data.courses as course (course.slug)}
			{@const mineHere = progress(course.slug)}
			<li class="rounded-lg border border-ink/10 bg-white p-5">
				<a href={localizeHref(`/courses/${course.slug}/`)} class="block">
					<p class="text-sm text-ink/60">
						{levels[course.level]?.() ?? course.level} · {m.course_lessons({ count: course.lessons })} ·
						{m.course_minutes({ minutes: course.minutes })}
					</p>
					<h2 class="mt-1 font-serif text-2xl font-semibold">{course.title}</h2>
					{#if course.summary}<p class="mt-2 text-ink/80">{course.summary}</p>{/if}
					{#if mineHere}
						<p class="mt-3 text-sm font-medium text-accent">
							{mineHere.certificate
								? m.course_certificate_ready()
								: m.course_progress({ done: mineHere.completed, total: mineHere.lessons })}
						</p>
					{/if}
					<span class="mt-3 inline-block text-accent">{mineHere ? m.course_continue() : m.course_start()} →</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}

<p class="mt-12 text-ink/70">
	<a class="text-accent underline" href={localizeHref('/plans/')}>{m.plans_title()}</a> ·
	<a class="text-accent underline" href={localizeHref('/presentations/')}>{m.presentations_title()}</a>
</p>
