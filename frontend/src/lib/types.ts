export type Kind = "articles" | "guides" | "testimonies";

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
  /** The topics by name in the piece's language (articles and guides only). */
  topic_links?: { slug: string; name: string }[];
  languages: string[];
  /** The person who checked it, shown to readers once someone has (articles and guides). */
  reviewed_by?: string;
  reviewed_at?: string | null;
  /** Further reading on the same topics (articles and guides only). */
  related_articles?: EntrySummary[];
  related_guides?: EntrySummary[];
}

export type Category =
  | "conversion"
  | "miracle"
  | "prayer"
  | "ministry"
  | "deliverance";
export type Verification =
  | "self_reported"
  | "church"
  | "documented"
  | "published";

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

/** A piece listed by slug, title and summary (a question, course or plan). */
export interface PieceSummary {
  slug: string;
  title: string;
  summary: string;
}

export interface TopicPage extends Topic {
  articles: EntrySummary[];
  guides: EntrySummary[];
  testimonies: TestimonySummary[];
  questions: (PieceSummary & { category: string })[];
  courses: PieceSummary[];
  plans: PieceSummary[];
  languages: string[];
}

export interface Passage {
  ref: string;
  book: string;
  chapter: number;
  verses: { verse: number; text: string }[];
}

export type QuestionCategory =
  | "god"
  | "jesus"
  | "bible"
  | "suffering"
  | "science"
  | "religions"
  | "life";
export type StudySection = "path" | "compare" | "evidence";

export interface QuestionSummary {
  slug: string;
  title: string;
  summary: string;
  order: number;
  category: QuestionCategory;
  /** A reader asked it through "Ask a question". */
  from_reader?: boolean;
}

export interface Question extends QuestionSummary {
  short_answer: string;
  video_url?: string;
  body: string;
  passages: string[];
  updated_at: string;
  related: QuestionSummary[];
  languages: string[];
  reviewed_by?: string;
  reviewed_at?: string | null;
  /** Where the question leads on to (content/links.py). */
  links?: QuestionLinks;
}

export interface QuestionLinks {
  topics: { slug: string; name: string }[];
  courses: PieceSummary[];
  articles: PieceSummary[];
  guides: PieceSummary[];
  lesson: { slug: string; title: string; course: { slug: string; title: string } } | null;
  verses: PieceSummary | null;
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
export interface SearchResult {
  kind: string;
  title: string;
  summary: string;
  /** Path on the site without the language prefix, e.g. "/articles/empty-tomb/". */
  path: string;
  theme?: string;
}

export interface SearchResponse {
  query: string;
  /** The query with its spelling corrected, when the words typed found nothing. */
  corrected: string | null;
  results: SearchResult[];
  scripture: {
    passage: Passage | null;
    verses: { ref: string; text: string }[];
  };
}

export interface SitemapPage {
  path: string;
  /** Language code → last modified date (YYYY-MM-DD) or null. */
  languages: Record<string, string | null>;
}
