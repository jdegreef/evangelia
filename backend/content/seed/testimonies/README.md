# Testimony drafts

Published and historical testimonies, each summarised in Evangelia's own
words from the source it cites, one file per language: `<slug>.<language>.toml`.
`manage.py load_testimony_drafts` (run on every deploy) creates any that are
missing as **drafts**. It publishes only the slugs in `approved.toml`, once, with
the file's text; a row already published or marked reviewed in the admin is
never changed. Until then, correct a draft here, not in the admin.

Before publishing one (docs/testimonies.md, docs/testimony-outreach.md):

1. Read it against the source. Each file's `editor_notes` says what to check.
2. Books in copyright (Lewis, ten Boom, Cruz, Qureshi, Pullinger) are told as
   short summaries with a link and no quotation. Decide whether to ask the
   publisher or the person first; for living people, asking is better, and
   they may add a current line.
3. Add the slug to `approved.toml` with who approved it and when (or set
   `reviewed_by` and `reviewed_at` in the admin and publish there).

Never add a testimony here that is not documented in a source you can cite
(CLAUDE.md).

| Slug | Person | Category | Source |
|---|---|---|---|
| augustine-take-up-and-read | Augustine of Hippo, 386 | Conversion | Confessions (public domain) |
| john-newton-amazing-grace | John Newton, 1748 | Conversion | An Authentic Narrative (public domain) |
| george-muller-orphans | George Müller, 1836 | Answered prayer | His Narrative (public domain) |
| spurgeon-look-and-live | C. H. Spurgeon, 1850 | Conversion | Autobiography (public domain) |
| sundar-singh-vision | Sadhu Sundar Singh, 1903 | Conversion (Sikh) | Parker 1920; Streeter & Appasamy 1921 (public domain) |
| cs-lewis-reluctant-convert | C. S. Lewis, 1931 | Conversion (atheist) | Surprised by Joy (in copyright) |
| corrie-ten-boom-forgiveness | Corrie ten Boom, 1947 | Ministry | The Hiding Place; Guideposts 1972 (in copyright) |
| nicky-cruz-gang-leader | Nicky Cruz, 1958 | Conversion (crime) | Run Baby Run (in copyright) |
| nabeel-qureshi-seeking-allah | Nabeel Qureshi, 2005 | Conversion (Muslim) | Seeking Allah, Finding Jesus (in copyright) |
| jackie-pullinger-walled-city | Jackie Pullinger, 1966 | Ministry | Chasing the Dragon (in copyright) |
