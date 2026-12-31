import { getPassages } from '$lib/api';

/** The verse on the page: "close to the brokenhearted". */
const VERSE = 'PSA.34.18';

export const load = async ({ fetch }) => ({ verse: (await getPassages(fetch, [VERSE]))[0] ?? null });
