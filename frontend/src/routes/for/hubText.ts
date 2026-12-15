import type { HubKey } from '$lib/hubs';
import { m } from '$lib/paraglide/messages';

type T = () => string;

export const hubText: Record<HubKey, { title: T; intro: T; questions: T; card: T }> = {
	skeptics: { title: m.hub_skeptics_title, intro: m.hub_skeptics_intro, questions: m.hub_skeptics_questions, card: m.hub_skeptics_card },
	'muslim-friends': {
		title: m.hub_muslim_title,
		intro: m.hub_muslim_intro,
		questions: m.hub_muslim_questions,
		card: m.hub_muslim_card
	},
	'youth-leaders': { title: m.hub_youth_title, intro: m.hub_youth_intro, questions: m.hub_youth_questions, card: m.hub_youth_card },
	parents: { title: m.hub_parents_title, intro: m.hub_parents_intro, questions: m.hub_parents_questions, card: m.hub_parents_card },
	disciplers: {
		title: m.hub_disciplers_title,
		intro: m.hub_disciplers_intro,
		questions: m.hub_disciplers_questions,
		card: m.hub_disciplers_card
	}
};

/** Names for the site pages a hub links. */
export const pageNames: Record<string, T> = {
	'/why-i-believe/': m.hubs_page_why,
	'/evidence/': m.hubs_page_evidence,
	'/compare/': m.hubs_page_compare,
	'/presentations/': m.nav_presentations,
	'/churches/': m.churches_title,
	'/prayer/': m.prayer_title,
	'/new/': m.new_title
};
