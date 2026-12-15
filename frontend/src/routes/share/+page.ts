import { listResources } from '$lib/share';

export const load = async ({ fetch }) => ({ resources: await listResources(fetch) });
