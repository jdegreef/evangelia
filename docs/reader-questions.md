# Reader questions

"Ask a question" (`/questions/ask/`, linked from the Questions hub and the
foot of every question) lets readers send the questions they really have.
Each arrives privately as a **Reader question** in the admin (Apologetics →
Reader questions). Nothing is published as it is. At most five an hour come from one address, and a hidden field catches most bots.

## Working the queue

1. Read the `new` ones. Set **Already answered elsewhere** and fill in
   *answer slug* when an existing question answers it; **Not for the hub**
   for the rest (keep a note why).
2. For a question worth answering, select it and run **Start a draft answer
   in the Questions hub**. It makes a draft Question in the reader's language,
   marked *from reader*, with the reader's words as the title (edit them;
   never publish a name or personal detail), and sets status *Being answered*.
   Only do this when the reader ticked *may publish*.
3. Write the short answer and the essay as for any question (Scripture links
   as `owb:JHN.3.16`), choose the category, and publish.
4. Run **Email the reader the answer**. It writes to readers who left an
   email, once, with a link to the published answer, and sets *Answered*. It
   skips any whose answer is not published yet. It needs email to be set up
   (docs/email.md); without it the email is only printed in the log.

The hub lists published reader questions under **Readers asked**, and their
pages say "A reader asked". `ask` is reserved and cannot be a question's slug.
Add a question to `apologetics/library/` instead when it should be part of the
bundled set in both languages.
