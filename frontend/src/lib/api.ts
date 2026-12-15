import { API_BASE_URL } from './config';
import { getLocale } from './paraglide/runtime';
import type {
	Collection,
	Entry,
	EntrySummary,
	Kind,
	Passage,
	Responses,
	Testimony,
	TestimonySummary,
	Topic,
	TopicPage
} from './types';

type Fetch = typeof fetch;

/**
 * GET a JSON path from the API in the current locale. A 404 is `null` (the
 * piece does not exist in this language: there is no English fallback). A
 * network failure is `null` too, so a build with the API down still writes
 * every page shell rather than failing.
 */
export async function apiGet<T>(fetch: Fetch, path: string, params: Record<string, string> = {}): Promise<T | null> {
	const query = new URLSearchParams({ language: getLocale(), ...params });
	let response: Response;
	try {
		response = await fetch(`${API_BASE_URL}/api/${path}?${query}`);
	} catch {
		return null;
	}
	if (response.status === 404 || !response.ok) return null;
	return (await response.json()) as T;
}

export async function listEntries(
	fetch: Fetch,
	kind: Exclude<Kind, 'testimonies'>,
	params: Record<string, string> = {}
) {
	const data = await apiGet<{ results: EntrySummary[] }>(fetch, `content/${kind}/`, params);
	return data?.results ?? [];
}

export const getEntry = (fetch: Fetch, kind: Exclude<Kind, 'testimonies'>, slug: string) =>
	apiGet<Entry>(fetch, `content/${kind}/${slug}/`);

export async function listTopics(fetch: Fetch) {
	const data = await apiGet<{ results: Topic[] }>(fetch, 'content/topics/');
	return data?.results ?? [];
}

export const getTopic = (fetch: Fetch, slug: string) => apiGet<TopicPage>(fetch, `content/topics/${slug}/`);

export async function getPassages(fetch: Fetch, refs: string[]) {
	const found = await Promise.all(refs.map((ref) => apiGet<Passage>(fetch, 'scripture/passage/', { ref })));
	return found.filter((p): p is Passage => p !== null);
}

// Testimonies

export async function listTestimonies(fetch: Fetch, params: Record<string, string> = {}) {
	const data = await apiGet<{ results: TestimonySummary[] }>(fetch, 'content/testimonies/', params);
	return data?.results ?? [];
}

export const getTestimony = (fetch: Fetch, slug: string) => apiGet<Testimony>(fetch, `content/testimonies/${slug}/`);

export const getFeaturedTestimony = (fetch: Fetch) => apiGet<TestimonySummary>(fetch, 'content/testimonies/featured/');

export async function listCollections(fetch: Fetch) {
	const data = await apiGet<{ results: Collection[] }>(fetch, 'content/testimony-collections/');
	return data?.results ?? [];
}

export const getCollection = (fetch: Fetch, slug: string) =>
	apiGet<Collection>(fetch, `content/testimony-collections/${slug}/`);

/** POST JSON to the API from the browser. Throws with the response's errors on failure. */
async function apiPost<T>(path: string, body: unknown, params: Record<string, string> = {}): Promise<T> {
	const query = new URLSearchParams(params);
	const response = await fetch(`${API_BASE_URL}/api/${path}${query.size ? `?${query}` : ''}`, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(body)
	});
	if (!response.ok) throw new Error(await response.text());
	return (await response.json()) as T;
}

export const getResponses = (slug: string) => apiGet<Responses>(fetch, `content/testimonies/${slug}/responses/`);

export const addResponse = (slug: string, response: 'prayed' | 'encouraged') =>
	apiPost<Responses>(`content/testimonies/${slug}/responses/`, { response }, { language: getLocale() });

export const submitTestimony = (form: Record<string, string | boolean>) =>
	apiPost<{ ok: boolean }>('content/testimonies/submit/', form);
