import { API_BASE_URL } from './config';

/** What someone writes to us about on /follow/ (the API's connect app). */
export const ABOUT = ['decided', 'questions', 'church', 'other'] as const;
export type About = (typeof ABOUT)[number];

/**
 * Whether a real person is in place to write back in this language
 * (docs/connect.md). The page is prerendered, so the browser asks; on any
 * doubt the answer is no, and the page never promises a reply nobody will send.
 */
export async function connectOpen(language: string, get: typeof fetch = fetch): Promise<boolean> {
	try {
		const response = await get(`${API_BASE_URL}/api/connect/`);
		if (!response.ok) return false;
		const { languages } = (await response.json()) as { languages?: string[] };
		return languages?.includes(language) ?? false;
	} catch {
		return false;
	}
}
