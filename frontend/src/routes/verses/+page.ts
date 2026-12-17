import { listResources } from '$lib/share';

export const load = async ({ fetch }) => ({
	pages: (await listResources(fetch)).filter((r) => r.kind === 'verses')
});
