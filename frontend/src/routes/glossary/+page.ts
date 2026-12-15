import { listTerms } from '$lib/api';

export const load = async ({ fetch }) => ({ terms: await listTerms(fetch) });
