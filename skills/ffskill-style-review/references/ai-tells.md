# AI-codegen tells

Expect the patch under review to be agent-written. Agents leave these
artifacts, and the fix is most often to simplify.

## Comments addressed to the author instead of the maintainer

- A comment narrating the reasoning that produced the code: "We need to handle
  the case where...", "First, we check...", "This ensures that...". It reads as
  the agent talking to itself and does not help anyone maintain the function.
- A comment restating the implementation in prose. In a test it leaks
  implementation details, the comment equivalent of a tautological test.
- Comments on every line of an obvious block, uniform in tone and length.

## Structure that exists because generation is cheap

- A named helper at file scope that only forwards its arguments or hides a
  straightforward operation. See Needless indirection in `simplicity.md`.
- Options, defaults, and config threaded through for a single call site. See
  Speculative configuration in `simplicity.md`.
- Defensive guards, `Object.freeze`, and `?.` where nothing can be absent.

## Patterns copied without understanding

- Hand-rolled string or HTML encoding instead of the DOM. Manual encoding is
  where bugs and security issues get in.
- A regex reimplementing what the platform normalizes or parses (`.href`, `URL`,
  `DOMParser`, `Intl.Segmenter`). See the parser table under Regex in
  `hygiene.md`.
- Dynamic access where the shape is fixed, such as indexing the last item.
- Idioms borrowed from another language or another module, dropped into a file
  that does things differently.

## Incoherence across the diff

Generated patches drift. Half a rename lands, an interface changes in one place
and not the next, formatting differs between adjacent functions.

- Unrelated edits scattered through the diff with no connection to the task.
  `hygiene.md` covers the cost. Here they show the author did not read the
  patch end to end.
- Naming inconsistent within one function. When the function binds one global
  to a local (`doc`), it should bind the others the same way (`win`), so the
  reader can tell which names are local.
- Two constants for one concept, one of them dead.

## Reporting from this lens

Do not report "this looks AI-generated"; the author cannot act on it. Report
the artifact and the simplification.
