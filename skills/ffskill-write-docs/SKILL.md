---
name: ffskill-write-docs
description: Write or rewrite Firefox documentation that stays brief and earns every paragraph. Use for in-tree source docs, READMEs, design or architecture docs, briefs, proposals, and postmortems, or to cut a bloated doc down to what readers need.
license: MPL-2.0
---

# Write useful Firefox docs

A doc is useful when it tells its reader something true, important, and new,
stated as firmly as the evidence allows. Length is a cost the reader pays, so
every paragraph has to buy something.

## 1. Pin the reader and the question

Name the reader (a new contributor, a reviewer, a decision maker, a future
maintainer) and the question the doc answers for them. Read the code, bugs,
and existing docs the doc describes. Every claim about behavior comes from
something you read or ran. Note the file, symbol, or bug behind it.

Done when you can say who reads this, what they do after reading it, and
where each fact comes from.

## 2. Write the silver bullet

Write the one sentence the reader needs if they read nothing else: the
recommendation, the invariant, the decision, or what the system does and why.
Make it specific enough to be wrong. "The cache keeps DNS results for 60
seconds so a reload skips the network" works. "This document describes
caching" says nothing.

When the sentence will not come, the thinking is unfinished. Go back to the
code or the author for the missing fact. More words will not fix it.

## 3. Draft around it

Open with the silver bullet. For a doc longer than a screen, follow it with a
TL;DR of three to six sentences that you write last.

Then give only what the reader needs:

- **Context**: a descriptive title, the scope, and for briefs and proposals
  the author, date, and status. Say which parts are unfinished.
- **Motivation**: why this matters to the reader or to Mozilla, in level
  terms. State the problem, its cost, and who hits it.
- **Substance**, shaped by doc type:
  - *In-tree source doc*: what the component does, how to use it, the
    constraints a caller must respect, where the code lives. These live in a
    `docs/` folder registered with `SPHINX_TREES` in `moz.build`, and
    `./mach doc` builds them.
  - *README*: what this is, how to run or use it, where to go next.
  - *Brief or proposal*: the problem, the recommendation, the alternatives
    considered and why they lost, the risks, and the decision you need from
    whom.
  - *Architecture or design*: the components, how data and control flow
    between them, and the invariants. A table or diagram often replaces
    paragraphs.
  - *Postmortem*: what happened, the impact, the root cause, and the changes
    that prevent a repeat.

Write plain words and short paragraphs. Link to the code, spec, or bug where
the reader can verify a claim, and give the link instead of restating its
contents. Leave out anything the reader can get from `--help`, the code's own
names, or a linked page.

## 4. Run the usefulness gate

Check each paragraph against four questions:

1. **True?** Every claim matches what you read or ran. Remove a claim you
   cannot back. Do not soften it into something vague.
2. **Important?** The reader acts differently for knowing it.
3. **New?** The reader does not already know it from the title, the code, or
   an earlier paragraph.
4. **Strong?** State certain claims flatly. Mark a guess as a guess ("likely",
   "we think", "unmeasured") at the claim itself, once. Make a vague hedge
   precise or cut it.

Delete a paragraph that fails, and rewrite it only when the reader needs its
fact. Check that the silver bullet still matches the body, and update one of
them when they disagree.

Done when every remaining paragraph passes all four questions.

## 5. Cut to length

Reread from the top as the reader. Wherever you stall, because a sentence is
unclear or you doubt it, fix or delete it. Then tighten what remains:

- Lead each section with its point.
- Make a sentence that repeats a heading, the silver bullet, or the previous
  paragraph into the next new fact instead.
- Replace filler phrases with the fact itself, a staged buildup with the
  conclusion, and a closing summary with nothing.
- When `ffskill-slopremover` is installed, apply its edit rules.

When the draft shrinks a lot, the doc is better for it.

## Deliver

For a new doc, write the file where it belongs and report its path. For a
rewrite, edit the file and summarize what you cut and why in one or two
lines. List any claim you could not verify so the author can confirm it, and
any decision the doc needs that only the author can make.
