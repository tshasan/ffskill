# Simplest thing first

When two checklists conflict, this one wins. Find the simplest implementation first, and add complexity only when the
code needs it.

Scope: "no caller yet" is not by itself a finding for a toolkit component whose
stated goal is to serve features other teams build. The platform half of such a
patch is the deliverable. Still flag the parts of it that encode guesses about
what those features will want, and suggest landing the platform half and the
first consumer as separate commits.

## Speculative configuration

Options added "for flexibility" before a second caller exists. The most
common finding under this checklist.

- An option for a value that should always hold, such as a `maxLength` limit.
  Hardcode it, and the code enforces the limit on every call. Defaults wired
  through as options are an anti-pattern that LLMs reinforce.
- A configurable behavior with one call site, every caller passing the same
  value. Make it the default behavior.
- A cluster of optional parameters justified in the abstract. Without a caller,
  the reviewer cannot tell which ones are needed.
- A preference for a tuning value with no current rollout, user, or operational
  need. Prefer a named constant when existing callers share the policy.

## Needless indirection

- A helper called once that only forwards or hides straightforward code.
  Keep a helper that gives a distinct strategy or shared decision a clear
  owner.
- Destructuring a parameter on the first line of the function.
- An options object for one or two arguments. Use positional parameters.
- Destructuring intermediates instead of building the result once at the end. You
  also lose the type annotation and the language-server docs.

## Defensiveness that buys nothing

- `Object.freeze` on internal, non-exported constants that nothing is likely to
  mutate.
- A guard the callee already performs, such as `if (href)` wrapping a
  `maybeAddLink` that checks.
- `?.` on something that always exists, such as `lazy.console?.debug`.
- `|| undefined` on a property read. Absent properties read as `undefined`
  already.

## Unnecessary dynamism

- Computing what the code already fixes, such as indexing "the last item" when
  the shape is deterministic. Bugs get in there.
- `while (true)` outside a program-lifetime loop. Use a loop form whose
  condition shows how it terminates.

## Complexity creep

Flag complexity added to code that is already hard to follow, such as a long
loop, even when you have no alternative to propose.

## Layering

Keep a concern inside the module that owns it. Callers should not have to learn
its vocabulary.

- Feature code that knows telemetry particulars, such as Glean details.
- A caller handling errors the owning module could absorb. Put the `try`/`catch`
  in the telemetry module and its recording function becomes infallible.
- Normalizing the same value in two layers. Normalize once, at one owner.
- A strategy-specific branch in the dispatcher. Keep it with the strategy
  unless the dispatcher needs it to choose which strategy to run.
- Widening or mutating an existing interface to fit a new caller.

## Narrow at the boundary

Collapse a union early and the downstream branches disappear. Convert a value to
an `Error` where it enters, and later code needs no `String(errorStr)`.
