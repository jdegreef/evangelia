/**
 * Course progress before sign-in, as Take Root's Seed Tray
 * (take-root/frontend/src/lib/anonTray.ts): a reader who isn't signed in can
 * still take a course. Each lesson they pass is kept on this device with the
 * answers they gave; once they sign in, the answers are sent to the API,
 * which grades them again and records the lessons, so nothing counts that
 * wasn't passed, and the certificate follows as usual.
 */
import { API_BASE_URL } from './config';
import { completeLesson, type CourseProgress, type QuizResult } from './learn';
import { getLocale } from './paraglide/runtime';

const KEY = 'evangelia.progress';
type Store = Record<string, Record<string, number[]>>;

export function parseStore(raw: string | null): Store {
	try {
		const data = JSON.parse(raw ?? '{}');
		if (!data || typeof data !== 'object' || Array.isArray(data)) return {};
		const out: Store = {};
		for (const [course, lessons] of Object.entries(data)) {
			if (!lessons || typeof lessons !== 'object' || Array.isArray(lessons)) continue;
			const kept: Record<string, number[]> = {};
			for (const [lesson, answers] of Object.entries(lessons as Record<string, unknown>)) {
				if (Array.isArray(answers) && answers.every((a) => Number.isInteger(a))) kept[lesson] = answers as number[];
			}
			out[course] = kept;
		}
		return out;
	} catch {
		return {};
	}
}

const read = (): Store => (typeof localStorage === 'undefined' ? {} : parseStore(localStorage.getItem(KEY)));
function write(store: Store) {
	try {
		localStorage.setItem(KEY, JSON.stringify(store));
	} catch {
		/* private mode */
	}
}
const keyOf = (course: string) => `${getLocale()}:${course}`;

/** Lessons of the course passed on this device. */
export const deviceDone = (course: string): string[] => Object.keys(read()[keyOf(course)] ?? {});

export function keepOnDevice(course: string, lesson: string, answers: number[]) {
	const store = read();
	store[keyOf(course)] = { ...(store[keyOf(course)] ?? {}), [lesson]: answers };
	write(store);
}

/** Grade answers without recording them (the API's lesson check). */
export async function checkLesson(course: string, lesson: string, answers: number[]): Promise<QuizResult | null> {
	try {
		const response = await fetch(
			`${API_BASE_URL}/api/learn/courses/${course}/lessons/${lesson}/check/?language=${getLocale()}`,
			{ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ answers }) }
		);
		return response.ok ? ((await response.json()) as QuizResult) : null;
	} catch {
		return null;
	}
}

/**
 * Once signed in: send the lessons passed on this device to the account and
 * forget them here. Returns the last result's certificate, if one was issued.
 */
export async function claimDeviceProgress(course: string): Promise<CourseProgress['certificate']> {
	const store = read();
	const lessons = store[keyOf(course)];
	if (!lessons) return null;
	let certificate: CourseProgress['certificate'] = null;
	for (const [lesson, answers] of Object.entries(lessons)) {
		const result = await completeLesson(course, lesson, answers);
		if (!result) return certificate; // offline or signed out: try again later
		if (result.certificate) certificate = result.certificate;
		delete lessons[lesson];
		write(store);
	}
	delete store[keyOf(course)];
	write(store);
	return certificate;
}
