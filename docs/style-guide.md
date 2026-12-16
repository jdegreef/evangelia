# Evangelia style guide

The reference for how Evangelia looks and behaves. Every page and component
follows it so the site feels like one whole, and like one of a family with
Open Word Bible, Logia and Ochorus. Where the code and this guide disagree,
fix the code.

The source of truth in code is `frontend/src/app.css` (tokens and component
classes). The live page at **/style-guide/** draws every token and component
from that file, in whatever appearance the reader has chosen, so it is the
quickest way to check a change in all six brightness modes.

> **One family.** Evangelia shares its faces, grounds, type scale, radii and
> component shapes with Open Word Bible (`web/style.css`) and Ochorus
> (`STYLE_GUIDE.md`). Change a shared value in the sister sites first, then
> here. The one deliberate difference is the accent: **oxblood** (the family
> palette's `--hue-oxblood`) where Open Word Bible and Ochorus use indigo.

> **Design direction: "a warm, honest page".** Evangelia is for people
> weighing the faith and for people learning to share it. The words are the
> hero and the interface is a quiet frame. Warm paper, generous space, one
> clear call per screen, nothing that shouts or sells.

---

## 1. Colour

Colours are semantic tokens set once in `app.css` and switched by
`data-theme` and `data-palette` on `<html>` (section 8). **Never write a hex
value in a component.** Use `var(--token)` or the Tailwind utilities that map
to them (`bg-surface`, `text-muted`, `border-line`…).

| Token | Role | Paper (light) | Lamplight (dark) |
|---|---|---|---|
| `--bg` | Page ground | `#faf6ef` | `#16130f` |
| `--surface` | Cards, inputs | `#ffffff` | `#201b15` |
| `--surface-2` | Recessed panels, bands, footer | `#f4eee3` | `#2a241c` |
| `--text` | Body text | `#221c15` | `#ece3d4` |
| `--muted` | Secondary text | `#6e6358` | `#ab9f8b` |
| `--line` | Hairlines, card edges | `#e8dfcf` | `#2d261d` |
| `--line-strong` | Edges of controls that have no fill | `#968462` | `#7c7060` |
| `--accent` | Oxblood: links, primary buttons, selection | `#8a2f2a` | `#ec958a` |
| `--accent-contrast` | Text on a solid accent | `#ffffff` | `#16130f` |
| `--accent-soft` | Soft accent fill (selected pill, icon badge) | `#f7e7e3` | `#33201d` |
| `--accent-soft-border` | Its edge | `#ecd0c9` | `#4f2f2a` |
| `--gold` | Ornament: eyebrows, hairlines, verse numbers | `#8a6114` | `#e0b45c` |

**Oxblood and gold** are the pairing. Oxblood is for what you act on; gold is
ornament (eyebrows, the footer hairline, rules, verse numbers). Use gold
sparingly, and never let gold alone carry a message.

**`--line` is a hairline, `--line-strong` is an edge.** A control whose only
affordance is its outline (an input, a pill, an unselected choice) uses
`--line-strong` so it clears 3:1 against its ground.

**Testimony categories** each keep one family hue on their label and card
edge: conversion (indigo), miracles and healing (gold), answered prayer
(cypress), ministry and mission (plum), deliverance (oxblood).

**Allowed literal colours:** drawn art and covers (`--art-*`, `--cover-*`
tokens, defined once in `app.css`); the appearance previews in
`AppearanceControls.svelte`, which must show looks other than the applied
one; the share-card and OG image scripts, which draw outside the page; and
the boot script and `$lib/appearance.ts`, whose browser-bar colours must be
literal. Nothing else.

## 2. Typography

Three faces, all SIL OFL and self-hosted, as on Open Word Bible:

- **Fraunces** (`--font-display`): headings and the wordmark. Weight 600.
- **Hanken Grotesk** (`--font-sans`): the interface, body copy, labels.
- **Gentium Book Plus** (`--font-serif`): reading text and Scripture
  (`.reading`, `.passage`, `.dek`, `.verse-art`).

Never set a heading in the sans or interface copy in the serif. The reader
may swap faces (section 8); code always names the token, never the family.

**Type scale**, ratio 1.25 anchored at 1rem (the Tailwind `text-*` steps in
`@theme`): eyebrow 0.75rem, small 0.875rem, body 1rem, h3 1.25rem, h2
1.563rem, h1 1.953rem, with page titles up to 46px through `.page-head h1`.
Pick the nearest step; don't invent one.

**Eyebrows** (`.eyebrow`, `.card-kind`) are 11.5–12.5px, weight 700, caps,
0.1em tracking. **Reading text** is Gentium at 1.18rem with 1.7 line height
and a 42rem measure. Every line height that sets running text multiplies by
`var(--leading)` so the reader's line-spacing choice reaches it.

**Sizes in rem** for anything a reader reads, so the text-size choice scales
it. Pixel sizes are for chrome that must not grow (header pills, tiny
badges).

## 3. Space, radius and layout

- **Radii:** 12px (`--radius-card`: cards, panels, bands), 9px
  (`--radius-sm`: inputs, small tiles, choices), 999px for pills and buttons.
  No others.
- **Column:** `.wrap`, 1160px, 20px gutters. Full-bleed bands break out with
  `--page-w` as the home hero does. Reading pages keep the 42rem measure.
- **Rhythm:** 8px steps inside components (8, 12, 16, 20, 24), and 32–56px
  between page sections (`.block` is 52px).
- **Logical properties** (`padding-inline-start`, `inset-inline-end`), so a
  future right-to-left language needs no rework.
- **Touch targets** at least 44px tall on phones.

## 4. Icons and art

- **Icons:** `Icon.svelte`, one line-art set on a 24px grid, 1.6px stroke,
  round ends, `currentColor`. Add a glyph there; no icon fonts, no second set,
  no emoji. Icon-only controls carry an `aria-label`.
- **Art:** drawn SVG in theme tokens (the dawn landscape, covers generated
  from the slug in `art/Cover.svelte`). Photos only from licensed sources,
  and never a photo that implies it shows a testimony's subject.
- **Ornament:** the gold diamond before section headings, `Ornament.svelte`
  rules around set-apart verses, the oxblood-to-gold footer hairline.

## 5. Components

Use the class; don't restyle it locally.

| Component | Class | Notes |
|---|---|---|
| Primary button | `.button` | Solid oxblood pill, one per view. |
| Secondary button | `.button.ghost` | Surface fill, `--line-strong` edge. |
| Pill | `.pill` | Filters and topics. Selected: `aria-pressed="true"` or `aria-current="page"`. |
| Header tool | `.tool-btn` | Round 38px: search, language, Aa. |
| Card | `.card` (+ `.card-kind`, `.card-title`, `.card-summary`, `.card-meta`) | Lifts 2px and takes an accent edge on hover. |
| Tile | `.tile` (+ `.icon-badge`) | Section doors with an icon in a soft accent circle. |
| Panel | `.panel` | Recessed `--surface-2` box for asides and notes. |
| Page head | `PageHead.svelte` / `.page-head` | Eyebrow, title, `.dek` in Gentium. |
| Section | `.block` + `.block-head` | Gold diamond, Fraunces h2, optional "See all". |
| Reading | `.reading` | Gentium column for articles and lessons. |
| Scripture | `.passage`, `VerseArt.svelte` | Verse numbers small and gold, as Open Word Bible sets them. |
| Field | `.field`, `.field-row` | Inputs with a `--line-strong` edge. |
| Empty state | `Empty.svelte` / `.empty-state` | Prefer leaving a section out to showing it empty. |

**Selected state** is the soft accent fill with an accent edge, everywhere:
pills, appearance choices, the current nav section.

## 6. Writing on the page

- Plain, warm, short sentences. Say what something is, not how clever it is.
- Sentence case for headings and buttons. A button names its action ("Read
  the testimony", not "Click here").
- Scripture is quoted from the Open Word Bible in the page's language and
  always carries its reference.
- Every testimony shows its source. Placeholder copy in designs is marked as
  such in [square brackets]; never a made-up story, person or quotation.
- Every word of the interface lives in `messages/<locale>.json`.

## 7. Accessibility

- Text clears 4.5:1 and control edges 3:1 in **every** brightness mode and
  palette. Check sepia and night too; they are the ones that drift.
- Real elements: `<button>`, `<a href>`, `<input>` with a `<label>`. Choices
  are native radio groups so arrow keys work.
- Focus is a 2px accent outline, offset 2px, and is never removed.
- Pages pass axe with no issues in every brightness mode.

## 8. Appearance settings

Readers choose how the site looks from the **Aa** button in the header
(`AppearanceMenu.svelte`) or the **/settings/** page; both use
`AppearanceControls.svelte` and the store in `$lib/appearance.svelte.ts`.
Choices stay on the device (`localStorage` key `evangelia.appearance`) and
need no account. The inline script in `app.html` applies them before the
first paint.

| Choice | Attribute on `<html>` | Values | From |
|---|---|---|---|
| Brightness | `data-theme` (always set) | automatic (follows the device), light, sepia, dark, night, high contrast | Open Word Bible |
| Colours | `data-palette` | oxblood (house, no attribute), cathedral, olive, hearth, dawn, monastery | Ochorus palettes |
| Typeface | `data-font` | book (Gentium, house), modern (Hanken Grotesk), readable (Atkinson Hyperlegible Next everywhere) | Open Word Bible |
| Text size | `data-size` | s 90%, m 100% (house), l 112%, xl 125%, xxl 140% of the root size | Open Word Bible |
| Line spacing | `data-leading` | compact 0.9, normal (house), roomy 1.15, through `--leading` | Open Word Bible |
| Motion | `data-motion` | full (house), reduce | Open Word Bible |

Palettes tint the light and dark grounds and the accent; in sepia only the
accent; night and high contrast keep their own colours. A new token must be
defined for every brightness mode, and a new palette for light, sepia and
dark. When a value here changes, change `$lib/appearance.ts`, the boot script
in `app.html` and `AppearanceControls.svelte` together; `appearance.test.ts`
checks they agree.

## 9. Motion

Gentle and brief: cards fade up as they come into view (`$lib/reveal.ts`),
hovers move 1–2px over 150ms. All of it stops for `prefers-reduced-motion`
and for the reader's own Reduce motion switch.

## 10. Checklist for a new page or component

- Tokens only, no hex. Checked in all six brightness modes at /style-guide/.
- Faces through `--font-display`, `--font-sans`, `--font-serif`.
- Sizes in rem for text; line heights multiply `--leading`.
- Existing classes before new ones; a new shared pattern is added to
  `app.css` and to this guide.
- Words in `messages/` for every locale, or a line in
  `backend/editorial/translations_pending.txt`.
- Title through `Seo.svelte`; content types registered in
  `search/registry.py`.
- Keyboard, focus outline, labels, 44px targets; axe clean.
