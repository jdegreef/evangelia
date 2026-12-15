import { error } from '@sveltejs/kit';
import { getPassages, getQuestion } from '$lib/api';

export const load = async ({ fetch, params }) => {
	const question = await getQuestion(fetch, params.slug);
	if (!question) error(404);
	return { question, passages: await getPassages(fetch, question.passages), languages: question.languages };
};
