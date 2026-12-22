import { error } from '@sveltejs/kit';
import { getPassages, getQuestion } from '$lib/api';
import { glossaryTerms } from '$lib/glossaryLinks';

export const load = async ({ fetch, params }) => {
	const question = await getQuestion(fetch, params.slug);
	if (!question) error(404);
	const [passages, terms] = await Promise.all([getPassages(fetch, question.passages), glossaryTerms(fetch)]);
	return { question, passages, terms, languages: question.languages };
};
