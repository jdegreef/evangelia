import { getPassages } from '$lib/api';

/** The good news in four lines and the answer to it, each with its verse. */
const REFS = ['JHN.3.16', 'ROM.3.23', '1CO.15.3-4', 'EPH.2.8-9', 'ROM.10.9'];

export const load = async ({ fetch }) => {
	const passages = await getPassages(fetch, REFS);
	return { passages: Object.fromEntries(passages.map((p) => [p.ref, p])) };
};
