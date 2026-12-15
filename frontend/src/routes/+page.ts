import { getFeaturedTestimony, getPassages, listEntries, listQuestions, listTestimonies, listTopics } from '$lib/api';

/** The verse set apart on the home page: the gospel Evangelia exists to share. */
const HOME_VERSE = 'ROM.1.16';

export const load = async ({ fetch }) => {
	const [featured, testimonies, articles, guides, topics, verse, questions] = await Promise.all([
		getFeaturedTestimony(fetch),
		listTestimonies(fetch),
		listEntries(fetch, 'articles'),
		listEntries(fetch, 'guides'),
		listTopics(fetch),
		getPassages(fetch, [HOME_VERSE]),
		listQuestions(fetch)
	]);
	return {
		featured,
		testimonies: testimonies.filter((t) => t.slug !== featured?.slug).slice(0, 3),
		articles: articles.slice(0, 4),
		guides: guides.slice(0, 4),
		topics,
		verse: verse[0] ?? null,
		// Titles for the season's band (SeasonBand), by slug.
		questionTitles: Object.fromEntries(questions.map((q) => [q.slug, q.title]))
	};
};
