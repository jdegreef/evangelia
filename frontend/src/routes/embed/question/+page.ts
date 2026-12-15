import { listQuestions } from '$lib/api';

export const load = async ({ fetch }) => ({ questions: await listQuestions(fetch) });
