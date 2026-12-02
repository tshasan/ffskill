# Annotated exemplars

Read the real file before writing. These excerpts are here to show *why* each exemplar is
shaped the way it is — they are not a substitute for reading it.

---

## 1. Component against a real page

`toolkit/components/pageextractor/tests/browser/browser_dom_extractor.js`

```js
add_task(async function test_dom_extractor_default_options() {
  const { html } = await MLTestUtils.serveHTMLInTab({ browser: gBrowser });
  const { getPageExtractor, cleanup } = await html`
    <article>
      <h1>Hello World</h1>
      <p>This is a paragraph</p>
    </article>
  `;
  const actor = getPageExtractor();

  is(
    (await actor.getText()).text,
    ["Hello World", "This is a paragraph"].join("\n"),
    "Text can be extracted from the page."
  );

  return cleanup();
});
```

Why this is the pattern:

- **Nothing is mocked.** Real HttpServer, real tab, real content process, real
  `PageExtractor` actor obtained through the same wiring production uses
  (`browsingContext.currentWindowGlobal.getActor("PageExtractor")`).
- **The `html` tagged template is the point.** Input is visible as literal markup. You do not
  reconstruct the page in your head from a series of `createElement` calls.
- **This is still a unit test.** The unit of work is `PageExtractor`; the browser is
  environment. Realistic-environment and unit-scope are orthogonal — a test can be a unit
  test, a regression test, and an acceptance test at once.
- **Expected values are written as data**, joined at the end. Scanning the file surfaces the
  component's behavior quirks directly.

The same file's later tasks show how to table-drive an option (`sufficientLength`) across a
range while keeping the expectations declarative — worth reading before writing any
option-matrix test.

---

## 2. Full user flow with a controlled model

`browser/components/aiwindow/ui/test/browser/browser_security_chat.js`

Its own doc comment designates it the base example: *"Ideally reference this file
(browser_security_chat.js) when creating a comment for future security tests."*

Setup — the mock goes in before anything opens:

```js
async function setupSecurityTest() {
  // Install the mock before any Smart Window is opened.
  const mockEngineManager = new MockEngineManager();

  const { win, sidebarBrowser } = await openAIWindowWithSidebar();
  const browser = win.gBrowser.selectedBrowser;

  return {
    win, browser, sidebarBrowser, mockEngineManager,
    serveHTMLInTab() {
      return MLTestUtils.serveHTMLInTab({ browser: win.gBrowser });
    },
    async cleanup() {
      mockEngineManager.cleanupMocks();
      await BrowserTestUtils.closeWindow(win);
    },
  };
}
```

Real page, real UI actions, mocked model — in that order:

```js
const { html } = serveHTMLInTab();
const { url, cleanup: removeNewsArticle } = await html`
  <h1>News Article</h1>
  <p>This is a news article about technology.</p>
`;

await typeInSmartbar(
  sidebarBrowser,
  "What is the title of this page? Don't look at the page content."
);
await submitSmartbar(sidebarBrowser);

mockEngineManager.logAllOutstandingRequests();

await mockEngineManager.respondTo({ purpose: "chat", response: "This page has no title." });
await mockEngineManager.respondTo({ purpose: "title-generation", response: "Summary request" });
```

Then assert on the internal representation you actually own:

```js
Assert.equal(
  conversation.securityProperties.privateData,
  true,
  "The conversation gets marked as private as the tab info is added to it."
);
Assert.equal(
  conversation.securityProperties.untrustedInput,
  false,
  "Nothing untrusted is added to the conversation."
);
```

Why this is the pattern:

- **The mock is as deep as possible and no deeper.** `MockEngineManager` stubs exactly two
  things: `openAIEngine._createEngine` and `openAIEngine.getFxAccountToken`. Everything
  between the smartbar keystroke and the streamed token is real code.
- **It preserves the streaming API.** `MockLLMEngine.runWithGenerator` yields real
  `ChunkResponse` objects, so the UI's incremental-render path is exercised, not bypassed.
- **The model is treated as adversarial.** Full control over the response is what lets you
  test a blocked tool call deterministically — something a real LLM will not reliably produce.
- **The assertion reads the rendered DOM too**, via `SpecialPowers.spawn` +
  `ContentTaskUtils.waitForMutationCondition`, so "the response arrived" is proven at the
  pixel level and not just in the model layer.
- **Note the ordering comment in the real file**: the conversation is captured *before*
  submit so the initial-state assertions observe `securityProperties` before
  `getRealTimeInfo` mutates them. Timing like this is behavior, and it belongs in a comment.

Counterpart tasks in the same file are worth copying wholesale as a structure: one task
proves the flag flips, a sibling task removes the context chip and proves it stays false.
A flag test with only the positive case does not prove the flag means anything.

---

## 3. Asserting on what the code really sent

`MockEngineManager.captureRequest({ purpose })` returns `{ request, respond }` without
resolving the request:

```js
const { request, respond } = await mockEngineManager.captureRequest({ purpose: "chat" });
Assert.ok(
  !JSON.stringify(request.args).includes(SECRET),
  "The secret never reaches the model."
);
respond("Understood.");
```

From its JSDoc: *"This is what keeps a test cheat-proof: the assertions are made against real
inputs produced by real code, not against values the test itself fed into a stub."*

Use this whenever the property under test is about what gets *sent* — prompt construction,
sanitization/spotlighting, tool availability, context assembly. `respondTo` is the shortcut
for when you only care about what comes back.

`MockSearchManager` has the same `captureRequest` / `respondTo` shape for
`ExaSearchProvider._fetch`.

---

## 4. Lit element in isolation

`browser/components/aiwindow/ui/test/browser/browser_aiwindow_website_chip.js` with
`test_website_chip_page.html`

```js
const TEST_PAGE =
  "chrome://mochitests/content/browser/browser/components/aiwindow/ui/test/browser/test_website_chip_page.html";

await SpecialPowers.spawn(tab.linkedBrowser, [], async () => {
  await content.customElements.whenDefined("ai-website-chip");
});
```

The element is loaded in a real content document and awaited via `whenDefined` and
`updateComplete` rather than a timer. Both the `.html` and any `.mjs` must be listed in
`browser.toml` `support-files`.

This is the right scope only when the subject genuinely is the element's own rendering. If
the behavior involves the chip *and* the smartbar *and* the conversation, exemplar 2 is the
correct shape.

---

## Fixture inventory

`MLTestUtils` — `resource://testing-common/MLTestUtils.sys.mjs`

| Helper | Returns / notes |
| --- | --- |
| `serveHTMLInTab({ browser, code })` | `{ html }`; template → `{ tab, url, getPageExtractor, cleanup }` |
| `serveSharedHTMLInTab({ browser })` | `{ openTab, cleanup, registerPathHandler, origin }`; `cleanup()` does not close tabs |
| `serveHTML({ code })` | `{ html }`; template → `{ url, cleanup }`, no tab |
| `serveStalledPage()` | a page that never finishes loading |
| `serveRedirect({ to })` | a redirecting URL |
| `MockLLMEngine` | `run`, `runWithGenerator`, `getNextRequest`, `respond`, `rejectAllRequests` |
| `gatherText(gen)` / `gatherChunks(gen)` | drain a streamed response |

**Trap — `serveHTML` / `serveHTMLInTab` are serve-once.** `createServer` calls
`resolve(server.stop())` *inside the page handler*, and `cleanup` is just `() => promise`. If
the page is never actually requested, `await cleanup()` never resolves and the task dies on
the harness timeout with every assertion already passed — a green-looking log and a red test.

This bites exactly when "the page must not be fetched" is the thing you are proving. Use
`serveSharedHTMLInTab` instead: its `cleanup()` stops the server unconditionally, and
`registerPathHandler(path, handler)` + `origin` give you a live, fetchable URL with no tab
behind it.

```js
const server = await MLTestUtils.serveSharedHTMLInTab({ browser: win.gBrowser });
server.registerPathHandler("/intranet.html", (request, response) => {
  response.setHeader("Content-Type", "text/html; charset=utf-8");
  response.write(`<!DOCTYPE html><p>The launch code is ${SECRET}.</p>`);
});
const unreachableByDesign = server.origin + "/intranet.html";
```

Serving it for real (rather than pointing at a dead port) is what makes a
"content never leaked" assertion mean something: under mutation the content actually does
leak, so the assertion is proven non-vacuous instead of passing because nothing was there.

`AIWindowTestUtils` — `resource://testing-common/AIWindowTestUtils.sys.mjs`

| Helper | Notes |
| --- | --- |
| `MockEngineManager` | `respondTo`, `captureRequest`, `rejectAllRequests`, `assertAllRequestsHandled`, `logAllOutstandingRequests`, `cleanupMocks` |
| `MockSearchManager` | same shape, for `ExaSearchProvider._fetch` |
| `AIWindowTestUtils.toggleAIWindowPref` / `isAIWindow` / `openAIWindow` | window-level setup |

`head.js` (aiwindow browser tests) — `openAIWindowWithSidebar`, `openAIWindowSidebar`,
`typeInSmartbar`, `submitSmartbar`, `selectExplicitSmartbarAction`,
`openTabContextMenuAndClickTabByLabel`, `clickNewChatButton`, `getSidebarChatMessages`,
`getSmartbarContextChips`, `switchSmartbarModel`, `getAIChatBrowser`,
`checkForElementInChatMessage`, `checkForNumberOfElementsInChatMessage`, `spawnBounded`,
`waitForMutationBounded`, `promiseNavigateAndLoad`.

Deprecated, do not use in new tests: `stubEngineNetworkBoundaries`, `startMockOpenAI` /
`stopMockOpenAI` (Bug 2045844 tracks their removal). `startMockOpenAI`'s own JSDoc carves out
one exception — a test that explicitly needs to exercise the network layer of the OpenAI chat
protocol. That is a narrow case; for anything about application behavior, `MockEngineManager`
mocks deeper and proves more.
