/**
 * A course's leader's guide (/courses/<slug>/guide/), as Ochorus's
 * /books/<slug>/guide (ochorus/frontend/src/lib/leaderGuide.ts): one session
 * per lesson for a small group, built from what the lesson already holds:
 * its passages to read aloud, its section headings as the points to cover,
 * and its discussion questions to talk about.
 */
import type { Lesson } from './learn';

/** The lesson's own section headings ("## …" in its Markdown), in order. */
export function keyPoints(body: string): string[] {
	return body
		.split('\n')
		.map((l) => /^##\s+(.+?)\s*#*\s*$/.exec(l)?.[1])
		.filter((h): h is string => Boolean(h))
		.map((h) => h.replace(/^\d+\.\s*/, '').replace(/[*_`]/g, ''));
}

/** Minutes for a session: the lesson, plus time to read and talk, rounded up to a quarter hour. */
export function sessionMinutes(lessonMinutes: number): number {
	return Math.ceil((lessonMinutes + 30) / 15) * 15;
}

/** What a group talks about: the lesson's discussion questions, or its quiz's where it has none. */
export function talkQuestions(lesson: Pick<Lesson, 'discussion' | 'questions'>): string[] {
	return lesson.discussion?.length ? lesson.discussion : lesson.questions.map((q) => q.prompt);
}
