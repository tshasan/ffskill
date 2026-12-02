---
name: ffskill-stop-slop
description: Edit Firefox bug reports, review comments, commit text, UI copy, and other engineering prose for clarity. Use when asked to remove filler or formulaic writing, or to clean up code comments while preserving their technical meaning.
license: MPL-2.0
---

# Edit engineering prose

Use the draft and its audience to decide what earns a sentence. Preserve
technical claims, identifiers, links, quotations, and the author's degree
of certainty. Keep wording the author explicitly wants to retain.

- In a review comment, lead with the failing case, the effect on a caller, or
  the question that would resolve the concern. Make the requested change
  clear. Preserve the author's distinction between a blocker and an option.
- In a bug report, keep the steps, observed result, and expected result
  distinct. Retain exact error text, build details, and conditions that
  affect reproduction when the draft supplies them.
- In a commit description, use the patch or bug context to establish what
  changed and why. Keep the bug ID, reviewer markers, and revision links.
  For a request to rewrite actual commits, use `ffskill-clean-commits`.
- In UI copy, name the action or destination in the control label. Keep
  headings and nearby text when they help the reader choose or act. Cut
  slogans, unsupported promises, and labels that repeat adjacent text.

## Edit the draft

- Lead with the useful fact, action, or consequence. Cut ceremonial
  introductions, staged reveals, imagined objections, and generic closers.
  Keep a real contrast when it changes what the reader needs to know.
- Tie performance, privacy, and compatibility claims to the evidence in the
  task. Keep the test conditions with any number. If a draft says a change
  is faster and gives no measurement, describe the verified change, such as
  the request it avoids. Use figures, quotes, and attributions only when a
  source supports them. Flag missing evidence when the claim matters.
- Use the specific verb or component name where a broad statement hides
  what happened. Name who acted when that affects accountability. Keep
  passive voice when the actor is unknown or irrelevant.
- Unpack repeated slogans, forced groups of three, and identical sentence
  patterns. Keep the author's register and intentional emphasis. Remove
  bold labels, extra headings, or quotation marks used only for decoration.
  Break up asides when repeated dashes make sentences harder to follow.

## When asked to edit code comments

Limit edits to the requested comments. Remove decorative banners, workflow
narration, and descriptions that merely repeat a signature. Keep tool
directives, license notices, meaningful JSDoc types, and the constraints a
maintainer needs, such as why an observer must run before teardown or which
bug requires a workaround. Check that the diff leaves executable code intact.

## Deliver

Compare the result with the source for changed facts, scope, and certainty.
For a chat draft, return the edited copy ready to paste. For an identified
local file, edit only the requested passage. Flag a factual ambiguity briefly
if resolving it would require guessing.
