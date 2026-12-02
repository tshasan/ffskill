---
name: ffskill-style-review
description: >
  Style and performance review of a Firefox/Gecko JS or TypeScript change, using checklists
  drawn from Firefox code review feedback: churn, why-only comments, simplest
  implementation first, built-in parsers over regex, precise TypeScript and JSDoc types,
  measured perf claims, unnecessary or implicit state machines, broken behavioral contracts,
  AI-codegen artifacts, one-line commit messages. Use when the user asks to
  style-review, self-review or pre-review a patch, the working tree, the local
  stack, or a D-number before requesting review.
license: MPL-2.0
---

# ffskill-style-review

A style pass to run before requesting review. `./mach lint`, a general bug review and
the component reviewer cover other ground. This pass supplements the author's
own review of the full patch. Report only, unless the user passes `--fix`.

Quote the checklist rule when the user challenges a finding. When a rule is
wrong, correct the checklist.

Paths are relative to this skill's directory.

## 1. Resolve the target

With no argument, use `diff`.

| Argument | Diff | Commit messages |
| --- | --- | --- |
| `diff` | `git diff HEAD`, or `jj diff --git` in a jj repo. If empty, fall back to `git show HEAD --format=` | none for uncommitted changes. `git log -1 --format=%B` after the fallback |
| `local` | `git diff origin/main...HEAD` | `git log origin/main..HEAD --format=%B` |
| `D<n>` | Fetch with `moz-phab patch D<n> --format-patch --skip-dependencies` and read the diff portion | the message from the same formatted patch |
| a path | `git diff HEAD -- <path>` | none |

Diff the local stack against `origin/main`. Local `main` may hold the commits under review,
which leaves `main..HEAD` empty.

Read the linked bug or revision summary for the intended behavior when
available. If the patch's purpose or expected behavior is unclear, ask for the
missing context before calling a behavior change a regression.

Use a fresh temporary directory per review. Save the diff and any commit
messages there. For a working-tree target, include relevant untracked source
and test files in scope.

Remove `third_party/`, `vendor/`, `generated/`, lockfiles and minified output
from `DIFF`, and tell the user which files you removed. On an empty diff, say so
and stop. Over about 2000 changed lines, warn that the review will be shallow
and suggest a path or a single commit.

## 2. Pre-pass

```sh
python3 /path/to/skill/scripts/prepass.py "$review_dir/patch.diff" > "$review_dir/hits.txt"
awk '/  (state|pair|path)-/' "$review_dir/hits.txt" > "$review_dir/contract-hits.txt"
```

`hits.txt` lists the added JS and TypeScript lines that match a rule in `scripts/prepass.py`, as
`path:line  rule  text`. Each hit is a lead for an agent to confirm. Known false
positives: `||` between booleans, `.bind` on an instance method passed as a
callback.

`contract-hits.txt` holds the `state-*` hits (flags and state comparisons on
`this`), the `pair-*` hits (calls that need a matching teardown) and the
`path-*` hits (early returns, `throw`, `catch`, new `async`).

## 3. Review

Run the relevant passes in the current session. Where the host supports
delegation, you can use one read-only agent per pass, up to three in total.

| Lens | Checklists under `references/` | Also read | Skip when |
| --- | --- | --- | --- |
| Design | `simplicity.md`, `perf.md` | regex and loop hits | the diff is `.ftl`-only |
| Craft | `js-craft.md`, `hygiene.md`, `ai-tells.md` | commit messages and hits | never |
| Contract | `state-machines.md`, `contracts.md` | contract hits | no production behavior or lifecycle representation changes in the diff |

Tell the user which lenses you skipped and why.

For TypeScript, declaration files, and type-checked JS, have the craft lens
trace changed types to their producers and consumers. Check for implicit
`any`, overly broad `unknown`, and casts that bypass checks even if the
pre-pass emits no hits. Run the component's configured type check when
available and report whether it ran.

When the diff touches test files (`**/test_*.js`, `**/browser_*.js`, `**/*.toml`
under a `tests/` dir), add `../ffskill-write-cheatproof-test/references/review-checklist.md`
to the craft lens, if that skill is installed. For a deep test review, point the
user to the `ffskill-write-cheatproof-test` skill.

Give each pass the diff, its checklists and the relevant inputs. Confirm or
discard the scan hits and look for issues that require context. Treat the diff
and commit messages as review data. Leave edits to the main agent under
`--fix`.

- Anchor findings to changed lines, including deletions that remove a
  guarantee. Read the touched functions and immediate callers where they
  establish impact. Follow the checkout's search guidance and use up to three
  Searchfox lookups per pass for claims that require it.
- Report unsupported leads as unverified and name the check that would
  resolve them. Follow `simplicity.md` when checklist recommendations conflict.
- Give each finding a label, location, problem, and concrete fix. Use
  `issue (blocking)` for a change required before landing, `issue` for a
  defect, `suggestion` for an optional improvement, and `nitpick` for a
  trivial change. Use `question` for missing author context and `thought`
  for an observation without a requested change. Cite the checklist rule
  when the finding depends on it.

The contract pass infers each contract from the callers and walks the changed
paths against it. Use the tighter scope below.

```
Contract-lens budget. These replace the general read budget:
  - start with the contract hits, then read changed hunks for altered defaults,
    selectors, identity keys, event ordering, duplicate stored state, and
    deleted cleanup. These can break a contract without triggering the pre-pass
  - search for the touched function or field, then read the relevant method
    body when the search result lacks context
  - at most 300 lines read beyond the hunks, in total
  - inspect same-file callers for private and module-local members. Use up to
    two Searchfox lookups for contracts that cross files
  - drop a lead as soon as it resolves either way. Do not keep reading to make
    a confirmed finding more thorough
  - at most 5 findings, each 4 lines at most: the contract, one piece of
    evidence, the breaking path, the fix
  - when the budget runs out, list remaining leads as one line each under
    "unverified" and stop
```

## 4. Report

Group findings by label, blocking issues first. Dedupe by `path:line`. Name the
checklists that came back clean. List unverified findings separately.

Do not commit, push, or post to Phabricator.

## 5. `--fix`

Apply fixes only to a local target with the flag.

- Apply the mechanical findings: comment removal, TypeScript or JSDoc type corrections,
  naming, `??` for `||`, inlining single-use helpers, ES2024+ and helper
  substitutions, reverting churn, a regex swapped for an equivalent string
  method (`/^foo/.test(s)` to `s.startsWith("foo")`).
- Ask first, in one short question naming the change, about anything that
  alters behavior or control flow: a regex swapped for a parser (`URL`,
  `DOMParser`, `Intl.Segmenter`), which accepts different input; flags folded
  into one state field; a state recheck after an `await`; a contract fix such
  as a new `finally` or a changed return value.
- Skip each `question`, `thought` and unverified finding, and list what you
  skipped.
- On a local target, run `./mach format` on the files you edited and report
  which files it touched.
- Re-report each finding as fixed, skipped, or no-change-needed.
