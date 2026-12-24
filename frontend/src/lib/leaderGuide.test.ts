import { describe, expect, it } from 'vitest';
import { keyPoints, sessionMinutes, talkQuestions } from './leaderGuide';

describe("leader's guide", () => {
	it('takes the lesson headings as key points', () => {
		expect(keyPoints('Intro\n\n## Jesus sends us\ntext\n## 2. *Sin* ##\n### Not this')).toEqual(['Jesus sends us', 'Sin']);
	});
	it('rounds sessions to a quarter hour', () => {
		expect(sessionMinutes(12)).toBe(45);
		expect(sessionMinutes(15)).toBe(45);
		expect(sessionMinutes(16)).toBe(60);
	});
});

describe('talkQuestions', () => {
	const questions = [{ prompt: 'Who rose?', choices: [] }];
	it('uses the discussion questions', () => {
		expect(talkQuestions({ discussion: ['What moved you?'], questions })).toEqual(['What moved you?']);
	});
	it('falls back to the quiz', () => {
		expect(talkQuestions({ discussion: [], questions })).toEqual(['Who rose?']);
	});
});
