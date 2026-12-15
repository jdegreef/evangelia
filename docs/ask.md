# Ask Evangelia

An assistant at `/ask/` that answers a reader's question **only from Evangelia's
own pages and the Open Word Bible**, with numbered links to each source. It is
the `ask` app in the API and `src/routes/ask/` on the site.

## Turning it on

Set `ANTHROPIC_API_KEY` on `evangelia-api` in Render (a key from
console.anthropic.com, in a workspace with a spend limit). Until it is set, the
API answers `GET /api/ask/` with `{"enabled": false}` and the site shows no way
in: the footer link, the "Didn't find your question?" box on /questions/ and
the "Ask Evangelia" line in search appear only when it is on. The page itself
says it is not open yet.

| Variable | Default | What it does |
|---|---|---|
| `ANTHROPIC_API_KEY` | (none) | Turns the assistant on |
| `ASK_MODEL` | `claude-opus-5-5` | The Claude model. `claude-sonnet-5-5` costs half; `claude-haiku-5-5` about a fortieth, with plainer answers |
| `ASK_DAILY_LIMIT` | `300` | Questions answered per day (UTC), all readers together |
| `ASK_MONTHLY_BUDGET_USD` | `50` | Dollars per calendar month; past it the assistant rests until the 1st |
| `ASK_REPEAT_DAYS` | `7` | The same question again within these days gets the stored answer, free |

Each reader may also ask 6 questions a minute and 40 a day
(`ask_burst`, `ask_daily` in `REST_FRAMEWORK`).

## What a question costs

About 8,000 tokens in (the question, the rules and up to six pages plus four
passages, each cut at about 4,500 characters) and 500 to 1,000 out, so about
**$0.04 to $0.06 a question** on Opus 5.5 ($4 / $20 per million tokens).
A question the site has nothing on is not sent to the API and costs nothing;
nor does a repeat. The admin's **Asked questions** list shows each one's cost.

## How it answers

1. `ask/retrieval.py` finds the pages that share words with the question, in
   the reader's language, through the search registry (every content type
   registered in `search/registry.py` is a possible source), and the Open
   Word Bible passages those pages cite (`owb:` links).
2. `ask/assistant.py` sends them to Claude as search results with citations
   on, under rules in `SYSTEM`: answer only from the sources, quote Scripture
   only from the passages given, never invent a story, person, quotation or
   miracle, hold to historic Christian teaching, be warm and brief, decline
   questions off the subject, and point anyone in danger to real help.
3. Each citation becomes a numbered link to its page; the API escapes any HTML
   and drops links other than Scripture and the cited pages.

## For editors

Admin → **Ask Evangelia → Asked questions** lists every question (no names or
addresses are kept), what was answered and its sources. Questions marked
`no_sources` are ones the site has not answered yet: good candidates for new
pages. To improve an answer, improve the page it draws on.
