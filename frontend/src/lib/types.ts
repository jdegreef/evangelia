export type Kind = 'articles' | 'guides' | 'testimonies';

export interface EntrySummary {
	slug: string;
	language: string;
	title: string;
	summary: string;
	published_at: string | null;
}

export interface Entry extends EntrySummary {
	body: string;
	source_type: string;
	updated_at: string;
	passages: string[];
	ochorus_links: string[];
	topics: string[];
	languages: string[];
}

export type Category = 'conversion' | 'miracle' | 'prayer' | 'ministry' | 'deliverance';
export type Verification = 'self_reported' | 'church' | 'documented' | 'published';

export interface TestimonySummary extends EntrySummary {
	category: Category;
	background: string;
	person_name: string;
	protect_identity: boolean;
	country: string;
	place: string;
	year: number | null;
	verification: Verification;
	image_url: string;
	has_video: boolean;
	has_audio: boolean;
	featured_from: string | null;
}

export interface Testimony extends TestimonySummary {
	body: string;
	source_type: string;
	updated_at: string;
	passages: string[];
	ochorus_links: string[];
	topics: string[];
	languages: string[];
	before: string;
	turning_point: string;
	after: string;
	key_verse: string;
	video_url: string;
	audio_url: string;
	verification_note: string;
	source: string;
	source_url: string;
	prayed_count: number;
	encouraged_count: number;
	related: TestimonySummary[];
	related_articles: EntrySummary[];
	related_guides: EntrySummary[];
}

export interface Collection {
	slug: string;
	title: string;
	description: string;
	count: number;
	testimonies?: TestimonySummary[];
	languages?: string[];
}

export interface Responses {
	prayed: number;
	encouraged: number;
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
	testimonies: TestimonySummary[];
	languages: string[];
}

export interface Passage {
	ref: string;
	book: string;
	chapter: number;
	verses: { verse: number; text: string }[];
}
