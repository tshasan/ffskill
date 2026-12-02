---
name: ffskill-tight-comments
description: Tighten the code comments a Firefox patch adds or changes, keeping only the ones that tell a maintainer something the code cannot. Use on a working tree, commit, local stack, or D-number when comments or JSDoc are verbose, narrate the code, or restate it.
license: MPL-2.0
---

# Tighten comments in a Firefox patch

A comment earns its place by telling the next maintainer something true that
the code in front of them cannot: why this approach, where a value comes from,
what breaks if it changes. Most comments that pass this test fit on one line.

## 1. Collect the comments the patch touched

Select the patch:

- **Working tree**: `git diff HEAD` plus untracked files from
  `git status --short --untracked-files=all`, or `jj diff --git` in jj.
- **A commit**: its diff against its parent.
- **`local` or "my stack"**: the diff from the stack's upstream base.
- **A D-number**: `moz-phab patch D123456 --raw --skip-dependencies`.

List every comment the patch adds or changes. That includes line and block
comments, JSDoc, comments in tests, manifests, CSS, and Fluent files, and
comments in new files. Comments the patch leaves untouched are out of scope.

Done when every added or changed comment is on the list with its file and
line.

## 2. Judge each comment

Read the code each comment sits on, then give the comment one verdict:

- **Keep**: it is true, short, and gives the reason, origin, or constraint.
- **Tighten**: the reason is real but buried. Cut it down to the reason. In
  "We need to clone the metrics here because the observer mutates them later,"
  only "the observer mutates them later" is the reason, so write
  `// Clone: the observer mutates them later.`
- **Delete**: it repeats the code, the names, or the types. Delete narration
  ("Now we loop over the tabs"), history ("Changed from X to Y", "New
  approach"), notes to the reviewer, section banners, commented-out code, and
  anything that is no longer true.
- **Move**: it is useful but in the wrong place. Rationale for the change
  goes in the commit message. A design overview goes in the component's docs.
  An open question goes in the bug or the review.

Keep these as they are: license headers, lint and tool directives
(`eslint-disable`, `@ts-expect-error`, `prettier-ignore`), JSDoc types the
type checker reads, and `TODO` with a bug number.

For JSDoc, keep a one-line summary only when the name does not already say it.
Keep `@param` and `@returns` for the types and for meaning the name hides,
such as units, ranges, ownership, or `null`. Leave out the descriptions that
restate a parameter's name.

When the author's checklist in
`../ffskill-style-review/references/hygiene.md#comments` is installed, apply
it as well.

Done when every comment on the list has a verdict.

## 3. Apply

By default, edit the comments in place. For a review-only request, report the
verdicts and the suggested wording instead.

- Change only comment text. Leave executable code, string literals, and
  formatting outside the comment exactly as they were.
- Keep the author's voice and terms. Use the same terms as the code and the
  spec.
- For a committed patch, leave the edits in the working tree and name the
  commit they belong in. Fold them in only when the user asks (in jj, with
  `jj squash` into that change).

Check the result. The new diff should change only comment lines. Run
`./mach lint` on the touched files so a removed directive or broken JSDoc
shows up.

## Deliver

Report the count of comments kept, tightened, deleted, and moved. Show each
tightened comment before and after. For a moved comment, show where its text
should go, such as the commit message line. Flag a comment that seems to
contradict the code instead of quietly rewriting it.
