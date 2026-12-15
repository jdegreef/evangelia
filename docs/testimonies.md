# Testimonies

The Testimonies section (`/testimonies/`, `/es/testimonies/`) is Evangelia's
largest: true accounts of what God has done, told so that readers meet Christ,
not a hero. This page is the editors' guide. Rows are the `Story` model in
`backend/content/models.py`; the API is under `/api/content/testimonies/`.

## Categories

| Tab | `category` | For |
|---|---|---|
| Conversions | `conversion` | Coming to faith. Set `background` too (atheist, Muslim, Hindu, addiction, prison...) |
| Miracles & healing | `miracle` | Healings and other miracles. Aim for "Records seen" |
| Answered prayer | `prayer` | Specific prayers and specific answers |
| Ministry & mission | `ministry` | Evangelism, mission, church planting, Bible translation |
| Deliverance & restoration | `deliverance` | Freedom from addiction, the occult, despair; restored families |

Readers can also filter by background, country, decade and format (written,
video, audio). Collections (`TestimonyCollection` in the admin) gather
testimonies under a title, such as "From Islam to Christ", or make a page to
send to a friend, such as "Read this if you doubt God exists".

## The shape of a testimony

Write **Before**, **The turning point** and **After**, each a few paragraphs,
then choose a **key verse** (`2CO.5.17`). The page shows the verse from the
Open Word Bible. A video testimony goes in `video_url` (YouTube or Vimeo,
embedded without tracking cookies) with its transcript in `body`.

Every testimony should point to Christ. Avoid praising the person, a ministry
or a method; avoid promising readers the same outcome ("God will heal you
too"); and keep to what the person actually says happened. Never add detail
for drama. Claude drafts wording only from a source an editor supplies and
never invents a story, a person, a quotation or a miracle.

## Trust

The admin will not publish a testimony without a **source** and, unless it is
a published or historical record, **consent on file**. Choose the
verification level honestly; readers see it under "How we know":

| `verification` | Means |
|---|---|
| Told by the person | We spoke with the person (or have their written account) and found nothing against it |
| Confirmed by a church | A pastor or ministry that knows the person confirms it. Name them in the note if they agree |
| Records seen | We have seen medical or other records. Do not publish the records |
| Published record | Taken from a published book, article or historical account, cited in `source` |

`reviewed_by`, `reviewed_at`, `follow_up_on` and `editor_notes` are never
shown. Use `follow_up_on` to check in with the person after a year: an
"after" that has lasted is the strongest part of a testimony.

## Protecting people

Tick **protect identity** for anyone at risk, above all converts from Islam or
where conversion is dangerous, and for testimonies involving abuse or crime.
Then use a first name or a changed name, no photo (the admin refuses one),
and the country at most; leave `country` blank if even that could identify
them. The page tells readers that names and places were changed. Submissions
marked "could put me in danger" arrive with protect identity already ticked.

## Readers' stories

"Share your story" (`/testimonies/share/`) saves a private
`TestimonySubmission`: the story in three parts (before, what happened,
since) and the reader's verse, or a request to tell it in a call ("prefers
call"), with contact details, consent to publish and to
be contacted, and whether to publish anonymously. Nothing a reader sends is
published as is. In the admin, work through `new` submissions: contact the
person, interview them (a 20-minute call gives a far better testimony than the
form), then use the **Make a draft testimony** action, edit it into the shape
above, set verification, and publish. Submissions are limited to 5 an hour per
address and carry a hidden field that catches most bots.

Churches and ministries gather stories with the printable kit at
`/testimonies/share/church/`; the messages to send them, and the whole
outreach process, are in [testimony-outreach.md](testimony-outreach.md).
Published testimonies summarised from books wait as drafts in
`backend/content/seed/testimonies/` (see its README).

## Featuring

The featured testimony (top of `/testimonies/` and the home page) is the one
with the newest `featured_from` that is not in the future, so a month of
features can be scheduled ahead. The site is static, so it changes when the
site is rebuilt; a daily rebuild moves it on. The admin action "Feature from
today" sets it.

## Sourcing

- James's circles: churches, pastors and missionaries, and the Ochorus and
  Open Word Bible readers.
- Partner ministries: mission agencies, prison ministries, Bible translators,
  addiction recovery ministries. Many have stories waiting for a wider
  audience; agree how they are credited.
- Spanish-speaking churches in Costa Rica and Latin America.
- Interviews, written up by an editor and approved by the person.
- Published testimonies, only with the publisher's permission, or as a short
  summary that links to the source.
- The "Share your story" invitation at the foot of every testimony page.

## Not built yet

- **Generated share images** (a picture card with the title and key verse for
  WhatsApp and Instagram). Pages already carry Open Graph tags and use the
  testimony's photo when it has one.
- **Video and audio hosting and subtitles**: link YouTube or Vimeo for now;
  Cloudflare R2 or Stream later.
- **World map** of testimonies; the country filter covers it for now.
- **Prayer wall**, where answered requests later become testimonies.
- **"One story a week" email**: needs an email service.
- **Daily rebuild** so the featured testimony moves on by itself (a Render
  cron job calling the static site's deploy hook).
