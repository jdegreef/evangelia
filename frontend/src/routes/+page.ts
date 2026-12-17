import { getFeaturedTestimony, getPassages, listQuestions, listTestimonies, listTopics } from '$lib/api';
import { listResources } from '$lib/share';
import { listCourses, listPlans } from '$lib/learn';

/** The verse set apart on the home page: the gospel Evangelia exists to share. */
const HOME_VERSE = 'ROM.1.16';

export const load = async ({ fetch }) => {
	const [featured, testimonies, resources, topics, verse, questions, courses, plans] = await Promise.all([
		getFeaturedTestimony(fetch),
		listTestimonies(fetch),
		listResources(fetch),
		listTopics(fetch),
		getPassages(fetch, [HOME_VERSE]),
		listQuestions(fetch),
		listCourses(fetch),
		listPlans(fetch)
	]);
	return {
		featured,
		testimonies: testimonies.filter((t) => t.slug !== featured?.slug).slice(0, 3),
		// The home page's two lists come from the Questions hub and the Share
		// resources, where the bundled content lives.
		questions: [...questions].sort((a, b) => a.order - b.order).slice(0, 4),
		resources: resources.filter((r) => r.kind !== 'verses').slice(0, 4),
		topics,
		// The shelf: courses then plans, with what each asks of a reader.
		courses: courses.slice(0, 3),
		plans: plans.slice(0, 3),
		verse: verse[0] ?? null,
		// Titles for the season's band (SeasonBand), by slug.
		questionTitles: Object.fromEntries(questions.map((q) => [q.slug, q.title]))
	};
};
