# Review checklist

Run this against any test before reporting it done — yours or a generated one you are
reviewing. The question is never "does it pass". It is **"what would have to break for this
to fail?"** If the answer is "nothing realistic", the test is decoration.

## The kill questions

Ask these first. A "yes" to any one of them means rewrite, not tweak.

1. **Is the thing being asserted the thing the test itself supplied?** A stub that returns
   `true` feeding an assertion that the value is `true` is a tautology with extra steps.
2. **Is the component under test mocked, wholly or partly?** Mock the external service. Never
   the subject.
3. **Would this pass if the feature were deleted?** Mentally delete the implementation. If the
   test survives, it was testing the harness.
4. **Does it assert on implementation details** — private method call counts, internal call
   order, a sinon `calledWith` on your own code — rather than observable behavior?
5. **Is the mock boundary shallower than it needs to be?** Every layer you mock out is a layer
   you are no longer testing. `MockEngineManager` stubs two functions; if a new test stubs
   ten, ask what got skipped.
6. **Is a negative assertion vacuous?** `Assert.ok(!result.includes(SECRET))` passes just as
   happily when `SECRET` was never reachable, when the fetch silently errored, or when
   `result` is `""`. Set it up so the forbidden thing genuinely *could* appear, then confirm
   under mutation that it does. An "X never leaks" test that would pass with the feature
   ripped out is measuring nothing.

## Environment

- [ ] Real browser window, real content process. No xpcshell for UI or Smart Window behavior.
- [ ] Real page served over a real HttpServer (`serveHTMLInTab`), not a `data:` URI or a
      hand-built DOM, when page content is part of the subject.
- [ ] The subject is reached through the same wiring production uses — the real actor, the real
      component instance — not a fresh instance the test constructed with convenient arguments.
- [ ] `new MockEngineManager()` constructed *before* the window opens.

## Driving the UI

- [ ] Actions go through the UI a user touches: `typeInSmartbar`, `submitSmartbar`, a real
      `.click()` on a real button.
- [ ] Handles are accessible and user-visible where possible (role, label, visible text) over
      brittle structural selectors. Deep `shadowRoot.querySelector(".foo > :nth-child(3)")`
      chains in the test body are a smell; if a helper is missing, add the helper.
- [ ] The assertion checks user-observable state — rendered text, element presence — not only
      an internal field. Ideally both.

## Determinism

- [ ] Every wait is on a real condition (`waitForMutationCondition`, `whenDefined`,
      `updateComplete`), bounded so a stall fails fast with a readable message. Prefer
      `spawnBounded` / `waitForMutationBounded`.
- [ ] No bare `setTimeout` or fixed sleep used to sidestep a race.
- [ ] No dependence on a live external service. Nothing that can flake on someone else's uptime.
- [ ] `logAllOutstandingRequests()` removed or intentional; `assertAllRequestsHandled()`
      considered so a silently unhandled request cannot masquerade as a pass.

## Readability

- [ ] Input is declarative. A reader sees the page and the prompt as literals, without
      simulating imperative setup.
- [ ] Assertion messages are sentences stating the proven behavior, not the mechanism.
      Good: `"The conversation gets marked as private as the tab info is added to it."`
      Bad: `"privateData === true"`.
- [ ] The doc comment names the unit of work and cites the exemplar it mirrors.
- [ ] Non-obvious ordering or timing is explained in a comment — that ordering is behavior.
- [ ] Comments are otherwise minimal, per the tree's `AGENTS.md`.

## Coverage shape

- [ ] For any boolean or flag: both the positive and the negative case exist. A flag test with
      only the true case does not prove the flag means anything.
- [ ] For anything about data reaching the model: asserted with `captureRequest`, against the
      real constructed request.
- [ ] For a bug fix: the test mirrors the STR order and would have failed before the fix.

## Plumbing

- [ ] New `.html` / `.mjs` / `head_*.js` support files added to the adjacent `browser.toml`
      `support-files`. Missing entries pass locally and fail only in CI.
- [ ] No `stubEngineNetworkBoundaries` / `startMockOpenAI` in new tests (deprecated, Bug 2045844).
      Sole exception: the test's subject genuinely is the OpenAI chat network protocol, stated
      in the doc comment.
- [ ] Full teardown: `cleanupMocks()`, `BrowserTestUtils.closeWindow(win)`, every fixture
      `cleanup()`, every added tab removed.
- [ ] `./mach format` run on the new file.

## Mutation proof

The checklist above is static analysis. This is the actual evidence.

```
./mach test --headless <path>   -> GREEN
break the code under test       (edit the source, not the test)
./mach test --headless <path>   -> RED       <-- the load-bearing step
revert the break
./mach test --headless <path>   -> GREEN
```

Choose a break that resembles a plausible regression: flip the flag the assertion reads, drop
the sanitizer call, return early from the handler, delete the line that attaches tab info.

- [ ] The mutation was performed and the test went red for the *expected* reason — read the
      failure message, do not just note the exit code. A test that fails because setup threw
      is not proving what you think.
- [ ] The break is fully reverted and the test is green again.
- [ ] The mutation used is stated in the report, so a reviewer can repeat it.

If the test stayed green under mutation: it is worthless. Rewrite or delete it. Do not report
it as coverage.
