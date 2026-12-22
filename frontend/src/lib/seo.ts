/**
 * Search-engine and social-card helpers: hreflang alternates, the sitemap and
 * JSON-LD. Pure functions, so they are tested without a browser.
 *
 * English pages have no prefix; every other language lives under /<code>/
 * (Paraglide's URL strategy).
 */
export const BASE_LOCALE = 'en';

/**
 * The languages shown to search engines. Every language is built and
 * readable, but a page in any other is `noindex`, left out of the sitemap,
 * llms.txt and hreflang links, until a fluent speaker has checked that
 * language's pages. To open a language to search, add it here.
 */
export const INDEXED_LOCALES: readonly string[] = ['en', 'es', 'pt'];
export const isIndexed = (locale: string) => INDEXED_LOCALES.includes(locale);

/** A de-localized path in a locale: ("/stories/", "es") → "/es/stories/". */
export const localePath = (path: string, locale: string) => (locale === BASE_LOCALE ? path : `/${locale}${path}`);

/**
 * <link rel="alternate" hreflang> entries for a page that exists in `locales`,
 * plus x-default (English when it exists, otherwise the first).
 */
export function alternates(siteUrl: string, path: string, locales: readonly string[]) {
	const links = locales.map((locale) => ({ hreflang: locale, href: siteUrl + localePath(path, locale) }));
	if (locales.length) {
		const fallback = locales.includes(BASE_LOCALE) ? BASE_LOCALE : locales[0];
		links.push({ hreflang: 'x-default', href: siteUrl + localePath(path, fallback) });
	}
	return links;
}

const escapeXml = (s: string) =>
	s.replace(/[<>&'"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', "'": '&apos;', '"': '&quot;' })[c]!);

/**
 * sitemap.xml: one <url> per page per language, each listing its translations
 * with xhtml:link hreflang. `pages` maps a de-localized path to the languages
 * it exists in, each with an optional last-modified date.
 */
export function sitemapXml(siteUrl: string, pages: { path: string; languages: Record<string, string | null> }[]) {
	const urls: string[] = [];
	for (const page of pages) {
		const locales = Object.keys(page.languages).sort();
		const links = alternates(siteUrl, page.path, locales)
			.map((a) => `<xhtml:link rel="alternate" hreflang="${a.hreflang}" href="${escapeXml(a.href)}"/>`)
			.join('');
		for (const locale of locales) {
			const lastmod = page.languages[locale];
			urls.push(
				`<url><loc>${escapeXml(siteUrl + localePath(page.path, locale))}</loc>` +
					(lastmod ? `<lastmod>${lastmod}</lastmod>` : '') +
					links +
					'</url>'
			);
		}
	}
	return (
		'<?xml version="1.0" encoding="UTF-8"?>\n' +
		'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
		urls.join('\n') +
		'\n</urlset>\n'
	);
}

/** A JSON-LD <script> tag, safe to put in the page with {@html}. */
export const jsonLdTag = (data: unknown) =>
	`<script type="application/ld+json">${JSON.stringify(data).replace(/</g, '\\u003c')}</script>`;

/** schema.org Article for an article, guide or story. */
export function articleLd(opts: {
	url: string;
	siteUrl: string;
	title: string;
	summary: string;
	language: string;
	published: string | null;
	updated: string | null;
	/** Pages it quotes or rests on, such as the Open Word Bible passages. */
	citation?: string[];
	/** The person who checked it, once someone has. */
	reviewedBy?: string;
	reviewedAt?: string | null;
}) {
	return {
		'@context': 'https://schema.org',
		'@type': 'Article',
		headline: opts.title,
		description: opts.summary || undefined,
		inLanguage: opts.language,
		datePublished: opts.published ?? undefined,
		dateModified: opts.updated ?? opts.published ?? undefined,
		mainEntityOfPage: opts.url,
		image: `${opts.siteUrl}/og.png`,
		author: organizationLd(opts.siteUrl),
		publisher: organizationLd(opts.siteUrl),
		citation: opts.citation?.length ? opts.citation : undefined,
		reviewedBy: opts.reviewedBy ? { '@type': 'Person', name: opts.reviewedBy } : undefined,
		lastReviewed: opts.reviewedBy && opts.reviewedAt ? opts.reviewedAt : undefined
	};
}

/** schema.org WebSite with a search box, for the home page. */
export const websiteLd = (siteUrl: string, locale: string) => ({
	'@context': 'https://schema.org',
	'@type': 'WebSite',
	name: 'Evangelia',
	url: siteUrl + localePath('/', locale),
	inLanguage: locale,
	potentialAction: {
		'@type': 'SearchAction',
		target: `${siteUrl}${localePath('/search/', locale)}?q={search_term_string}`,
		'query-input': 'required name=search_term_string'
	}
});

/** Cloudflare Web Analytics' beacon: cookieless, counts visits without personal data. */
export const analyticsTag = (token: string) =>
	`<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='${JSON.stringify({ token }).replace(/[<>&']/g, '')}'></script>`;

/**
 * schema.org FAQPage for a question page: the question with its short answer
 * as plain text, so search engines can show it as a rich result.
 */
export const faqLd = (question: string, answer: string, language: string) => ({
	'@context': 'https://schema.org',
	'@type': 'FAQPage',
	inLanguage: language,
	mainEntity: [{ '@type': 'Question', name: question, acceptedAnswer: { '@type': 'Answer', text: answer } }]
});

/** Markdown to plain text, for structured data: links keep their words. */
export const plainText = (markdown: string) =>
	markdown
		.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
		.replace(/[*_#>`]/g, '')
		.replace(/^\s*[-\d.]+\s+/gm, '')
		.replace(/\s+/g, ' ')
		.trim();

/** Evangelia as a schema.org Organization: the publisher of every page. */
export const organizationLd = (siteUrl: string) => ({
	'@type': 'Organization',
	'@id': `${siteUrl}/#organization`,
	name: 'Evangelia',
	url: siteUrl,
	logo: `${siteUrl}/icon-512.png`
});

/** Several JSON-LD objects as one @graph, for a page that says more than one thing. */
export const graphLd = (...items: unknown[]) => ({
	'@context': 'https://schema.org',
	'@graph': items.filter(Boolean).map((item) => {
		const { '@context': _, ...rest } = item as Record<string, unknown>;
		return rest;
	})
});

/** A crumb: its name and its de-localized path ("/questions/"). */
export type Crumb = { name: string; path: string };

/**
 * schema.org BreadcrumbList: Home, then each crumb, in the page's language.
 * Search engines show it in place of the bare URL.
 */
export const breadcrumbLd = (siteUrl: string, locale: string, home: string, crumbs: Crumb[]) => ({
	'@context': 'https://schema.org',
	'@type': 'BreadcrumbList',
	itemListElement: [{ name: home, path: '/' }, ...crumbs].map((crumb, i) => ({
		'@type': 'ListItem',
		position: i + 1,
		name: crumb.name,
		item: siteUrl + localePath(crumb.path, locale)
	}))
});

/** schema.org ItemList for a section page: its pieces in order, by URL. */
export const itemListLd = (siteUrl: string, locale: string, name: string, items: Crumb[]) => ({
	'@context': 'https://schema.org',
	'@type': 'ItemList',
	name,
	numberOfItems: items.length,
	itemListElement: items.map((item, i) => ({
		'@type': 'ListItem',
		position: i + 1,
		name: item.name,
		url: siteUrl + localePath(item.path, locale)
	}))
});

/**
 * schema.org Course for a course page: free, online, at the reader's own pace,
 * with its lessons as syllabus sections. Google shows courses as their own
 * rich result.
 */
export function courseLd(opts: {
	siteUrl: string;
	url: string;
	title: string;
	summary: string;
	language: string;
	minutes: number;
	lessons: { title: string; summary: string }[];
}) {
	return {
		'@context': 'https://schema.org',
		'@type': 'Course',
		name: opts.title,
		description: opts.summary || opts.title,
		url: opts.url,
		inLanguage: opts.language,
		isAccessibleForFree: true,
		provider: organizationLd(opts.siteUrl),
		offers: { '@type': 'Offer', category: 'Free', price: 0, priceCurrency: 'USD' },
		hasCourseInstance: {
			'@type': 'CourseInstance',
			courseMode: 'Online',
			courseWorkload: `PT${Math.max(1, Math.round(opts.minutes))}M`,
			courseSchedule: { '@type': 'Schedule', repeatFrequency: 'P1D', repeatCount: opts.lessons.length || 1 }
		},
		syllabusSections: opts.lessons.map((lesson) => ({
			'@type': 'Syllabus',
			name: lesson.title,
			description: lesson.summary || undefined
		}))
	};
}

/** schema.org DefinedTermSet for the glossary: each term with its anchor on the page. */
export const definedTermSetLd = (url: string, name: string, terms: { term: string; definition: string; id: string }[]) => ({
	'@context': 'https://schema.org',
	'@type': 'DefinedTermSet',
	'@id': url,
	name,
	hasDefinedTerm: terms.map((t) => ({
		'@type': 'DefinedTerm',
		name: t.term,
		description: t.definition,
		url: `${url}#${t.id}`,
		inDefinedTermSet: url
	}))
});

/**
 * A summary cut to fit a search result (about 155 characters): whole
 * sentences when they fit, else whole words and an ellipsis. Search engines
 * cut longer descriptions themselves, mid-word.
 */
export function metaDescription(text: string, max = 155): string {
	const clean = text.replace(/\s+/g, ' ').trim();
	if (clean.length <= max) return clean;
	// Sentences, in any script ("。" and "।" end sentences too).
	const sentences = clean.match(/[^.!?。！？।]+[.!?。！？।]+["'”’»)]*\s*/g) ?? [];
	let out = '';
	for (const s of sentences) {
		if ((out + s).trim().length > max) break;
		out += s;
	}
	if (out.trim().length >= max * 0.5) return out.trim();
	const cut = clean.slice(0, max - 1);
	const space = cut.lastIndexOf(' ');
	return `${(space > max * 0.6 ? cut.slice(0, space) : cut).replace(/[\s,;:–—-]+$/, '')}…`;
}
