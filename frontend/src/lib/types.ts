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

export type QuestionCategory = 'god' | 'jesus' | 'bible' | 'suffering' | 'science' | 'religions' | 'life';
export type StudySection = 'path' | 'compare' | 'evidence';

export interface QuestionSummary {
	slug: string;
	title: string;
	summary: string;
	order: number;
	category: QuestionCategory;
}

export interface Question extends QuestionSummary {
	short_answer: string;
	body: string;
	passages: string[];
	updated_at: string;
	related: QuestionSummary[];
	languages: string[];
}

export interface StudySummary {
	slug: string;
	title: string;
	summary: string;
	order: number;
	section: StudySection;
}

export interface Study extends StudySummary {
	body: string;
	passages: string[];
	updated_at: string;
	related: QuestionSummary[];
	languages: string[];
	previous: { slug: string; title: string } | null;
	next: { slug: string; title: string } | null;
}

export interface Term {
	slug: string;
	title: string;
	body: string;
	passages: string[];
	related: { slug: string; title: string }[];
}
