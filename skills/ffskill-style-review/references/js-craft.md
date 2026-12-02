# JS and TypeScript craft

## Keep shapes simple for the type checker

Monomorphic shapes make type checking and reading easier. Lead with that
argument.

- A function returning a string on one path and an object on another. Split it or
  normalize the return when callers expect one shape. Keep a discriminated
  union when callers need to distinguish meaningful variants.
- A field assigned outside the constructor, or on some paths only. Initialize
  every field an instance will hold in the constructor or as a class field, so
  the documented type is the true type.
- `delete obj.prop`. Assign `null`, or use a `Map` when the key set is dynamic.
- A plain object used as a dictionary with runtime string keys. Use `Map` or
  `Set`.
- `Object.assign(this, caller.data)` in a constructor, which makes the shape a
  function of the caller's input.
- Arrays with holes or mixed element types.

## Types must match reality

A documented type that lies is worse than a missing one.

- A field typed `{string}` that reads `undefined` before first assignment,
  because the constructor does not set it. Either initialize it or type it
  `{?string}`.
- A parameter documented optional that the implementation requires.
- `{object}` where a real type fits: `{Map<string, ChunkResolver>}`,
  `{Promise<string[]>}`, `{?Window}`, `{Record<string, ToolHandler>}`.
- A module constant with no doc comment. Give it a `/** */` comment with
  `@type`.
- An inline `/** @type {Element} */` cast where a typed accessor such as
  `asElement` exists.

## TypeScript, declarations, and type-checked JS

- Reuse the type owned by the API, generated binding, or schema. Check
  parameters, returns, callbacks, event payloads, and collection elements
  against real producers and consumers. Model optional fields and nullability
  to match runtime behavior. Let accurate local inference stand.
- Flag explicit and implicit `any`, including `as any` and broad generic
  defaults that erase a known shape. Use the actual type or a constrained
  generic when an API preserves a caller-supplied type.
- Flag `unknown` where the shape is known or where the value stays untyped
  past its boundary. Raw JSON, external messages, and thrown values may enter
  as `unknown`. Validate or narrow them where they enter and pass a concrete
  type onward.
- Flag double casts such as `as unknown as Result`, unchecked non-null
  assertions, and suppression comments that hide a type mismatch. Prefer a
  typed API, a corrected declaration, or a runtime check that proves the shape.

## API design

- Return `T | null`. Do not signal absence with a blank string or a falsy
  value: `Promise<ExtractionResult | null>`, where the caller would otherwise
  truthy-check the content.
- Put defaults in the parameter list, not the body.
- Set a default at the boundary that owns it. Flag pass-through layers that
  restate the same default without changing behavior.
- `??` over `||`. `||` falls through on any falsy value, `??` only on `null` or
  `undefined`.
- No `.bind()` on a static method, which wastes an allocation. You need `bind`
  only when passing an instance method elsewhere.

## Naming

- **Spell words out.** `newline`, not `nl`. Abbreviations make the code harder
  to search.
- **Say what the value is.** `setTimeout` returns a `timeoutId` of type
  `number`, not a timer or a task.
- **Get the units right.** String length counts code units, which do not map
  1:1 to characters, so `MAX_CHARS` and `MAX_CHARACTERS` are both wrong.
- **`maybeX` when the function may decline.** Example: `maybeAddLink`.
- **Keep the domain word that explains why the code exists**, such as
  `metadata` in a function name.
- **Drop names that describe a mechanism and say nothing.** "Handle" tells the
  reader nothing. Rename it or document it.
- Prefer the specific type name: `EngineRunRequest` over `MLRequest`.

## ES2024+

| Hand-rolled | Use |
| --- | --- |
| a `{promise, resolve, reject}` deferred, `PromiseUtils.defer()` | `Promise.withResolvers()` |
| `arr[arr.length - 1]` | `arr.at(-1)` |
| reverse loop to find the last match | `findLast`, `findLastIndex` |
| a `reduce` that buckets by key | `Object.groupBy`, `Map.groupBy` |
| `obj.hasOwnProperty(k)` | `Object.hasOwn(obj, k)` |
| `for await` collecting into an array | `Array.fromAsync` |
| manual deep copy | `structuredClone` |
| `if (!x) x = v` | `x ??= v` |
| wrapping to preserve context | `new Error(msg, { cause })` |
| racing two signals by hand | `AbortSignal.any([a, b])` |
| `var`, `function` hoisting | `let`, `const`, arrows |

Counter-rule: `toSorted`, `toReversed`, `toSpliced` and `with` allocate a copy.
On a hot path or a large array the in-place form is correct. Say so instead of
flagging it.

## Tests

Flag only these here. A deep test review belongs to the `ffskill-write-cheatproof-test` skill.

- Include-style assertions where the test could assert the whole output with
  `Assert.deepEqual`. The reader then sees the output without running the code.

  `Assert.deepEqual` treats `null` and `undefined` as equal, so reach for
  `strictEqual` when absence is the point.
- A new property in a `metrics.yaml` with no assertion, even one as weak as
  `>= 0`. Blocking.
- A changed telemetry value or label that the existing assertion cannot
  distinguish. Check that the recorded value matches the metric definition and
  use an input whose expected result exercises the changed field.
- An assertion of a required property guarded by a check for that same
  property. Make absence fail. Give each fixture source distinct values when
  the test needs to prove where a result came from.
- A new task that duplicates an existing invariant or lives outside the tests
  for that behavior. Prefer the existing suite and the lightest harness that
  exercises the real boundary. Keep small fixtures explicit. Use a case table
  when several inputs exercise the same contract.
- A fixed sleep to reach an event or deadline. Wait for the event or control
  the clock or deadline. For ordering bugs, drive both events explicitly and
  use a targeted `--verify` run when evidence of flakiness matters.
- One `add_task` carved into sections by comment separators. Split it into
  several `add_task` calls.
- A workaround hiding a real failure. Remove it and check whether the failure
  still occurs.
- A security-relevant test asserting no security property.
- A test that cannot distinguish the mechanism it claims to prove. Example: a
  test for stopping extraction early, when post-processing truncates to
  `maxLength` and yields the same result either way.
