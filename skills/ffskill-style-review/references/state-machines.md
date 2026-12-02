# Implicit state machines

An object whose behavior depends on what happened to it earlier is a state
machine, whether or not the code says so. When the states live in scattered
booleans, nullable fields, and early returns, you cannot list the states, the
legal transitions, or what happens when an event arrives in the wrong one.

`simplicity.md` still outranks this file. First ask whether the code needs to
remember a lifecycle at all.

## Remove state when possible

- **Derive a value from its source of truth.** If `isLoading` always means a
  request is pending, use the existing request or promise. Check that both
  representations have the same lifetime and meaning before suggesting removal.
- **Keep per-operation state local.** If a flag exists only to coordinate steps
  in one async operation, see whether straight-line control flow, a local
  value, or `finally` covers the same paths. Preserve cancellation and stale
  completion handling when operations overlap.
- **Reuse the existing lifecycle.** Check whether the owning object, request,
  or signal already exposes the status the caller needs before adding another
  set of transitions.

## What to look for

- **Flags that encode one mode between them.** Two or more booleans such as
  `#isLoading`, `#isReady`, `#hasError`, `#destroyed`, where only some
  combinations are legal. Ask what `#isLoading && #hasError` means. When the
  answer is "that can't happen", check whether one of the flags can be
  derived. If the modes need to be stored, model them together.
- **A nullable field standing in for a state.** `this.#pendingRequest = null`
  meaning idle, non-null meaning busy, while a separate flag says whether the
  result arrived. Two fields, three states, one of them unnamed.
- **String or number states with no defined set.** `this.state = "fetching"`
  assigned in one method and compared against `"loaded"` in another, with
  nothing listing the values. A typo becomes a new state.
- **Check, then await, then set.** `if (this.#running) return;` followed by an
  `await` before `this.#running = true`. Two callers both pass the check. The
  same goes for a `#destroyed` or `#cancelled` flag that is not rechecked after
  each `await`: the object is torn down mid-operation and keeps writing.
- **Handlers branching on accumulated history.** An event listener or observer
  whose body is a ladder of `if (this.#a && !this.#b)` conditions. Each new
  event adds a flag and doubles the combinations nobody tested.
- **Transitions spread across the file.** The same flag set to `true` in three
  methods and reset in two others, so no single place says how the object moves
  from one state to the next.
- **Reset code that misses a flag.** A `reset()`, `uninit()`, or error path that
  clears some state fields but not all of them, leaving the object in a
  combination no other path produces.

## Not a finding

- A single boolean with two meaningful values (`#initialized`) and no
  interaction with other state.
- A cache or memo field. It holds a value, not a mode.
- Code the diff does not touch. Point at the `+` lines that add a flag, a
  transition, or a check, even when the machine predates the patch.

## When the lifecycle needs stored state

- Use a single field with a literal union for mutually exclusive modes. In
  TypeScript, use a discriminated union when each mode has different required
  data. In JS, document the same shape with JSDoc. Plain strings are enough
  for a mode without associated data:

  ```js
  /** @type {"idle" | "loading" | "ready" | "failed" | "destroyed"} */
  #state = "idle";
  ```

- Transitions at the event that causes them, each checking the state it expects
  to leave. After an `await`, confirm this is still the same operation if a new
  one could have entered the same state in the meantime.
- Data that belongs to one state set and cleared with it. A result field that
  is only meaningful in `"ready"` gets cleared on every exit from `"ready"`.
- Report removable state as a `suggestion`. Report a reachable illegal
  combination or a check-await-set race as an `issue` and name the
  interleaving that triggers it.
