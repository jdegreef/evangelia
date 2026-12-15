export type Kind = 'articles' | 'guides' | 'stories';

export interface EntrySummary {
	slug: string;
	language: string;
	title: string;
	summary: string;
	published_at: string | null;
	theme?: string;
	place?: string;
	year?: string;
}

export interface Entry extends EntrySummary {
	body: string;
	source_type: string;
	updated_at: string;
	passages: string[];
	ochorus_links: string[];
	topics: string[];
	source?: string;
	source_url?: string;
	languages: string[];
}

export interface Topic {
	slug: string;
	name: string;
	question: string;
	summary: string;
}

export interface TopicPage extends Topic {
	articles: EntrySummary[];
	guides: EntrySummary[];
	stories: EntrySummary[];
	languages: string[];
}

export interface Passage {
	ref: string;
	book: string;
	chapter: number;
	verses: { verse: number; text: string }[];
}
