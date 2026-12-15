# Photos

Evangelia's pictures are drawn for the site (the home landscape, the section
icons, the course covers) in the theme's own colours. Licensed photographs can
be added on top, slot by slot, in `frontend/src/lib/photos.ts`. An empty slot
keeps the drawn art.

## Rules

- **Licence**: only photos the licence lets us use without asking: Unsplash,
  Pexels, CC0, or CC BY 4.0 with the credit shown. Keep the photo's page as
  `creditUrl`. No "free" images from search results without a licence page.
- **No implied subjects**: never put a face next to a testimony unless the
  photo *is* that person, sent by them with consent (testimonies carry their
  own `image` in the admin). Section and hero photos show places, light, hands,
  open books, groups seen from behind: nothing a reader could take for the
  person in a story.
- **Size**: about 1600px wide for the hero, WebP or JPEG, under 250 KB, in
  `frontend/static/photos/`. Fill `width` and `height` so the page does not jump.
- **Alt text**: what the picture shows, briefly; `''` when it only sets a mood.

## The hero slot

The hero photo sits behind the words under a veil of the page's own colour, so
the text keeps AA contrast in light and dark mode, and the drawn hills still
run into the page below it. The credit shows at its foot.

Good subjects: first light over hills or mountains (Costa Rica's central
valley, the Andes), a path or road at dawn, an open Bible in window light,
people walking together seen from behind. Searches to start from:
"sunrise mountains road", "morning light valley", "open bible window light",
"friends walking sunset" on unsplash.com and pexels.com.
