# Performance

Two rules come first: measure before you claim, and add no complexity for a
cold path.

## Measure before claiming

Flag a performance claim that has no measurement behind it.

- A patch or comment asserting something is faster, citing no profile,
  benchmark, or prior art. Ask how the author validated it.
- A new profiler marker submitted without a linked profile showing the marker
  in practice.

## Leave cold paths alone

Revert a micro-optimization that adds complexity on a path that is fast enough
on the slow JS path, such as hoisting small objects out of a function.

Draw the line at parse and compile cost, not allocation:

- **Hoist** what gets re-parsed or re-compiled per call, regexes above all. In
  hot code, move the regex to a named variable at the top of the file.

  `Intl.*` formatters carry comparable setup cost.
- **Leave inline** cheap literals, small objects, and closures on paths that run
  a bounded number of times. Hoisting them costs readability and buys nothing.
- **Cache statically** a value computed once that never changes, on the class,
  where the reader can see the caching.

Flag an un-hoisted regex in hot code. Flag a hoisted object literal in cold code.
Before you flag hoisting, check whether the regex should
exist at all (Regex in `hygiene.md`). Replacing it with a built-in beats caching
it.

## Cost that should vanish when disabled

Logging should be a no-op when turned off. JS evaluates the arguments before
the call, so a `JSON.stringify` in a log call costs the same when the logger
discards the result.

## Early exit over trim-after

Push the limit into the traversal instead of extracting everything and cutting it
down. A `maxLength` option should stop the walk once it reaches the threshold.

Same shape: `filter` before `map`, `some` instead of `filter(...).length`, a loop
that stops instead of `map(...).find(...)`.

## Big-O

Name the input that grows, the current bound, and the bound you propose. A
quadratic over a list of length 3 is not a finding. Say so instead of reporting
it.

- A linear scan inside a loop over the same data: `includes`, `indexOf`, `find`,
  or a nested loop. Build a `Set` or `Map` once outside.
- `shift()` or `splice(0, 1)` as a queue drain. `unshift()` in a loop.
- String `+=` accumulating a large result. Push and `join("")`.
- `Object.keys`, `entries`, or `values` recomputed per iteration.
- `sort()` inside a loop, or re-sorting a sorted list.
- `concat` or spread-merge inside a `reduce`, which copies at O(n²).
- Repeated DOM queries in a loop where one lookup outside suffices.
- `structuredClone` or `JSON.parse(JSON.stringify(x))` per iteration.
- Membership tests want a `Set`. Keyed lookup wants a `Map`. Object keys that
  must not leak want a `WeakMap`.

## Bounds and cancellation

Anything sized by network input, page content, token stream, tab count, or
profile data is unbounded.

- A cache, map, or array keyed by such input with no cap and no eviction.
- A resolver or callback registry that shrinks only on the success path. An error
  or abort path that skips cleanup leaks entries.
- A listener or observer added per item and never removed.
- **A timeout that does not cancel the work.** When `Promise.race()` resolves
  with the timeout, the underlying operation can stay pending. For an async
  generator, `return()` can queue behind a blocked `next()`. Trace abort to
  the underlying read and check that teardown can finish with a stalled peer.
- **Recovery that repeats expensive work indefinitely.** Trace a reproducible
  failure through repeated user actions. Check the retry bound and when it
  resets. When identity or caching changes, check how many heavy resources
  can coexist and what releases them after use.

## Browser UI styles

For selectors affected by frequently toggled state, check the scope of style
invalidation. A shorter selector can still cause a whole subtree to restyle
each time a selection moves. Verify which subtree can be affected before
reporting the cost.

## Latency

`await` in a loop over independent work serializes it. Collect the promises and
`Promise.all`, or bound the concurrency on purpose.
