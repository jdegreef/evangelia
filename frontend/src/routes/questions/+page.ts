import { listQuestions, listStudies } from '$lib/api';

export const load = async ({ fetch }) => {
	const [questions, studies] = await Promise.all([listQuestions(fetch), listStudies(fetch)]);
	return { questions, studies };
};
