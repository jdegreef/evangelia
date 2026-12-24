# Courses, reading plans, presentations and the editorial workflow

All in the backend app `learn` (models, API, admin) and `editorial` (who may
publish, translations, admin sign-in). Pages are under `frontend/src/routes/`
`courses/`, `plans/`, `presentations/`, `certificate/` and `editor/`.

## Courses

A course is one row per language sharing a slug, like an article. Its lessons
and quiz questions belong to that language's row, and lessons share slugs
across languages so the language switcher can move between them.

- A lesson has Markdown, an optional YouTube or Vimeo link (embedded without
  tracking cookies), passages and a quiz of multiple-choice questions.
- The API never sends the right answers with a lesson. The reader submits
  their answers; the API grades them, and on a pass (the course's
  `pass_mark`, 70% by default) records the lesson as finished. A lesson with
  no quiz is finished with "Mark as finished".
- Finishing every lesson issues a certificate with a short code. Anyone can
  check it at `/certificate/?code=…`, and the reader can print it or save it
  as a PDF from that page.
- Progress needs an Open Word Bible sign-in; reading does not.

## Reading plans

Days of passages with a short note. Each day links to the chapter on
openwordbible.org and has the text inline (prerendered). Signed-in readers can
tick days off.

## Presentations

Slides written in Markdown in the admin:

```
## Slide title
- A point
Notes:
What the leader says here.
---
## Next slide
```

The site shows them as a slide viewer (arrow keys, full screen, speaker
notes, print one slide per page) and offers a PowerPoint download
(`/api/learn/presentations/<slug>/download.pptx?language=en`), which also opens
in Keynote and Google Slides.

## Starter content

`backend/learn/seed/*.toml` holds the first course ("Sharing your faith",
8 lessons), two reading plans ("Meet Jesus: 7 days in John", "First steps: 10
days for new believers") and a small-group presentation, in English,
Spanish and Portuguese. Migration `learn.0002` loads them once as drafts, and `learn.0003`
publishes them (James approved them on 2026-12-15). Every deploy then runs
`load_learning_seed --publish` (from `release`): a new TOML file added to
`learn/seed/` is created **published** on the next deploy, and a piece that
already exists (same slug and language) is never changed, so edits made in the
admin stay. (One exception: a lesson with no `discussion` questions gets the
file's. Any other change to a loaded course needs a data migration, as
`learn.0008`.) To start a piece as a draft instead, add it in the admin.

## Editorial workflow

Run on every deploy (`release`): groups **Writers**, **Translators** and
**Editors**.

- Writers and translators add and change content in every section; when they
  save something as published it stays a draft for an editor.
- Editors (and superusers, and the accounts in `ADMIN_EMAILS`) publish with
  the **Publish** action or by saving as published. A story can't be published
  without its source.
- **Start a Spanish (or Portuguese, or English) translation** copies a piece into that
  language as a draft, with a course's lessons and quiz or a plan's days, for a
  translator to work on. The **In languages** column and the **Not yet in …**
  filter show what still needs translating.
- The course list in the admin counts lessons and certificates issued; each
  lesson shows how many readers have finished it.

### Signing in to the admin

There are no passwords here. Go to **evangelia.life/editor/**, sign in with
Open Word Bible, and press **Open the admin**: the page posts the Open Word
Bible token to `/api/editorial/sign-in/`, which checks it and starts an admin
session. Accounts in `ADMIN_EMAILS` become superusers. To add a writer or
translator: they sign in on Evangelia once, then an editor ticks **Staff
status** on their user and adds them to a group.
