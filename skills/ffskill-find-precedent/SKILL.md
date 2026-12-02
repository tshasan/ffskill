---
name: ffskill-find-precedent
description: Find an existing Firefox or Gecko helper, implementation, or test to reuse. Use when someone asks how Firefox already handles a behavior, whether a helper exists, or which in-tree example to follow before writing a patch.
license: MPL-2.0
---

# Find a Firefox precedent

Answer the implementation decision first. Name the symbol to reuse, show a caller in the same situation, and explain the condition that makes it fit.

1. Identify what the caller needs. A chrome-window helper, a content actor, and a browser test fixture can all sound like matches for “open a tab.” Use the requested process, lifetime, and observable result to narrow the search.
2. Follow the checkout’s search guidance. Start in the owning component and its likely shared layer. Use Searchfox text queries scoped by path for front-end JS, markup, and Fluent strings. For indexed native symbols, follow definitions and callers. Check branch-specific changes in the local checkout.
3. Read the definition **and a real use**. Follow the import, registration, or manifest if that is what makes the example work. For a test fixture, check who constructs it, the assertion it enables, and who cleans up. For production code, check that the API is available in the caller’s process and handles the required inputs.
4. Cite the definition and caller by symbol and location. Use a revision-pinned Searchfox link when sharing indexed code, or a local path for work on the branch. If the closest candidate falls short, name the missing behavior and where you looked. A search result alone is insufficient grounds to recommend an API.

For a mochitest that needs several pages on one server, `searchfox-cli -q 'serveSharedHTMLInTab' -p 'browser/components/aiwindow/ui/test/browser/' -l 5 --permalink` finds callers. Read one alongside `MLTestUtils.serveSharedHTMLInTab`. The fixture stops the server. The caller owns the opened tabs. That detail decides whether copying the example will leak tabs into the next test.

One agent usually handles the lookup. When the question spans independent components, two read-only searches can run in parallel if the host supports delegation. Reconcile both against the same checkout. A lookup request ends with the recommendation and its evidence.
