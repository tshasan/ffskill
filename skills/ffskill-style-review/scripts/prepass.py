#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0

"""Cheap mechanical pre-pass over a unified diff.

Usage: prepass.py DIFF

Prints `path:line  rule  text` for added lines matching a known pattern. These
are leads for the review agents, not findings: an agent still has to confirm
each one against its checklist.
"""

import re
import sys

JS_SUFFIXES = (".js", ".mjs", ".jsx", ".ts", ".tsx")

# Code no human wrote in this patch: vendored or generated.
SKIPPED_PATHS = re.compile(
    r"(?:^|/)(?:third_party|node_modules|generated|vendor)/"
    r"|\.min\.js$"
)

STRING_LITERAL = re.compile(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`")

# (rule, pattern) pairs, matched against the text of each added JS line.
RULES = [
    ("regex-literal", re.compile(r"(?:^|[=(,:!&|?{};]|return)\s*/(?![/*\s])(?:\\.|[^/\n])+/[dgimsuvy]*")),
    ("regex-constructor", re.compile(r"\bnew RegExp\(")),
    ("or-default", re.compile(r"[^|]\|\|\s*(?:\"|'|`|\d|\[|\{|null\b|undefined\b|false\b|true\b)")),
    ("or-undefined", re.compile(r"\|\|\s*undefined\b")),
    ("console-log", re.compile(r"\bconsole\.log\(")),
    ("test-only-skip", re.compile(r"\.(?:only|skip)\(")),
    ("delete-prop", re.compile(r"\bdelete\s+[\w$.\[\]\"']+")),
    ("has-own-property", re.compile(r"\.hasOwnProperty\(")),
    ("length-minus-one", re.compile(r"\[\s*([\w$.]+)\.length\s*-\s*1\s*\]")),
    ("while-true", re.compile(r"\bwhile\s*\(\s*true\s*\)")),
    ("object-freeze", re.compile(r"\bObject\.freeze\(")),
    ("promise-defer", re.compile(r"\bPromiseUtils\.defer\(")),
    ("var", re.compile(r"^\s*var\s")),
    ("json-clone", re.compile(r"JSON\.parse\(\s*JSON\.stringify\(")),
    ("bind", re.compile(r"\.bind\(")),
    ("innerHTML", re.compile(r"\.(?:innerHTML|outerHTML)\s*=")),
    # Leads for the state lens: boolean flags and string states on `this`.
    ("state-flag", re.compile(r"\bthis\.#?_?\w+\s*=\s*(?:true|false)\b")),
    ("state-string", re.compile(r"(?:[sS]tate|[sS]tatus|[pP]hase|[mM]ode)\b\s*(?:={1,3}|!==?)\s*[\"'`]")),
    # Leads for the contract lens: resources that need a matching teardown.
    ("pair-listener", re.compile(r"\.(?:add|remove)(?:EventListener|Observer|MessageListener|Listener|ProgressListener)\(")),
    ("pair-timer", re.compile(r"\b(?:set|clear)(?:Timeout|Interval)\(|\bnew\s+AbortController\(")),
    ("pair-register", re.compile(r"\.(?:un)?register\w*\(|\.addBlocker\(|\.removeBlocker\(")),
    # Leads for the contract lens: where a new execution path starts.
    # Limit the scan to early exits and sync-to-async changes.
    ("path-early-return", re.compile(r"\bif\s*\(.*\)\s*\{?\s*return\b|^\s*return\s*(?:;|null\b|undefined\b|$)")),
    ("path-throw", re.compile(r"\bthrow\b")),
    ("path-catch", re.compile(r"\bcatch\b")),
    ("path-async", re.compile(r"\basync\s+(?:function\b|[\w$#]+\s*\(|\()")),
    ("state-guard", re.compile(r"^\s*if\s*\(\s*!?this\.#?_?\w+\s*\)\s*(?:\{\s*)?return\b")),
]

# Rules that only make sense inside comments.
COMMENT_RULES = [
    ("todo-no-bug", re.compile(r"\b(?:TODO|FIXME|XXX)\b(?!.*\b[Bb]ug\s*\d)")),
    ("section-banner", re.compile(r"//\s*[-=*]{3,}")),
]

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def main(diff_path):
    path = None
    line = 0
    with open(diff_path, encoding="utf-8", errors="replace") as diff:
        for raw in diff:
            text = raw.rstrip("\n")
            if text.startswith("+++ "):
                target = text[4:]
                path = None if target == "/dev/null" else target.removeprefix("b/")
                continue
            hunk = HUNK.match(text)
            if hunk:
                line = int(hunk.group(1))
                continue
            if path is None or text.startswith("--- "):
                continue
            if text.startswith("+"):
                if path.endswith(JS_SUFFIXES) and not SKIPPED_PATHS.search(path):
                    added = text[1:]
                    is_comment = added.lstrip().startswith(("//", "*", "/*"))
                    code = STRING_LITERAL.sub(lambda m: m.group(0)[0] * 2, added)
                    rules = COMMENT_RULES if is_comment else RULES + COMMENT_RULES
                    for rule, pattern in rules:
                        if pattern.search(added if is_comment else code):
                            print(f"{path}:{line}  {rule}  {added.strip()[:120]}")
                line += 1
            elif text.startswith(" "):
                line += 1


if __name__ == "__main__":
    main(sys.argv[1])
