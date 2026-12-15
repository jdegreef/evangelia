import { describe, expect, it } from 'vitest';
import { keyPoints, sessionMinutes } from './leaderGuide';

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
