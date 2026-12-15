import { m } from '$lib/paraglide/messages';
import type { QuestionCategory, StudySection } from '$lib/types';

/** Where each study section lives on the site, and its words. */
export const SECTIONS: Record<StudySection, { path: string; title: () => string; intro: () => string }> = {
	path: { path: '/why-i-believe/', title: m.path_title, intro: m.path_intro },
	compare: { path: '/compare/', title: m.compare_title, intro: m.compare_intro },
	evidence: { path: '/evidence/', title: m.evidence_title, intro: m.evidence_intro }
};

export const CATEGORIES: [QuestionCategory, () => string][] = [
	['god', m.category_god],
	['jesus', m.category_jesus],
	['bible', m.category_bible],
	['suffering', m.category_suffering],
	['science', m.category_science],
	['religions', m.category_religions],
	['life', m.category_life]
];
