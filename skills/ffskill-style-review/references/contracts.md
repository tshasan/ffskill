# Implicit behavioral contracts

Callers rely on promises a function does not state: that it returns an array and never `null`, that `init()` ran first, that
the promise always settles, that every `addObserver` has a matching
`removeObserver`. A patch breaks one of these by adding a path, such as an early
return, a new `catch`, a new caller, or a new `await`, that the old code never
had.

`state-machines.md` covers the contracts about order of operations on a single
object. This file covers the rest.

## Method

1. For each function or class the diff touches, write down the contract its
   existing code and callers already rely on. Infer it from evidence: the
   function name, its JSDoc, how every current caller uses the result, and how
   sibling implementations (other actors, other providers, other `handleEvent`
   branches) behave.
2. List every execution path the `+` lines add or change: early `return`s,
   `throw`s, `catch` blocks, `await` points, new call sites, new branches.
3. Walk each path against the contract. Report a path that breaks it.

A contract needs evidence. Name it in the finding, such as "all
four callers index into the result without a null check (a.mjs:40, b.mjs:88,
...)".

## Contracts to check

- **Return shape.** The function always returned an array, an object, or a
  resolved value. The new early return yields `undefined` or `null`, and callers
  dereference it.
- **Promise and callback settlement.** Every path resolves or rejects the
  promise, or calls the callback exactly once. Watch for a new early return
  inside `new Promise(...)`, a callback skipped on the error path, or one fired
  twice when both the success and the `finally` path call it.
- **Sync versus async.** A function callers treated as synchronous became
  `async`, and callers do not `await` it, so errors become unhandled rejections
  and ordering changes. A callback that always fired asynchronously now fires
  synchronously on a cache hit, before the caller finishes setting up.
- **Throw versus return.** Callers have no `try` because the function never
  threw. The patch adds a `throw`. Or callers rely on a rejection to detect
  failure, and the patch now catches and returns a default.
- **Paired resources.** `addEventListener` and `removeEventListener`,
  `Services.obs.addObserver` and `removeObserver`, `setTimeout` and
  `clearTimeout`, `register*` and `unregister*`, an `AsyncShutdown` blocker added
  and removed, an `AbortController` created and aborted. The patch adds one half
  without the other, or adds an early return or `throw` between them with no
  `try`/`finally`.
- **Preconditions guaranteed by callers.** The function skips a null check
  because every caller already checks. The patch adds a caller that does not.
- **Invariants between fields.** Two fields kept in sync, such as `#items` and
  `#itemsById`, or a count and the collection it counts. The new path updates
  one and not the other.
- **Notification order.** Observers, events, or telemetry fire after the state
  they describe is committed. The new path notifies first, or notifies on the
  failure path as if it succeeded.
- **Idempotency.** `init()`, `uninit()`, or a listener registration was safe to
  call twice. The new path makes a second call double-register or throw.
- **Lifetime.** A JSWindowActor, window, or browser that can go away during an
  `await`. A path that uses `this.browsingContext`, `this.contentWindow`, or a
  cached DOM node after the `await` without checking it still exists, when
  sibling code does check.
- **Readiness and event ordering.** Verify which Gecko event marks the state a
  consumer needs. For navigation, distinguish a request starting, a document
  committing, a same-document update, and a load that never replaces the
  document. For rendering, confirm where the event falls relative to the
  required style, layout, or paint phase. Check sibling entry points for the
  same guarantee.
- **Shared identity and status.** Trace what happens when two callers share a
  key or now get distinct keys. Check collisions, accidental serialization,
  and overlapping resource lifetimes. When an object becomes reusable after
  shutdown, compare its reported status with what existing readiness checks
  and methods actually do.
- **Message shape across processes.** A parent actor reads fields the child
  actor's message does not always send, or the other way round.

## External input

- **Site heuristics.** Try selectors and ranking rules against representative
  real page shapes, including plausible alternatives or missing data. Check
  what happens when a site changes its markup. Keep regression fixtures local
  and assert that the intended result wins over a realistic competing result.
- **Parsing and normalization.** Identify which layer owns normalization and
  whether equivalent fields get equivalent treatment. Check allowed URL
  schemes, size limits, and what the result signals when data is invalid,
  dropped, or truncated.

## Not a finding

- A contract that is already written down and checked, such as a typed
  parameter with an assertion. `js-craft.md` covers those.
- A path that cannot be reached. Show the reachable input or interleaving, or
  report it as `question`.
- A pre-existing break the patch leaves unaffected. Anchor findings to the
  change that affects the contract.

## Reporting

Name three things in each finding: the contract, the evidence for it, and the
path that breaks it. For example: "`getTabs()` never returns null (all three
callers call `.map` on it directly). The new `if (!this.#window) return;` at
foo.mjs:52 returns `undefined`." Rate it `issue` when the path is reachable,
`question` when you can't tell. The fix restores the contract (return `[]`,
settle the promise, add the `finally`). Prefer that to changing the callers.
