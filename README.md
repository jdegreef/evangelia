# Evangelia

**[evangelia.life](https://evangelia.life)**: a free, multilingual place to learn
to understand, defend and share the Christian faith. Courses, articles, guides
and true stories of evangelism, prayer, miracles and conversions, all tied back
to Scripture. Books and sermons live on the sister site
[Ochorus](https://ochorus.com) and are linked from here.

A sister site to [Open Word Bible](https://openwordbible.org) (its Bible text
and its accounts), [Logia](https://logia.faith) and Ochorus (its stack).

## Layout

| Path | Holds |
|---|---|
| `backend/` | Django + DRF API on Render Postgres. Apps: `content` (topics, articles, guides, testimonies), `search` (site search and sitemap), `newsletter` (the weekly email), `share` (gospel presentations, conversation guides and next steps for new believers, seeded from `share/seed/`), `learn` (courses, reading plans, presentations, progress, certificates), `editorial` (publishing, translations, admin sign-in), `scripture` (the bundled Open Word Bible), `accounts` (sign-in through Open Word Bible), `ask` (Ask Evangelia, the assistant that answers from the site's pages), `common` (health, deploy) |
| `frontend/` | SvelteKit static site, prerendered for search; Paraglide interface text in `messages/<locale>.json` |
| `render.yaml` | Render blueprint: database, API, site |
| `docs/` | `deploy.md` (Render + Cloudflare), `accounts.md` (sign-in), `testimonies.md` (editors' guide to testimonies), `testimony-outreach.md` and `.es.md` (the kit for gathering testimonies: messages, interviews, consent), `reader-questions.md` ("Ask a question" and its queue), `share-your-faith-course.md` (the first course's lessons), `seo.md` (search, sitemap, social cards), `photos.md` (licensed photos and their credits), `email.md` (weekly email), `analytics.md`, `learning.md` (courses, plans, presentations, editorial workflow), `crisis-help.md` (the help page, its phone lines and when to check them), `ask.md` (Ask Evangelia, the AI assistant: turning it on, limits, cost) |

## Local development

```bash
# API, on SQLite with no other services
cd backend
cp .env.example .env
uv sync
uv run python manage.py migrate
uv run python manage.py createsuperuser   # for /admin/
uv run python manage.py runserver

# Site, in another terminal
cd frontend
cp .env.example .env
npm install
npm run dev        # http://localhost:5173, Spanish at /es/, Portuguese at /pt/
```

Write content in the Django admin (http://localhost:8000/admin/). Each article,
guide, testimony, course, plan or presentation is one row per language with the
same slug. In production the admin is reached through Open Word Bible sign-in at
/editor/ (docs/learning.md). For placeholder
testimonies to look at locally, run `uv run python manage.py seed_sample_testimonies`
(development only; they are marked SAMPLE). Real published testimonies, summarised from their sources, load as drafts for review with `load_testimony_drafts` (also run on deploy).

## Checks

```bash
cd backend && uv run python manage.py test && uv run ruff check . && uv run ruff format --check .
cd frontend && npm run check && npm test && npm run build
```

## API

All reads take `?language=en|es|pt`.

- `GET /api/content/topics/`, `/api/content/topics/<slug>/` (the topic with its articles, guides and stories)
- `GET /api/content/{articles,guides,testimonies}/`, `.../<slug>/`
- Testimonies filter by `?category=`, `?background=`, `?country=`, `?decade=1990`, `?media=video|audio|written`; a testimony brings `related`, `related_articles`, `related_guides`
- `GET /api/content/testimonies/featured/`, `/api/content/testimony-collections/`, `.../<slug>/`
- `GET`/`POST /api/content/testimonies/<slug>/responses/` (`{"response": "prayed" | "encouraged"}`)
- `POST /api/content/testimonies/submit/` ("Share your story", in three parts or as a request for a call; private, for editors)
- `POST /api/apologetics/ask/` ("Ask a question"; private, for editors, who answer in the Questions hub)
- `GET /api/connect/` (`{languages}` the form is open in), `POST /api/connect/` ("Write to us" on /follow/; private, answered by a person; docs/connect.md)
- `GET /api/share/` (`?kind=presentation|conversation|next_steps`), `/api/share/<slug>/` (sections with their verses in the asked language)
- `GET /api/scripture/passage/?ref=JHN.3.16-18`
- `GET /api/learn/courses/`, `.../<slug>/`, `.../<slug>/lessons/<lesson>/`
- `POST /api/learn/courses/<slug>/lessons/<lesson>/complete/` `{"answers": [..]}` (signed in; grades the quiz)
- `GET /api/learn/courses/<slug>/progress/`, `/api/learn/me/` (signed in)
- `GET /api/learn/certificates/<code>/`
- `GET /api/learn/presentations/`, `.../<slug>/`, `.../<slug>/download.pptx`
- `GET /api/learn/plans/`, `.../<slug>/`; `GET .../<slug>/progress/`, `POST|DELETE .../<slug>/days/<n>/done/` (signed in)
- `GET /api/search/?q=` (every registered content type, plus Scripture), `/api/search/sitemap/`
- `POST /api/newsletter/{subscribe,confirm,unsubscribe}/`
- `GET /api/me/` (signed in)
- `GET /api/ask/` (`{enabled}`), `POST /api/ask/` `{question, language}` (Ask Evangelia; docs/ask.md)
- `GET /api/health/`

## Licence

Scripture: the Open Word Bible, CC0. Code and site content: to be decided.
