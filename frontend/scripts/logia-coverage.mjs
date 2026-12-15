// Which Bible chapters Logia (logia.faith) has commentary on, so Evangelia links
// to Logia only where a page exists. Run with a clone of jdegreef/logia:
//   node scripts/logia-coverage.mjs ../../logia
// and commit src/lib/logia-coverage.json.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = process.argv[2];
if (!root) throw new Error('usage: node scripts/logia-coverage.mjs <path to logia clone>');
const comments = join(root, 'library', 'comments');
const books = {};
for (const work of readdirSync(comments)) {
	for (const file of readdirSync(join(comments, work))) {
		if (!file.endsWith('.json')) continue;
		for (const entry of JSON.parse(readFileSync(join(comments, work, file), 'utf8')).entries) {
			const [book, chapter] = entry.start.split('.');
			(books[book] ??= new Set()).add(Number(chapter));
		}
	}
}
const ranges = (set) => {
	const out = [];
	for (const n of [...set].sort((a, b) => a - b)) {
		const last = out.at(-1);
		if (last && n === last[1] + 1) last[1] = n;
		else out.push([n, n]);
	}
	return out.map(([a, b]) => (a === b ? `${a}` : `${a}-${b}`)).join(',');
};
const sorted = Object.fromEntries(Object.keys(books).sort().map((b) => [b, ranges(books[b])]));
writeFileSync(new URL('../src/lib/logia-coverage.json', import.meta.url), JSON.stringify(sorted, null, '\t') + '\n');
console.log(`${Object.keys(sorted).length} books`);
