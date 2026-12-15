/** Reading helpers for long pages: an honest estimate of the minutes a piece takes. */

/** Words a minute for unhurried reading of serious prose. */
const WORDS_PER_MINUTE = 220;

/** Counts the words of a Markdown body, leaving out link targets and markup. */
export function countWords(markdown: string): number {
	const text = markdown
		.replace(/```[\s\S]*?```/g, ' ')
		.replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
		.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
		.replace(/<[^>]+>/g, ' ')
		.replace(/[#>*_`~|-]+/g, ' ');
	return text.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
}

/** Whole minutes to read a Markdown body, at least one. */
export function readingMinutes(...bodies: string[]): number {
	const words = bodies.reduce((sum, body) => sum + countWords(body ?? ''), 0);
	return Math.max(1, Math.round(words / WORDS_PER_MINUTE));
}
