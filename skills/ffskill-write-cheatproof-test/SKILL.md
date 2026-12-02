---
name: ffskill-write-cheatproof-test
description: Write a cheat-proof end-to-end test in the Firefox tree — one that runs the real code in a realistic environment (real browser, real server, real UI) and mocks only the expensive external boundary. Use when asked to write, add, or fix a test for Firefox front-end or Smart Window / AI Window / PageExtractor code; when a generated test needs review for whether it actually proves anything; or when reproducing a bug as a test (STR/ER/AR). Trigger on "write a test for X", "add test coverage", "reproduce this bug as a test", "is this test cheat-proof", "does this test prove anything".
license: MPL-2.0
---

# Cheat-proof tests

One rule: **if the test passes, it must prove the code works when it leaves the harness.**

A test that passes because it was mocked into passing is worse than no test — it convinces a
domain expert that broken code works. Language models are very good at writing
plausible-looking tests. This skill exists to stop that.

Corollary: **patterns are stronger than prompts.** Do not invent a testing approach from
this document. Find the exemplar, read it, mirror it. The exemplars below already encode
where the acceptable mock boundary is; that judgment is in the code, not in prose.

## The method

Do these in order. Do not skip step 1 or step 5.

1. **Pick the exemplar** from the index below and `Read` it in full, plus its `head.js`.
2. **State the unit of work** in one sentence — the component whose behavior you are proving.
   Everything above it is environment, not subject.
3. **Reuse the vocabulary** (below). If no helper exists for a seam you need, that is a
   signal to build the helper by hand, not to reach into internals from the test.
4. **Write declaratively** — the input should be readable without simulating imperative
   code in your head.
5. **Prove it can fail** — the mutation loop below. Non-negotiable.
6. **Cite the exemplar** in your report and in the test's doc comment.

## Exemplar index

| Testing this | Read and mirror |
| --- | --- |
| A component against a real web page | `toolkit/components/pageextractor/tests/browser/browser_dom_extractor.js` |
| A full user flow through the Smart Window UI, with a controlled LLM | `browser/components/aiwindow/ui/test/browser/browser_security_chat.js` |
| Security properties (private data / untrusted content) | `browser/components/aiwindow/ui/test/browser/browser_security_chat.js` — the base example; its own doc comment says to cite it |
| A tool call being made or blocked | `browser/components/aiwindow/ui/test/browser/browser_security_run_search.js` |
| What the real code actually sent to the model | `MockEngineManager.captureRequest()` — see `AIWindowTestUtils.sys.mjs` |
| The mock LLM engine API itself | `toolkit/components/ml/tests/browser/browser_ml_mock_llm_engine.js` |
| A Lit custom element in isolation | `browser/components/aiwindow/ui/test/browser/browser_aiwindow_website_chip.js` + its `test_website_chip_page.html` |

Outside these areas, find the exemplar the same way: locate the nearest `browser.toml`, read
the `head.js` next to it, and pick the existing test that runs closest to real. If nothing
nearby is cheat-proof, say so rather than copying a bad neighbor.

See [annotated exemplars](references/exemplars.md) for fixture details and
the [review checklist](references/review-checklist.md) when reviewing a test.

## Vocabulary

Use these names. They are the encoded boundary between acceptable environment and
application internals — that is the whole reason they exist.

**Real page in a real tab** — `MLTestUtils` (`resource://testing-common/MLTestUtils.sys.mjs`)

```js
const { html } = MLTestUtils.serveHTMLInTab({ browser: gBrowser });
const { tab, url, getPageExtractor, cleanup } = await html`
  <h1>News Article</h1>
  <p>This is a news article about technology.</p>
`;
```

- `serveHTMLInTab({ browser })` — real HttpServer, real tab. Returns `{ html }`; the tagged
  template returns `{ tab, url, getPageExtractor, cleanup }`.
- `serveSharedHTMLInTab({ browser })` — one server, many tabs via `openTab({ title, body })`.
  `cleanup()` stops the server but does **not** close the tabs.
- `serveStalledPage()`, `serveRedirect({ to })` — for load-timeout and redirect behavior.

**Controlled language model** — `AIWindowTestUtils` (`resource://testing-common/AIWindowTestUtils.sys.mjs`)

```js
const mockEngineManager = new MockEngineManager();   // before any Smart Window opens
await mockEngineManager.respondTo({ purpose: "chat", response: "This page has no title." });
```

- `new MockEngineManager()` — must be constructed **before** the window opens.
- `respondTo({ purpose, response })` — `response` is a string, an array of strings (streamed
  as chunks), or a full response object. Purposes seen in the tree: `chat`,
  `title-generation`, `convo-starters-sidebar`.
- `captureRequest({ purpose })` → `{ request, respond }` — assert on what real code actually
  sent (`request.args`, `request.tools`) *before* deciding the reply. This is the strongest
  cheat-proof move available: the assertion is against real inputs, not test-fed values.
- `logAllOutstandingRequests()` while debugging; `assertAllRequestsHandled()` and
  `rejectAllRequests()` to prove the run was clean.
- `MockSearchManager` — same shape, mocks only `ExaSearchProvider._fetch`.

**Driving the real UI** — `browser/components/aiwindow/ui/test/browser/head.js`

`openAIWindowWithSidebar(url)` · `typeInSmartbar(browser, text)` ·
`submitSmartbar(browser, { useButton })` · `openTabContextMenuAndClickTabByLabel` ·
`clickNewChatButton(win)` · `getSidebarChatMessages(sidebarBrowser)` ·
`getAIChatBrowser(browser)` · `checkForElementInChatMessage` ·
`spawnBounded` / `waitForMutationBounded` (bounded waits that fail fast with a clear
message instead of hanging until the harness aborts).

Drive the UI the way a user does — click the button, type in the field. Per Testing Library's
guiding principles, prefer accessible, user-visible handles over structural selectors. That
buys behavior correctness and cheat-proof accessibility at the same time.

## Hard rules

- **Never stub the code under test.** Mock the external service, not your own component.
  If the stub is what makes the assertion pass, the test proves nothing.
- **Never use `stubEngineNetworkBoundaries`** in new tests — it is `@deprecated` in `head.js`
  in favor of `MockEngineManager` (Bug 2045844). `startMockOpenAI` is likewise deprecated,
  with one documented exception: a test whose actual subject is the network layer of the
  OpenAI chat protocol. If you invoke that exception, say so explicitly in the doc comment.
- **Never write an xpcshell test for AI Window / Smart Window behavior.** These need a real
  window, real sidebar, real content process. Browser mochitest only.
- **No `waitForCondition` on a bare timer** to paper over a race. Wait on the actual
  condition, bounded.
- **Register new support files** in the adjacent `browser.toml` `support-files` list, or the
  test will fail only in CI.
- **Assertion messages are sentences** that state the behavior being proven, not the
  mechanism: `"The conversation gets marked as private as the tab info is added to it."`
- Clean up: `cleanupMocks()`, `BrowserTestUtils.closeWindow(win)`, and every `cleanup()` the
  fixtures handed you.

## Prove it can fail

A test you have only ever seen pass is not evidence. Run the loop:

```
1. ./mach test --headless <test path>          -> must be GREEN
2. break the code under test (one real edit)
3. ./mach test --headless <test path>          -> must be RED
4. revert the break
5. ./mach test --headless <test path>          -> must be GREEN again
```

Step 2 means editing the actual source file, not the test — flip the boolean the assertion
reads, drop the sanitizer call, return early from the handler. Pick a break that a plausible
future regression would look like.

**If step 3 stays green, the test is worthless — rewrite it or delete it.** Do not debug
around it, and do not report the test as done.

Save the exact mutation as a patch before applying it. Reverse only that patch
and verify that pre-existing changes are intact before running step 5.

Editing an existing JS/HTML test file needs no build step. But run `./mach build faster` if a
`.sys.mjs` was **added** (yours or someone else's, e.g. after a pull) — new files must be
packaged into the objdir or they fail to load at runtime with a misleading
`Failed to load moz-src:///…` and a stale, wrong test result. When a fixture behaves
impossibly, suspect a stale objdir before suspecting your test.

Redirect slow test output to a file under `artifacts/` and read it selectively rather than
piping through `tail` or `grep`.

## Reproducing a bug as a test

When handed STR / ER / AR, the test should mirror the STR almost line for line — same order,
same user actions, same page. The reader should be able to diff the bug report against the
test. Write the test first, watch it fail for the reported reason, then fix.

## Report

State: the unit of work, the exemplar you mirrored, the one thing mocked and why, and the
mutation you used to prove the test can fail. If any hard rule had to be bent, say which and
why — do not bury it.
