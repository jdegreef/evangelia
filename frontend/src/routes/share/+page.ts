import { listCourses } from '$lib/learn';
import { listResources } from '$lib/share';

export const load = async ({ fetch }) => {
	const [resources, courses] = await Promise.all([listResources(fetch), listCourses(fetch)]);
	// The course on sharing your faith, offered beside the tools where it exists.
	return { resources, course: courses.find((c) => c.slug === 'sharing-your-faith') ?? null };
};
