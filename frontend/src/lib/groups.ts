/**
 * Long lists in short groups: which conversation guide or article sits under
 * which heading, by slug. A piece not named here (one an editor adds later)
 * is still listed, under "More", so nothing is lost by not being sorted.
 */

export type ConversationGroup = 'close' | 'beliefs' | 'hurting';
export type ArticleGroup = 'passages' | 'background' | 'seasons' | 'sharing';

export const CONVERSATION_GROUPS: Record<ConversationGroup, string[]> = {
	close: ['talking-with-family', 'talking-with-your-kids-and-teens', 'talking-with-a-coworker', 'reaching-your-neighbors'],
	beliefs: [
		'talking-with-a-skeptic',
		'talking-with-spiritual-but-not-religious',
		'talking-with-a-catholic-friend',
		'talking-with-a-muslim-friend',
		'talking-with-a-friend-into-spiritism',
		'when-jehovahs-witnesses-or-latter-day-saints-knock'
	],
	hurting: ['talking-with-someone-grieving-or-ill', 'talking-with-someone-hurt-by-church']
};

export const ARTICLE_GROUPS: Record<ArticleGroup, string[]> = {
	passages: [
		'psalm-23-explained',
		'lords-prayer-explained',
		'john-14-6-explained',
		'romans-8-28-explained',
		'psalm-91-explained',
		'jeremiah-29-11-in-context',
		'philippians-4-13-in-context'
	],
	background: ['bible-timeline', 'map-of-jesus-ministry', 'pauls-missionary-journeys'],
	seasons: ['why-was-jesus-born', 'what-is-easter'],
	sharing: [
		'the-great-commission',
		'isnt-evangelism-pushy',
		'what-happens-in-conversion',
		'evangelism-apologetics-discipleship'
	]
};

/** Rows under their groups, in the order the groups name them; the rest under "more". */
export function inGroups<K extends string, T extends { slug: string }>(
	groups: Record<K, string[]>,
	rows: T[]
): { key: K | 'more'; rows: T[] }[] {
	const bySlug = new Map(rows.map((r) => [r.slug, r]));
	const named = (Object.keys(groups) as K[]).map((key) => ({
		key: key as K | 'more',
		rows: groups[key].flatMap((slug) => bySlug.get(slug) ?? [])
	}));
	const known = new Set((Object.values(groups) as string[][]).flat());
	return [...named, { key: 'more' as const, rows: rows.filter((r) => !known.has(r.slug)) }].filter((g) => g.rows.length);
}
