import { getPassages } from '$lib/api';

/** Verses for "What to pray", from the bundled Open Word Bible. */
const PROMPTS = ['COL.4.3', '2CO.4.4', 'LUK.10.2', '1TI.2.3-4'];

export const load = async ({ fetch }) => ({ passages: await getPassages(fetch, PROMPTS) });
