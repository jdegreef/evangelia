/**
 * The site's sections, grouped for the phone menu and the footer, with the
 * sections that hold no content yet in this language left out. A section that
 * reads from the editors' content (articles, guides, testimonies) is hidden
 * only when the API answered with an empty list: a build that could not reach
 * the API keeps every section rather than hiding them all.
 */
import type { IconName } from '$lib/components/Icon.svelte';

/** Sections whose pages list editors' content and can be empty in a language. */
export type ContentSection = 'articles' | 'guides' | 'testimonies';
export const CONTENT_SECTIONS: ContentSection[] = ['articles', 'guides', 'testimonies'];

export type Group = 'learn' | 'share' | 'yours' | 'about';

export interface Section {
	href: string;
	/** A key into the menu's words (the layout maps it to a message). */
	key: string;
	icon: IconName;
	group: Group;
	/** Set for a section that can be empty. */
	content?: ContentSection;
	/** Also shown as a pill in the wide header. */
	primary?: boolean;
	/**
	 * Listed in the footer only, to keep the menus short: a section reached
	 * from another page (presentations from Share and Courses), from every
	 * footer (the weekly email, Ochorus's books) or from the home page's doors.
	 */
	footerOnly?: boolean;
}

export const SECTIONS: Section[] = [
	{ href: '/questions/', key: 'questions', icon: 'questions', group: 'learn', primary: true },
	{ href: '/follow/', key: 'follow', icon: 'testimonies', group: 'learn', footerOnly: true },
	{ href: '/topics/', key: 'topics', icon: 'library', group: 'learn' },
	{ href: '/courses/', key: 'courses', icon: 'courses', group: 'learn', primary: true },
	{ href: '/plans/', key: 'plans', icon: 'plans', group: 'learn', primary: true },
	{ href: '/verses/', key: 'verses', icon: 'library', group: 'learn' },
	{ href: '/articles/', key: 'articles', icon: 'articles', group: 'learn', content: 'articles', primary: true },
	{ href: '/guides/', key: 'guides', icon: 'guides', group: 'learn', content: 'guides', primary: true },
	{ href: '/presentations/', key: 'presentations', icon: 'presentations', group: 'learn', primary: true, footerOnly: true },
	{ href: '/library/', key: 'library', icon: 'library', group: 'learn', primary: true, footerOnly: true },
	{ href: '/share/', key: 'share', icon: 'share', group: 'share', primary: true },
	{ href: '/testimonies/', key: 'testimonies', icon: 'testimonies', group: 'share', content: 'testimonies', primary: true },
	{ href: '/prayer/', key: 'prayer', icon: 'friends', group: 'share' },
	{ href: '/saved/', key: 'saved', icon: 'saved', group: 'yours' },
	{ href: '/newsletter/', key: 'newsletter', icon: 'mail', group: 'yours', footerOnly: true },
	{ href: '/for/', key: 'hubs', icon: 'guides', group: 'about', footerOnly: true },
	{ href: '/churches/', key: 'churches', icon: 'church', group: 'about' },
	{ href: '/about/', key: 'about', icon: 'about', group: 'about', primary: true }
];

export const GROUPS: Group[] = ['learn', 'share', 'yours', 'about'];

/** The sections to show, given which content sections are empty. */
export function visibleSections(empty: readonly string[], sections: Section[] = SECTIONS): Section[] {
	return sections.filter((s) => !s.content || !empty.includes(s.content));
}

/** The sections the menus list: all but those kept to the footer. */
export const menuSections = (sections: Section[] = SECTIONS) => sections.filter((s) => !s.footerOnly);

/** Visible sections in their groups, empty groups dropped. */
export function groupSections(empty: readonly string[], sections: Section[] = SECTIONS) {
	const shown = visibleSections(empty, sections);
	return GROUPS.map((group) => ({ group, sections: shown.filter((s) => s.group === group) })).filter(
		(g) => g.sections.length > 0
	);
}

/**
 * Which content sections are empty, from each list's API answer: an empty
 * list is empty; a failed request (null) is not known to be, so it stays.
 */
export function emptyFrom(answers: Partial<Record<ContentSection, { results?: unknown[] } | unknown[] | null>>) {
	return CONTENT_SECTIONS.filter((kind) => {
		const answer = answers[kind];
		if (answer == null) return false;
		const list = Array.isArray(answer) ? answer : answer.results;
		return Array.isArray(list) && list.length === 0;
	});
}
