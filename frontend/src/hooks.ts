import type { Reroute } from '@sveltejs/kit';
import { deLocalizeUrl } from '$lib/paraglide/runtime';

// /es/testimonies/ serves the same route as /testimonies/; the runtime reads the
// locale from the URL.
export const reroute: Reroute = ({ url }) => deLocalizeUrl(url).pathname;
