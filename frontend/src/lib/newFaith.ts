/**
 * New to the Faith (/new/): one page written TO someone who has just put their
 * trust in Jesus, that the friend who led them can send that same week, as
 * Ochorus's /new/ (ochorus/frontend/src/lib/newFaith.ts). It arranges what
 * the site already holds (the next steps, the First steps plan, the Questions)
 * in the order a beginner needs it, and adds "Having a hard day?": for each
 * answer one verse to hold on to and the Questions that speak to it.
 *
 * Verses are fetched from the bundled Open Word Bible at build time; the
 * answers' words are interface messages (messages/<locale>.json).
 */

export type HardDayKey = 'doubt' | 'guilt' | 'fell' | 'alone' | 'family' | 'prayer';

export interface HardDay {
	key: HardDayKey;
	/** One verse or short passage, USFM (JHN.3.16). */
	ref: string;
	/** Question slugs under /questions/. */
	questions: string[];
}

export const HARD_DAYS: HardDay[] = [
	{ key: 'doubt', ref: '1JN.5.13', questions: ['doubt', 'is-faith-blind', 'did-jesus-rise'] },
	{ key: 'guilt', ref: 'ROM.8.1', questions: ['good-enough', 'why-did-jesus-die'] },
	{ key: 'fell', ref: '1JN.1.9', questions: ['good-enough', 'christian-hypocrites'] },
	{ key: 'alone', ref: 'HEB.13.5', questions: ['problem-of-evil'] },
	{ key: 'family', ref: 'MAT.10.32', questions: ['only-one-way', 'all-religions-same'] },
	{ key: 'prayer', ref: 'PHP.4.6-7', questions: ['unanswered-prayer'] }
];

/** The first-week steps, each a page on the site. */
export const FIRST_WEEK = [
	{ key: 'next_steps', href: '/next-steps/' },
	{ key: 'plan', href: '/plans/first-steps/' },
	{ key: 'why', href: '/why-i-believe/' },
	{ key: 'questions', href: '/questions/' }
] as const;
