/**
 * Courses, presentations and reading plans (the API's /api/learn/).
 *
 * Reading is public and prerendered; progress belongs to a signed-in reader
 * (Open Word Bible sign-in, $lib/auth.svelte.ts) and is fetched in the browser.
 *
 * Pure helpers (video links, Open Word Bible links, slide keys) are in learnHelpers.ts.
 */
import { apiGet } from './api';
import { auth, signOut } from './auth.svelte';
import { API_BASE_URL } from './config';
import { getLocale } from './paraglide/runtime';

type Fetch = typeof fetch;

export interface CourseSummary {
	slug: string;
	language: string;
	title: string;
	summary: string;
	level: string;
	lessons: number;
	minutes: number;
}

export interface LessonSummary {
	slug: string;
	order: number;
	title: string;
	summary: string;
	minutes: number;
	has_quiz: boolean;
	has_video: boolean;
}

export interface Course extends Omit<CourseSummary, 'lessons' | 'minutes'> {
	body: string;
	pass_mark: number;
	passages: string[];
	topics: string[];
	lessons: LessonSummary[];
	languages: string[];
}

export interface Lesson {
	slug: string;
	number: number;
	count: number;
	title: string;
	summary: string;
	body: string;
	video_url: string;
	minutes: number;
	passages: string[];
	/** Open questions to think or talk about; none in some languages. */
	discussion?: string[];
	questions: { prompt: string; choices: string[] }[];
	course: { slug: string; title: string };
	/** The question page on the same thing, for the full answer. */
	question?: { slug: string; title: string; summary: string } | null;
	previous: { slug: string; title: string } | null;
	next: { slug: string; title: string } | null;
	languages: string[];
}

export interface Certificate {
	code: string;
	name: string;
	course: { slug: string; title: string; language: string };
	issued_at: string;
}

export interface QuizResult {
	passed: boolean;
	score: number | null;
	pass_mark: number;
	results: { correct: boolean; answer: number; explanation: string }[];
	certificate: Certificate | null;
}

export interface CourseProgress {
	completed: string[];
	lessons: number;
	certificate: Certificate | null;
}

export interface Slide {
	title: string;
	body: string;
	notes: string;
}

export interface PresentationSummary {
	slug: string;
	title: string;
	summary: string;
	audience: string;
	slides: number;
}

export interface Presentation extends Omit<PresentationSummary, 'slides'> {
	slides: Slide[];
	passages: string[];
	languages: string[];
}

export interface PlanSummary {
	slug: string;
	title: string;
	summary: string;
	audience: string;
	days: number;
}

export interface PlanDay {
	day: number;
	title: string;
	passages: string[];
	note: string;
}

export interface Plan extends Omit<PlanSummary, 'days'> {
	body: string;
	days: PlanDay[];
	languages: string[];
}

const results = async <T>(fetch: Fetch, path: string) =>
	(await apiGet<{ results: T[] }>(fetch, path))?.results ?? [];

export const listCourses = (fetch: Fetch) => results<CourseSummary>(fetch, 'learn/courses/');
export const getCourse = (fetch: Fetch, slug: string) => apiGet<Course>(fetch, `learn/courses/${slug}/`);
export const getLesson = (fetch: Fetch, course: string, lesson: string) =>
	apiGet<Lesson>(fetch, `learn/courses/${course}/lessons/${lesson}/`);
export const listPresentations = (fetch: Fetch) => results<PresentationSummary>(fetch, 'learn/presentations/');
export const getPresentation = (fetch: Fetch, slug: string) =>
	apiGet<Presentation>(fetch, `learn/presentations/${slug}/`);
export const listPlans = (fetch: Fetch) => results<PlanSummary>(fetch, 'learn/plans/');
export const getPlan = (fetch: Fetch, slug: string) => apiGet<Plan>(fetch, `learn/plans/${slug}/`);

/**
 * A signed-in call to the API, from the browser. `null` when not signed in or
 * on any failure; a 401 means the Open Word Bible token expired, so sign out.
 */
export async function authed<T>(path: string, init: { method?: string; body?: unknown } = {}): Promise<T | null> {
	if (!auth.token) return null;
	const query = new URLSearchParams({ language: getLocale() });
	let response: Response;
	try {
		response = await fetch(`${API_BASE_URL}/api/${path}?${query}`, {
			method: init.method ?? 'GET',
			headers: {
				Authorization: `Bearer ${auth.token}`,
				...(init.body === undefined ? {} : { 'Content-Type': 'application/json' })
			},
			body: init.body === undefined ? undefined : JSON.stringify(init.body)
		});
	} catch {
		return null;
	}
	if (response.status === 401) {
		signOut();
		return null;
	}
	return response.ok ? ((await response.json()) as T) : null;
}

export const courseProgress = (course: string) => authed<CourseProgress>(`learn/courses/${course}/progress/`);
export const completeLesson = (course: string, lesson: string, answers: number[]) =>
	authed<QuizResult>(`learn/courses/${course}/lessons/${lesson}/complete/`, { method: 'POST', body: { answers } });
export const myLearning = () =>
	authed<{ courses: { slug: string; title: string; completed: number; lessons: number; certificate: string | null }[] }>(
		'learn/me/'
	);
export const planProgress = (plan: string) => authed<{ completed: number[] }>(`learn/plans/${plan}/progress/`);
export const setPlanDay = (plan: string, day: number, done: boolean) =>
	authed<{ completed: number[] }>(`learn/plans/${plan}/days/${day}/done/`, { method: done ? 'POST' : 'DELETE' });

export async function getCertificate(code: string): Promise<Certificate | null> {
	try {
		const response = await fetch(`${API_BASE_URL}/api/learn/certificates/${encodeURIComponent(code)}/`);
		return response.ok ? ((await response.json()) as Certificate) : null;
	} catch {
		return null;
	}
}

export const pptxUrl = (slug: string, locale: string) =>
	`${API_BASE_URL}/api/learn/presentations/${slug}/download.pptx?language=${locale}`;
