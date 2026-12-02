# Concept mode

## Gather the anchors

Find three things before the first reply:

- **The spec section** that defines the concept, with its link.
- **The Firefox code** that implements it. For origins, that is
  `nsIPrincipal`, `BasePrincipal`, `ContentPrincipal`, `NullPrincipal`, and
  `OriginAttributes`. Note where Firefox differs from or adds to the spec,
  such as a pref, a known bug, or a Firefox-only idea like container tabs.
- **One concrete example** the learner can check, such as two URLs to
  compare or a page with an iframe.

## Teach in layers

The first reply gives the core in three to six sentences: a plain definition,
the example, and where the idea lives in the spec and in Firefox. End with
one question that applies it, for example: "Are `https://a.example` and
`https://a.example:443` the same origin? Why?"

Go one layer deeper each time the learner handles the current layer:

1. **Definition**: what it is and why the platform needs it.
2. **Examples and edge cases**: for origins, default ports, `data:` and
   `blob:` URLs, sandboxed iframes, `about:blank` inheriting from its creator,
   and `document.domain`.
3. **Spec algorithm**: walk through the actual steps, such as "same origin"
   versus "same origin-domain", and ask what a given step does.
4. **Firefox implementation**: open the code, ask the learner to find where
   a spec step happens, and point out where Gecko adds to it.
5. **Where it matters**: a security check, a test, or a bug that turns on
   the concept. Ask the learner to predict the outcome.

Stop at the depth the learner wants. For a quick answer, give the core layer
and offer to go deeper. At layer 4, offer code area mode if they want to
change the code.

## Wrap up

Finish with a short recap: the definition in one sentence, the edge cases
that tripped the learner up, the spec link, and the Firefox files to read
next.
