import { API_BASE_URL } from './config';
import { getLocale } from './paraglide/runtime';
import type {
	Entry,
	EntrySummary,
	Kind,
	Passage,
	Question,
	QuestionSummary,
	Study,
	StudySection,
	StudySummary,
	Term,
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

export async function listEntries(fetch: Fetch, kind: Kind, params: Record<string, string> = {}) {
	const data = await apiGet<{ results: EntrySummary[] }>(fetch, `content/${kind}/`, params);
	return data?.results ?? [];
}

export const getEntry = (fetch: Fetch, kind: Kind, slug: string) =>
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

export async function listQuestions(fetch: Fetch) {
	const data = await apiGet<{ results: QuestionSummary[] }>(fetch, 'apologetics/questions/');
	return data?.results ?? [];
}

export const getQuestion = (fetch: Fetch, slug: string) => apiGet<Question>(fetch, `apologetics/questions/${slug}/`);

export async function listStudies(fetch: Fetch, section?: StudySection) {
	const data = await apiGet<{ results: StudySummary[] }>(
		fetch,
		'apologetics/studies/',
		section ? { section } : {}
	);
	return data?.results ?? [];
}

export const getStudy = (fetch: Fetch, slug: string) => apiGet<Study>(fetch, `apologetics/studies/${slug}/`);

export async function listTerms(fetch: Fetch) {
	const data = await apiGet<{ results: Term[] }>(fetch, 'apologetics/glossary/');
	return data?.results ?? [];
}
