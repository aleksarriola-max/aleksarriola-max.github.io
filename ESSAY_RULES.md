# How essays are written here

Six short ones a week, Monday to Saturday. One big one on Sunday. `publish_essay.py` puts them out at 9am UTC.
These rules replace any older instructions about essays, including the ones in scheduled tasks.

## For both

- **Start with the projects nobody has written about.** Run `python publish_essay.py projects`. It lists every project on the site, including new ones, which add themselves when they are published. Any project marked "WRITE ABOUT THIS ONE" goes first.
- **It comes from something Aleks made.** Read the repository before writing: README, `docs/`, `eval/`, tests. Use its real numbers and link to them. If a number can't be found in a file, it doesn't go in.
- **Don't invent a life.** No conversations, clients, feelings or scenes that aren't written down somewhere. "I expected X" needs a file that says so.
- **Say what failed.** The best line is usually in the limits section of a README.
- **One idea.** If the title needs "and," it's two essays.
- **Write the way he talks.** Short words, first person, some short sentences. No dashes used as commas, no "it's not X, it's Y" as a habit, no "quietly," no famous quotes as an opening, no closing line that sounds like a poster.
- Never write about the private repositories, and never about the fraud tabs of the scanner.

## Short ones (150 to 220 words)

- Keep between 15 and 30 waiting. When refilling, write at most 12 at a time.
- Out of every 12: at most 2 about the same project, at least 3 kinds of start (a scene, a number, a mistake, a rule someone got wrong, a question).
- Run `python publish_essay.py check`. It shows the closest published essay for each one. Rewrite anything above 0.45.
- Give each one a `"project"` (its slug on the site). The page shows a link to that project under the essay.
- Add each one to `essay_topics_log.json`. Bodies are `<p style="margin-bottom:1.4rem;">…</p>`, `date_label` is empty, ids continue from the highest.

## Big ones (one a week, 600 to 900 words)

A page of its own in `essays/<slug>/index.html`, using `essays/essay.css` and `essays/essay.js`. Look at `essays/one-day-late/` first.

- **The reader does something.** Moves a day, picks an email, judges an answer. The point has to land in their hands before the text explains it. If the essay works the same without the figure, it's a short one.
- **The figure uses the project's own numbers**, copied from its files, with a comment that says which file.
- **Blender when the object is the argument.** The doors in "One day late" are the model. A pretty picture next to the text isn't enough. Keep the script in `blender/essay_<name>.py`.
- **A link to finance, business or daily life** that a person outside tech would repeat at dinner.
- **A part called "What this doesn't prove"** or similar.
- **A different kind of interaction from the last three.**
- Works with a keyboard, on a phone, and with reduced motion. Cover: `cover.webp` (1600 or 2000 wide) and `cover.jpg` (1200 x 630).
- Add it to the end of `essays/big.json` with `"date": ""` and its `"project"`. The next free Sunday publishes it. Keep at least two ready.

### Ideas for next time

| Idea | Project | What the reader moves |
| --- | --- | --- |
| How many times can you hit undo on a payment? | OpsFlow, Tallyhound | Hold or release each line of a payment run |
| What did you know at 4:05pm? | Night Desk | A clock that hides everything published later |
| Which shot was better? | Performance Passport | Two shots on a pitch, against the model |
| A blind person reads your microwave | By Ear | Close your eyes, follow the voice |
| The same dollar, seven steps later | Token Station | Follow one dollar from the wallet to the Treasury bill |
