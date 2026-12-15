/**
 * Audience hubs (/for/<hub>/): one front door for each kind of reader, as
 * Ochorus's /for/<group> pages (ochorus/frontend/src/lib/forPages.ts). A hub
 * is an arrangement of what the site already holds, picked by slug; a piece
 * not written in the reader's language is left out, so a hub never links to a
 * page that doesn't exist. The hubs' own words are interface messages.
 */

export type HubKey = 'skeptics' | 'muslim-friends' | 'youth-leaders' | 'parents' | 'disciplers';

export interface Hub {
	key: HubKey;
	questions: string[];
	/** Share resources (/share/<slug>/, or /next-steps/). */
	resources: string[];
	courses: string[];
	plans: string[];
	/** Site pages always present in every language. */
	pages: string[];
	/** Testimonies with this background, if any. */
	background?: string;
}

export const HUBS: Hub[] = [
	{
		key: 'skeptics',
		questions: ['does-god-exist', 'did-jesus-exist', 'did-jesus-rise', 'is-faith-blind', 'problem-of-evil', 'bible-contradictions', 'science-and-faith'],
		resources: ['the-big-story'],
		courses: [],
		plans: ['meet-jesus'],
		pages: ['/why-i-believe/', '/evidence/'],
		background: 'atheist'
	},
	{
		key: 'muslim-friends',
		questions: ['trinity', 'did-jesus-claim-to-be-god', 'has-the-bible-changed', 'why-did-jesus-die', 'only-one-way'],
		resources: ['talking-with-a-muslim-friend'],
		courses: ['sharing-your-faith'],
		plans: [],
		pages: ['/compare/'],
		background: 'muslim'
	},
	{
		key: 'youth-leaders',
		questions: ['science-and-faith', 'genesis-and-science', 'good-without-god', 'christian-hypocrites', 'hell', 'doubt'],
		resources: ['talking-with-a-coworker', 'romans-road'],
		courses: ['sharing-your-faith'],
		plans: ['meet-jesus'],
		pages: ['/presentations/', '/churches/']
	},
	{
		key: 'parents',
		questions: ['who-made-god', 'does-god-exist', 'miracles', 'never-heard', 'unanswered-prayer', 'problem-of-evil'],
		resources: ['talking-with-family', 'john-3-16'],
		courses: [],
		plans: ['meet-jesus'],
		pages: ['/prayer/']
	},
	{
		key: 'disciplers',
		questions: ['doubt', 'good-enough', 'unanswered-prayer'],
		resources: ['next-steps'],
		courses: ['sharing-your-faith'],
		plans: ['first-steps'],
		pages: ['/new/', '/why-i-believe/', '/prayer/']
	}
];

export const hubByKey = (key: string) => HUBS.find((h) => h.key === key);

/** The pieces of `slugs` that exist, in the hub's order. */
export function pick<T extends { slug: string }>(slugs: string[], rows: T[]): T[] {
	const bySlug = new Map(rows.map((r) => [r.slug, r]));
	return slugs.map((s) => bySlug.get(s)).filter((r): r is T => r !== undefined);
}
