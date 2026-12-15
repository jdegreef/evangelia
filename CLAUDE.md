# Evangelia: conventions for Claude

Evangelia (evangelia.life) is a free, multilingual site, later also phone apps,
for learning to understand, defend and share the Christian faith: courses,
articles, guides and true stories. README.md describes the layout; the product
plan is James's "Evangelia product plan" doc.

## Architecture

- Same shape as Ochorus (github.com/jdegreef/ochorus): a **SvelteKit
  static-adapter site** with prerendered public pages, talking to a standalone
  **Django REST API**. SvelteKit is not the server: no `+page.server.ts`, no
  form actions. Page data comes from the API through `$lib/api.ts`.
- **Database: Render Postgres**, as Open Word Bible. No Supabase.
- **Sign-in belongs to Open Word Bible** (docs/accounts.md), as for Logia.
  Never build a separate sign-in or store passwords here.
- **Cloudflare** sits in front of the site and the API (docs/deploy.md).
- Phone apps (Phase 3) will be the same site wrapped by Capacitor, as Ochorus.

## Design

- Evangelia shares the family design of Open Word Bible, Logia and Ochorus:
  Fraunces headings, Hanken Grotesk interface, Gentium Book Plus reading text,
  the paper (light) and lamplight (dark) tokens, 12px/9px radii, pill nav and
  buttons, the accent-to-gold footer hairline. Its own accent is the family
  palette's oxblood where the others use indigo.
- Every colour is a token in `frontend/src/app.css`; components use its
  classes (`.card`, `.button`, `.pill`, `.page-head`, `.reading`…) and never a
  raw hex. A shared value changes in the sister sites first.

## Content model

- Articles, guides and stories are **one row per language sharing a slug**,
  unique by `(slug, language)`. There is **no English fallback**: a language
  shows only what exists in it. Topics are one row plus `TopicTranslation`.
- **Books and sermons are not kept here.** They live on Ochorus; a piece
  recommends them by Ochorus slug (`ochorus_links`).
- Every public content type **registers in `search/registry.py`** (from its
  app's `AppConfig.ready()`) so search and the sitemap include it (docs/seo.md).
  Pages set titles with `$lib/components/Seo.svelte`.
- A **testimony** (the `Story` model, served as `testimonies`) must be true
  and must say where it comes from (`source`); docs/testimonies.md is the
  editors' guide.
  Never invent a story, a person, a quotation or a miracle. Claude may draft
  wording only from a source James or an editor supplies.

## Scripture

- The text is the **Open Word Bible, Balanced** (CC0), bundled under
  `backend/scripture/data/` by `backend/scripts/build_owb_bible.py`. It is
  imported, never edited: a wording problem belongs in the open-word-bible
  repository.
- References are written `JHN.3.16`, `JHN.3.16-18` or `JHN.3` (USFM codes).
- Do not add ESV text: its licence forbids AI use of the text.

## Languages

- English, Spanish and Portuguese (Brazilian, "você"). Every interface word goes in
  `frontend/messages/<locale>.json` (Paraglide); add a locale to
  `project.inlang/settings.json` and `CONTENT_LANGUAGES` in settings together,
  and bundle that language's Open Word Bible (`build_owb_bible.py --language`).
- English is the source. A new English seed file (library Markdown, share
  guide, course or plan TOML) comes with its Spanish and Portuguese files, or
  gets a line in `backend/editorial/translations_pending.txt` until they come;
  a test enforces this (`manage.py translation_status` lists what is missing).
  Quote Scripture in each language from that language's OWB text.

## Checks

Run the backend tests, ruff, `npm run check`, `npm test` and `npm run build`
before a PR (README.md, "Checks"). CI runs the same.
