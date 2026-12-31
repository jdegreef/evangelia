# Testimony outreach kit

How Evangelia gathers true testimonies, again and again: who to ask, what to
send them, how to interview, and how to record consent. The Spanish version
is [testimony-outreach.es.md](testimony-outreach.es.md). The editors' guide to
writing and publishing a testimony is [testimonies.md](testimonies.md).

The public half of this kit is on the site:

- **Share your story** (`/testimonies/share/`, `/es/testimonies/share/`): the
  reader tells the story in three parts (before, what happened, since), or
  ticks "I would rather tell my story in a call".
- **Gather stories in your church** (`/testimonies/share/church/`): for
  pastors and ministry leaders. How to do it, an announcement to read out,
  the interview questions and a consent form, all printable. Send this link
  in every message below.

## The pipeline

1. **Ask** (the messages below). Aim for 10 published testimonies to start,
   at least 4 in Spanish, across the five categories.
2. **Receive**: each story arrives as a *Testimony submission* in the admin,
   status `new`. Those who asked for a call are filtered by "prefers call".
3. **Contact** within a week (status `contacted`). Thank them, and book a
   20-minute call (WhatsApp is fine).
4. **Interview** with the questions on the church kit page (status
   `interviewed`). Record only with permission. Ask who else knows the story.
5. **Draft**: the admin action *Make a draft testimony* copies the three parts
   into a draft. Write it up in the person's own words; never add detail.
6. **Approve**: send the person the final text and get their written "yes"
   (an email or WhatsApp reply is enough; keep it). Then tick *consent on
   file*, set *verification* honestly and publish.
7. **Follow up** after a year (`follow_up_on`): an "after" that has lasted is
   the strongest part of a testimony.

## Consent

- **In person**: the consent form on the church kit page, signed, photographed
  and kept (not in the database; note in *editor notes* where it is).
- **By message**: send the final text with the consent wording below, and keep
  the reply.
- **Minors**: a parent or guardian consents as well.
- **At risk** (converts from Islam, persecuted believers, victims of abuse):
  first name or a changed name, no photo, country at most. Say so on the form.
- The form is not legal advice. Before collecting stories at scale, have
  someone who knows the law in Costa Rica (and for EU readers, GDPR) look at
  it.

> **Consent by message.** Here is your story as we would publish it on
> Evangelia: [text]. If you agree, please reply "I agree" and tell us how you
> would like to be named: full name, first name only, or no name. You can ask
> us to take it down at any time by replying to this message.

## Messages

Replace the brackets. Keep each personal: name the person, say how you know
them. Link `https://evangelia.life/testimonies/share/church/` (or `/es/...`).

### To a pastor (email)

> Subject: The stories in your church
>
> Dear Pastor [name],
>
> I am writing from Evangelia (evangelia.life), a free site in English and
> Spanish that helps people understand, defend and share the Christian faith.
> One of its largest sections is true testimonies: conversions, answered
> prayer, healing, freedom, ministry, each one pointing to Christ and each
> with its source.
>
> Every church has people whose lives God has changed. Would you be willing to
> invite two or three in [church] to tell their story? We have a short kit for
> you, with an announcement, interview questions and a consent form:
> [link]. We publish nothing without the person's approval of the final words,
> and with your agreement we name your church as confirming the story.
>
> With thanks, [name]

### To a pastor or friend (WhatsApp)

> Hi [name]! I'm gathering true stories of what God has done for Evangelia,
> a free site for sharing the faith. Do you know someone in your church with a
> testimony that could help others meet Christ? Here's a short guide for
> churches: [link]. Thank you! 🙏

### To a ministry or mission agency

> Subject: Sharing your stories with a wider audience
>
> Dear [name],
>
> Evangelia (evangelia.life) is a free, bilingual site for learning to
> understand, defend and share the faith. Its Testimonies section tells true
> stories of conversion, answered prayer and ministry, with a clear source for
> each.
>
> [Ministry] has seen God at work in ways many people have never heard about.
> Would you let us share some of those stories? We can summarise published
> accounts with a link back to you, or write up new ones with the people
> involved, credited as you prefer. Anyone at risk is protected (no photo, a
> changed name). Our guide for partners is here: [link].
>
> Could we talk for 20 minutes in the next few weeks?
>
> [name]

### To Ochorus and Open Word Bible readers (newsletter or banner)

> **Has God changed your life?** Evangelia, our sister site, is gathering true
> stories of conversion, answered prayer, healing and freedom, so that others
> can meet Christ. Tell yours, in writing or in a short call. Nothing is
> published without your approval, and you can stay anonymous.
> [Share your story](https://evangelia.life/testimonies/share/)

### To a publisher or author (permission to summarise)

> Subject: Permission to summarise [title] on Evangelia
>
> Dear [name],
>
> Evangelia (evangelia.life) is a free, non-commercial site of true Christian
> testimonies. We would like to publish a short summary (about 400 words, in
> English and Spanish) of [person]'s story as told in [title], crediting the
> book and linking to where readers can buy it. We would not reproduce the
> text. May we? We are glad to send the summary for your approval first.
>
> [name]

### After a year

> Hi [name], it's a year since we published your story on Evangelia. Thank
> you again. How are you? We'd love to add a line on how things are now: an
> "after" that has lasted encourages readers more than anything.

## Published stories already on file

Ten well-documented published or historical testimonies are loaded as
**drafts** (`backend/content/seed/testimonies/`, loaded by
`load_testimony_drafts` on deploy; it publishes only those
listed in `approved.toml`). Each is
a short summary in Evangelia's words, citing the book and linking to it.
Before publishing one: read it against the source, check the facts and dates,
and, for books still in copyright, decide whether to ask the publisher (the
message above). See the README in that folder.
