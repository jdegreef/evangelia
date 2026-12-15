import { listTopics } from '$lib/api';

export const load = async ({ fetch }) => ({ topics: await listTopics(fetch) });
