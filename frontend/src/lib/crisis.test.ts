import { existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CRISIS_LINES, directoryUrl, linesFor, soundsLikeCrisis, telHref } from './crisis';

describe('crisis help', () => {
	it('knows a cry for help in any language, however it is typed', () => {
		for (const text of [
			'suicide', 'Suicidal thoughts', 'sucide', "I don't want to live", 'I want to KILL MYSELF', 'self-harm',
			'suicidio', 'quiero morir', 'não quero viver', 'nao quero viver', 'envie de mourir', 'bunuh diri', 'kujiua',
			'magpakamatay', 'आत्महत्या', '自杀', '死にたい', '죽고 싶어요', 'самоубийство', 'الانتحار', 'اريد ان اموت', 'خودکشی', 'می خواهم بمیرم'
		])
			expect(soundsLikeCrisis(text), text).toBe(true);
	});
	it('leaves other searches alone', () => {
		for (const text of ['', 'why did Jesus die', 'resurrection', 'life after death', 'por qué murió Jesús', 'heaven', '耶稣', 'anxiety'])
			expect(soundsLikeCrisis(text), text).toBe(false);
	});
	it("puts the reader's own lines first and keeps the rest", () => {
		expect(linesFor('pt')[0].country).toBe('BR');
		expect(linesFor('ar')).toEqual(CRISIS_LINES);
		expect(linesFor('es')).toHaveLength(CRISIS_LINES.length);
	});
	it('dials what it shows', () => {
		for (const line of CRISIS_LINES) expect(telHref(line)).toMatch(/^tel:\d+(,\d+)?$/);
		expect(telHref(CRISIS_LINES.find((l) => l.country === 'GB')!)).toBe('tel:116123');
	});
	it('says what to do when a line that keeps hours is closed', () => {
		expect(CRISIS_LINES.find((l) => l.country === 'CR')?.otherwise).toBe('911');
	});
	it('sends other countries to the directory', () => {
		expect(directoryUrl('es')).toBe('https://findahelpline.com/es-419');
		expect(directoryUrl('sw')).toBe('https://findahelpline.com');
	});
	it('has its source notes', () => {
		expect(existsSync(new URL('../../../docs/crisis-help.md', import.meta.url))).toBe(true);
	});
});
