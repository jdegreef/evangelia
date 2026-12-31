# People who write to us

`/follow/` ("I want to follow Jesus", a door on the home page) sets out the
good news, how to answer it, a prayer, what comes next, telling someone and
finding a church. Under "Tell someone" it can also show **Write to us**: a
form that reaches a real person, who writes back by email.

## Turning it on

The form is **hidden until someone is in place to reply**, and so is every
word that promises a reply. The rest of the page works without it. Set these
on `evangelia-api` in Render:

| Variable | Value |
|---|---|
| `CONNECT_EMAILS` | who is emailed when someone writes, comma-separated |
| `CONNECT_LANGUAGES` | the languages they can answer in; `en,es` when unset |
| `EMAIL_HOST` and the rest | the email service (docs/email.md) |

The browser asks the API whether the form is open, so nothing needs
rebuilding. To close it (a holiday, nobody free), clear `CONNECT_EMAILS`.

## Replying

1. Everyone in `CONNECT_EMAILS` gets an email with what the person wrote.
   **Reply** goes straight to that person, from the replier's own address.
2. Agree who takes it, and put their name in *replied by* in the admin
   (People who wrote to us → Contact requests). Set the status to *In
   conversation*, then *Finished*.
3. *Emailed to us* shows a red cross if the notice could not be sent. The
   request is still there; run **Email these to the people who reply, again**.
   Look at the list once a week in any case.

## Care

- What people write here says what they believe, and in some countries that
  is dangerous. Don't forward it, name them, or add them to a mailing list.
  Delete the request, and the emails about it, when the conversation ends.
- The form asks anyone under 18 to write with an adult. If a child writes
  alone, two adults should be on every email, with a parent brought in early.
- If someone is in danger or speaks of ending their life, reply at once and
  give them a helpline (findahelpline.com) or their emergency number.
- Point people to a church near them and to `/new/`. The aim is that they
  are known by Christians in person, not that they keep writing to us.

The count of requests per month (the admin's date filter) is one of the three
numbers the use case review suggests watching.
