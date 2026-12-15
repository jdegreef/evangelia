import { error } from '@sveltejs/kit';
import { getPassages } from '$lib/api';
import { getCourse, getLesson } from '$lib/learn';

export const load = async ({ fetch, params }) => {
	const course = await getCourse(fetch, params.slug);
	if (!course) error(404);
	const lessons = (await Promise.all(course.lessons.map((l) => getLesson(fetch, course.slug, l.slug)))).filter(
		(l) => l !== null
	);
	const passages = await getPassages(fetch, [...new Set(lessons.flatMap((l) => l.passages))]);
	return { course, lessons, passages: Object.fromEntries(passages.map((p) => [p.ref, p])), languages: course.languages };
};
