import { getPassages, listQuestions } from '$lib/api';
import { HARD_DAYS } from '$lib/newFaith';

export const load = async ({ fetch }) => {
	const [passages, questions] = await Promise.all([
		getPassages(
			fetch,
			HARD_DAYS.map((d) => d.ref)
		),
		listQuestions(fetch)
	]);
	return {
		passages: Object.fromEntries(passages.map((p) => [p.ref, p])),
		// Titles in this language; a question not written in it is left out.
		questions: Object.fromEntries(questions.map((q) => [q.slug, q.title]))
	};
};
