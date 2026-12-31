# Search and SEO

## Site search

`GET /api/search/?q=…&language=en` searches everything registered in
`backend/search/registry.py`: questions, articles, guides, testimonies and the Share resources (presentations, conversation guides, next steps) today.
On Postgres it is full-text search with English, Spanish or Portuguese stemming, ranked so
a word in a title counts for more than one in a body. It also looks up
Scripture: a reference ("John 3:16", "juan 3:16-18", "JHN.3.16") returns the
passage, and other words return the verses that contain them, exact phrase
first (`backend/scripture/lookup.py`).

**A new content type** (courses…) becomes searchable, and joins
the sitemap, by registering itself in its app's `AppConfig.ready()`; see the
docstring in `search/registry.py` and `content/apps.py` for examples.

On the site, search is a pop-up box (`$lib/components/SearchDialog.svelte`),
opened from the header's search button, Ctrl-K or ⌘-K, or `/`. Results come as
you type, grouped by kind, with Bible verses linking to Open Word Bible; the
arrow keys move through them and Enter opens one. On a phone it fills the
screen. `/search/?q=…` still works (the home page's search box for search
engines points there): it opens the pop-up with the query.

## For search engines and social cards

- `sitemap.xml` is written at build time from `GET /api/search/sitemap/` plus
  each section page, with `hreflang` alternates for every language a page
  exists in. `robots.txt` points to it. Submit it once in Google Search Console
  and Bing Webmaster Tools.
- Every page has a canonical URL and `hreflang` links (only to languages the
  piece exists in, as there is no English fallback), Open Graph and Twitter
  card tags, and its own social card: `npm run build` ends with
  `frontend/scripts/og-images.mjs`, which draws a 1200x630 PNG for every
  prerendered page from its title and description (in the site's faces and
  the light theme's tokens) at `/og/<path>/card.png`. A page that passes
  `image` to `Seo` (a testimony with a photo) keeps its own picture.
  `static/og.png` remains the site-wide card for JSON-LD.
- App and home-screen icons (`static/icon-*.png`, `apple-touch-icon.png`,
  `manifest.webmanifest`) are drawn from `static/favicon.svg` by
  `node frontend/scripts/app-icons.mjs`; run it after changing the mark.
- Structured data (schema.org JSON-LD, helpers in `$lib/seo.ts`): articles,
  guides, testimonies and Share and verse pages carry `Article` (with their
  Open Word Bible passages as `citation`) and a `BreadcrumbList`; questions
  carry `FAQPage`; courses carry `Course` (free, online, lessons as
  syllabus); the glossary is a `DefinedTermSet` with one anchor per term; the
  Questions, Courses and Verses pages carry an `ItemList`; the home page
  carries `WebSite` with a search box and the `Organization`. A page with more
  than one says them together with `graphLd`. Page titles and descriptions
  come from `$lib/components/Seo.svelte`.
- Every language in `project.inlang/settings.json` is prerendered
  (`svelte.config.js` reads it), so no page in the sitemap is drawn only in
  the browser.
- Every page's text, title and card tags are in the HTML the server sends, so
  crawlers and link previews need no JavaScript. This depends on Render having
  no `/*` rewrite (docs/deploy.md, "When inner pages arrive blank").
- Unknown addresses get the fallback page, `404.html`, with status 404. The
  not-found page also says `noindex`, as does any page showing an empty list
  (`Empty.svelte`): a section with nothing yet in a language stays out of
  search results, and the sitemap lists section pages only in languages with
  something written in them.
- The two faces every page opens with (Fraunces and Hanken Grotesk, Latin)
  are preloaded (`hooks.server.ts`).
- Articles and guides show when they were last updated and end with further
  reading on the same topics; long ones get "On this page" links.
- **Topics** tie the site together. `content/seed/topics.toml` names each
  topic in every language and tags questions, articles, guides, courses,
  plans and presentations by slug; `load_topics` (run on deploy) creates what
  is missing and tags only untagged pieces, so admin edits survive. A topic
  page (/topics/<slug>/) lists everything on it; it is indexed, searched and
  in the sitemap only in languages where its summary is written.
- **Links between kinds** (`content/links.py`): a question links to its
  topics, the courses, articles and guides on them, the lesson that shares
  its slug and the Bible-verses page of the same name; that lesson links back
  to the question as "The full answer".
- **Glossary terms** are linked where a question, lesson, article or guide
  first uses them, at most four a page (`$lib/glossaryLinks.ts`).
- Internal links in editors' Markdown get the reader's language prefix
  (`renderMarkdown`), so a Spanish page never links to an English one.
- Meta descriptions are cut to about 155 characters at a sentence or word
  (`metaDescription`).
- `search/test_links.py` fails when a seed file links to a page that does
  not exist.
- New pages: use `<Seo title=… description=… />` instead of `<svelte:head><title>`.

## llms.txt

`/llms.txt` is a plain Markdown map of every published page, for AI
assistants and answer engines (the llmstxt.org convention, as on Ochorus).
The build writes it from `GET /api/search/catalog/?language=…`, which lists
whatever is registered in `backend/search/registry.py`, so a new content type
appears there as soon as it registers. Visits that AI assistants send show up
in Cloudflare Web Analytics under referrers (chatgpt.com, perplexity.ai,
claude.ai, gemini.google.com…).

## Languages open to search engines

Every language is built and readable, but only those in `INDEXED_LOCALES`
(`$lib/seo.ts`; English, Spanish and Portuguese today) are open to search
engines. A page in any other language says `noindex` and is left out of the
sitemap, llms.txt and the hreflang links. Open a language by adding it to the
list once a fluent speaker has checked its pages.

## Who reviewed a page

Articles, guides and questions have `reviewed_by` and `reviewed_at`, filled in
the admin once a named person has checked the page. The page then says
"Reviewed by …" and its structured data carries `reviewedBy`. Until then
nothing is claimed. A translation never inherits the review of the text it was
copied from. Pages whose `source_type` is `ai_translation` say "Translated with
the help of AI", and the About page explains how the site is written.
