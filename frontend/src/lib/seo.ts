/**
 * Search-engine and social-card helpers: hreflang alternates, the sitemap and
 * JSON-LD. Pure functions, so they are tested without a browser.
 *
 * English pages have no prefix; every other language lives under /<code>/
 * (Paraglide's URL strategy).
 */
export const BASE_LOCALE = 'en';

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
		publisher: { '@type': 'Organization', name: 'Evangelia', url: opts.siteUrl, logo: `${opts.siteUrl}/favicon.svg` }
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
