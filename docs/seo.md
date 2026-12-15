# Search and SEO

## Site search

`GET /api/search/?q=…&language=en` searches everything registered in
`backend/search/registry.py`: questions, articles, guides, testimonies and the Share resources (presentations, conversation guides, next steps) today.
On Postgres it is full-text search with English or Spanish stemming, ranked so
a word in a title counts for more than one in a body. It also looks up
Scripture: a reference ("John 3:16", "juan 3:16-18", "JHN.3.16") returns the
passage, and other words return the verses that contain them, exact phrase
first (`backend/scripture/lookup.py`).

**A new content type** (courses…) becomes searchable, and joins
the sitemap, by registering itself in its app's `AppConfig.ready()`; see the
docstring in `search/registry.py` and `content/apps.py` for examples.

The site's `/search/` page is prerendered empty and calls the API in the
browser.

## For search engines and social cards

- `sitemap.xml` is written at build time from `GET /api/search/sitemap/` plus
  each section page, with `hreflang` alternates for every language a page
  exists in. `robots.txt` points to it. Submit it once in Google Search Console
  and Bing Webmaster Tools.
- Every page has a canonical URL and `hreflang` links (only to languages the
  piece exists in, as there is no English fallback), Open Graph and Twitter
  card tags, and the default card image `static/og.png`.
- Articles, guides and testimonies carry schema.org `Article` JSON-LD; the home
  page carries `WebSite` with a search box. Page titles and descriptions come
  from `$lib/components/Seo.svelte`.
- New pages: use `<Seo title=… description=… />` instead of `<svelte:head><title>`.
