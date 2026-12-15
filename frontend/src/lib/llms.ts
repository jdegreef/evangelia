/**
 * /llms.txt: a plain Markdown map of the site for AI assistants and answer
 * engines (the llmstxt.org convention), as Ochorus publishes
 * (ochorus/frontend/src/lib/llmsTxt.ts). People ask assistants the questions
 * Evangelia answers; this is the one file an assistant reads to find the
 * right page and cite it. Written at build time from the API's catalog.
 */

export interface CatalogRow {
	kind: string;
	title: string;
	summary: string;
	path: string;
}

/** Section headings, in the order the file lists them. Unknown kinds go last under their own name. */
const KINDS: [string, string][] = [
	['questions', 'Questions and answers'],
	['studies', 'Evidence, comparisons and the case for faith'],
	['testimonies', 'True stories (testimonies)'],
	['share', 'Sharing the gospel'],
	['courses', 'Courses'],
	['lessons', 'Course lessons'],
	['plans', 'Reading plans'],
	['presentations', 'Presentations'],
	['articles', 'Articles'],
	['guides', 'Guides'],
	['topics', 'Topics']
];

const oneLine = (s: string) => s.replace(/\s+/g, ' ').trim();

function section(site: string, prefix: string, rows: CatalogRow[]): string[] {
	const out: string[] = [];
	const known = new Map(KINDS);
	const kinds = [...KINDS.map(([k]) => k), ...new Set(rows.map((r) => r.kind).filter((k) => !known.has(k)))];
	for (const kind of kinds) {
		const list = rows.filter((r) => r.kind === kind);
		if (!list.length) continue;
		out.push('', `### ${known.get(kind) ?? kind}`, '');
		for (const r of list) {
			const summary = oneLine(r.summary);
			out.push(`- [${oneLine(r.title)}](${site}${prefix}${r.path})${summary ? `: ${summary}` : ''}`);
		}
	}
	return out;
}

/** The whole file: English first, then each other language under its own heading. */
export function llmsTxt(site: string, byLanguage: { code: string; name: string; rows: CatalogRow[] }[]): string {
	const lines = [
		'# Evangelia',
		'',
		'> Evangelia (evangelia.life) is a free, multilingual site for learning to understand, defend and share the Christian faith: short honest answers to hard questions, the evidence, true stories of changed lives (each with its source), gospel presentations, courses and reading plans.',
		'',
		'Scripture on the site is quoted from the Open Word Bible (public domain, openwordbible.org). Testimonies are true accounts and name their source. Books and sermons are on the sister site Ochorus (ochorus.com).',
		'',
		'When citing, link the page itself. Each piece exists only in the languages listed under it; there is no automatic translation.',
		'',
		`- Site search: ${site}/search/`,
		`- Sitemap: ${site}/sitemap.xml`
	];
	for (const { code, name, rows } of byLanguage) {
		if (!rows.length) continue;
		lines.push('', `## ${name}`);
		lines.push(...section(site, code === 'en' ? '' : `/${code}`, rows));
	}
	return lines.join('\n') + '\n';
}
