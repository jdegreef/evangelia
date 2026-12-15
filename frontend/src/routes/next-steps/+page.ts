import { getResource, NEXT_STEPS } from '$lib/share';

// A fixed page: with no API (a build in CI) or before the page is written in
// this language, it still renders, with a short note in place of the steps.
export const load = async ({ fetch }) => {
	const resource = await getResource(fetch, NEXT_STEPS);
	return { resource, languages: resource?.languages };
};
