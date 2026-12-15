import { listEntries, listTopics } from '$lib/api';

export const load = async ({ fetch }) => {
	const [stories, articles, guides, topics] = await Promise.all([
		listEntries(fetch, 'stories'),
		listEntries(fetch, 'articles'),
		listEntries(fetch, 'guides'),
		listTopics(fetch)
	]);
	return { stories: stories.slice(0, 4), articles: articles.slice(0, 4), guides: guides.slice(0, 4), topics };
};
