# Churn, comments, reuse, regex, commit message

## Zero churn

Each touched line must serve the task.
Reviewers read and comment on every extra change, so re-read the whole diff
before requesting review and revert what the task did not need.

Flag:

- A `-`/`+` pair that means the same thing: requoting, reflowing, reordered
  arguments, a renamed local.
- An errant capitalization or wording change.
- A deleted or reworded pre-existing comment the change did not require.
  Blocking: the reviewer will ask whether the comment was outdated or the edit
  was a mistake.
- Any edit outside the task, however defensible on its own. It can introduce
  bugs the review is not looking for, and belongs in its own patch with its own
  bug.
- Work belonging to another patch in the stack.
- Scope creep on a security patch, which should address the security issue and
  nothing else.
- Debug leftovers: `console.log`, commented-out code, a loosened pref or timeout,
  `.only` or `.skip`.

Two exceptions:

- Editing outside your component is legitimate when it is the fix. The monorepo
  lets you edit the whole platform, at the cost of extra reviewers. The rule
  bans unrelated churn.
- Churn is the cleanup you volunteer. A reviewer may still ask for a drive-by
  cleanup in code you touched.

## Comments

Terse, minimal, why only. A comment
gives context the code cannot: "Clone the metrics because <reason>", where
"Clone the metrics" alone restates the line. When the code is short, leave the
what out.

Flag:

- Any comment restating the line below it.
- A comment describing work nobody is doing, or one that has drifted from the
  code.
- A security-relevant constant with no documented reasoning: why it exists, why
  it has this value, why it is hardcoded.
- Section banners and `// --- setup ---` dividers.
- `TODO` or `FIXME` with no bug number, commented-out code, emoji.

Keep: why this approach beat the obvious one, where a constant came from, the bug
number behind a workaround and what breaks without it, an invariant a future
editor would otherwise violate, a pointer to the spec or platform quirk.

Put the reason for a non-obvious threshold, deadline, or re-arming rule next
to the code. Use longer-lived docs for the feature's purpose and caller-facing
behavior. Use the same terms as the policy or API the docs describe.

Removing a comment is in scope only when the patch added it. Leave pre-existing
comments alone.

## Reuse what the tree already has

Flag a new helper that duplicates one the tree already has. Verify
with `searchfox-cli` before claiming a helper exists.

- A duplicated constant or selector, above all across modules that will drift.
  Export it from one module.
- A constant left dead by a refactor, or two constants for one concept holding
  different values.
- Hand-rolled equivalents of `PathUtils`, `IOUtils`, `Services.*`,
  `AppConstants`, `DeferredTask`, `EventEmitter`,
  `ChromeUtils.defineESModuleGetters`, `XPCOMUtils.defineLazyPreferenceGetter`,
  `console.createInstance`, `crypto.randomUUID()`, `TestUtils`,
  `BrowserTestUtils`, `moz-*` widgets, design tokens, Fluent.
- **Parsing what the platform normalizes for you.** An anchor's `.href` gives
  the normalized absolute URL. A regex over the raw attribute can break URLs.

## Regex

Reject by default. Every added regex is an `issue` unless no built-in parser or
string method can do the job. The author justifies the regex; the reviewer
does not owe an alternative. A regex standing in for a parser accepts input the
format rejects and rejects input the format allows.

| Regex doing this | Use |
| --- | --- |
| prefix, suffix, substring test | `startsWith`, `endsWith`, `includes` |
| fixed-delimiter split, literal replace | `split`, `replaceAll` with a string |
| trimming whitespace | `trim`, `trimStart`, `trimEnd` |
| URL parts, query strings, validity | `URL`, `URL.parse`, `URL.canParse`, `URLSearchParams` |
| URL matching against a pattern | `URLPattern`, or `MatchPattern` in chrome code |
| scheme, host, base domain in chrome code | `Services.io.newURI`, `nsIURI` fields, `Services.eTLD.getBaseDomain` |
| HTML stripping, tag or attribute extraction | `DOMParser`, `textContent`, `querySelector`, `getAttribute` |
| escaping for a selector | `CSS.escape` |
| JSON-shaped text | `JSON.parse` |
| numbers | `Number`, `Number.parseInt`, `Number.parseFloat`, `Number.isInteger` |
| dates and times | `Temporal`, `Date`, `Intl.DateTimeFormat` |
| words, sentences, graphemes | `Intl.Segmenter`. `\w` and `\b` break on non-Latin text |
| file paths | `PathUtils.filename`, `PathUtils.split`, `PathUtils.join` |
| headers, MIME types | `Headers`, `Services.netUtils.parseResponseContentType` |

Allow a regex only when the input has no structured format the platform can
parse and a chain of string methods would be harder to read. In that case:

- hoist it to a module-level `const`, since per-call parse cost is a real
  finding (see `perf.md`)
- avoid nested quantifiers on untrusted input
- use `matchAll` over an `exec` loop sharing `lastIndex`
- set `u` or `v` on user text
- comment the why: which format it parses and why no built-in fits. Do not
  restate the pattern

Flag a hoisted, well-commented regex anyway when a built-in from the table
covers it.

## Commit message

One line, no summary body.

```
Bug NNNNNNN - Terse imperative description of the change r?reviewer
```

Groups take `r?#group-name`, individuals `r?username`. Imperative, no trailing
period, under 72 characters where it fits. Flag a body paragraph, a bullet list
of changes, a "Summary:" section, "This patch...", a test plan, or any
generated-by or co-authored-by trailer. Allow a body only for a why the
one-liner cannot carry. Flag a missing or wrong bug number, a missing `r?`, and
stray `DONTBUILD`.
